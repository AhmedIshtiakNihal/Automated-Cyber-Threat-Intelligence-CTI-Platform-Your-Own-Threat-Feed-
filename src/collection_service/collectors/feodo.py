"""Feodo Tracker collector."""

from typing import Any, Dict, List

import requests

from src.collection_service.collectors.base import BaseCollector


class FeodoCollector(BaseCollector):
    source_name = "Feodo Tracker"

    def fetch(self) -> Any:
        url = "https://feodotracker.abuse.ch/downloads/ipblocklist.txt"
        response = self.session.get(url, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.text

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        for line in raw_data.splitlines():
            if not line or line.startswith("#"):
                continue
            value = line.strip()
            if value:
                iocs.append(self.normalize_ioc(value, "ip", description="Feodo C2"))
        return iocs
