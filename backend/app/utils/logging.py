"""Structured logging configuration."""
import logging
import sys
from pythonjsonlogger import jsonlogger
from app.config import get_settings

settings = get_settings()


def setup_logging() -> logging.Logger:
    """Configure structured logging."""
    logger = logging.getLogger("bess_api")
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))

    # Clear existing handlers
    logger.handlers = []

    # Create handler
    handler = logging.StreamHandler(sys.stdout)

    if settings.LOG_FORMAT == "json":
        # JSON formatter for production
        formatter = jsonlogger.JsonFormatter(
            "%(timestamp)s %(level)s %(name)s %(message)s %(pathname)s %(lineno)d",
            rename_fields={"levelname": "level", "asctime": "timestamp"},
        )
    else:
        # Standard formatter for development
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger


# Global logger instance
logger = setup_logging()


def log_api_call(
    endpoint: str,
    method: str,
    status_code: int,
    duration_ms: float,
    extra: dict = None,
) -> None:
    """Log API call with structured data."""
    log_data = {
        "event": "api_call",
        "endpoint": endpoint,
        "method": method,
        "status_code": status_code,
        "duration_ms": duration_ms,
    }
    if extra:
        log_data.update(extra)

    logger.info("API call completed", extra=log_data)


def log_error(
    error: Exception,
    context: dict = None,
) -> None:
    """Log error with context."""
    log_data = {
        "event": "error",
        "error_type": type(error).__name__,
        "error_message": str(error),
    }
    if context:
        log_data.update(context)

    logger.error("Error occurred", extra=log_data, exc_info=True)
