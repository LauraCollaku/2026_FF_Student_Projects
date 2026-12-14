"""Persistent, content-addressed AI response storage."""

import json
import sqlite3

from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path


AI_CACHE_VERSION = "1.0.0"

DEFAULT_CACHE_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "ai_cache.sqlite3"
)


# ============================================================
# CANONICAL REQUEST FINGERPRINTING
# ============================================================

def canonical_json(value):

    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )


def fingerprint(value):

    return sha256(
        canonical_json(value).encode("utf-8")
    ).hexdigest()


def prepare_request(provider, model, payload):

    if not isinstance(provider, str) or not provider.strip():

        raise ValueError("Invalid AI provider.")

    if not isinstance(model, str) or not model.strip():

        raise ValueError("Invalid AI model.")

    if not isinstance(payload, dict):

        raise ValueError("Request payload must be a dictionary.")

    request = {

        "cache_version": AI_CACHE_VERSION,

        "provider": provider,

        "model": model,

        "payload": payload,

    }

    # Validate that the request is serializable and
    # produce an independent copy.

    return json.loads(canonical_json(request))


def request_fingerprint(request):

    return fingerprint(request)


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_ai_cache(cache_path=DEFAULT_CACHE_PATH):

    path = Path(cache_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with closing(sqlite3.connect(path, timeout=30)) as connection:

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS ai_responses (

                    request_key TEXT PRIMARY KEY NOT NULL,

                    provider TEXT NOT NULL,

                    model TEXT NOT NULL,

                    request_json TEXT NOT NULL,

                    response_json TEXT NOT NULL,

                    response_sha256 TEXT NOT NULL,

                    created_at TEXT NOT NULL,

                    CHECK(length(request_key) = 64),

                    CHECK(length(response_sha256) = 64)

                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_ai_responses_provider_model

                ON ai_responses(provider, model)
            """)

    return path


# ============================================================
# STORED RESPONSE INTEGRITY
# ============================================================

def decode_cached_response(row, request):

    expected_key = request_fingerprint(request)

    if row["request_key"] != expected_key:

        raise ValueError("Cache request fingerprint mismatch.")

    if row["request_json"] != canonical_json(request):

        raise ValueError("Cached request identity mismatch.")

    actual_hash = sha256(

        row["response_json"].encode("utf-8")

    ).hexdigest()

    if actual_hash != row["response_sha256"]:

        raise ValueError("Cached response integrity mismatch.")

    response = json.loads(row["response_json"])

    if not isinstance(response, dict):

        raise ValueError("Invalid cached response format.")

    return {

        "request_key": expected_key,

        "provider": row["provider"],

        "model": row["model"],

        "response": response,

        "created_at": row["created_at"],

        "cache_hit": True,

        "response_integrity_verified": True,

        "scientifically_verified": False,

    }


# ============================================================
# CACHE LOOKUP
# ============================================================

def get_cached_response(
    request,
    cache_path=DEFAULT_CACHE_PATH,
):

    path = Path(cache_path)

    if not path.exists():

        return None

    key = request_fingerprint(request)

    with closing(sqlite3.connect(path, timeout=30)) as connection:

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA query_only = ON")

        row = connection.execute(

            """
            SELECT *
            FROM ai_responses
            WHERE request_key = ?
            """,

            (key,),

        ).fetchone()

    if row is None:

        return None

    return decode_cached_response(
        row,
        request,
    )


# ============================================================
# PERSISTENT RESPONSE STORAGE
# ============================================================

def store_ai_response(
    request,
    response,
    cache_path=DEFAULT_CACHE_PATH,
):

    if not isinstance(response, dict):

        raise ValueError("AI response must be a dictionary.")

    path = initialize_ai_cache(cache_path)

    key = request_fingerprint(request)

    request_json = canonical_json(request)

    response_json = canonical_json(response)

    response_hash = sha256(

        response_json.encode("utf-8")

    ).hexdigest()

    created_at = datetime.now(timezone.utc).isoformat()

    with closing(sqlite3.connect(path, timeout=30)) as connection:

        connection.row_factory = sqlite3.Row

        with connection:

            connection.execute("BEGIN IMMEDIATE")

            cursor = connection.execute(

                """
                INSERT INTO ai_responses (

                    request_key,

                    provider,

                    model,

                    request_json,

                    response_json,

                    response_sha256,

                    created_at

                )

                VALUES (?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(request_key) DO NOTHING
                """,

                (

                    key,

                    request["provider"],

                    request["model"],

                    request_json,

                    response_json,

                    response_hash,

                    created_at,

                ),

            )

            inserted = cursor.rowcount == 1

            row = connection.execute(

                """
                SELECT *
                FROM ai_responses
                WHERE request_key = ?
                """,

                (key,),

            ).fetchone()

            result = decode_cached_response(
                row,
                request,
            )

    result["cache_hit"] = not inserted

    result["new_response_stored"] = inserted

    result["existing_response_reused"] = not inserted

    return result


# ============================================================
# CACHE INVENTORY
# ============================================================

def get_cache_summary(cache_path=DEFAULT_CACHE_PATH):

    path = Path(cache_path)

    if not path.exists():

        return {

            "response_count": 0,

            "stored_response_bytes": 0,

            "models": [],

        }

    with closing(sqlite3.connect(path, timeout=30)) as connection:

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA query_only = ON")

        totals = connection.execute("""
            SELECT

                COUNT(*) AS response_count,

                COALESCE(
                    SUM(length(CAST(response_json AS BLOB))),
                    0
                ) AS stored_response_bytes

            FROM ai_responses
        """).fetchone()

        models = connection.execute("""
            SELECT

                provider,

                model,

                COUNT(*) AS response_count

            FROM ai_responses

            GROUP BY provider, model

            ORDER BY provider, model
        """).fetchall()

    return {

        "response_count": totals["response_count"],

        "stored_response_bytes":
            totals["stored_response_bytes"],

        "models": [
            dict(row)
            for row in models
        ],

    }

