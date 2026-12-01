
import logging
import os

from logging.handlers import RotatingFileHandler


def setup_logging():
    """Configure application logging with file rotation."""

    # Create logs directory
    os.makedirs("logs", exist_ok=True)

    # Create a formatter
    formatter = logging.Formatter(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )

    # File handler: store detailed logs
    file_handler = RotatingFileHandler(
        filename="logs/app.log",
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8"
    )

    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Console handler: display warnings and errors only
    console_handler = logging.StreamHandler()

    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)

    # Configure root logger
    root_logger = logging.getLogger()

    # Remove previously configured handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
        handler.close()

    root_logger.setLevel(logging.INFO)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    # Reduce unnecessary third-party logs
    logging.getLogger("google_genai").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)

    # Return application logger
    logger = logging.getLogger("gemini_chatbot")

    logger.info("Logging system initialized.")

    return logger
