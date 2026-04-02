"""Logging configuration for the application.

Provides structured logging setup with configurable log levels and formatting.
"""

import logging
import sys
from typing import Literal

from .config import get_settings


def setup_logging(
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] | None = None,
) -> logging.Logger:
    """Configure and return the application logger.
    
    Args:
        level: Override log level. If None, uses settings.log_level.
        
    Returns:
        Configured logger instance for the application.
    """
    settings = get_settings()
    log_level = level or settings.log_level
    
    # Create formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    
    # Configure stream handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    handler.setLevel(log_level)
    
    # Configure root logger for the api package
    logger = logging.getLogger("api")
    logger.setLevel(log_level)
    logger.addHandler(handler)
    logger.propagate = False
    
    # Reduce noise from uvicorn access logs in debug mode
    if log_level == "DEBUG":
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger for a specific module.
    
    Args:
        name: Module name (typically __name__).
        
    Returns:
        Logger instance for the module.
    """
    return logging.getLogger(f"api.{name}")
