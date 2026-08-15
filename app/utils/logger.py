import logging
from logging.handlers import RotatingFileHandler
import os


LOG_DIRECTORY = "logs"
LOG_FILE = os.path.join(LOG_DIRECTORY, "ecommerce.log")
MAX_LOG_BYTES = 1024 * 1024  # 1 MB
BACKUP_COUNT = 5              # Retain 5 rotated backup archives (e.g. ecommerce.log.1..5)


def get_logger(name="ecommerce"):
    """
    Creates and returns the application logger configured with rotating backup file retention.
    """
    os.makedirs(LOG_DIRECTORY, exist_ok=True)

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    # Enterprise RotatingFileHandler to satisfy log retention/backup requirement
    rotating_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=MAX_LOG_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"
    )

    rotating_handler.setFormatter(formatter)
    logger.addHandler(rotating_handler)

    return logger