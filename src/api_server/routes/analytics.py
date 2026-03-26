"""Analytics routes."""

from flask import Blueprint, jsonify
from sqlalchemy import text

from src.api_server.auth import require_api_key
from src.api_server.db import get_engine

bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


def row_to_dict(row):
    if row is None:
        return None
    return {key: value for key, value in row.items()}


@bp.get("/summary")
@require_api_key
def summary():
    with get_engine().connect() as conn:
        totals = (
            conn.execute(
                text(
                    "SELECT COUNT(*) AS total_iocs, AVG(threat_score) AS avg_threat_score FROM iocs"
                )
            )
            .mappings()
            .first()
        )
        actors = (
            conn.execute(text("SELECT COUNT(*) AS total_actors FROM threat_actors"))
            .mappings()
            .first()
        )
        by_type = (
            conn.execute(
                text("SELECT ioc_type, COUNT(*) AS count FROM iocs GROUP BY ioc_type")
            )
            .mappings()
            .all()
        )

    return jsonify(
        {
            "total_iocs": totals.get("total_iocs"),
            "avg_threat_score": float(totals.get("avg_threat_score") or 0),
            "total_actors": actors.get("total_actors"),
            "iocs_by_type": {row["ioc_type"]: row["count"] for row in by_type},
        }
    )


@bp.get("/threats")
@require_api_key
def top_threats():
    sql = """
    SELECT ta.name, COUNT(l.ioc_id) AS indicator_count
    FROM threat_actors ta
    LEFT JOIN ioc_threat_actor_links l ON ta.id = l.actor_id
    GROUP BY ta.name
    ORDER BY indicator_count DESC
    LIMIT 10
    """
    with get_engine().connect() as conn:
        rows = conn.execute(text(sql)).mappings().all()
    return jsonify({"data": [row_to_dict(row) for row in rows]})


@bp.get("/sources")
@require_api_key
def sources():
    sql = """
    SELECT s.name, COUNT(i.id) AS ioc_count
    FROM sources s
    LEFT JOIN iocs i ON i.source_id = s.id
    GROUP BY s.name
    ORDER BY ioc_count DESC
    """
    with get_engine().connect() as conn:
        rows = conn.execute(text(sql)).mappings().all()
    return jsonify({"data": [row_to_dict(row) for row in rows]})
