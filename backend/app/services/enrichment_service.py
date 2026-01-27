import logging
from typing import List, Dict, Any

from app.integrations.openai_client import openai_client
from app.db.neo4j_client import neo4j_client
from app.config.settings import settings

logger = logging.getLogger(__name__)


class EnrichmentService:
    """Service for enriching person and company data using LLM."""

    def __init__(self):
        self.openai_client = openai_client
        self.batch_size = settings.BATCH_SIZE

    def enrich_persons(self, person_ids: List[str] = None, limit: int = 100) -> Dict[str, Any]:
        """
        Enrich persons by parsing their job titles with LLM.

        Args:
            person_ids: Specific person IDs to enrich (None = enrich all needing enrichment)
            limit: Max number of persons to enrich

        Returns:
            {
                "enriched_count": int,
                "skipped_count": int,
                "errors": list
            }
        """
        enriched_count = 0
        skipped_count = 0
        errors = []

        try:
            # Get persons needing enrichment
            if person_ids:
                persons = [neo4j_client.get_person_by_id(pid) for pid in person_ids]
                persons = [p for p in persons if p]  # Filter out None
            else:
                # Get persons with no enrichment data
                persons_data = neo4j_client.get_all_persons(limit=limit)
                persons = [pd["person"] for pd in persons_data if self._needs_enrichment(pd["person"])]

            if not persons:
                logger.info("No persons need enrichment")
                return {
                    "enriched_count": 0,
                    "skipped_count": 0,
                    "errors": [],
                }

            logger.info(f"Enriching {len(persons)} persons...")

            # Process in batches
            for i in range(0, len(persons), self.batch_size):
                batch = persons[i:i+self.batch_size]

                try:
                    # Extract titles
                    titles = [p.get("current_title", "") for p in batch]

                    # Filter out empty titles
                    valid_indices = [idx for idx, title in enumerate(titles) if title]

                    if not valid_indices:
                        skipped_count += len(batch)
                        continue

                    valid_titles = [titles[idx] for idx in valid_indices]

                    # Call LLM (batch or single)
                    if len(valid_titles) == 1:
                        results = [self.openai_client.parse_title(valid_titles[0])]
                    else:
                        results = self.openai_client.parse_titles_batch(valid_titles)

                    # Update persons with enriched data
                    for idx, result in zip(valid_indices, results):
                        person = batch[idx]

                        if "error" in result:
                            errors.append({
                                "person_id": person.get("id"),
                                "error": result["error"],
                            })
                            continue

                        # Extract enrichment data
                        enrichment = {
                            "seniority_level": result.get("seniority_level"),
                            "function": result.get("function"),
                            "is_decision_maker": result.get("is_decision_maker"),
                            "last_enriched_at": "now",
                        }

                        # Update person in Neo4j
                        neo4j_client.update_person(person["id"], enrichment)
                        enriched_count += 1

                except Exception as e:
                    logger.error(f"Batch enrichment failed: {e}")
                    errors.append({"batch": i, "error": str(e)})

            logger.info(
                f"Enrichment completed: {enriched_count} enriched, {skipped_count} skipped, "
                f"{len(errors)} errors"
            )

            return {
                "enriched_count": enriched_count,
                "skipped_count": skipped_count,
                "errors": errors,
            }

        except Exception as e:
            logger.error(f"Enrichment failed: {e}")
            return {
                "enriched_count": enriched_count,
                "skipped_count": skipped_count,
                "errors": [{"error": str(e)}],
            }

    def enrich_companies(self, company_ids: List[str] = None, limit: int = 50) -> Dict[str, Any]:
        """
        Enrich companies with industry, size, etc.

        Args:
            company_ids: Specific company IDs to enrich
            limit: Max number of companies to enrich

        Returns:
            {
                "enriched_count": int,
                "errors": list
            }
        """
        enriched_count = 0
        errors = []

        try:
            # For MVP, we'll skip company enrichment or implement basic version
            # In production, you'd fetch company data and enrich similar to persons

            logger.info("Company enrichment not fully implemented in MVP")

            return {
                "enriched_count": enriched_count,
                "errors": errors,
            }

        except Exception as e:
            logger.error(f"Company enrichment failed: {e}")
            return {
                "enriched_count": 0,
                "errors": [{"error": str(e)}],
            }

    def _needs_enrichment(self, person: Dict) -> bool:
        """Check if person needs enrichment."""
        # Check if enrichment fields are missing
        needs = (
            not person.get("seniority_level")
            or not person.get("function")
            or person.get("is_decision_maker") is None
        )

        # Also check if person has a title to parse
        has_title = bool(person.get("current_title"))

        return needs and has_title


# Global enrichment service instance
enrichment_service = EnrichmentService()
