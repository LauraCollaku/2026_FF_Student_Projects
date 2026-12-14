"""Compilation of scientific research strategies into arXiv queries."""

from collections.abc import Mapping
from copy import deepcopy
from hashlib import sha256
from unicodedata import category
from urllib.parse import urlencode

from .research_search_planning import (
    generate_entity_search_plan,
)


QUERY_COMPILER_VERSION = "1.1.0"

PROVIDER = "arxiv"

MAX_ENCODED_QUERY_LENGTH = 7500

SCOPE_GROUP_COUNTS = {
    "scientific_foundations": 1,
    "classification_context": 2,
    "entity_specific": 2,
}


class ResearchQueryError(ValueError):
    """Invalid scientific literature query."""


# ============================================================
# SCIENTIFIC QUERY TERM VALIDATION
# ============================================================


def normalize_query_phrase(value):
    """Validate a phrase before inserting it into arXiv syntax."""

    if not isinstance(value, str):

        raise ResearchQueryError(
            "Query phrases must be strings."
        )

    if any(
        category(character) in ("Cc", "Cf", "Cs")
        for character in value
    ):

        raise ResearchQueryError(
            "Control characters are not permitted."
        )

    phrase = " ".join(value.split())

    if not phrase or len(phrase) > 200:

        raise ResearchQueryError(
            "Query phrases must contain 1 to 200 characters."
        )

    if '"' in phrase or "\\" in phrase:

        raise ResearchQueryError(
            f"Unsupported query phrase: {phrase!r}"
        )

    return phrase


# ============================================================
# FIELD-SPECIFIC SCIENTIFIC SEARCH
# ============================================================


def compile_arxiv_phrase(value):
    """Search a scientific phrase in titles and abstracts."""

    phrase = normalize_query_phrase(value)

    return (
        f'(ti:"{phrase}" OR abs:"{phrase}")'
    )


def compile_arxiv_term_group(terms):
    """Combine alternative scientific terms using Boolean OR."""

    if not isinstance(terms, (list, tuple)) or not terms:

        raise ResearchQueryError(
            "A query term group must be non-empty."
        )

    if len(terms) > 164:

        raise ResearchQueryError(
            "Too many alternative query phrases."
        )

    phrases = {}

    for value in terms:

        phrase = normalize_query_phrase(value)

        phrases.setdefault(
            phrase.casefold(),
            phrase
        )

    expressions = [

        compile_arxiv_phrase(phrases[key])

        for key in sorted(phrases)

    ]

    return "(" + " OR ".join(expressions) + ")"


# ============================================================
# COMPLETE SPECIALIZED ARXIV QUERY
# ============================================================


def compile_arxiv_query(term_groups):
    """Require every scientific query group using Boolean AND."""

    if (
        not isinstance(term_groups, (list, tuple))
        or not 1 <= len(term_groups) <= 2
    ):

        raise ResearchQueryError(
            "Expected one or two required query groups."
        )

    groups = [

        compile_arxiv_term_group(group)

        for group in term_groups

    ]

    # Deterministic ordering allows identical queries
    # to be recognized across research strategies.

    query = " AND ".join(sorted(set(groups)))

    encoded = urlencode({
        "search_query": query
    })

    if len(encoded) > MAX_ENCODED_QUERY_LENGTH:

        raise ResearchQueryError(
            "Encoded query exceeds the supported length."
        )

    # Return raw syntax. URL encoding belongs to the
    # existing literature retrieval component.

    return query


def build_query_identity(query):
    """Create a stable provider-specific query fingerprint."""

    content = f"{PROVIDER}\n{query}"

    return sha256(
        content.encode("utf-8")
    ).hexdigest()


# ============================================================
# INDIVIDUAL SCIENTIFIC STRATEGY COMPILATION
# ============================================================


