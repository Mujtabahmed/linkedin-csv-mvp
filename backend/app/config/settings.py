from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Neo4j settings
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password123"

    # PostgreSQL settings
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "linkedin_icp"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password123"

    # OpenAI settings
    OPENAI_API_KEY: str = "sk-placeholder"  # Replace with real key for AI enrichment
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_MAX_TOKENS: int = 500
    OPENAI_TEMPERATURE: float = 0.1

    # Application settings
    APP_NAME: str = "LinkedIn ICP Matching System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # File upload settings
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10 MB
    ALLOWED_EXTENSIONS: list = [".csv"]

    # Entity resolution settings
    FUZZY_MATCH_THRESHOLD: float = 0.5
    AUTO_MERGE_THRESHOLD: float = 0.9

    # Enrichment settings
    BATCH_SIZE: int = 50
    ENABLE_LLM_CACHE: bool = True

    @property
    def DATABASE_URL(self) -> str:
        """PostgreSQL connection URL."""
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
