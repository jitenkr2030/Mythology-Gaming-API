"""
Mythology Gaming API - Configuration Package
"""
from .settings import get_settings, settings
from .logging_config import get_logger, configure_logging, LOGGER_LORE, LOGGER_DHARMA, LOGGER_TIMELINE

__all__ = [
    "get_settings",
    "settings",
    "get_logger",
    "configure_logging",
    "LOGGER_LORE",
    "LOGGER_DHARMA",
    "LOGGER_TIMELINE"
]
