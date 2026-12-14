"""Regression tests for the scientific chapter engine."""

from copy import deepcopy

import pytest

from cosmic_discovery.scientific_chapters import (
    build_chapter_index,
    integrate_relationship_topics,
    ScientificChapterError,
)

from cosmic_discovery.scientific_relationship_topics import (
    build_relationship_topic_index,
    RELATIONSHIP_TOPIC_RULES,
)

from cosmic_discovery.research_catalogue import RESEARCH_TOPICS


@pytest.fixture
def sample_book():

    resolution = {
        "research_plan": {
            "included_topics": [
                {"topic_key": "event_horizons"}
            ],
            "excluded_topics": [],
            "conflicting_topics": [],
        }
    }

    chapters, topics = build_chapter_index(resolution)

    return {
        "entity": {"object_id": 6},

        "topics": topics,

        "chapters": chapters,

        "excluded_topics": [],

        "conflicting_topics": [],

        "coverage": {},

        "scientific_context": {
            "relationships": [
                {
                    "object_id": 6,
                    "relationship_id": 1,
                    "relationship_name": "accretes_from",
                    "connected_object_id": 5,
                    "connected_object_name": "Example donor",
                    "scientific_status": "supported",
                    "evidence": [
                        {"evidence_role": "supporting"}
                    ],
                }
            ]
        },
    }


def test_all_relationship_rules_exist_in_catalogue():

    for scopes in RELATIONSHIP_TOPIC_RULES.values():
        for topic_keys in scopes.values():
            for key in topic_keys:
                assert key in RESEARCH_TOPICS


def test_relationship_topics_are_generated(sample_book):

    topics = build_relationship_topic_index(sample_book)

    assert "accretion_flow_physics" in topics
    assert "atomic_ionization" in topics
    assert "plasma_fundamentals" in topics


def test_relationship_provenance_preserved(sample_book):

    topics = build_relationship_topic_index(sample_book)

    topic = topics["accretion_flow_physics"]

    assert topic["relationship_sources"][0][
        "connected_object_id"
    ] == 5

    assert topic["entity_properties_verified"] is False


@pytest.mark.parametrize(
    "status",
    ["proposed", "disputed", "rejected", "unknown"],
)
def test_unsupported_relationships_are_ignored(
    sample_book,
    status,
):

    sample_book["scientific_context"]["relationships"][0][
        "scientific_status"
    ] = status

    assert build_relationship_topic_index(sample_book) == {}


def test_relationship_without_evidence_is_ignored(sample_book):

    sample_book["scientific_context"]["relationships"][0][
        "evidence"
    ] = []

    assert build_relationship_topic_index(sample_book) == {}


@pytest.mark.parametrize(
    "bucket",
    ["excluded_topics", "conflicting_topics"],
)
def test_blocked_topics_remain_blocked(sample_book, bucket):

    sample_book[bucket].append({
        "topic_key": "accretion_flow_physics"
    })

    result = integrate_relationship_topics(sample_book)

    assert "accretion_flow_physics" not in result["topics"]


def test_original_topics_preserved(sample_book):

    original = deepcopy(sample_book["topics"])

    result = integrate_relationship_topics(sample_book)

    assert "event_horizons" in result["topics"]

    assert result["topics"]["event_horizons"] == (
        original["event_horizons"]
    )


def test_chapter_index_consistency(sample_book):

    result = integrate_relationship_topics(sample_book)

    indexed_topics = {
        key
        for chapter in result["chapters"]
        for key in chapter["topic_keys"]
    }

    assert indexed_topics == set(result["topics"])

    assert result["coverage"]["topic_count"] == (
        len(indexed_topics)
    )

    for chapter in result["chapters"]:

        assert chapter["topic_count"] == len(
            chapter["topic_keys"]
        )

        assert len(chapter["topic_keys"]) == len(
            set(chapter["topic_keys"])
        )


def test_duplicate_classification_topics_rejected():

    resolution = {
        "research_plan": {
            "included_topics": [
                {"topic_key": "event_horizons"},
                {"topic_key": "event_horizons"},
            ],
            "excluded_topics": [],
            "conflicting_topics": [],
        }
    }

    with pytest.raises(ScientificChapterError):
        build_chapter_index(resolution)


def test_missing_research_plan():

    assert build_chapter_index({
        "research_plan": None
    }) == ([], {})
