from neo4j import GraphDatabase, Driver
from typing import Dict, List, Optional, Any
import uuid
from datetime import datetime
import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)


class Neo4jClient:
    """Neo4j database client for graph operations."""

    def __init__(self):
        self.driver: Optional[Driver] = None
        self.connect()

    def connect(self):
        """Establish connection to Neo4j."""
        try:
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
            )
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info(f"Connected to Neo4j at {settings.NEO4J_URI}")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    def close(self):
        """Close Neo4j connection."""
        if self.driver:
            self.driver.close()
            logger.info("Closed Neo4j connection")

    def create_indexes(self):
        """Create indexes for better query performance."""
        indexes = [
            "CREATE INDEX person_full_name IF NOT EXISTS FOR (p:Person) ON (p.full_name)",
            "CREATE INDEX person_email IF NOT EXISTS FOR (p:Person) ON (p.email)",
            "CREATE INDEX person_icp_score IF NOT EXISTS FOR (p:Person) ON (p.overall_icp_score)",
            "CREATE INDEX person_tier IF NOT EXISTS FOR (p:Person) ON (p.icp_tier)",
            "CREATE INDEX company_name IF NOT EXISTS FOR (c:Company) ON (c.name)",
            "CREATE INDEX company_domain IF NOT EXISTS FOR (c:Company) ON (c.domain)",
            "CREATE INDEX team_member_email IF NOT EXISTS FOR (tm:TeamMember) ON (tm.email)",
        ]

        with self.driver.session() as session:
            for index_query in indexes:
                try:
                    session.run(index_query)
                    logger.info(f"Created index: {index_query[:50]}...")
                except Exception as e:
                    logger.warning(f"Index creation failed or already exists: {e}")

    # ==================== Person Operations ====================

    def create_person(self, person_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new person node."""
        query = """
        CREATE (p:Person {
            id: $id,
            full_name: $full_name,
            first_name: $first_name,
            last_name: $last_name,
            email: $email,
            linkedin_url: $linkedin_url,
            current_title: $current_title,
            current_company: $current_company,
            connection_degree: $connection_degree,
            connected_at: $connected_at,
            created_at: $created_at,
            updated_at: $updated_at
        })
        RETURN p
        """

        person_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        params = {
            "id": person_id,
            "full_name": person_data.get("full_name"),
            "first_name": person_data.get("first_name"),
            "last_name": person_data.get("last_name"),
            "email": person_data.get("email"),
            "linkedin_url": person_data.get("linkedin_url"),
            "current_title": person_data.get("current_title"),
            "current_company": person_data.get("current_company"),
            "connection_degree": person_data.get("connection_degree", "1st"),
            "connected_at": person_data.get("connected_at"),
            "created_at": now,
            "updated_at": now,
        }

        with self.driver.session() as session:
            result = session.run(query, params)
            record = result.single()
            return dict(record["p"]) if record else None

    def get_person_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get person by email."""
        query = "MATCH (p:Person {email: $email}) RETURN p"

        with self.driver.session() as session:
            result = session.run(query, {"email": email})
            record = result.single()
            return dict(record["p"]) if record else None

    def get_person_by_id(self, person_id: str) -> Optional[Dict[str, Any]]:
        """Get person by ID."""
        query = "MATCH (p:Person {id: $id}) RETURN p"

        with self.driver.session() as session:
            result = session.run(query, {"id": person_id})
            record = result.single()
            return dict(record["p"]) if record else None

    def update_person(self, person_id: str, updates: Dict[str, Any]) -> bool:
        """Update person properties."""
        updates["updated_at"] = datetime.utcnow().isoformat()

        set_clauses = ", ".join([f"p.{key} = ${key}" for key in updates.keys()])
        query = f"MATCH (p:Person {{id: $id}}) SET {set_clauses} RETURN p"

        params = {"id": person_id, **updates}

        with self.driver.session() as session:
            result = session.run(query, params)
            return result.single() is not None

    def get_persons_by_company(self, company_name: str) -> List[Dict[str, Any]]:
        """Get all people working at a specific company."""
        query = """
        MATCH (p:Person)-[:WORKS_AT]->(c:Company {name: $company_name})
        RETURN p
        ORDER BY p.overall_icp_score DESC
        """

        with self.driver.session() as session:
            result = session.run(query, {"company_name": company_name})
            return [dict(record["p"]) for record in result]

    # ==================== Company Operations ====================

    def create_company(self, company_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new company node."""
        query = """
        CREATE (c:Company {
            id: $id,
            name: $name,
            domain: $domain,
            linkedin_url: $linkedin_url,
            industry: $industry,
            employee_count: $employee_count,
            funding_stage: $funding_stage,
            description: $description,
            created_at: $created_at,
            updated_at: $updated_at
        })
        RETURN c
        """

        company_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        params = {
            "id": company_id,
            "name": company_data.get("name"),
            "domain": company_data.get("domain"),
            "linkedin_url": company_data.get("linkedin_url"),
            "industry": company_data.get("industry"),
            "employee_count": company_data.get("employee_count"),
            "funding_stage": company_data.get("funding_stage"),
            "description": company_data.get("description"),
            "created_at": now,
            "updated_at": now,
        }

        with self.driver.session() as session:
            result = session.run(query, params)
            record = result.single()
            return dict(record["c"]) if record else None

    def get_company_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get company by name."""
        query = "MATCH (c:Company {name: $name}) RETURN c"

        with self.driver.session() as session:
            result = session.run(query, {"name": name})
            record = result.single()
            return dict(record["c"]) if record else None

    def get_or_create_company(self, company_name: str) -> Dict[str, Any]:
        """Get existing company or create new one."""
        existing = self.get_company_by_name(company_name)
        if existing:
            return existing

        return self.create_company({"name": company_name})

    # ==================== Team Member Operations ====================

    def create_team_member(self, member_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create or update team member node."""
        query = """
        MERGE (tm:TeamMember {email: $email})
        ON CREATE SET
            tm.id = $id,
            tm.name = $name,
            tm.role = $role,
            tm.created_at = $created_at
        ON MATCH SET
            tm.name = $name,
            tm.role = $role
        RETURN tm
        """

        params = {
            "id": str(uuid.uuid4()),
            "email": member_data.get("email"),
            "name": member_data.get("name"),
            "role": member_data.get("role", "Sales"),
            "created_at": datetime.utcnow().isoformat(),
        }

        with self.driver.session() as session:
            result = session.run(query, params)
            record = result.single()
            return dict(record["tm"]) if record else None

    # ==================== Upload Operations ====================

    def create_upload(self, upload_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an upload node and link to team member."""
        query = """
        MATCH (tm:TeamMember {email: $uploaded_by_email})
        CREATE (u:Upload {
            id: $id,
            filename: $filename,
            row_count: $row_count,
            status: $status,
            uploaded_at: $uploaded_at
        })
        CREATE (u)-[:UPLOADED_BY]->(tm)
        RETURN u, tm
        """

        params = {
            "id": str(uuid.uuid4()),
            "filename": upload_data.get("filename"),
            "row_count": upload_data.get("row_count", 0),
            "status": upload_data.get("status", "processing"),
            "uploaded_at": datetime.utcnow().isoformat(),
            "uploaded_by_email": upload_data.get("uploaded_by_email"),
        }

        with self.driver.session() as session:
            result = session.run(query, params)
            record = result.single()
            return dict(record["u"]) if record else None

    # ==================== Relationship Operations ====================

    def create_works_at_relationship(self, person_id: str, company_id: str):
        """Create WORKS_AT relationship between person and company."""
        query = """
        MATCH (p:Person {id: $person_id})
        MATCH (c:Company {id: $company_id})
        MERGE (p)-[r:WORKS_AT]->(c)
        RETURN r
        """

        with self.driver.session() as session:
            session.run(query, {"person_id": person_id, "company_id": company_id})

    def create_knows_relationship(
        self, person1_id: str, person2_id: str, strength: str = "1st", source_upload_id: str = None
    ):
        """Create KNOWS relationship between two people."""
        query = """
        MATCH (p1:Person {id: $person1_id})
        MATCH (p2:Person {id: $person2_id})
        MERGE (p1)-[r:KNOWS {
            strength: $strength,
            source_upload_id: $source_upload_id,
            created_at: $created_at
        }]-(p2)
        RETURN r
        """

        params = {
            "person1_id": person1_id,
            "person2_id": person2_id,
            "strength": strength,
            "source_upload_id": source_upload_id,
            "created_at": datetime.utcnow().isoformat(),
        }

        with self.driver.session() as session:
            session.run(query, params)

    def link_person_to_upload(self, person_id: str, upload_id: str):
        """Link person to upload for data lineage."""
        query = """
        MATCH (p:Person {id: $person_id})
        MATCH (u:Upload {id: $upload_id})
        MERGE (p)-[:UPLOADED_BY]->(u)
        """

        with self.driver.session() as session:
            session.run(query, {"person_id": person_id, "upload_id": upload_id})

    # ==================== Query Operations ====================

    def find_introduction_path(
        self, team_member_email: str, target_company: str, max_hops: int = 2
    ) -> List[Dict[str, Any]]:
        """Find paths to introduce to someone at a target company."""
        query = """
        MATCH (tm:TeamMember {email: $email})-[:UPLOADED_BY]-(upload:Upload)-[:UPLOADED_BY]-(contact:Person)
        MATCH (target:Person)-[:WORKS_AT]->(c:Company {name: $company})
        MATCH path = (contact)-[:KNOWS*1..{max_hops}]-(target)
        RETURN DISTINCT contact, target, length(path) as hops, path
        ORDER BY hops ASC, target.overall_icp_score DESC
        LIMIT 10
        """

        query = query.format(max_hops=max_hops)

        with self.driver.session() as session:
            result = session.run(query, {"email": team_member_email, "company": target_company})
            return [
                {
                    "contact": dict(record["contact"]),
                    "target": dict(record["target"]),
                    "hops": record["hops"],
                }
                for record in result
            ]

    def search_prospects(
        self,
        min_score: float = 0,
        tier: Optional[str] = None,
        company: Optional[str] = None,
        seniority: Optional[List[str]] = None,
        function: Optional[List[str]] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Search for prospects with filters."""
        conditions = ["p.overall_icp_score >= $min_score"]

        if tier:
            conditions.append("p.icp_tier = $tier")
        if company:
            conditions.append("c.name = $company")
        if seniority:
            conditions.append("p.seniority_level IN $seniority")
        if function:
            conditions.append("p.function IN $function")

        where_clause = " AND ".join(conditions)

        query = f"""
        MATCH (p:Person)-[:WORKS_AT]->(c:Company)
        WHERE {where_clause}
        RETURN p, c
        ORDER BY p.overall_icp_score DESC
        LIMIT $limit
        """

        params = {
            "min_score": min_score,
            "tier": tier,
            "company": company,
            "seniority": seniority or [],
            "function": function or [],
            "limit": limit,
        }

        with self.driver.session() as session:
            result = session.run(query, params)
            return [
                {"person": dict(record["p"]), "company": dict(record["c"])} for record in result
            ]

    def get_all_persons(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all persons with optional limit."""
        query = """
        MATCH (p:Person)
        OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
        RETURN p, c
        ORDER BY p.created_at DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, {"limit": limit})
            return [
                {
                    "person": dict(record["p"]),
                    "company": dict(record["c"]) if record["c"] else None,
                }
                for record in result
            ]

    def execute_cypher(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute custom Cypher query."""
        params = params or {}

        with self.driver.session() as session:
            result = session.run(query, params)
            return [dict(record) for record in result]


# Global Neo4j client instance
neo4j_client = Neo4jClient()
