"""Collection service orchestrator."""

import os
from apscheduler.schedulers.blocking import BlockingScheduler
from prometheus_client import Counter, start_http_server

from src.collection_service.collectors import (
    AbuseIPDBCollector,
    AlienVaultCollector,
    CisaKevCollector,
    FeodoCollector,
    PhishTankCollector,
    ShodanCollector,
    ThreatFoxCollector,
    UrlhausCollector,
)
from src.collection_service.deduplicator import Deduplicator
from src.config import get_config
from src.utils import setup_logging

COLLECTION_IOCS = Counter("cti_collection_iocs_total", "Total IOCs collected")
COLLECTION_RUNS = Counter("cti_collection_runs_total", "Total collection cycles")


def run_collection_cycle() -> None:
    logger = setup_logging("collection.main")
    dedup = Deduplicator()

    collectors = [
        AlienVaultCollector(),
        AbuseIPDBCollector(),
        PhishTankCollector(),
        CisaKevCollector(),
        ShodanCollector(),
        UrlhausCollector(),
        FeodoCollector(),
        ThreatFoxCollector(),
    ]

    for collector in collectors:
        logger.info("Starting %s collection", collector.source_name)
        iocs = collector.run()
        iocs = collector.filter_empty(iocs)
        stats = dedup.persist(iocs)
        COLLECTION_IOCS.inc(len(iocs))
        logger.info(
            "%s: %s fetched, %s inserted, %s updated",
            collector.source_name,
            len(iocs),
            stats["inserted"],
            stats["updated"],
        )

    COLLECTION_RUNS.inc()
    logger.info("Collection cycle complete")


def main() -> None:
    config = get_config()
    logger = setup_logging("collection.scheduler")

    prom_port = int(os.getenv("PROMETHEUS_PORT", "8000"))
    start_http_server(prom_port)
    logger.info("Prometheus metrics on port %s", prom_port)

    scheduler = BlockingScheduler()
    scheduler.add_job(
        run_collection_cycle,
        "interval",
        hours=int(config.collector.INTERVAL_ALIENVAULT / 60),
        id="collection_cycle",
        replace_existing=True,
    )

    logger.info("Scheduler started. Running initial collection cycle.")
    run_collection_cycle()
    scheduler.start()


if __name__ == "__main__":
    main()
