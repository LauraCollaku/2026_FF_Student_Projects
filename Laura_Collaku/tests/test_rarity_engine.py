"""Regression tests for astronomical gameplay rarity."""

import random
import sqlite3

import pytest

from src.cosmic_discovery import rarity_engine as re


@pytest.mark.parametrize(
    "object_type, expected",
    [
        ("Spiral galaxy", "Rare"),
        ("H II region", "Rare"),
        ("Galaxy group", "Epic"),
        ("Blue supergiant", "Epic"),
        ("High-mass X-ray binary", "Mythic"),
        ("Stellar-mass black hole", "Mythic"),
    ],
)
def test_rarity_classification(object_type, expected):

    entity = {"object_type": object_type}

    assert re.determine_rarity(entity) == expected


def test_sqlite_row_compatibility():

    with sqlite3.connect(":memory:") as conn:

        conn.row_factory = sqlite3.Row

        entity = conn.execute(
            "SELECT ? AS object_type",
            ("Stellar-mass black hole",),
        ).fetchone()

        assert re.determine_rarity(entity) == "Mythic"

    conn.close()


def test_unknown_classification_rejected():

    with pytest.raises(ValueError):

        re.determine_rarity({
            "object_type": "Unknown classification"
        })


def test_empty_catalogue():

    assert re.select_weighted_entity([]) is None


def test_rarity_weights():

    assert re.RARITY_WEIGHTS == {
        "Rare": 60,
        "Epic": 25,
        "Mythic": 12,
        "Cosmic": 3,
    }

    assert sum(re.RARITY_WEIGHTS.values()) == 100


def test_official_rarity_colors():

    assert re.RARITY_COLORS == {
        "Rare": "#328BFF",
        "Epic": "#B15CFF",
        "Mythic": "#FF4141",
        "Cosmic": "#FFD700",
    }


def test_single_available_tier():

    entities = [{
        "object_id": 1,
        "object_type": "Stellar-mass black hole",
    }]

    result = re.select_weighted_entity(
        entities,
        rng=random.Random(42),
    )

    assert result["rarity"] == "Mythic"
    assert result["entity"] == entities[0]


def test_unavailable_tiers_excluded():

    entities = [
        {"object_id": 1, "object_type": "Spiral galaxy"},
        {"object_id": 2, "object_type": "Galaxy group"},
    ]

    rng = random.Random(42)

    for _ in range(100):

        result = re.select_weighted_entity(
            entities,
            rng=rng,
        )

        assert result["rarity"] in {"Rare", "Epic"}

        assert result["entity"] in entities


def test_cosmic_rarity_supported(monkeypatch):

    monkeypatch.setitem(
        re.OBJECT_TYPE_RARITY,
        "Simulated exceptional entity",
        "Cosmic",
    )

    entity = {
        "object_id": 99,
        "object_type": "Simulated exceptional entity",
    }

    result = re.select_weighted_entity([entity])

    assert result["rarity"] == "Cosmic"


def test_reproducible_weighted_selection():

    entities = [
        {"object_id": 1, "object_type": "Spiral galaxy"},
        {"object_id": 2, "object_type": "Galaxy group"},
        {"object_id": 3, "object_type": "Stellar-mass black hole"},
    ]

    first = re.select_weighted_entity(
        entities,
        rng=random.Random(42),
    )

    second = re.select_weighted_entity(
        entities,
        rng=random.Random(42),
    )

    assert first == second
