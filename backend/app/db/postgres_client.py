from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)

Base = declarative_base()


# ==================== SQLAlchemy Models ====================

class Upload(Base):
    """Upload tracking table."""

    __tablename__ = "uploads"

    id = Column(String(36), primary_key=True)
    filename = Column(String(255), nullable=False)
    uploaded_by = Column(String(255), nullable=False)
    uploaded_by_email = Column(String(255), nullable=False)
    row_count = Column(Integer, default=0)
    status = Column(String(50), default="processing")  # processing, completed, failed
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class RawConnection(Base):
    """Raw CSV data storage for audit trail."""

    __tablename__ = "raw_connections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    upload_id = Column(String(36), nullable=False)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    full_name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    company = Column(String(255), nullable=True)
    position = Column(String(255), nullable=True)
    connected_on = Column(String(100), nullable=True)
    linkedin_url = Column(Text, nullable=True)
    raw_data = Column(JSON, nullable=True)  # Store entire row as JSON
    created_at = Column(DateTime, default=datetime.utcnow)


class MergeHistory(Base):
    """Track entity resolution merges."""

    __tablename__ = "merge_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    canonical_person_id = Column(String(36), nullable=False)
    merged_person_id = Column(String(36), nullable=False)
    confidence = Column(Float, nullable=False)
    merge_reason = Column(Text, nullable=True)
    merged_at = Column(DateTime, default=datetime.utcnow)
    merged_by = Column(String(255), default="system")


class LLMCache(Base):
    """Cache LLM responses to avoid reprocessing."""

    __tablename__ = "llm_cache"

    id = Column(Integer, primary_key=True, autoincrement=True)
    input_hash = Column(String(64), unique=True, nullable=False)  # SHA256 hash
    model = Column(String(50), nullable=False)
    prompt_type = Column(String(50), nullable=False)  # title_parse, company_enrich, etc.
    input_data = Column(JSON, nullable=False)
    response = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# ==================== PostgreSQL Client ====================

class PostgresClient:
    """PostgreSQL database client."""

    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        # Lazy connection - connect() will be called when needed
        # self.connect()

    def connect(self):
        """Establish connection to PostgreSQL."""
        try:
            self.engine = create_engine(
                settings.DATABASE_URL,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
            )
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

            # Create tables if they don't exist
            Base.metadata.create_all(bind=self.engine)

            logger.info(f"Connected to PostgreSQL at {settings.POSTGRES_HOST}")
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise

    def get_session(self):
        """Get database session."""
        return self.SessionLocal()

    def close(self):
        """Close PostgreSQL connection."""
        if self.engine:
            self.engine.dispose()
            logger.info("Closed PostgreSQL connection")

    # ==================== Upload Operations ====================

    def create_upload(self, upload_data: dict) -> Upload:
        """Create upload record."""
        session = self.get_session()
        try:
            upload = Upload(
                id=upload_data["id"],
                filename=upload_data["filename"],
                uploaded_by=upload_data["uploaded_by"],
                uploaded_by_email=upload_data["uploaded_by_email"],
                row_count=upload_data.get("row_count", 0),
                status=upload_data.get("status", "processing"),
            )
            session.add(upload)
            session.commit()
            session.refresh(upload)
            return upload
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to create upload: {e}")
            raise
        finally:
            session.close()

    def update_upload_status(self, upload_id: str, status: str, error_message: str = None):
        """Update upload status."""
        session = self.get_session()
        try:
            upload = session.query(Upload).filter(Upload.id == upload_id).first()
            if upload:
                upload.status = status
                upload.error_message = error_message
                if status == "completed":
                    upload.completed_at = datetime.utcnow()
                session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to update upload status: {e}")
            raise
        finally:
            session.close()

    def get_upload(self, upload_id: str) -> Upload:
        """Get upload by ID."""
        session = self.get_session()
        try:
            return session.query(Upload).filter(Upload.id == upload_id).first()
        finally:
            session.close()

    # ==================== Raw Connection Operations ====================

    def insert_raw_connections(self, connections: list):
        """Bulk insert raw connection data."""
        session = self.get_session()
        try:
            raw_connections = [
                RawConnection(
                    upload_id=conn.get("upload_id"),
                    first_name=conn.get("first_name"),
                    last_name=conn.get("last_name"),
                    full_name=conn.get("full_name"),
                    email=conn.get("email"),
                    company=conn.get("company"),
                    position=conn.get("position"),
                    connected_on=conn.get("connected_on"),
                    linkedin_url=conn.get("linkedin_url"),
                    raw_data=conn.get("raw_data"),
                )
                for conn in connections
            ]
            session.bulk_save_objects(raw_connections)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to insert raw connections: {e}")
            raise
        finally:
            session.close()

    def get_raw_connections_by_upload(self, upload_id: str) -> list:
        """Get all raw connections for an upload."""
        session = self.get_session()
        try:
            return session.query(RawConnection).filter(RawConnection.upload_id == upload_id).all()
        finally:
            session.close()

    # ==================== Merge History Operations ====================

    def insert_merge_history(self, merge_data: dict):
        """Record entity merge."""
        session = self.get_session()
        try:
            merge_history = MergeHistory(
                canonical_person_id=merge_data["canonical_person_id"],
                merged_person_id=merge_data["merged_person_id"],
                confidence=merge_data["confidence"],
                merge_reason=merge_data.get("merge_reason"),
                merged_by=merge_data.get("merged_by", "system"),
            )
            session.add(merge_history)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to insert merge history: {e}")
            raise
        finally:
            session.close()

    def get_merge_history(self, canonical_person_id: str) -> list:
        """Get merge history for a person."""
        session = self.get_session()
        try:
            return (
                session.query(MergeHistory)
                .filter(MergeHistory.canonical_person_id == canonical_person_id)
                .all()
            )
        finally:
            session.close()

    # ==================== LLM Cache Operations ====================

    def get_llm_cache(self, input_hash: str) -> LLMCache:
        """Get cached LLM response by input hash."""
        session = self.get_session()
        try:
            return session.query(LLMCache).filter(LLMCache.input_hash == input_hash).first()
        finally:
            session.close()

    def insert_llm_cache(self, cache_data: dict):
        """Cache LLM response."""
        session = self.get_session()
        try:
            cache = LLMCache(
                input_hash=cache_data["input_hash"],
                model=cache_data["model"],
                prompt_type=cache_data["prompt_type"],
                input_data=cache_data["input_data"],
                response=cache_data["response"],
            )
            session.add(cache)
            session.commit()
        except Exception as e:
            session.rollback()
            # If duplicate, it's fine (cache already exists)
            if "unique constraint" not in str(e).lower():
                logger.error(f"Failed to insert LLM cache: {e}")
        finally:
            session.close()


# Global PostgreSQL client instance
postgres_client = PostgresClient()
