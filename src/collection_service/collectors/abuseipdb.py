"""AbuseIPDB collector."""

from typing import Any, Dict, List

import csv
import io
import requests

from src.collection_service.collectors.base import BaseCollector


class AbuseIPDBCollector(BaseCollector):
    source_name = "AbuseIPDB"

    def fetch(self) -> Any:
        url = f"{self.config.osint_sources.ABUSEIPDB_URL}/blacklist"
        headers = {
            "Key": self.config.osint_sources.ABUSEIPDB_API_KEY,
            "Accept": "text/plain",
        }
        params = {"confidenceMinimum": 50}
        response = self.session.get(url, headers=headers, params=params, timeout=self.config.collector.TIMEOUT)
        response.raise_for_status()
        return response.text

    def parse(self, raw_data: Any) -> List[Dict[str, Any]]:
        iocs: List[Dict[str, Any]] = []
        reader = csv.DictReader(io.StringIO(raw_data))
        for row in reader:
            value = row.get("ipAddress")
            if value:
                iocs.append(
                    self.normalize_ioc(
                        value,
                        "ip",
                        description=f"AbuseConfidenceScore={row.get('abuseConfidenceScore')}",
                    )
                )
        return iocs
