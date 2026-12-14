"""Structured scientific research planning for astronomical entities."""

from collections import defaultdict
from copy import deepcopy

from .research_catalogue import (
    RESEARCH_DOMAINS,
    RESEARCH_TOPICS,
)

from .research_resolution import (
    resolve_entity_research_topics,
)


RESEARCH_PLAN_VERSION = "1.1.0"


class ResearchPlanningError(ValueError):
    """Invalid scientific research planning operation."""


# ============================================================
# RESEARCH PRIORITY
# ============================================================


def determine_research_priority(topic):
    """Determine taxonomic research priority.

    Priority describes classification relevance, not
    scientific certainty or universal scientific importance.
    """

    effective_sources = [

        source

        for source in topic["sources"]

        if source["effective"]

    ]

    if not effective_sources:

        raise ResearchPlanningError(
            f"No effective sources for {topic['topic_key']}"
        )

    if any(
        source["direct_for"]
        for source in effective_sources
    ):

        return "direct_classification"

    return "inherited_context"


# ============================================================
# RESEARCH INVESTIGATION SCOPES
# ============================================================


def build_investigation_scopes():
    """Define complementary scientific investigation scopes."""

    return [

        {
            "scope": "scientific_foundations",

            "objective": (
                "Investigate the physical, mathematical, "
                "chemical or methodological foundations "
                "of the research topic."
            ),

            "evidence_required": [

                "Authoritative theoretical references",

                "Explicit assumptions and validity conditions",

                "Relevant equations and derivations "
                "where applicable",

            ],

        },

        {
            "scope": "classification_context",

            "objective": (
                "Investigate how the topic applies to "
                "the relevant astronomical classifications."
            ),

            "evidence_required": [

                "Relevant scientific literature",

                "Established classification-level knowledge",

                "Distinction between typical, possible "
                "and necessary physical properties",

            ],

        },

        {
            "scope": "entity_specific",

            "objective": (
                "Determine whether reliable scientific "
                "evidence establishes the applicability "
                "of this topic to the individual entity."
            ),

            "evidence_required": [

                "Entity-specific scientific publications",

                "Observational or computational evidence "
                "where available",

                "Measurement uncertainties where applicable",

                "Explicit distinction between established "
                "results, models and hypotheses",

            ],

            "applicability_status": "not_assessed",

        },

    ]


# ============================================================
# INDIVIDUAL SCIENTIFIC RESEARCH TASKS
# ============================================================


def build_research_task(topic):
    """Enrich a resolved research topic with catalogue metadata."""

    if topic["resolution_status"] != "included":

        raise ResearchPlanningError(
            "Only included topics can become research tasks."
        )

    topic_key = topic["topic_key"]

    if topic_key not in RESEARCH_TOPICS:

        raise ResearchPlanningError(
            f"Unknown research topic: {topic_key}"
        )

    name, description, domains, keywords = (
        RESEARCH_TOPICS[topic_key]
    )

    scientific_domains = [

        {
            "domain_key": domain_key,

            "domain_name": RESEARCH_DOMAINS[
                domain_key
            ][0],

        }

        for domain_key in sorted(domains)

    ]

    return {

        "task_key": topic_key,

        "topic_key": topic_key,

        "topic_name": name,

        "description": description,

        "priority": determine_research_priority(topic),

        "scientific_domains": scientific_domains,

        "search_keywords": list(keywords),

        "research_scopes": build_investigation_scopes(),

        "classification_provenance": deepcopy(
            topic["sources"]
        ),

        "effective_classifications": list(
            topic["effective_classifications"]
        ),

        "status": "pending_research",

        "scientific_evidence_status": "not_assessed",

        "entity_applicability_status": "not_assessed",

    }


# ============================================================
# SCIENTIFIC DOMAIN ORGANIZATION
# ============================================================


def organize_tasks_by_domain(tasks):
    """Create a multidisciplinary index without duplicating tasks."""

    grouped = defaultdict(list)

    for task in tasks:

        for domain in task["scientific_domains"]:

            grouped[domain["domain_key"]].append(
                task["task_key"]
            )

    return [

        {

            "domain_key": domain_key,

            "domain_name": RESEARCH_DOMAINS[
                domain_key
            ][0],

            "task_count": len(set(task_keys)),

            "task_keys": sorted(set(task_keys)),

        }

        for domain_key, task_keys
        in sorted(grouped.items())

    ]


# ============================================================
# STRUCTURED SCIENTIFIC RESEARCH PLAN
# ============================================================