def compile_search_strategy(strategy):
    """Translate a research strategy into an arXiv query."""

    if not isinstance(strategy, Mapping):

        raise ResearchQueryError(
            "Expected a scientific search strategy."
        )

    scope = strategy["scope"]

    if scope not in SCOPE_GROUP_COUNTS:

        raise ResearchQueryError(
            f"Unknown research scope: {scope!r}"
        )

    groups = strategy["query_term_groups"]

    if (
        not isinstance(groups, (list, tuple))
        or len(groups) != SCOPE_GROUP_COUNTS[scope]
    ):

        raise ResearchQueryError(
            f"Invalid term groups for scope: {scope}"
        )

    identity_required = scope == "entity_specific"

    if (
        strategy["entity_identity_verification_required"]
        is not identity_required
    ):

        raise ResearchQueryError(
            "Inconsistent entity identity requirements."
        )

    query = compile_arxiv_query(groups)

    return {

        "compiler_version": QUERY_COMPILER_VERSION,

        "provider": PROVIDER,

        "strategy_key": strategy["strategy_key"],

        "task_key": strategy["task_key"],

        "topic_key": strategy["topic_key"],

        "topic_name": strategy["topic_name"],

        "scope": scope,

        "priority": strategy["priority"],

        **(
            {
                "relationship_context": deepcopy(
                    strategy["relationship_context"]
                )
            }
            if "relationship_context" in strategy
            else {}
        ),

        "query": query,

        "query_key": build_query_identity(query),

        "query_term_groups": deepcopy(groups),

        "scientific_domain_keys": list(
            strategy["scientific_domain_keys"]
        ),

        "source_preferences": list(
            strategy["source_preferences"]
        ),

        "queue_status": strategy["queue_status"],

        "entity_identity_verification_required":
            identity_required,

        "scientifically_verified": False,

        "status": "compiled",

    }


# ============================================================
# SEARCH EXECUTION DEDUPLICATION
# ============================================================


def build_query_execution_queue(compiled, strategy_queue):
    """Combine identical queued queries while retaining provenance."""

    index = {}

    for item in compiled:

        key = item["strategy_key"]

        if key in index:

            raise ResearchQueryError(
                f"Duplicate strategy: {key}"
            )

        index[key] = item

    if len(strategy_queue) != len(set(strategy_queue)):

        raise ResearchQueryError(
            "Duplicate queued strategy."
        )

    if set(strategy_queue) - set(index):

        raise ResearchQueryError(
            "Unknown queued strategy."
        )

    expected_queue = {

        item["strategy_key"]

        for item in compiled

        if item["queue_status"] == "queued"

    }

    if expected_queue != set(strategy_queue):

        raise ResearchQueryError(
            "Inconsistent strategy queue membership."
        )

    jobs = {}

    for strategy_key in strategy_queue:

        item = index[strategy_key]

        query_key = item["query_key"]

        if query_key not in jobs:

            jobs[query_key] = {

                "query_key": query_key,

                "provider": item["provider"],

                "query": item["query"],

                "strategy_keys": [],

                "topic_keys": [],

                "research_scopes": [],

                "entity_identity_verification_required":
                    False,

                "status": "pending_execution",

                "scientifically_verified": False,

            }

        job = jobs[query_key]

        if job["query"] != item["query"]:

            raise ResearchQueryError(
                "Query fingerprint collision."
            )

        job["strategy_keys"].append(
            strategy_key
        )

        if item["topic_key"] not in job["topic_keys"]:

            job["topic_keys"].append(
                item["topic_key"]
            )

        if item["scope"] not in job["research_scopes"]:

            job["research_scopes"].append(
                item["scope"]
            )

        if item["entity_identity_verification_required"]:

            job["entity_identity_verification_required"] = (
                True
            )

    return list(jobs.values())


# ============================================================
# COMPLETE SCIENTIFIC QUERY PLAN
# ============================================================


