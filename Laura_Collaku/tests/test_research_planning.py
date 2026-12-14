"""Tests for structured scientific research planning."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.research_catalogue import (
    RESEARCH_TOPICS,
    RESEARCH_DOMAINS,
)

from src.cosmic_discovery.research_inheritance import (
    resolve_classification_research_topics,
)

from src.cosmic_discovery.research_planning import (
    ResearchPlanningError,
    build_research_task,
    build_structured_research_plan,
)


def make_resolution(classification):

    plan = resolve_classification_research_topics(
        classification
    )

    plan["taxonomy_version"] = "1.0.0"

    return {

        "entity": {

            "object_id": 1,

            "canonical_name": "Synthetic entity",

            "object_type": classification,

            "entity_kind": "object",

            "entity_kind_status": "resolved",

        },

        "status": "research_plan_resolved",

        "review_required": False,

        "classification_claims": [],

        "research_plan": plan,

    }


@pytest.mark.parametrize(
    "classification,expected_count",
    [

        ("Spiral galaxy", 31),

        ("H II region", 23),

        ("High-mass X-ray binary", 33),

        ("Galaxy group", 17),

        ("Blue supergiant", 33),

        ("Stellar-mass black hole", 22),

        ("Hot Jupiter", 35),

        ("Bok globule", 36),

    ]
)
def test_complete_research_task_generation(
    classification,
    expected_count
):

    resolution = make_resolution(classification)

    result = build_structured_research_plan(
        resolution
    )

    assert result["status"] == "ready_for_research"

    assert result["summary"][
        "research_task_count"
    ] == expected_count

    actual = {

        task["topic_key"]

        for task in result["research_tasks"]

    }

    expected = {

        topic["topic_key"]

        for topic in resolution[
            "research_plan"
        ]["included_topics"]

    }

    assert actual == expected


def test_research_priorities():

    result = build_structured_research_plan(
        make_resolution("Stellar-mass black hole")
    )

    tasks = {

        task["topic_key"]: task

        for task in result["research_tasks"]

    }

    assert tasks["stellar_core_collapse"][
        "priority"
    ] == "direct_classification"

    assert tasks["kerr_spacetime"][
        "priority"
    ] == "inherited_context"

    summary = result["summary"]

    assert (

        summary["direct_classification_count"]

        + summary["inherited_context_count"]

        == summary["research_task_count"]

    )


def test_research_metadata():

    result = build_structured_research_plan(
        make_resolution("Stellar-mass black hole")
    )

    for task in result["research_tasks"]:

        key = task["topic_key"]

        name, description, domains, keywords = (
            RESEARCH_TOPICS[key]
        )

        assert task["topic_name"] == name

        assert task["description"] == description

        assert set(task["search_keywords"]) == set(
            keywords
        )

        assert {

            domain["domain_key"]

            for domain in task["scientific_domains"]

        } == set(domains)

        assert task["classification_provenance"]


def test_scientific_investigation_scopes():

    result = build_structured_research_plan(
        make_resolution("Stellar-mass black hole")
    )

    for task in result["research_tasks"]:

        scopes = {

            scope["scope"]: scope

            for scope in task["research_scopes"]

        }

        assert set(scopes) == {

            "scientific_foundations",

            "classification_context",

            "entity_specific",

        }

        assert scopes["entity_specific"][
            "applicability_status"
        ] == "not_assessed"

        assert not result["entity_properties_verified"]

        assert task[
            "scientific_evidence_status"
        ] == "not_assessed"


def test_multidisciplinary_domain_index():

    result = build_structured_research_plan(
        make_resolution("High-mass X-ray binary")
    )

    tasks = {

        task["task_key"]: task

        for task in result["research_tasks"]

    }

    for domain in result["scientific_domains"]:

        domain_key = domain["domain_key"]

        assert domain_key in RESEARCH_DOMAINS

        expected = {

            key

            for key, task in tasks.items()

            if domain_key in {

                item["domain_key"]

                for item in task["scientific_domains"]

            }

        }

        assert set(domain["task_keys"]) == expected

        assert domain["task_count"] == len(expected)


def test_excluded_topic_does_not_become_task():

    result = build_structured_research_plan(
        make_resolution("Stellar-mass black hole")
    )

    assert "equations_of_state" not in {

        task["topic_key"]

        for task in result["research_tasks"]

    }

    assert {

        topic["topic_key"]

        for topic in result["excluded_topics"]

    } == {"equations_of_state"}


def test_excluded_task_rejected():

    resolution = make_resolution(
        "Stellar-mass black hole"
    )

    topic = resolution[
        "research_plan"
    ]["excluded_topics"][0]

    with pytest.raises(ResearchPlanningError):

        build_research_task(topic)


def test_unclassified_entity():

    resolution = make_resolution("Galaxy")

    resolution["research_plan"] = None

    resolution["status"] = (
        "no_supported_classifications"
    )

    resolution["review_required"] = True

    result = build_structured_research_plan(
        resolution
    )

    assert result["status"] == (
        "awaiting_classification"
    )

    assert result["review_required"]

    assert not result["research_tasks"]

    assert result["summary"][
        "research_task_count"
    ] == 0


def test_review_requirement_preserved():

    resolution = make_resolution("Galaxy")

    resolution["review_required"] = True

    result = build_structured_research_plan(
        resolution
    )

    assert result["review_required"]

    assert result["status"] == "review_required"


def test_conflicting_topic_preserved():

    resolution = make_resolution("Galaxy")

    plan = resolution["research_plan"]

    conflict = deepcopy(
        plan["included_topics"].pop()
    )

    conflict["resolution_status"] = "conflict"

    conflict["review_required"] = True

    plan["conflicting_topics"].append(conflict)

    result = build_structured_research_plan(
        resolution
    )

    assert result["review_required"]

    assert result["status"] == "review_required"

    assert result["conflicting_topics"] == [
        conflict
    ]

    assert conflict["topic_key"] not in {

        task["topic_key"]

        for task in result["research_tasks"]

    }


def test_deterministic_and_independent_results():

    resolution = make_resolution(
        "Stellar-mass black hole"
    )

    original = deepcopy(resolution)

    first = build_structured_research_plan(
        resolution
    )

    second = build_structured_research_plan(
        resolution
    )

    assert first == second

    first["research_tasks"][0][
        "classification_provenance"
    ].clear()

    first["research_tasks"][0][
        "search_keywords"
    ].clear()

    first["scientific_domains"].clear()

    assert resolution == original

    assert build_structured_research_plan(
        resolution
    ) == second

