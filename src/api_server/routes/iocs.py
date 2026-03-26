"""IOC routes."""

from flask import Blueprint, jsonify, request
from sqlalchemy import text

from src.api_server.auth import require_api_key
from src.api_server.db import get_engine

bp = Blueprint("iocs", __name__, url_prefix="/api/iocs")


def row_to_dict(row):
    if row is None:
        return None
    return {key: value for key, value in row.items()}


@bp.get("")
@require_api_key
def list_iocs():
    ioc_type = request.args.get("type")
    limit = int(request.args.get("limit", 100))
    score_min = float(request.args.get("score_min", 0))

    sql = """
    SELECT id, ioc_value, ioc_type, threat_score, last_seen
    FROM iocs
    WHERE threat_score >= :score_min
    """
    params = {"score_min": score_min, "limit": limit}

    if ioc_type:
        sql += " AND ioc_type = :ioc_type"
        params["ioc_type"] = ioc_type

    sql += " ORDER BY threat_score DESC LIMIT :limit"

    with get_engine().connect() as conn:
        rows = conn.execute(text(sql), params).mappings().all()

    return jsonify({"count": len(rows), "data": [row_to_dict(row) for row in rows]})


@bp.get("/<ioc_id>")
@require_api_key
def get_ioc(ioc_id: str):
    with get_engine().connect() as conn:
        ioc = (
            conn.execute(text("SELECT * FROM iocs WHERE id = :id"), {"id": ioc_id})
            .mappings()
            .first()
        )
        enrichments = (
            conn.execute(
                text("SELECT enricher_name, data FROM enrichments WHERE ioc_id = :id"),
                {"id": ioc_id},
            )
            .mappings()
            .all()
        )

    if not ioc:
        return jsonify({"error": "IOC not found"}), 404

    return jsonify(
        {
            "ioc": row_to_dict(ioc),
            "enrichments": [row_to_dict(row) for row in enrichments],
        }
    )


@bp.post("/lookup")
@require_api_key
def lookup_ioc():
    payload = request.get_json(force=True)
    value = payload.get("ioc_value")
    ioc_type = payload.get("ioc_type")

    with get_engine().connect() as conn:
        ioc = (
            conn.execute(
                text(
                    "SELECT * FROM iocs WHERE ioc_value = :value AND ioc_type = :ioc_type"
                ),
                {"value": value, "ioc_type": ioc_type},
            )
            .mappings()
            .first()
        )

    if not ioc:
        return jsonify({"found": False})

    return jsonify({"found": True, "ioc": row_to_dict(ioc)})
