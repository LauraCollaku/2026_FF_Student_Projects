"""Progressive scientific research campaigns."""

import time

from . import research_execution as execution

from .research_queries import generate_entity_query_plan

from .research_resolution import research_read_connection

from .research_library import require_library_schema

from .research_literature_ingestion import (
    ingest_specialized_search_records,
)


CAMPAIGN_VERSION = "1.0.0"

MAX_CAMPAIGN_STRATEGIES = 100

MAX_BATCH_SEARCHES = 12


class ResearchCampaignError(ValueError):
    """Invalid scientific research campaign."""


# ============================================================
# CAMPAIGN CONFIGURATION
# ============================================================


def validate_batch_budget(max_new_searches):

    if (
        type(max_new_searches) is not int
        or not 1 <= max_new_searches <= MAX_BATCH_SEARCHES
    ):

        raise ResearchCampaignError(
            "max_new_searches must be an integer "
            "from 1 to 12."
        )


# ============================================================
# SCIENTIFIC CAMPAIGN PROGRESS
# ============================================================


def assess_campaign_progress(
    plan,
    cached_searches
):
    """Summarize fresh retrieval coverage, not scientific evidence."""

    jobs = plan["execution_queue"]

    fresh = []

    pending = []

    fresh_strategy_keys = set()

    for job in jobs:

        key = job["query_key"]

        cached = cached_searches.get(key)

        if cached is None:

            pending.append(job)

        else:

            fresh.append(cached)

            fresh_strategy_keys.update(
                job["strategy_keys"]
            )

    total_strategies = len(
        plan["compiled_queries"]
    )

    completed_strategies = len(
        fresh_strategy_keys
    )

    if plan["status"] != "ready_for_execution":

        status = plan["status"]

    elif pending:

        status = "research_pending"

    elif plan["deferred_strategies"]:

        status = "scheduled_portion_complete"

    else:

        status = "all_searches_fresh"

    return {

        "status": status,

        "fresh_searches": fresh,

        "pending_jobs": pending,

        "summary": {

            "total_strategy_count": total_strategies,

            "scheduled_query_count": len(jobs),

            "fresh_query_count": len(fresh),

            "pending_query_count": len(pending),

            "fresh_empty_search_count": sum(
                item["result_count"] == 0
                for item in fresh
            ),

            "fresh_nonempty_search_count": sum(
                item["result_count"] > 0
                for item in fresh
            ),

            "completed_strategy_count":
                completed_strategies,

            "deferred_strategy_count": len(
                plan["deferred_strategies"]
            ),

            "retrieval_completion_percent": (

                100 * completed_strategies
                / total_strategies

                if total_strategies else 0.0

            ),

        },

        "scientifically_verified": False,

    }


# ============================================================
# LOAD CAMPAIGN AND EXISTING SEARCH HISTORY
# ============================================================


def load_campaign(
    object_id,
    *,
    aliases=None,
    max_results=5,
    cache_hours=24,
    database_path=None
):

    execution.validate_execution_parameters(
        max_results,
        cache_hours,
        False
    )

    plan = generate_entity_query_plan(

        object_id,

        aliases=aliases,

        max_searches=MAX_CAMPAIGN_STRATEGIES,

        database_path=database_path,

    )

    with research_read_connection(
        database_path
    ) as connection:

        require_library_schema(connection)

    cached_searches = {}

    if (
        plan["status"] == "ready_for_execution"
        and not plan["review_required"]
    ):

        for job in plan["execution_queue"]:

            cached = execution.find_cached_search(

                plan,

                job,

                max_results,

                cache_hours,

                database_path,

            )

            if cached is not None:

                cached_searches[
                    job["query_key"]
                ] = cached

    progress = assess_campaign_progress(
        plan,
        cached_searches
    )

    return plan, progress


# ============================================================
# READ-ONLY CAMPAIGN INSPECTION
# ============================================================


def inspect_entity_research_campaign(
    object_id,
    *,
    aliases=None,
    max_results=5,
    cache_hours=24,
    database_path=None
):
    """Inspect retrieval progress without contacting arXiv."""

    plan, progress = load_campaign(

        object_id,

        aliases=aliases,

        max_results=max_results,

        cache_hours=cache_hours,

        database_path=database_path,

    )

    return {

        "campaign_version": CAMPAIGN_VERSION,

        "entity": plan["entity"],

        "review_required": plan["review_required"],

        "max_results": max_results,

        "cache_hours": cache_hours,

        **progress,

    }


# ============================================================
# PROGRESSIVE SCIENTIFIC RETRIEVAL
# ============================================================


def execute_next_research_batch(
    object_id,
    *,
    aliases=None,
    max_new_searches=3,
    max_results=5,
    cache_hours=24,
    database_path=None
):
    """Execute the next bounded batch of unfinished searches."""

    validate_batch_budget(max_new_searches)

    settings = {

        "aliases": aliases,

        "max_results": max_results,

        "cache_hours": cache_hours,

        "database_path": database_path,

    }

    plan, before = load_campaign(
        object_id,
        **settings
    )

    jobs = before["pending_jobs"][
        :max_new_searches
    ]

    completed = []

    attempted = 0

    failure = None

    if (
        plan["status"] == "ready_for_execution"
        and not plan["review_required"]
    ):

        for job in jobs:

            try:

                if attempted:

                    time.sleep(
                        execution.REQUEST_DELAY
                    )

                attempted += 1

                record = execution.retrieve_scientific_search(

                    plan,

                    job,

                    max_results,

                )

                registration = (
                    ingest_specialized_search_records(

                        [record],

                        object_id=object_id,

                        aliases=aliases,

                        max_searches=MAX_CAMPAIGN_STRATEGIES,

                        database_path=database_path,

                    )
                )

                completed.append({

                    "search_id":
                        registration["searches"][0]["search_id"],

                    "query_key": job["query_key"],

                    "topic_keys": list(
                        job["topic_keys"]
                    ),

                    "research_scopes": list(
                        job["research_scopes"]
                    ),

                    "result_count":
                        record["result_count"],

                })

            except Exception as error:

                failure = {

                    "query_key": job["query_key"],

                    "error_type": type(error).__name__,

                    "message": str(error),

                }

                break

    after = inspect_entity_research_campaign(

        object_id,

        **settings,

    )

    return {

        "campaign_version": CAMPAIGN_VERSION,

        "entity": plan["entity"],

        "status": (

            "batch_incomplete"

            if failure is not None

            else after["status"]

        ),

        "batch_budget": max_new_searches,

        "retrieval_function_calls": attempted,

        "completed_searches": completed,

        "failure": failure,

        "progress_before": before["summary"],

        "progress_after": after["summary"],

        "scientifically_verified": False,

    }

