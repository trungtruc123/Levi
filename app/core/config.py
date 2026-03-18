from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_nested_delimiter='__', extra='ignore')

    app_name: str = 'travel_planner_agent'
    environment: Literal['development', 'staging', 'production'] = 'development'
    api_prefix: str = '/api/v1'

    jwt_secret_key: str = Field(default='change_me', alias='JWT_SECRET_KEY')
    jwt_algorithm: str = 'HS256'
    jwt_exp_minutes: int = 60

    rate_limit_default: str = '30/minute'
    cors_origins: list[str] = ['*']

    memory_collection_name: str = Field(default='travel_agent_memory', alias='MEMORY_COLLECTION_NAME')
    postgres_dsn: str = Field(default='postgresql+asyncpg://postgres:postgres@localhost:5432/travel')
    redis_url: str = Field(default='redis://localhost:6379/0')
    neo4j_uri: str = Field(default='bolt://localhost:7687')
    neo4j_username: str = Field(default='neo4j')
    neo4j_password: str = Field(default='password')

    weather_api_base_url: str = 'https://api.open-meteo.com/v1/forecast'


@lru_cache
def get_settings() -> Settings:
    return Settings()
