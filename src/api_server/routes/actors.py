"""Threat actor routes."""

from flask import Blueprint, jsonify
from sqlalchemy import text

from src.api_server.auth import require_api_key
from src.api_server.db import get_engine

bp = Blueprint("actors", __name__, url_prefix="/api/actors")


def row_to_dict(row):
    if row is None:
        return None
    return {key: value for key, value in row.items()}


@bp.get("")
@require_api_key
def list_actors():
    with get_engine().connect() as conn:
        rows = (
            conn.execute(text("SELECT * FROM threat_actors ORDER BY name LIMIT 100"))
            .mappings()
            .all()
        )
        return jsonify({"count": len(rows), "data": [row_to_dict(row) for row in rows]})


@bp.get("/<actor_id>/indicators")
@require_api_key
def actor_indicators(actor_id: str):
    sql = """
    SELECT i.*
    FROM iocs i
    JOIN ioc_threat_actor_links l ON i.id = l.ioc_id
    WHERE l.actor_id = :actor_id
    """
    with get_engine().connect() as conn:
        rows = conn.execute(text(sql), {"actor_id": actor_id}).mappings().all()
        return jsonify({"count": len(rows), "data": [row_to_dict(row) for row in rows]})


@bp.get("/<actor_id>/ttps")
@require_api_key
def actor_ttps(actor_id: str):
    with get_engine().connect() as conn:
        actor = (
            conn.execute(
                text("SELECT ttps FROM threat_actors WHERE id = :actor_id"),
                {"actor_id": actor_id},
            )
            .mappings()
            .first()
        )

    if not actor:
        return jsonify({"error": "Actor not found"}), 404

    return jsonify({"ttps": actor.get("ttps")})
