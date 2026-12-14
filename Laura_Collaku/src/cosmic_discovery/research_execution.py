"""Automated scientific literature retrieval and cache reuse."""

import json
import time

from datetime import datetime, timezone, timedelta

from .literature_retrieval import search_arxiv_query

from .research_queries import generate_entity_query_plan

from .research_resolution import research_read_connection

from .research_library import (
    require_library_schema,
    get_entity_research_library,
)

from .research_literature_ingestion import (
    prepare_search_record,
    retrieval_fingerprint,
    validate_existing_search,
    ingest_specialized_search_records,
)


EXECUTION_VERSION = "1.0.0"

REQUEST_DELAY = 3.1


class ResearchExecutionError(ValueError):
    """Invalid scientific research execution."""


# ============================================================
# EXECUTION CONFIGURATION
# ============================================================


def validate_execution_parameters(
    max_results,
    cache_hours,
    force_refresh
):

    if (
        type(max_results) is not int
        or not 1 <= max_results <= 100
    ):

        raise ResearchExecutionError(
            "max_results must be an integer from 1 to 100."
        )

    if (
        type(cache_hours) is not int
        or not 1 <= cache_hours <= 720
    ):

        raise ResearchExecutionError(
            "cache_hours must be an integer from 1 to 720."
        )

    if type(force_refresh) is not bool:

        raise ResearchExecutionError(
            "force_refresh must be a Boolean."
        )


# ============================================================
# SCIENTIFIC CACHE RETRIEVAL
# ============================================================


def find_cached_search(
    plan,
    job,
    max_results,
    cache_hours,
    database_path=None
):
    """Find a recent retrieval with compatible scientific provenance."""

    now = datetime.now(timezone.utc)

    cutoff = now - timedelta(hours=cache_hours)

    with research_read_connection(
        database_path
    ) as connection:

        require_library_schema(connection)

        candidates = connection.execute(
            """
            SELECT *
            FROM specialized_literature_searches
            WHERE object_id = ?
              AND provider = ?
              AND query_key = ?
              AND requested_limit = ?
            ORDER BY retrieved_at DESC, search_id DESC
            """,
            (
                plan["entity"]["object_id"],
                job["provider"],
                job["query_key"],
                max_results,
            )
        ).fetchall()

        for candidate in candidates:

            retrieved = datetime.fromisoformat(
                candidate["retrieved_at"]
            )

            if retrieved.tzinfo is None:

                raise ResearchExecutionError(
                    "Cached retrieval timestamp lacks a timezone."
                )

            if not cutoff <= retrieved <= now:

                continue

            record = json.loads(
                candidate["search_metadata"]
            )

            # Cache reuse must preserve the exact scientific
            # context of the current investigation.

            if record["entity"] != plan["entity"]:

                continue

            if any(

                record[field] != job[field]

                for field in (
                    "query",
                    "strategy_keys",
                    "topic_keys",
                    "research_scopes",
                )

            ):

                continue

            rows = connection.execute(
                """
                SELECT raw_metadata
                FROM specialized_literature_results
                WHERE search_id = ?
                ORDER BY result_position
                """,
                (candidate["search_id"],)
            ).fetchall()

            record["publications"] = [

                json.loads(row["raw_metadata"])

                for row in rows

            ]

            if retrieval_fingerprint(record) != (
                candidate["retrieval_fingerprint"]
            ):

                raise ResearchExecutionError(
                    "Cached retrieval fingerprint mismatch."
                )

            prepared = prepare_search_record(
                record,
                plan
            )

            validate_existing_search(
                connection,
                candidate,
                prepared
            )

            return {

                "search_id": candidate["search_id"],

                "query_key": job["query_key"],

                "research_scopes": list(
                    job["research_scopes"]
                ),

                "result_count": candidate["result_count"],

                "status": "cache_hit",

                "retrieved_at": candidate["retrieved_at"],

            }

    return None


# ============================================================
# LIVE SCIENTIFIC RETRIEVAL RECORD
# ============================================================


