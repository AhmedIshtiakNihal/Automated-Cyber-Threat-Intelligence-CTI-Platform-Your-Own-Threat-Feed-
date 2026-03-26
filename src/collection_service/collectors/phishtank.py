"""PhishTank collector."""

from typing import Any, Dict, List

import requests

from src.collection_service.collectors.base import BaseCollector


class PhishTankCollector(BaseCollector):
    source_name = "PhishTank"

    def fetch(self) -> Any:
        url = "https://data.phishtank.com/data/online-valid.json"
        response = self.session.get(url, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.json()

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        for entry in raw_data:
            value = entry.get("url")
            if value:
                iocs.append(
                    self.normalize_ioc(
                        value,
                        "url",
                        description=f"Target={entry.get('target', '')}"
                    )
                )
        return iocs
