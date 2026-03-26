"""PostgreSQL access layer for enrichers."""

from contextlib import contextmanager
from typing import Dict, Iterable, List

import psycopg2
import psycopg2.extras
from psycopg2 import pool

from src.config import get_config
from src.utils import setup_logging


class EnrichmentDatabase:
    """Database wrapper for enrichment pipeline."""

    def __init__(self) -> None:
        self.config = get_config().database
        self.logger = setup_logging("enrichment.db")
        self.pool = pool.SimpleConnectionPool(
            1,
            10,
            host=self.config.host,
            port=self.config.port,
            user=self.config.user,
            password=self.config.password,
            dbname=self.config.database,
        )

    @contextmanager
    def get_conn(self):
        conn = self.pool.getconn()
        try:
            yield conn
        finally:
            self.pool.putconn(conn)

    def fetch_pending_iocs(self, limit: int = 100) -> List[Dict[str, str]]:
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, ioc_value, ioc_type
                    FROM iocs
                    WHERE id NOT IN (
                        SELECT DISTINCT ioc_id FROM enrichments
                    )
                    ORDER BY last_seen DESC
                    LIMIT %s
                    """,
                    (limit,),
                )
                rows = cur.fetchall()
                return [
                    {"id": row[0], "ioc_value": row[1], "ioc_type": row[2]}
                    for row in rows
                ]

    def store_enrichment(
        self,
        ioc_id: str,
        enricher_name: str,
        data: Dict[str, str],
        confidence: float = 0.5,
    ) -> None:
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO enrichments (ioc_id, enricher_name, data, confidence)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (ioc_id, enricher_name)
                    DO UPDATE SET data = EXCLUDED.data, confidence = EXCLUDED.confidence, updated_at = NOW()
                    """,
                    (ioc_id, enricher_name, psycopg2.extras.Json(data), confidence),
                )
                conn.commit()

    def update_threat_score(self, ioc_id: str, score: float) -> None:
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE iocs SET threat_score = %s, updated_at = NOW() WHERE id = %s",
                    (score, ioc_id),
                )
                conn.commit()
