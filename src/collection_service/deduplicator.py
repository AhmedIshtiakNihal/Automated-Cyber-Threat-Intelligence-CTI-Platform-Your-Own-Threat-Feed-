"""IOC deduplication helper."""

from typing import Dict, Iterable, List

from src.collection_service.database import Database
from src.utils import setup_logging


class Deduplicator:
    """Deduplicate and persist IOCs to PostgreSQL."""

    def __init__(self) -> None:
        self.db = Database()
        self.logger = setup_logging("collection.dedup")

    def persist(self, iocs: Iterable[Dict[str, str]]) -> Dict[str, int]:
        ioc_list: List[Dict[str, str]] = list(iocs)
        if not ioc_list:
            return {"inserted": 0, "updated": 0}

        stats = self.db.upsert_iocs(ioc_list)
        self.logger.info(
            "Dedup results: %s inserted, %s updated",
            stats["inserted"],
            stats["updated"],
        )
        return stats
