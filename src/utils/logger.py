from pathlib import Path
import logging


class Logger:
    """
    Logger utility for AFC Automation.
    Creates logs in the logs/ directory.
    """

    @staticmethod
    def setup(log_file: str = "afc_automation.log") -> logging.Logger:
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)

        logger = logging.getLogger("AFC-Automation")
        logger.setLevel(logging.INFO)

        # Prevent duplicate handlers
        if logger.hasHandlers():
            logger.handlers.clear()

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(message)s"
        )

        # File Handler
        file_handler = logging.FileHandler(log_dir / log_file)
        file_handler.setFormatter(formatter)

        # Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

        return logger