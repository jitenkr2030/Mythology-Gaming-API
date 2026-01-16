"""
Mythology Gaming API - Configuration Settings
Loads environment variables and provides typed configuration
"""
import os
from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class Neo4jSettings(BaseModel):
    """Neo4j database configuration"""
    uri: str = "bolt://localhost:7687"
    user: str = "neo4j"
    password: str = "mythology123"
    database: str = "mythology"
    
    @property
    def connection_string(self) -> str:
        return f"{self.uri} (user={self.user})"


class PostgresSettings(BaseModel):
    """PostgreSQL database configuration"""
    host: str = "localhost"
    port: int = 5432
    database: str = "mythology_gaming"
    user: str = "postgres"
    password: str = "postgres123"
    
    @property
    def dsn(self) -> str:
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


class RedisSettings(BaseModel):
    """Redis cache configuration"""
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    key_prefix: str = "mga:"
    cache_ttl: int = 3600  # 1 hour default TTL


class APISettings(BaseModel):
    """API server configuration"""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    title: str = "Mythology Gaming API"
    version: str = "1.0.0"
    description: str = (
        "Canonical truth engine for Indian mythology-based games. "
        "Provides character lore, dharma decision trees, and timeline consistency validation."
    )
    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:3000", "http://localhost:8080"])
    docs_url: str = "/docs"
    openapi_url: str = "/openapi.json"


class DharmaSettings(BaseModel):
    """Dharma engine configuration"""
    default_axis_weights: dict = Field(default_factory=lambda: {
        "satya": 1.0,
        "kartavya": 1.0,
        "karuna": 1.0,
        "ahimsa": 1.0,
        "nyaya": 1.0
    })
    karma_scale_min: float = -1.0
    karma_scale_max: float = 1.0
    divine_intervention_threshold: float = -0.8


class Settings(BaseSettings):
    """Main settings class combining all configurations"""
    neo4j: Neo4jSettings = Field(default_factory=Neo4jSettings)
    postgres: PostgresSettings = Field(default_factory=PostgresSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    api: APISettings = Field(default_factory=APISettings)
    dharma: DharmaSettings = Field(default_factory=DharmaSettings)
    
    # Application metadata
    app_name: str = "Mythology Gaming API"
    environment: str = "development"
    
    class Config:
        env_prefix = "MGA_"
        env_nested_delimiter = "__"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Convenience accessors
settings = get_settings()
