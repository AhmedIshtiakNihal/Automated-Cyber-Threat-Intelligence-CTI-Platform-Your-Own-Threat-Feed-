"""Passive DNS enricher."""

from typing import Any, Dict

import requests

from src.enrichment_service.enrichers.base import BaseEnricher


class PassiveDnsEnricher(BaseEnricher):
    enricher_name = "passive_dns"

    def enrich(self, ioc_value: str, ioc_type: str) -> Dict[str, Any]:
        if ioc_type != "domain":
            return {}

        api_key = self.config.osint_sources.SECURITYTRAILS_API_KEY
        if not api_key:
            return {}

        url = f"https://api.securitytrails.com/v1/domain/{ioc_value}/history/a"
        headers = {"APIKEY": api_key}
        response = self.session.get(url, headers=headers, timeout=20)
        if response.status_code != 200:
            return {}

        data = response.json()
        records = data.get("records", [])
        return {
            "record_count": len(records),
            "records": records[:5],
        }
