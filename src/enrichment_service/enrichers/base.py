"""Base class for enrichers."""

from typing import Any, Dict
import requests

from src.config import get_config
from src.utils import setup_logging


class BaseEnricher:
    """Base enrichment class with shared request utilities."""

    enricher_name: str = "base"

    def __init__(self) -> None:
        self.config = get_config()
        self.session = requests.Session()
        self.logger = setup_logging(f"enricher.{self.enricher_name}")

    def enrich(self, ioc_value: str, ioc_type: str) -> Dict[str, Any]:
        """Return enrichment data for IOC."""
        raise NotImplementedError