def retrieve_scientific_search(
    plan,
    job,
    max_results
):
    """Execute one specialized search and preserve its provenance."""

    started = datetime.now(timezone.utc).isoformat()

    publications = search_arxiv_query(

        job["query"],

        max_results=max_results,

        start=0,

    )

    if (
        not isinstance(publications, list)
        or len(publications) > max_results
    ):

        raise ResearchExecutionError(
            "Unexpected scientific retrieval response."
        )

    return {

        "entity": dict(plan["entity"]),

        "provider": job["provider"],

        "query_key": job["query_key"],

        "query": job["query"],

        "topic_keys": list(job["topic_keys"]),

        "strategy_keys": list(job["strategy_keys"]),

        "research_scopes": list(job["research_scopes"]),

        "requested_limit": max_results,

        "started_at": started,

        "completed_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": "retrieved",

        "result_count": len(publications),

        "publications": publications,

        "scientifically_verified": False,

        "entity_applicability_assessed": False,

    }


# ============================================================
# AUTOMATED SCIENTIFIC RESEARCH EXECUTION
# ============================================================


def execute_entity_research(
    object_id,
    *,
    aliases=None,
    max_searches=3,
    max_results=5,
    cache_hours=24,
    force_refresh=False,
    database_path=None
):
    """Execute, screen and register a bounded research agenda.

    Successful searches are committed individually.

    Cached searches are reused only when their scientific
    provenance matches the current investigation.
    """

    validate_execution_parameters(

        max_results,

        cache_hours,

        force_refresh,

    )

    plan = generate_entity_query_plan(

        object_id,

        aliases=aliases,

        max_searches=max_searches,

        database_path=database_path,

    )

    with research_read_connection(
        database_path
    ) as connection:

        require_library_schema(connection)

    jobs = plan["execution_queue"]

    results = []

    retrieval_calls = 0

    cached_count = 0

    failure = None

    if (
        plan["status"] == "ready_for_execution"
        and not plan["review_required"]
    ):

        for job in jobs:

            try:

                cached = None

                if not force_refresh:

                    cached = find_cached_search(

                        plan,

                        job,

                        max_results,

                        cache_hours,

                        database_path,

                    )

                if cached is not None:

                    results.append(cached)

                    cached_count += 1

                    continue

                # Sequential requests within this execution.

                if retrieval_calls:

                    time.sleep(REQUEST_DELAY)

                retrieval_calls += 1

                record = retrieve_scientific_search(

                    plan,

                    job,

                    max_results,

                )

                ingestion = ingest_specialized_search_records(

                    [record],

                    object_id=object_id,

                    max_searches=max_searches,

                    aliases=aliases,

                    database_path=database_path,

                )

                registration = ingestion["searches"][0]

                results.append({

                    "search_id":
                        registration["search_id"],

                    "query_key":
                        job["query_key"],

                    "research_scopes":
                        list(job["research_scopes"]),

                    "result_count":
                        record["result_count"],

                    "retrieved_at":
                        record["completed_at"],

                    "status": "retrieved",

                })

            except Exception as error:

                failure = {

                    "query_key": job["query_key"],

                    "error_type": type(error).__name__,

                    "message": str(error),

                }

                # Earlier successful searches remain committed.
                # Stop instead of repeatedly contacting the archive.

                break

    if failure is not None:

        status = "execution_incomplete"

    elif plan["status"] != "ready_for_execution":

        status = plan["status"]

    elif plan["review_required"]:

        status = "awaiting_scientific_review"

    elif len(results) == len(jobs):

        status = "execution_complete"

    else:

        status = "execution_incomplete"

    library = get_entity_research_library(

        object_id,

        database_path=database_path,

    )

    return {

        "execution_version": EXECUTION_VERSION,

        "entity": plan["entity"],

        "status": status,

        "search_results": results,

        "failure": failure,

        "scientifically_verified": False,

        "summary": {

            "planned_search_count": len(jobs),

            "completed_search_count": len(results),

            "retrieval_function_calls": retrieval_calls,

            "cache_hit_count": cached_count,

            "result_occurrences": sum(

                item["result_count"]

                for item in results

            ),

            "deferred_strategy_count": plan["summary"][
                "deferred_strategy_count"
            ],

        },

        "library_summary": library["summary"],

    }