def build_structured_research_plan(resolution):
    """Transform entity research resolution into a research agenda."""

    entity = deepcopy(resolution["entity"])

    plan = resolution["research_plan"]

    result = {

        "plan_version": RESEARCH_PLAN_VERSION,

        "entity": entity,

        "resolution_status": resolution["status"],

        "review_required": resolution["review_required"],

        "classification_claims": deepcopy(
            resolution["classification_claims"]
        ),

        "entity_properties_verified": False,

        "scientific_review_status": "not_assessed",

        "research_tasks": [],

        "scientific_domains": [],

        "excluded_topics": [],

        "conflicting_topics": [],

    }

    if plan is None:

        result["status"] = "awaiting_classification"

        result["summary"] = {

            "research_task_count": 0,

            "direct_classification_count": 0,

            "inherited_context_count": 0,

            "scientific_domain_count": 0,

            "excluded_topic_count": 0,

            "conflicting_topic_count": 0,

        }

        return result

    # Preserve the versions of the scientific inputs.

    result["catalogue_version"] = (
        plan["catalogue_version"]
    )

    result["taxonomy_version"] = (
        plan["taxonomy_version"]
    )

    result["resolution_version"] = (
        plan["resolution_version"]
    )

    result["selected_classifications"] = list(
        plan["selected_classifications"]
    )

    result["relevant_classifications"] = list(
        plan["relevant_classifications"]
    )

    # Only included topics become research tasks.

    tasks = [

        build_research_task(topic)

        for topic in plan["included_topics"]

    ]

    # Deterministic ordering based on taxonomic relevance.

    priority_order = {

        "direct_classification": 0,

        "inherited_context": 1,

    }

    tasks.sort(
        key=lambda task: (

            priority_order[task["priority"]],

            task["topic_key"],

        )
    )

    task_keys = [

        task["task_key"]

        for task in tasks

    ]

    if len(task_keys) != len(set(task_keys)):

        raise ResearchPlanningError(
            "Duplicate scientific research tasks detected."
        )

    result["research_tasks"] = tasks

    result["scientific_domains"] = (
        organize_tasks_by_domain(tasks)
    )

    result["excluded_topics"] = deepcopy(
        plan["excluded_topics"]
    )

    result["conflicting_topics"] = deepcopy(
        plan["conflicting_topics"]
    )

    direct_count = sum(

        task["priority"] == "direct_classification"

        for task in tasks

    )

    inherited_count = sum(

        task["priority"] == "inherited_context"

        for task in tasks

    )

    result["review_required"] = bool(

        resolution["review_required"]

        or result["conflicting_topics"]

    )

    result["status"] = (

        "review_required"

        if result["review_required"]

        else "ready_for_research"

    )

    result["summary"] = {

        "research_task_count": len(tasks),

        "direct_classification_count": direct_count,

        "inherited_context_count": inherited_count,

        "scientific_domain_count": len(
            result["scientific_domains"]
        ),

        "excluded_topic_count": len(
            result["excluded_topics"]
        ),

        "conflicting_topic_count": len(
            result["conflicting_topics"]
        ),

    }

    return result


# ============================================================
# PUBLIC ENTITY RESEARCH PLANNING INTERFACE
# ============================================================



def integrate_relationship_research_tasks(plan, context):
    """Reuse supported relationship-based scientific topics."""

    from .scientific_relationship_topics import (
        build_relationship_topic_index,
        RELATIONSHIP_TOPIC_VERSION,
    )

    result = deepcopy(plan)

    if result["status"] == "awaiting_classification":
        return result

    if (
        context["entity"]["object_id"]
        != result["entity"]["object_id"]
    ):
        raise ResearchPlanningError(
            "Relationship context entity mismatch."
        )

    existing = {
        task["topic_key"]: task
        for task in result["research_tasks"]
    }

    related = build_relationship_topic_index({
        "entity": result["entity"],
        "scientific_context": context,
        "topics": existing,
        "excluded_topics": result["excluded_topics"],
        "conflicting_topics": result["conflicting_topics"],
    })

    original_count = len(existing)

    for key, relationship_topic in related.items():

        # Preserve original classification-derived tasks.
        if key in existing:

            existing[key]["relationship_context"] = deepcopy(
                relationship_topic
            )

            continue

        name, description, domains, keywords = RESEARCH_TOPICS[key]

        task = {
            "task_key": key,
            "topic_key": key,
            "topic_name": name,
            "description": description,
            "priority": "relationship_context",

            "scientific_domains": [
                {
                    "domain_key": domain_key,
                    "domain_name": RESEARCH_DOMAINS[domain_key][0],
                }
                for domain_key in sorted(domains)
            ],

            "search_keywords": list(keywords),

            "research_scopes": build_investigation_scopes(),

            "classification_provenance": [],

            "effective_classifications": [],

            "context_classifications": list(
                result["selected_classifications"]
            ),

            "relationship_context": deepcopy(
                relationship_topic
            ),

            "status": "pending_research",

            "scientific_evidence_status": "not_assessed",

            "entity_applicability_status": "not_assessed",
        }

        existing[key] = task

    priority_order = {
        "direct_classification": 0,
        "inherited_context": 1,
        "relationship_context": 2,
    }

    tasks = sorted(
        existing.values(),
        key=lambda task: (
            priority_order[task["priority"]],
            task["topic_key"],
        ),
    )

    result["research_tasks"] = tasks

    result["scientific_domains"] = organize_tasks_by_domain(
        tasks
    )

    result["relationship_topic_version"] = (
        RELATIONSHIP_TOPIC_VERSION
    )

    result["summary"].update({
        "research_task_count": len(tasks),

        "classification_topic_count": original_count,

        "relationship_topic_count": len(related),

        "relationship_context_count": (
            len(tasks) - original_count
        ),

        "scientific_domain_count": len(
            result["scientific_domains"]
        ),
    })

    return result


def generate_entity_research_plan(
    object_id,
    database_path=None
):
    """Generate a deterministic scientific research agenda."""

    resolution = resolve_entity_research_topics(
        object_id,
        database_path
    )

    plan = build_structured_research_plan(
        resolution
    )

    if plan["status"] == "awaiting_classification":
        return plan

    from .scientific_context import build_scientific_context

    context = build_scientific_context(
        plan["entity"]["canonical_name"],
        database_path=database_path,
        max_characters=1_000_000,
    )

    return integrate_relationship_research_tasks(
        plan,
        context,
    )

