from enum import StrEnum
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    development = "development"
    staging = "staging"
    production = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env.development", extra="ignore")

    app_name: str = "tourist_recommender_agent"
    env: Environment = Environment.development
    api_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    jwt_secret: str = "change_me"
    jwt_algorithm: str = "HS256"

    postgres_dsn: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/tourist"
    redis_url: str = "redis://localhost:6379/0"
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = "neo4j"

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    mem0_collection_name: str = "tourist_memories"
    rate_limit_default: str = "30/minute"


@lru_cache

def get_settings() -> Settings:
    return Settings()
