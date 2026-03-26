"""IPInfo enricher."""

from typing import Any, Dict

import requests

from src.enrichment_service.enrichers.base import BaseEnricher


class IpInfoEnricher(BaseEnricher):
    enricher_name = "ipinfo"

    def enrich(self, ioc_value: str, ioc_type: str) -> Dict[str, Any]:
        if ioc_type not in {"ip", "ipv4", "ipv6"}:
            return {}

        token = self.config.osint_sources.IPINFO_API_KEY
        if not token:
            return {}

        url = f"{self.config.osint_sources.IPINFO_URL}/{ioc_value}"
        params = {"token": token}
        response = self.session.get(url, params=params, timeout=20)
        if response.status_code != 200:
            return {}

        data = response.json()
        return {
            "country": data.get("country"),
            "city": data.get("city"),
            "org": data.get("org"),
            "asn": data.get("asn"),
            "loc": data.get("loc"),
        }
