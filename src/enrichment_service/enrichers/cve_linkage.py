"""CVE linkage enricher."""

from typing import Any, Dict

import requests

from src.enrichment_service.enrichers.base import BaseEnricher


class CveLinkageEnricher(BaseEnricher):
    enricher_name = "cve_linkage"

    def enrich(self, ioc_value: str, ioc_type: str) -> Dict[str, Any]:
        if ioc_type != "cve":
            return {}

        url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={ioc_value}"
        response = self.session.get(url, timeout=20)
        if response.status_code != 200:
            return {}

        data = response.json()
        items = data.get("vulnerabilities", [])
        if not items:
            return {}

        cve = items[0].get("cve", {})
        metrics = cve.get("metrics", {})
        return {
            "description": cve.get("descriptions", [{}])[0].get("value"),
            "published": cve.get("published"),
            "last_modified": cve.get("lastModified"),
            "metrics": metrics,
        }
