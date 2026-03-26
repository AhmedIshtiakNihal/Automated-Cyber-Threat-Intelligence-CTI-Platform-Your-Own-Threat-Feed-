"""Shodan collector."""

from typing import Any, Dict, List

import requests

from src.collection_service.collectors.base import BaseCollector


class ShodanCollector(BaseCollector):
    source_name = "Shodan"

    def fetch(self) -> Any:
        api_key = self.config.osint_sources.SHODAN_API_KEY
        if not api_key:
            return {"matches": []}
        url = "https://api.shodan.io/shodan/host/search"
        params = {"key": api_key, "query": "vuln"}
        response = self.session.get(url, params=params, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.json()

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        for match in raw_data.get("matches", []):
            ip = match.get("ip_str")
            if ip:
                iocs.append(self.normalize_ioc(ip, "ip", description="Shodan exposed host"))
        return iocs
