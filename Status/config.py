"""Application configuration using Pydantic Settings.

This module provides type-safe configuration management with support for
environment variables and .env files. All configuration values have sensible
defaults for development but should be overridden in production.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.
    
    Attributes:
        app_name: The name of the application displayed in API docs.
        app_version: Semantic version of the application.
        debug: Enable debug mode with auto-reload and verbose logging.
        host: Host address to bind the server to.
        port: Port number for the server.
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        cors_origins: List of allowed CORS origins. Use ["*"] for development only.
        cors_allow_credentials: Whether to allow credentials in CORS requests.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # Application
    app_name: str = "System Status API"
    app_version: str = "0.1.0"
    app_description: str = "API for monitoring system resources including CPU, memory, storage, network, and host information"
    debug: bool = True
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    
    # CORS
    cors_origins: list[str] = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings.
    
    Uses LRU cache to ensure settings are only loaded once.
    
    Returns:
        Settings instance with configuration values.
    """
    return Settings()
