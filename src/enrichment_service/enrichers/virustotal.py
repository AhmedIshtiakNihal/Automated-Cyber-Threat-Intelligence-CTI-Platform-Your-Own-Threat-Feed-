"""VirusTotal enricher."""

import base64
from typing import Any, Dict

import requests

from src.enrichment_service.enrichers.base import BaseEnricher


class VirusTotalEnricher(BaseEnricher):
    enricher_name = "virustotal"

    def enrich(self, ioc_value: str, ioc_type: str) -> Dict[str, Any]:
        api_key = self.config.osint_sources.VIRUSTOTAL_API_KEY
        if not api_key:
            return {}

        headers = {"x-apikey": api_key}
        base_url = self.config.osint_sources.VIRUSTOTAL_URL

        if ioc_type in {"ip", "ipv4", "ipv6"}:
            url = f"{base_url}/ip_addresses/{ioc_value}"
        elif ioc_type in {"domain"}:
            url = f"{base_url}/domains/{ioc_value}"
        elif ioc_type in {"url"}:
            encoded = base64.urlsafe_b64encode(ioc_value.encode("utf-8")).decode("utf-8").strip("=")
            url = f"{base_url}/urls/{encoded}"
        else:
            url = f"{base_url}/files/{ioc_value}"

        response = self.session.get(url, headers=headers, timeout=30)
        if response.status_code != 200:
            return {}

        data = response.json().get("data", {}).get("attributes", {})
        stats = data.get("last_analysis_stats", {})
        detected = int(stats.get("malicious", 0))
        total = sum(int(v) for v in stats.values()) if stats else 0

        return {
            "detected": detected,
            "total": total,
            "last_analysis_date": data.get("last_analysis_date"),
            "reputation": data.get("reputation"),
        }
