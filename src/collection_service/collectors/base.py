"""Base class for IOC collectors."""

import time
from typing import Any, Dict, Iterable, List
import requests

from src.config import get_config
from src.utils import setup_logging, sha256_hash, utc_now


class BaseCollector:
    """Base collector with retry logic and standard IOC schema."""

    source_name: str = "base"

    def __init__(self) -> None:
        self.config = get_config()
        self.session = requests.Session()
        self.logger = setup_logging(f"collector.{self.source_name}")

    def fetch(self) -> Any:
        """Fetch raw data from source."""
        raise NotImplementedError

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        """Parse raw data into standard IOC objects."""
        raise NotImplementedError

    def run(self) -> List[Dict[str, Any]]:
        """Fetch, parse, and return normalized IOCs."""
        retries = self.config.collector.MAX_RETRIES
        delay = self.config.collector.RETRY_DELAY
        for attempt in range(1, retries + 1):
            try:
                raw = self.fetch()
                iocs = self.parse(raw)
                self.logger.info("Fetched %s IOCs", len(iocs))
                return iocs
            except requests.RequestException as exc:
                self.logger.warning("Attempt %s failed: %s", attempt, exc)
                if attempt == retries:
                    self.logger.error("Source failed after %s attempts", retries)
                    return []
                time.sleep(delay)
        return []

    def normalize_ioc(
        self,
        value: str,
        ioc_type: str,
        description: str = "",
        severity: str = "",
    ) -> Dict[str, Any]:
        """Create a normalized IOC object."""
        key = f"{value}|{ioc_type}"
        return {
            "ioc_value": value,
            "ioc_type": ioc_type,
            "ioc_hash": sha256_hash(key),
            "source": self.source_name,
            "description": description,
            "severity": severity,
            "first_seen": utc_now(),
            "last_seen": utc_now(),
        }

    def filter_empty(self, items: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove entries missing value/type."""
        valid = []
        for item in items:
            if item.get("ioc_value") and item.get("ioc_type"):
                valid.append(item)
        return valid
