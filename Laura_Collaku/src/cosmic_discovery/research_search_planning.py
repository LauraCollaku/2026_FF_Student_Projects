"""Scientific literature search strategies and bounded search planning."""

from collections import defaultdict, deque
from copy import deepcopy

from .research_planning import generate_entity_research_plan


SEARCH_PLANNING_VERSION = "1.1.0"

SEARCH_SCOPES = (
    "entity_specific",
    "classification_context",
    "scientific_foundations",
)

PRIORITY_ORDER = {
    "direct_classification": 0,
    "inherited_context": 1,
    "relationship_context": 2,
}


class ResearchSearchPlanningError(ValueError):
    """Invalid scientific literature search strategy."""


def normalize_search_term(value):
    """Normalize whitespace without changing scientific identity."""

    if not isinstance(value, str):
        raise ResearchSearchPlanningError(
            "Search terms must be strings."
        )

    normalized = " ".join(value.split())

    if not normalized or len(normalized) > 200:
        raise ResearchSearchPlanningError(
            "Search terms must contain 1 to 200 characters."
        )

    if any(ord(character) < 32 for character in normalized):
        raise ResearchSearchPlanningError(
            "Invalid control character in search term."
        )

    return normalized


def unique_search_terms(values):
    """Deduplicate terms while preserving their original order."""

    result = []
    seen = set()

    for value in values:

        term = normalize_search_term(value)

        identity = term.casefold()

        if identity not in seen:

            result.append(term)

            seen.add(identity)

    return result


# ============================================================
# ASTRONOMICAL ENTITY SEARCH IDENTITY
# ============================================================


def build_entity_search_terms(entity, aliases=None):
    """Construct candidate entity terms without inventing aliases."""

    if aliases is None:
        aliases = ()

    if not isinstance(aliases, (list, tuple)):
        raise ResearchSearchPlanningError(
            "Aliases must be a list or tuple of strings."
        )

    if len(aliases) > 10:
        raise ResearchSearchPlanningError(
            "At most ten additional aliases are permitted."
        )

    return unique_search_terms(
        [entity["canonical_name"], *aliases]
    )


# ============================================================
# SCIENTIFIC TOPIC SEARCH TERMS
# ============================================================


def build_topic_search_terms(task):
    """Retrieve useful scientific terminology from the catalogue."""

    keywords = unique_search_terms(
        task["search_keywords"]
    )

    # Keep the initial search focused. The full keyword
    # inventory remains available for later expansion.

    if keywords:
        return keywords[:3]

    return [
        normalize_search_term(task["topic_name"])
    ]


def build_classification_search_terms(task):
    """Retrieve classification contexts for a research task."""

    if task["priority"] == "relationship_context":

        terms = unique_search_terms(
            task["context_classifications"]
        )

        if not terms:
            raise ResearchSearchPlanningError(
                "Missing relationship research context."
            )

        return terms

    classifications = set()

    for source in task["classification_provenance"]:

        if not source["effective"]:
            continue

        classifications.update(source["direct_for"])

        classifications.update(source["inherited_for"])

    if not classifications:
        raise ResearchSearchPlanningError(
            f"No effective classification context for "
            f"{task['topic_key']}."
        )

    return unique_search_terms(
        sorted(classifications)
    )


# ============================================================
# INDIVIDUAL SCIENTIFIC SEARCH STRATEGIES
# ============================================================


def build_task_search_strategies(task, entity_terms):
    """Construct three complementary literature search strategies."""

    topic_terms = build_topic_search_terms(task)

    classification_terms = (
        build_classification_search_terms(task)
    )

    if task["priority"] not in PRIORITY_ORDER:
        raise ResearchSearchPlanningError(
            "Unknown scientific research priority."
        )

    common = {

        "task_key": task["task_key"],

        "topic_key": task["topic_key"],

        "topic_name": task["topic_name"],

        "priority": task["priority"],

        "scientific_domain_keys": [
            domain["domain_key"]
            for domain in task["scientific_domains"]
        ],

        "status": "pending_search",

        "scientifically_verified": False,

    }

    if "relationship_context" in task:

        common["relationship_context"] = deepcopy(
            task["relationship_context"]
        )

    strategies = []

    for scope in SEARCH_SCOPES:

        # Terms within a group are alternatives (OR).
        # Separate groups must both match (AND).

        groups = [list(topic_terms)]

        if scope == "entity_specific":

            groups.append(list(entity_terms))

            objective = (
                "Find candidate literature concerning "
                "the individual astronomical entity "
                "and the selected research topic."
            )

            source_preferences = [
                "primary_observational_study",
                "entity_specific_model",
                "measurement_publication",
            ]

        elif scope == "classification_context":

            groups.append(list(classification_terms))

            objective = (
                "Investigate the relevance of the topic "
                "to the entity's astronomical classifications."
            )

            source_preferences = [
                "review_article",
                "classification_level_study",
                "comparative_astrophysical_study",
            ]

        else:

            objective = (
                "Investigate general scientific theory, "
                "mathematical foundations and methods."
            )

            source_preferences = [
                "review_article",
                "foundational_theoretical_study",
                "textbook",
            ]

        strategy = {

            **common,

            "scientific_domain_keys": list(
                common["scientific_domain_keys"]
            ),

            "strategy_key": (
                f"{task['task_key']}:{scope}"
            ),

            "scope": scope,

            "objective": objective,

            "query_term_groups": groups,

            "source_preferences": source_preferences,

            "entity_identity_verification_required": (
                scope == "entity_specific"
            ),

            "entity_applicability_assessed": False,

        }

        strategies.append(strategy)

    return strategies


