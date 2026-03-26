"""WHOIS enricher."""

from typing import Any, Dict

try:
    import whois
except Exception:  # pragma: no cover - optional dependency
    whois = None

from src.enrichment_service.enrichers.base import BaseEnricher


class WhoisEnricher(BaseEnricher):
    enricher_name = "whois"

    def enrich(self, ioc_value: str, ioc_type: str) -> Dict[str, Any]:
        if ioc_type not in {"domain"} or whois is None:
            return {}

        try:
            data = whois.whois(ioc_value)
            return {
                "registrar": data.registrar,
                "creation_date": str(data.creation_date),
                "expiration_date": str(data.expiration_date),
                "name_servers": data.name_servers,
            }
        except Exception:
            return {}
