"""API key authentication helpers."""

import hashlib
from functools import wraps
from typing import Callable

from flask import request, jsonify
from sqlalchemy import text

from src.api_server.db import get_engine


def hash_key(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def require_api_key(func: Callable):
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing API key"}), 401

        key = auth.replace("Bearer ", "", 1)
        key_hash = hash_key(key)

        with get_engine().connect() as conn:
            result = conn.execute(
                text("SELECT id FROM api_keys WHERE key_hash = :key_hash AND is_active = true"),
                {"key_hash": key_hash},
            ).fetchone()
            if not result:
                return jsonify({"error": "Invalid API key"}), 403

        return func(*args, **kwargs)

    return wrapper