def compile_scientific_search_plan(search_plan):
    """Compile scientific search strategies without network access."""

    strategies = search_plan["search_strategies"]

    queue = search_plan["search_queue"]

    budget = search_plan["search_budget"]

    if (
        type(budget) is not int
        or not 1 <= budget <= 100
    ):

        raise ResearchQueryError(
            "Invalid scientific search budget."
        )

    if len(queue) > budget:

        raise ResearchQueryError(
            "Scientific search budget exceeded."
        )

    status = search_plan["status"]

    if status not in (
        "ready_for_search",
        "awaiting_classification",
        "awaiting_scientific_review",
        "no_search_strategies",
    ):

        raise ResearchQueryError(
            "Unknown search planning status."
        )

    if queue and (
        search_plan["review_required"]
        or status != "ready_for_search"
    ):

        raise ResearchQueryError(
            "Blocked research plan contains queued searches."
        )

    compiled = []

    for strategy in strategies:

        try:

            item = compile_search_strategy(strategy)

        except ResearchQueryError as error:

            raise ResearchQueryError(
                f"Failed strategy "
                f"{strategy['strategy_key']}: {error}"
            ) from error

        compiled.append(item)

    jobs = build_query_execution_queue(
        compiled,
        queue
    )

    return {

        "query_compiler_version":
            QUERY_COMPILER_VERSION,

        "search_planning_version":
            search_plan["search_planning_version"],

        "provider": PROVIDER,

        "entity": deepcopy(search_plan["entity"]),

        "status": (
            "ready_for_execution"
            if status == "ready_for_search" and jobs
            else status
        ),

        "search_budget": budget,

        "review_required": search_plan["review_required"],

        "compiled_queries": compiled,

        "execution_queue": jobs,

        "deferred_strategies": list(
            search_plan["deferred_strategies"]
        ),

        "network_requests_performed": 0,

        "scientifically_verified": False,

        "summary": {

            "compiled_strategy_count": len(compiled),

            "distinct_query_count": len({

                item["query_key"]

                for item in compiled

            }),

            "queued_strategy_count": len(queue),

            "unique_execution_count": len(jobs),

            "duplicate_executions_avoided": (
                len(queue) - len(jobs)
            ),

            "deferred_strategy_count": len(
                search_plan["deferred_strategies"]
            ),

        },

    }


# ============================================================
# PUBLIC SCIENTIFIC QUERY GENERATION
# ============================================================



def select_scheduled_query_plan(plan, strategy_keys):
    """Authorize selected foundational research strategies."""

    if (
        plan["review_required"]
        or plan["status"] != "ready_for_execution"
    ):
        raise ResearchQueryError(
            "Scientific research plan is blocked."
        )

    if not isinstance(strategy_keys, (list, tuple)):
        raise ResearchQueryError(
            "Expected a collection of scheduled strategy keys."
        )

    if not strategy_keys:
        raise ResearchQueryError(
            "No scheduled strategies supplied."
        )

    if any(
        not isinstance(key, str)
        for key in strategy_keys
    ):
        raise ResearchQueryError(
            "Invalid scheduled strategy identifier."
        )

    if len(strategy_keys) != len(set(strategy_keys)):
        raise ResearchQueryError(
            "Duplicate scheduled strategies."
        )

    result = deepcopy(plan)

    compiled = result["compiled_queries"]

    index = {
        strategy["strategy_key"]: strategy
        for strategy in compiled
    }

    selected = set(strategy_keys)

    if selected - set(index):
        raise ResearchQueryError(
            "Unknown scheduled research strategy."
        )

    for key in selected:

        if index[key]["scope"] != "scientific_foundations":
            raise ResearchQueryError(
                "Scheduled research must concern general theory."
            )

    for strategy in compiled:

        strategy["queue_status"] = (
            "queued"
            if strategy["strategy_key"] in selected
            else "deferred"
        )

    jobs = build_query_execution_queue(
        compiled,
        list(strategy_keys),
    )

    if len(jobs) > result["search_budget"]:
        raise ResearchQueryError(
            "Scheduled unique query budget exceeded."
        )

    result["execution_queue"] = jobs

    result["deferred_strategies"] = [
        strategy["strategy_key"]
        for strategy in compiled
        if strategy["strategy_key"] not in selected
    ]

    result["selection_mode"] = "scheduled_foundations"

    result["summary"].update({
        "queued_strategy_count": len(strategy_keys),
        "unique_execution_count": len(jobs),
        "duplicate_executions_avoided": (
            len(strategy_keys) - len(jobs)
        ),
        "deferred_strategy_count": len(
            result["deferred_strategies"]
        ),
    })

    return result


def generate_entity_query_plan(
    object_id,
    *,
    aliases=None,
    max_searches=12,
    database_path=None
):
    """Generate an executable arXiv query plan for an entity."""

    search_plan = generate_entity_search_plan(

        object_id,

        aliases=aliases,

        max_searches=max_searches,

        database_path=database_path,

    )

    return compile_scientific_search_plan(
        search_plan
    )

