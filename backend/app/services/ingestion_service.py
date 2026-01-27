import uuid
import logging
from typing import List, Dict, Any
from datetime import datetime

from app.utils.csv_parser import CSVParser
from app.utils.normalization import Normalizer
from app.db.neo4j_client import neo4j_client
from app.db.postgres_client import postgres_client

logger = logging.getLogger(__name__)


class IngestionService:
    """Service for ingesting LinkedIn CSV uploads."""

    def __init__(self):
        self.csv_parser = CSVParser()
        self.normalizer = Normalizer()

    def process_upload(
        self,
        file_path: str,
        filename: str,
        uploaded_by: str,
        uploaded_by_email: str,
    ) -> Dict[str, Any]:
        """
        Process a CSV upload end-to-end.

        Args:
            file_path: Path to uploaded CSV file
            filename: Original filename
            uploaded_by: Name of uploader
            uploaded_by_email: Email of uploader

        Returns:
            {
                "upload_id": str,
                "status": str,
                "row_count": int,
                "persons_created": int,
                "companies_created": int
            }
        """
        upload_id = str(uuid.uuid4())

        try:
            # Step 1: Validate CSV structure
            validation = self.csv_parser.validate_csv_structure(file_path)

            if not validation["valid"]:
                error_msg = "; ".join(validation["errors"])
                postgres_client.update_upload_status(upload_id, "failed", error_msg)
                return {
                    "upload_id": upload_id,
                    "status": "failed",
                    "error": error_msg,
                }

            # Step 2: Create upload record in PostgreSQL
            postgres_client.create_upload({
                "id": upload_id,
                "filename": filename,
                "uploaded_by": uploaded_by,
                "uploaded_by_email": uploaded_by_email,
                "row_count": validation["row_count"],
                "status": "processing",
            })

            # Step 3: Create/get team member node in Neo4j
            team_member = neo4j_client.create_team_member({
                "email": uploaded_by_email,
                "name": uploaded_by,
                "role": "Sales",
            })

            # Step 4: Create upload node in Neo4j
            upload_node = neo4j_client.create_upload({
                "filename": filename,
                "row_count": validation["row_count"],
                "status": "processing",
                "uploaded_by_email": uploaded_by_email,
            })

            upload_node_id = upload_node["id"]

            # Step 5: Parse CSV
            connections = self.csv_parser.parse_csv(
                file_path, uploaded_by_email, upload_id
            )

            # Step 6: Store raw data in PostgreSQL
            postgres_client.insert_raw_connections(connections)

            # Step 7: Process each connection and create graph nodes
            persons_created = 0
            companies_created = 0
            companies_cache = {}  # Cache to avoid duplicate company creation

            for connection in connections:
                try:
                    person_id = self._create_person_node(connection, upload_node_id)
                    if person_id:
                        persons_created += 1

                        # Create company and relationship
                        company_name = connection.get("company") or connection.get("current_company")
                        if company_name:
                            if company_name not in companies_cache:
                                company = neo4j_client.get_or_create_company(company_name)
                                companies_cache[company_name] = company["id"]
                                companies_created += 1

                            company_id = companies_cache[company_name]
                            neo4j_client.create_works_at_relationship(person_id, company_id)

                except Exception as e:
                    logger.warning(f"Failed to process connection: {e}")
                    continue

            # Step 8: Update status
            postgres_client.update_upload_status(upload_id, "completed")

            logger.info(
                f"Upload {upload_id} completed: {persons_created} persons, {companies_created} companies"
            )

            return {
                "upload_id": upload_id,
                "status": "completed",
                "row_count": len(connections),
                "persons_created": persons_created,
                "companies_created": companies_created,
            }

        except Exception as e:
            logger.error(f"Upload processing failed: {e}")
            postgres_client.update_upload_status(upload_id, "failed", str(e))
            return {
                "upload_id": upload_id,
                "status": "failed",
                "error": str(e),
            }

    def _create_person_node(self, connection: Dict, upload_id: str) -> str:
        """Create person node in Neo4j."""
        # Check if person already exists (by email)
        email = connection.get("email")
        if email:
            existing = neo4j_client.get_person_by_email(email)
            if existing:
                # Link to upload
                neo4j_client.link_person_to_upload(existing["id"], upload_id)
                return existing["id"]

        # Create new person
        person_data = {
            "full_name": connection.get("full_name"),
            "first_name": connection.get("first_name"),
            "last_name": connection.get("last_name"),
            "email": connection.get("email"),
            "linkedin_url": connection.get("linkedin_url"),
            "current_title": connection.get("position"),
            "current_company": connection.get("company"),
            "connection_degree": "1st",  # Assume 1st degree from LinkedIn export
            "connected_at": connection.get("connected_on"),
        }

        person = neo4j_client.create_person(person_data)
        person_id = person["id"]

        # Link to upload
        neo4j_client.link_person_to_upload(person_id, upload_id)

        return person_id


# Global ingestion service instance
ingestion_service = IngestionService()
