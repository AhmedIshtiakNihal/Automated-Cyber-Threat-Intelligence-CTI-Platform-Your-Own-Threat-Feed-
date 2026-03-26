"""CISA Known Exploited Vulnerabilities collector."""

from typing import Any, Dict, List

import requests

from src.collection_service.collectors.base import BaseCollector


class CisaKevCollector(BaseCollector):
    source_name = "CISA KEV"

    def fetch(self) -> Any:
        url = self.config.osint_sources.CISA_KEV_URL
        response = self.session.get(url, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.json()

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        vulnerabilities = raw_data.get("vulnerabilities", [])
        for item in vulnerabilities:
            cve_id = item.get("cveID")
            if cve_id:
                iocs.append(
                    self.normalize_ioc(
                        cve_id,
                        "cve",
                        description=item.get("shortDescription", ""),
                        severity=item.get("cvssV3Severity", ""),
                    )
                )
        return iocs
