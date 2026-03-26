"""URLhaus collector."""

from typing import Any, Dict, List

import requests

from src.collection_service.collectors.base import BaseCollector


class UrlhausCollector(BaseCollector):
    source_name = "URLhaus"

    def fetch(self) -> Any:
        url = "https://urlhaus-api.abuse.ch/v1/urls/recent/"
        response = self.session.post(url, data={"limit": 1000}, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.json()

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        for item in raw_data.get("urls", []):
            url = item.get("url")
            if url:
                iocs.append(self.normalize_ioc(url, "url", description=item.get("status", "")))
        return iocs
