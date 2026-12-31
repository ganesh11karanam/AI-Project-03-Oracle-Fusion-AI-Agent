import logging
import os
import json

from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler

from app.correlation_context import get_correlation_id


# Project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Log directory
LOG_DIR = os.path.join(BASE_DIR, "logs")

os.makedirs(LOG_DIR, exist_ok=True)

# Application log file
LOG_FILE = os.path.join(LOG_DIR, "application.log")


# JSON Structured Logging Formatter
class JSONFormatter(logging.Formatter):

    def format(self, record):

        correlation_id = get_correlation_id()

        log_data = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc
            ).isoformat(),

            "level": record.levelname,

            "logger": record.name,

            "correlation_id": correlation_id,

            "message": record.getMessage()
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data)


# Centralised Logging Configuration
def setup_logging():

    logger = logging.getLogger("oracle_fusion_ai_agent")

    logger.setLevel(logging.INFO)

    logger.propagate = False

    # Prevent duplicate handler registration
    if getattr(logger, "_central_logging_configured", False):
        return logger

    formatter = JSONFormatter()

    # Console logging
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Persistent rotating file logging
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )

    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Register handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    logger._central_logging_configured = True

    logger.info("Centralised JSON logging initialised")

    return logger