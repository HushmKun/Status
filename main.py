"""Application entry point.

This module provides the main entry point for running the FastAPI
application with uvicorn. Configuration is loaded from environment
variables and .env files.
"""

import uvicorn

from status.config import get_settings


def main() -> None:
    """Run the FastAPI application with uvicorn.
    
    Loads configuration from environment and starts the server
    with appropriate settings for development or production.
    """
    settings = get_settings()
    
    uvicorn.run(
        "status.app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()

