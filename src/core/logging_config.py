"""
Centralized logging configuration.

Usage:
    from src.core.logging_config import setup_logging
    logger = setup_logging(__name__)
"""
from __future__ import annotations

import logging
import os
from typing import Optional


DEFAULT_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DEFAULT_LOG_LEVEL = "INFO"


def _parse_level(level_name: str) -> int:
    """Map string level names to logging levels."""
    level_name = (level_name or DEFAULT_LOG_LEVEL).upper()
    return {
        "CRITICAL": logging.CRITICAL,
        "ERROR": logging.ERROR,
        "WARNING": logging.WARNING,
        "INFO": logging.INFO,
        "DEBUG": logging.DEBUG,
        "NOTSET": logging.NOTSET,
    }.get(level_name, logging.INFO)


def setup_logging(name: Optional[str] = None, level: Optional[str] = None) -> logging.Logger:
    """
    Configure and return a logger.

    - Respects LOG_LEVEL environment variable, defaulting to INFO.
    - Initializes root logging only once to avoid duplicate handlers in Streamlit reloads.

    Args:
        name: Optional logger name. If None, returns the root logger.
        level: Optional level string (e.g., "DEBUG"). If None, uses LOG_LEVEL env or default.

    Returns:
        logging.Logger: Configured logger instance.
    """
    # Basic configuration only once
    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=_parse_level(os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL)),
            format=DEFAULT_LOG_FORMAT,
        )

    logger = logging.getLogger(name) if name else logging.getLogger()
    target_level = _parse_level(level or os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL))
    logger.setLevel(target_level)
    return logger