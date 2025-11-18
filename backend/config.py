"""
Configuration management with sensible defaults.
Environment variables are optional - the app will work without them.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with defaults that work out of the box."""

    # Database Configuration
    database_url: str = Field(
        default="postgresql://bess_user:bess_password@localhost:5432/bess_db",
        description="PostgreSQL connection string"
    )

    # Qdrant Configuration
    qdrant_host: str = Field(default="localhost", description="Qdrant server host")
    qdrant_port: int = Field(default=6333, description="Qdrant server port")
    qdrant_collection_name: str = Field(
        default="bess_cells",
        description="Name of the Qdrant collection"
    )
    qdrant_vector_size: int = Field(
        default=384,
        description="Size of embedding vectors (sentence-transformers/all-MiniLM-L6-v2)"
    )

    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    api_reload: bool = Field(default=True, description="Auto-reload on code changes")

    # Data Paths
    data_path_task1: str = Field(
        default="../Bess data task 1.csv",
        description="Path to Task 1 CSV file"
    )
    data_path_task2: str = Field(
        default="../BESS_data_task2.csv",
        description="Path to Task 2 CSV file"
    )

    # Application Settings
    environment: str = Field(default="development", description="Environment name")
    log_level: str = Field(default="INFO", description="Logging level")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # Don't raise error if .env file doesn't exist
        env_ignore_empty = True

    def get_absolute_data_path(self, relative_path: str) -> Path:
        """Convert relative data path to absolute path."""
        backend_dir = Path(__file__).parent
        return (backend_dir / relative_path).resolve()


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Dependency for FastAPI to inject settings."""
    return settings
