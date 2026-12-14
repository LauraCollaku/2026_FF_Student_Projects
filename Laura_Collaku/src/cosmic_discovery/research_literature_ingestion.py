"""Transactional ingestion of specialized scientific literature."""

import json

from hashlib import sha256
from pathlib import Path

from .database import get_connection

from .literature_registration import (
    register_retrieved_publication,
)

from .research_queries import (
    generate_entity_query_plan,
    build_query_identity,
    select_scheduled_query_plan,
)

from .research_publication_screening import (
    assess_publication_for_strategy,
)


INGESTION_VERSION = "1.0.0"


class ResearchLiteratureIngestionError(ValueError):
    """Invalid specialized scientific literature ingestion."""


def require(condition, message):

    if not condition:

        raise ResearchLiteratureIngestionError(message)


def canonical_json(value):
    """Produce deterministic scientific provenance records."""

    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False
    )


def retrieval_fingerprint(record):

    return sha256(
        canonical_json(record).encode("utf-8")
    ).hexdigest()


# ============================================================
# SCIENTIFIC RETRIEVAL VALIDATION
# ============================================================


def prepare_search_record(record, plan):
    """Validate a saved retrieval against its scientific query plan."""

    require(
        record["status"] == "retrieved",
        "Only successful retrievals may be imported."
    )

    require(
        record["provider"] == "arxiv",
        "Unsupported scientific archive."
    )

    require(
        record["entity"] == plan["entity"],
        "Astronomical entity mismatch."
    )

    require(
        record["scientifically_verified"] is False,
        "Retrieval metadata cannot verify scientific claims."
    )

    require(
        record["query_key"] == build_query_identity(
            record["query"]
        ),
        "Invalid scientific query fingerprint."
    )

    publications = record["publications"]

    limit = record["requested_limit"]

    require(
        type(limit) is int and 1 <= limit <= 100,
        "Invalid retrieval limit."
    )

    require(
        isinstance(publications, list),
        "Invalid publication collection."
    )

    require(
        type(record["result_count"]) is int
        and len(publications) == record["result_count"]
        and len(publications) <= limit,
        "Publication count mismatch."
    )

    matching_jobs = [

        job

        for job in plan["execution_queue"]

        if job["query_key"] == record["query_key"]

    ]

    require(
        len(matching_jobs) == 1,
        "Retrieved query not found in execution queue."
    )

    job = matching_jobs[0]

    for field in (
        "query",
        "strategy_keys",
        "topic_keys",
        "research_scopes",
    ):

        require(
            record[field] == job[field],
            f"Scientific provenance mismatch: {field}"
        )

    strategy_index = {

        item["strategy_key"]: item

        for item in plan["compiled_queries"]

    }

    strategies = [

        strategy_index[key]

        for key in record["strategy_keys"]

    ]

    prepared_results = []

    for position, publication in enumerate(
        publications,
        start=1
    ):

        require(
            publication.get("provider") == "arxiv",
            "Invalid publication provider."
        )

        assessments = [

            (
                strategy,
                assess_publication_for_strategy(
                    publication,
                    strategy
                )
            )

            for strategy in strategies

        ]

        prepared_results.append({

            "position": position,

            "publication": publication,

            "assessments": assessments,

        })

    return {

        "record": record,

        "fingerprint": retrieval_fingerprint(record),

        "metadata": {

            key: value

            for key, value in record.items()

            if key != "publications"

        },

        "results": prepared_results,

    }


# ============================================================
# PUBLICATION IDENTITY
# ============================================================


def resolve_publication_id(connection, publication):
    """Reuse the existing scientific publication registry."""

    register_retrieved_publication(
        publication,
        connection=connection
    )

    row = connection.execute(
        """
        SELECT publication_id
        FROM publication_identifiers
        WHERE identifier_type = 'arxiv'
          AND identifier_value = ?
        """,
        (publication["arxiv_id"],)
    ).fetchone()

    require(
        row is not None,
        "Registered publication identity could not be resolved."
    )

    return row["publication_id"]


# ============================================================
# SCREENING STORAGE
# ============================================================


def screening_values(connection, result):

    values = []

    for strategy, assessment in result["assessments"]:

        topic = connection.execute(
            """
            SELECT topic_id
            FROM research_topics
            WHERE topic_key = ?
            """,
            (strategy["topic_key"],)
        ).fetchone()

        require(
            topic is not None,
            "Unknown scientific research topic."
        )

        values.append((

            topic["topic_id"],

            strategy["strategy_key"],

            assessment["screening_version"],

            strategy["scope"],

            assessment["screening_status"],

            canonical_json(strategy),

            canonical_json(assessment),

        ))

    return values


# ============================================================
# EXISTING RETRIEVAL VALIDATION
# ============================================================