# ============================================================
# BOUNDED SCIENTIFIC SEARCH QUEUE
# ============================================================


def select_search_queue(strategies, max_searches):
    """Select a bounded, deterministic initial search queue.

    Searches alternate between the scientific scopes.
    Within each scope, direct classification tasks
    precede inherited research context.
    """

    if (
        type(max_searches) is not int
        or not 1 <= max_searches <= 100
    ):
        raise ResearchSearchPlanningError(
            "max_searches must be an integer from 1 to 100."
        )

    grouped = defaultdict(list)

    for strategy in strategies:

        if strategy["scope"] not in SEARCH_SCOPES:
            raise ResearchSearchPlanningError(
                "Unknown investigation scope."
            )

        grouped[strategy["scope"]].append(strategy)

    queues = {}

    for scope in SEARCH_SCOPES:

        ordered = sorted(
            grouped[scope],
            key=lambda item: (
                PRIORITY_ORDER[item["priority"]],
                item["topic_key"],
            )
        )

        queues[scope] = deque(ordered)

    selected = []

    while len(selected) < max_searches:

        added = False

        for scope in SEARCH_SCOPES:

            if len(selected) >= max_searches:
                break

            if queues[scope]:

                strategy = queues[scope].popleft()

                selected.append(
                    strategy["strategy_key"]
                )

                added = True

        if not added:
            break

    return selected


# ============================================================
# COMPLETE SCIENTIFIC SEARCH PLAN
# ============================================================


def build_scientific_search_plan(
    research_plan,
    *,
    aliases=None,
    max_searches=12
):
    """Build literature search strategies without network access."""

    entity = research_plan["entity"]

    entity_terms = build_entity_search_terms(
        entity,
        aliases
    )

    strategies = []

    for task in research_plan["research_tasks"]:

        strategies.extend(
            build_task_search_strategies(
                task,
                entity_terms
            )
        )

    identities = [
        strategy["strategy_key"]
        for strategy in strategies
    ]

    if len(identities) != len(set(identities)):
        raise ResearchSearchPlanningError(
            "Duplicate scientific search strategies."
        )

    # Validate the search budget even when research is blocked.

    candidate_queue = select_search_queue(
        strategies,
        max_searches
    )

    if research_plan["status"] == "awaiting_classification":

        status = "awaiting_classification"

        queue = []

    elif research_plan["review_required"]:

        status = "awaiting_scientific_review"

        queue = []

    elif research_plan["status"] == "ready_for_research":

        status = "ready_for_search" if strategies else (
            "no_search_strategies"
        )

        queue = candidate_queue

    else:

        raise ResearchSearchPlanningError(
            "Unknown research planning status."
        )

    selected = set(queue)

    for strategy in strategies:

        strategy["queue_status"] = (

            "queued"

            if strategy["strategy_key"] in selected

            else "deferred"

        )

    deferred = [
        identity
        for identity in identities
        if identity not in selected
    ]

    return {

        "search_planning_version": SEARCH_PLANNING_VERSION,

        "research_plan_version": research_plan["plan_version"],

        "entity": dict(entity),

        "entity_search_terms": entity_terms,

        "status": status,

        "review_required": research_plan["review_required"],

        "search_budget": max_searches,

        "search_strategies": strategies,

        "search_queue": queue,

        "deferred_strategies": deferred,

        "network_requests_performed": 0,

        "scientifically_verified": False,

        "summary": {

            "research_task_count": len(
                research_plan["research_tasks"]
            ),

            "strategy_count": len(strategies),

            "queued_count": len(queue),

            "deferred_count": len(deferred),

            "scope_counts": {

                scope: sum(
                    strategy["scope"] == scope
                    for strategy in strategies
                )

                for scope in SEARCH_SCOPES

            },

        },

    }


# ============================================================
# PUBLIC ENTITY SEARCH PLANNING INTERFACE
# ============================================================


def generate_entity_search_plan(
    object_id,
    *,
    aliases=None,
    max_searches=12,
    database_path=None
):
    """Generate an initial scientific literature search agenda."""

    research_plan = generate_entity_research_plan(
        object_id,
        database_path
    )

    return build_scientific_search_plan(
        research_plan,
        aliases=aliases,
        max_searches=max_searches
    )

