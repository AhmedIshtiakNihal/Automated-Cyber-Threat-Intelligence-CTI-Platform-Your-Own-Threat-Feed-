"""PostgreSQL access layer for collectors."""

from contextlib import contextmanager
from typing import Dict, Iterable, List, Optional

import psycopg2
from psycopg2 import pool

from src.config import get_config
from src.utils import setup_logging


class Database:
    """Simple PostgreSQL connection pool wrapper."""

    def __init__(self) -> None:
        self.config = get_config().database
        self.logger = setup_logging("collection.db")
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

    def get_source_id(self, source_name: str) -> Optional[str]:
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM sources WHERE name = %s", (source_name,))
                row = cur.fetchone()
                if row:
                    return row[0]

                cur.execute(
                    "INSERT INTO sources (name, reliability_score, is_active) VALUES (%s, %s, %s) RETURNING id",
                    (source_name, 0.7, True),
                )
                source_id = cur.fetchone()[0]
                conn.commit()
                return source_id

    def upsert_iocs(self, iocs: Iterable[Dict[str, str]]) -> Dict[str, int]:
        stats = {"inserted": 0, "updated": 0}
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                for ioc in iocs:
                    source_id = self.get_source_id(ioc["source"])
                    cur.execute(
                        """
                        INSERT INTO iocs
                            (ioc_value, ioc_type, ioc_hash, source_id, first_seen, last_seen, occurrences_count, status)
                        VALUES (%s, %s, %s, %s, %s, %s, 1, 'active')
                        ON CONFLICT (ioc_hash)
                        DO UPDATE SET
                            last_seen = EXCLUDED.last_seen,
                            occurrences_count = iocs.occurrences_count + 1,
                            source_id = EXCLUDED.source_id,
                            updated_at = NOW()
                        RETURNING (xmax = 0) AS inserted;
                        """,
                        (
                            ioc["ioc_value"],
                            ioc["ioc_type"],
                            ioc["ioc_hash"],
                            source_id,
                            ioc["first_seen"],
                            ioc["last_seen"],
                        ),
                    )
                    inserted = cur.fetchone()[0]
                    if inserted:
                        stats["inserted"] += 1
                    else:
                        stats["updated"] += 1
                conn.commit()
        return stats
