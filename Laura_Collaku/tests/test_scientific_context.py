"""Offline regression tests for scientific context."""

import json

import pytest

from src.cosmic_discovery import scientific_context as sc


@pytest.fixture
def scientific_records(monkeypatch):

    monkeypatch.setattr(
        sc.database,
        "get_object",
        lambda *args, **kwargs: {
            "object_id": 1,
            "canonical_name": "Test Galaxy",
            "object_type": "Galaxy",
        },
    )

    monkeypatch.setattr(
        sc.database,
        "get_object_identifiers",
        lambda *args, **kwargs: [],
    )

    monkeypatch.setattr(
        sc.classification_engine,
        "get_object_classification_claims",
        lambda *args, **kwargs: [
            {
                "claim_id": 1,
                "classification_name": "Galaxy",
                "scientific_status": "supported",
            }
        ],
    )

    monkeypatch.setattr(
        sc.measurements,
        "get_measurements",
        lambda *args, **kwargs: [
            {
                "quantity_name": "distance",
                "measurement_value": 100,
                "unit_symbol": "pc",
                "uncertainty_lower": 5,
                "uncertainty_upper": 8,
                "source_name": "Simulated source",
            }
        ],
    )

    monkeypatch.setattr(
        sc.measurements,
        "get_preferred_measurements",
        lambda *args, **kwargs: [],
    )

    monkeypatch.setattr(
        sc.relationships,
        "get_object_relationships",
        lambda *args, **kwargs: [],
    )



    monkeypatch.setattr(
        sc.classification_engine,
        "get_classification_evidence",
        lambda *args, **kwargs: [],
    )


def test_context_construction(scientific_records):

    context = sc.build_scientific_context("Test Galaxy")

    assert context["entity"]["object_id"] == 1
    assert context["context_version"] == sc.CONTEXT_VERSION
    assert len(context["classification_claims"]) == 1
    assert len(context["measurements"]) == 1


def test_measurement_uncertainty_preserved(scientific_records):

    context = sc.build_scientific_context("Test Galaxy")

    measurement = context["measurements"][0]

    assert measurement["measurement_value"] == 100
    assert measurement["unit_symbol"] == "pc"
    assert measurement["uncertainty_lower"] == 5
    assert measurement["uncertainty_upper"] == 8
    assert measurement["source_name"] == "Simulated source"


def test_serialization_round_trip(scientific_records):

    context = sc.build_scientific_context("Test Galaxy")

    serialized = sc.serialize_scientific_context(context)

    assert json.loads(serialized) == context


def test_context_size_limit(scientific_records):

    with pytest.raises(sc.ContextTooLargeError):

        sc.build_scientific_context(
            "Test Galaxy",
            max_characters=10,
        )


def test_unknown_entity(monkeypatch):

    monkeypatch.setattr(
        sc.database,
        "get_object",
        lambda *args, **kwargs: None,
    )

    with pytest.raises(sc.ScientificContextError):

        sc.build_scientific_context("Unknown Object")


@pytest.mark.parametrize("name", ["", " ", None, 123])
def test_invalid_entity_name(name):

    with pytest.raises(ValueError):

        sc.build_scientific_context(name)


def test_missing_information_remains_empty(scientific_records):

    context = sc.build_scientific_context("Test Galaxy")

    assert context["identifiers"] == []
    assert context["relationships"] == []
    assert context["preferred_measurements"] == []


def test_classification_evidence_preserved(
    scientific_records,
    monkeypatch,
):

    evidence = [
        {
            "evidence_id": 1,
            "claim_id": 1,
            "source_name": "Supporting source",
            "source_url": "https://example.org/support",
            "bibcode": "TEST001",
            "evidence_role": "supporting",
            "evidence_description": "Supporting observation",
        },
        {
            "evidence_id": 2,
            "claim_id": 1,
            "source_name": "Contradicting source",
            "evidence_role": "contradicting",
            "evidence_description": "Conflicting observation",
        },
        {
            "evidence_id": 3,
            "claim_id": 1,
            "source_name": "Neutral source",
            "evidence_role": "neutral",
        },
    ]

    monkeypatch.setattr(
        sc.classification_engine,
        "get_classification_evidence",
        lambda *args, **kwargs: evidence,
    )

    context = sc.build_scientific_context("Test Galaxy")

    claim = context["classification_claims"][0]

    assert claim["evidence"] == evidence
    assert claim["scientific_status"] == "supported"


def test_relationship_evidence_preserved(
    scientific_records,
    monkeypatch,
):

    relationship = {
        "relationship_id": 7,
        "relationship_name": "member_of",
        "scientific_status": "supported",
    }

    evidence = [{
        "evidence_id": 3,
        "relationship_id": 7,
        "source_name": "Scientific publication",
        "evidence_role": "supporting",
    }]

    monkeypatch.setattr(
        sc.relationships,
        "get_object_relationships",
        lambda *args, **kwargs: [relationship],
    )

    monkeypatch.setattr(
        sc.relationships,
        "get_relationship_evidence",
        lambda *args, **kwargs: evidence,
    )

    context = sc.build_scientific_context("Test Galaxy")

    assert context["relationships"][0]["evidence"] == evidence


def test_evidence_parent_mismatch_rejected(
    scientific_records,
    monkeypatch,
):

    monkeypatch.setattr(
        sc.classification_engine,
        "get_classification_evidence",
        lambda *args, **kwargs: [
            {
                "evidence_id": 1,
                "claim_id": 999,
                "evidence_role": "supporting",
            }
        ],
    )

    with pytest.raises(sc.ScientificContextError):

        sc.build_scientific_context("Test Galaxy")


def test_empty_evidence_remains_empty(scientific_records):

    context = sc.build_scientific_context("Test Galaxy")

    assert context["classification_claims"][0]["evidence"] == []


def test_evidence_respects_context_limit(
    scientific_records,
    monkeypatch,
):

    monkeypatch.setattr(
        sc.classification_engine,
        "get_classification_evidence",
        lambda *args, **kwargs: [
            {
                "evidence_id": 1,
                "claim_id": 1,
                "evidence_description": "x" * 40000,
            }
        ],
    )

    with pytest.raises(sc.ContextTooLargeError):

        sc.build_scientific_context("Test Galaxy")
