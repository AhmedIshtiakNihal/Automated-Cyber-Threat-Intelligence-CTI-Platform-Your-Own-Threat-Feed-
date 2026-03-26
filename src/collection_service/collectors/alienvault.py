"""AlienVault OTX collector."""

from typing import Any, Dict, List

import requests

from src.collection_service.collectors.base import BaseCollector


class AlienVaultCollector(BaseCollector):
    source_name = "AlienVault OTX"

    def fetch(self) -> Any:
        url = f"{self.config.osint_sources.ALIENVAULT_OTX_URL}/pulses/subscribed"
        headers = {"X-OTX-API-KEY": self.config.osint_sources.ALIENVAULT_OTX_API_KEY}
        response = self.session.get(url, headers=headers, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.json()

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        pulses = raw_data.get("results", [])
        for pulse in pulses:
            for indicator in pulse.get("indicators", []):
                value = indicator.get("indicator")
                ioc_type = indicator.get("type")
                description = indicator.get("description", "")
                if value and ioc_type:
                    iocs.append(self.normalize_ioc(value, ioc_type, description=description))
        return iocs
