
import logging
from pathlib import Path


def get_logger(name="JARVIS"):

    # Project root directory
    project_root = Path(__file__).resolve().parent.parent

    # Logs directory
    logs_directory = project_root / "logs"
    logs_directory.mkdir(exist_ok=True)

    # Log file
    log_file = logs_directory / "jarvis.log"

    logger = logging.getLogger(name)

    # Set logging level
    logger.setLevel(logging.INFO)

    # Prevent duplicate logs
    logger.propagate = False

    if not logger.handlers:

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # File handler
        file_handler = logging.FileHandler(
            log_file,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)

        # Terminal handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger
