"""Enrichment service orchestrator."""

import os
import time
from typing import List

from prometheus_client import Counter, Gauge, start_http_server

from src.config import get_config
from src.enrichment_service.database import EnrichmentDatabase
from src.enrichment_service.enrichers import (
    CveLinkageEnricher,
    IpInfoEnricher,
    MalwareClassifierEnricher,
    PassiveDnsEnricher,
    VirusTotalEnricher,
    WhoisEnricher,
)
from src.enrichment_service.scoring import compute_threat_score, normalize_vt_ratio
from src.utils import setup_logging

ENRICHMENT_IOCS = Counter("cti_enrichment_iocs_total", "Total IOCs enriched")
ENRICHMENT_COVERAGE = Gauge("cti_enrichment_coverage_pct", "IOC enrichment coverage percent")


def enrich_ioc(ioc: dict, enrichers: List) -> None:
    db = EnrichmentDatabase()
    logger = setup_logging("enrichment.worker")
    vt_detected = 0
    vt_total = 0
    enrichment_count = 0

    for enricher in enrichers:
        data = enricher.enrich(ioc["ioc_value"], ioc["ioc_type"])
        if data:
            enrichment_count += 1
            db.store_enrichment(ioc["id"], enricher.enricher_name, data, confidence=0.7)
            if enricher.enricher_name == "virustotal":
                vt_detected = data.get("detected", 0)
                vt_total = data.get("total", 0)

    vt_ratio = normalize_vt_ratio(vt_detected, vt_total)
    score = compute_threat_score(vt_ratio, source_reliability=0.7, recency_factor=0.8, enrichment_count=min(enrichment_count / 5, 1.0))
    db.update_threat_score(ioc["id"], score)
    ENRICHMENT_IOCS.inc()
    logger.info("Enriched %s (%s) score=%s", ioc["ioc_value"], ioc["ioc_type"], score)


def main() -> None:
    config = get_config()
    logger = setup_logging("enrichment.main")
    db = EnrichmentDatabase()

    prom_port = int(os.getenv("PROMETHEUS_PORT", "8000"))
    start_http_server(prom_port)
    logger.info("Prometheus metrics on port %s", prom_port)

    enrichers = [
        VirusTotalEnricher(),
        IpInfoEnricher(),
        WhoisEnricher(),
        PassiveDnsEnricher(),
        CveLinkageEnricher(),
        MalwareClassifierEnricher(),
    ]

    while True:
        pending = db.fetch_pending_iocs(limit=200)
        if not pending:
            logger.info("No pending IOCs. Sleeping.")
            time.sleep(30)
            continue

        for ioc in pending:
            enrich_ioc(ioc, enrichers)

        if pending:
            ENRICHMENT_COVERAGE.set(min(len(pending) / 200, 1.0) * 100)
        logger.info("Enrichment batch complete.")
        time.sleep(10)


if __name__ == "__main__":
    main()