def validate_existing_search(connection, search, prepared):

    record = prepared["record"]

    require(

        search["object_id"] == record["entity"]["object_id"]

        and search["provider"] == record["provider"]

        and search["query_key"] == record["query_key"]

        and search["search_query"] == record["query"]

        and search["requested_limit"] == record["requested_limit"]

        and search["result_count"] == record["result_count"]

        and search["retrieved_at"] == record["completed_at"]

        and search["search_metadata"] == canonical_json(
            prepared["metadata"]
        ),

        "Existing scientific search metadata differs."

    )

    stored = connection.execute(
        """
        SELECT *
        FROM specialized_literature_results
        WHERE search_id = ?
        ORDER BY result_position
        """,
        (search["search_id"],)
    ).fetchall()

    require(
        len(stored) == len(prepared["results"]),
        "Stored retrieval results are incomplete."
    )

    for actual, expected in zip(
        stored,
        prepared["results"]
    ):

        publication = expected["publication"]

        require(

            actual["result_position"] == expected["position"]

            and actual["provider_identifier"]
                == publication["arxiv_id"]

            and actual["versioned_identifier"]
                == publication["versioned_arxiv_id"]

            and actual["raw_metadata"]
                == canonical_json(publication),

            "Stored publication metadata differs."

        )

        registered = connection.execute(
            """
            SELECT publication_id
            FROM publication_identifiers
            WHERE identifier_type = 'arxiv'
              AND identifier_value = ?
            """,
            (publication["arxiv_id"],)
        ).fetchone()

        require(
            registered is not None
            and registered["publication_id"]
                == actual["publication_id"],
            "Stored publication identity differs."
        )

        assessments = connection.execute(
            """
            SELECT
                topic_id,
                strategy_key,
                screening_version,
                research_scope,
                screening_status,
                strategy_snapshot,
                assessment
            FROM specialized_literature_screenings
            WHERE result_id = ?
            """,
            (actual["result_id"],)
        ).fetchall()

        require(
            sorted(tuple(row) for row in assessments)
            == sorted(screening_values(connection, expected)),
            "Stored screening assessments differ."
        )


# ============================================================
# PERSISTENT SCIENTIFIC SEARCH
# ============================================================


def store_prepared_search(connection, prepared):

    record = prepared["record"]

    existing = connection.execute(
        """
        SELECT *
        FROM specialized_literature_searches
        WHERE retrieval_fingerprint = ?
        """,
        (prepared["fingerprint"],)
    ).fetchone()

    if existing is not None:

        validate_existing_search(
            connection,
            existing,
            prepared
        )

        return {

            "search_id": existing["search_id"],

            "status": "already_registered",

        }

    cursor = connection.execute(
        """
        INSERT INTO specialized_literature_searches (
            object_id,
            provider,
            query_key,
            search_query,
            retrieval_fingerprint,
            requested_limit,
            result_count,
            retrieved_at,
            search_metadata
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (

            record["entity"]["object_id"],

            record["provider"],

            record["query_key"],

            record["query"],

            prepared["fingerprint"],

            record["requested_limit"],

            record["result_count"],

            record["completed_at"],

            canonical_json(prepared["metadata"]),

        )
    )

    search_id = cursor.lastrowid

    for result in prepared["results"]:

        publication = result["publication"]

        publication_id = resolve_publication_id(
            connection,
            publication
        )

        cursor = connection.execute(
            """
            INSERT INTO specialized_literature_results (
                search_id,
                result_position,
                publication_id,
                provider_identifier,
                versioned_identifier,
                raw_metadata
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (

                search_id,

                result["position"],

                publication_id,

                publication["arxiv_id"],

                publication["versioned_arxiv_id"],

                canonical_json(publication),

            )
        )

        result_id = cursor.lastrowid

        connection.executemany(
            """
            INSERT INTO specialized_literature_screenings (
                result_id,
                topic_id,
                strategy_key,
                screening_version,
                research_scope,
                screening_status,
                strategy_snapshot,
                assessment
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [

                (result_id, *values)

                for values in screening_values(
                    connection,
                    result
                )

            ]
        )

    return {

        "search_id": search_id,

        "status": "registered",

    }


# ============================================================
# TRANSACTIONAL BATCH INGESTION
# ============================================================


def ingest_specialized_search_records(
    records,
    *,
    object_id,
    max_searches=12,
    aliases=None,
    database_path=None,
    scheduled_strategy_keys=None,
):
    """Import successful scientific searches in one transaction."""

    require(
        isinstance(records, list) and bool(records),
        "Expected a non-empty retrieval batch."
    )

    plan = generate_entity_query_plan(

        object_id,

        aliases=aliases,

        max_searches=max_searches,

        database_path=database_path,

    )

    require(
        plan["status"] == "ready_for_execution"
        and not plan["review_required"],
        "Scientific research plan is not eligible."
    )

    if scheduled_strategy_keys is not None:

        plan = select_scheduled_query_plan(
            plan,
            scheduled_strategy_keys,
        )

    prepared = [

        prepare_search_record(record, plan)

        for record in records

    ]

    require(

        len({
            item["fingerprint"]
            for item in prepared
        }) == len(prepared),

        "Duplicate retrieval records in the ingestion batch."

    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require(

            connection.execute(
                """
                SELECT 1
                FROM schema_migrations
                WHERE version = '045'
                """
            ).fetchone() is not None,

            "Migration 045 is required."

        )

        results = [

            store_prepared_search(
                connection,
                item
            )

            for item in prepared

        ]

    return {

        "ingestion_version": INGESTION_VERSION,

        "object_id": object_id,

        "searches": results,

        "search_count": len(results),

        "new_search_count": sum(

            item["status"] == "registered"

            for item in results

        ),

        "scientifically_verified": False,

    }


def ingest_specialized_search_directory(
    directory,
    **kwargs
):
    """Import the saved records from a retrieval experiment."""

    paths = sorted(
        Path(directory).glob("search_*.json")
    )

    require(
        bool(paths),
        "No saved scientific search records found."
    )

    records = [

        json.loads(
            path.read_text(encoding="utf-8")
        )

        for path in paths

    ]

    return ingest_specialized_search_records(
        records,
        **kwargs
    )

