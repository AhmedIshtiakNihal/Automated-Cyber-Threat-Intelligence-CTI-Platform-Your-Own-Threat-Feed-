"""Shared utilities for the CTI platform."""

import hashlib
import json
import logging
import os
from datetime import datetime, timezone
from typing import Any, Dict


def setup_logging(name: str) -> logging.Logger:
    """Configure a consistent logger for services."""
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def sha256_hash(text: str) -> str:
    """Create a deterministic hash for deduplication keys."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def json_dumps(data: Dict[str, Any]) -> str:
    """Serialize to JSON with stable formatting."""
    return json.dumps(data, indent=2, default=str)
