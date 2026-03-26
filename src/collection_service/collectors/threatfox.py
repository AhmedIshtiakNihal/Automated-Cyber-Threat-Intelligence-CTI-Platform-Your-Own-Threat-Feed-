"""ThreatFox collector."""

from typing import Any, Dict, List

import requests

from src.collection_service.collectors.base import BaseCollector


class ThreatFoxCollector(BaseCollector):
    source_name = "ThreatFox"

    def fetch(self) -> Any:
        url = "https://threatfox-api.abuse.ch/api/v1/"
        payload = {"query": "get_iocs", "limit": 1000}
        response = self.session.post(url, json=payload, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.json()

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        for item in raw_data.get("data", []):
            value = item.get("ioc")
            ioc_type = item.get("ioc_type")
            if value and ioc_type:
                iocs.append(
                    self.normalize_ioc(
                        value,
                        ioc_type,
                        description=item.get("malware", ""),
                    )
                )
        return iocs
