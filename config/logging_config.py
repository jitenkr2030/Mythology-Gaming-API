"""
Mythology Gaming API - Logging Configuration
"""
import logging
import sys
from typing import Optional
from datetime import datetime

# Custom log format with mythology-themed naming
MYTHOLOGY_LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"
)

LOG_COLORS = {
    "DEBUG": "\033[94m",      # Blue
    "INFO": "\033[92m",       # Green
    "WARNING": "\033[93m",    # Yellow
    "ERROR": "\033[91m",      # Red
    "CRITICAL": "\033[95m",   # Magenta
}


def get_logger(
    name: str,
    level: Optional[int] = None,
    log_file: Optional[str] = None
) -> logging.Logger:
    """
    Get a configured logger instance
    
    Args:
        name: Logger name (typically __name__)
        level: Logging level (defaults to INFO)
        log_file: Optional file path for file logging
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Set level
    log_level = level or logging.INFO
    logger.setLevel(log_level)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatter
    formatter = logging.Formatter(MYTHOLOGY_LOG_FORMAT)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (optional)
    if log_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_handler = logging.FileHandler(f"logs/{log_file}_{timestamp}.log")
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def configure_logging(
    level: int = logging.INFO,
    log_dir: str = "logs"
) -> None:
    """
    Configure root logging for the application
    
    Args:
        level: Global logging level
        log_dir: Directory for log files
    """
    import os
    os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=level,
        format=MYTHOLOGY_LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(f"{log_dir}/mythology_api.log")
        ]
    )


# Logger instances for major components
LOGGER_LORE = "mythology.engines.lore"
LOGGER_DHARMA = "mythology.engines.dharma"
LOGGER_TIMELINE = "mythology.engines.timeline"
LOGGER_API = "mythology.api"
LOGGER_DB = "mythology.database"
