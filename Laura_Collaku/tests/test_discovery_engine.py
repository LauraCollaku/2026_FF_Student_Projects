"""Offline tests for astronomical discovery mechanics."""

import pytest

from src.cosmic_discovery import discovery_engine as de


@pytest.fixture
def catalogue(monkeypatch):

    entities = [
        {
            "object_id": 1,
            "canonical_name": "Test Galaxy",
            "object_type": "Spiral galaxy",
        },
        {
            "object_id": 2,
            "canonical_name": "Test Star",
            "object_type": "Blue supergiant",
        },
        {
            "object_id": 3,
            "canonical_name": "Test Black Hole",
            "object_type": "Stellar-mass black hole",
        },
    ]

    monkeypatch.setattr(
        de,
        "get_all_objects",
        lambda **kwargs: entities,
    )

    return entities


def test_first_discovery(catalogue, tmp_path):

    result = de.discover_next(
        progress_path=tmp_path / "progress.db"
    )

    assert result["entity"] in catalogue
    assert result["discovered_at"]


def test_duplicate_discoveries_prevented(
    catalogue,
    tmp_path,
):

    path = tmp_path / "progress.db"

    discovered = [
        de.discover_next(progress_path=path)
        for _ in range(3)
    ]

    ids = {
        record["entity"]["object_id"]
        for record in discovered
    }

    assert len(ids) == 3


def test_catalogue_exhaustion(catalogue, tmp_path):

    path = tmp_path / "progress.db"

    for _ in catalogue:
        de.discover_next(progress_path=path)

    assert de.discover_next(progress_path=path) is None


def test_discovery_persistence(catalogue, tmp_path):

    path = tmp_path / "progress.db"

    result = de.discover_next(progress_path=path)

    records = de.get_discoveries(progress_path=path)

    assert len(records) == 1

    assert (
        records[0]["object_id"]
        == result["entity"]["object_id"]
    )


def test_empty_catalogue(monkeypatch, tmp_path):

    monkeypatch.setattr(
        de,
        "get_all_objects",
        lambda **kwargs: [],
    )

    assert de.discover_next(
        progress_path=tmp_path / "progress.db"
    ) is None


def test_scientific_database_protected(tmp_path):

    path = tmp_path / "scientific.db"

    with pytest.raises(ValueError):

        de.discover_next(
            database_path=path,
            progress_path=path,
        )


def test_discovery_rarity_persisted(catalogue, tmp_path):

    path = tmp_path / "progress.db"

    result = de.discover_next(progress_path=path)

    saved = de.get_discoveries(progress_path=path)[0]

    assert saved["rarity"] == result["rarity"]
    assert saved["rarity_version"] == result["rarity_version"]
    assert saved["rarity_color"] == result["rarity_color"]


def test_legacy_discovery_migration(catalogue, tmp_path):

    import sqlite3
    from contextlib import closing

    path = tmp_path / "legacy.db"

    with closing(sqlite3.connect(path)) as conn:

        with conn:

            conn.execute("""
                CREATE TABLE discoveries (
                    object_id INTEGER PRIMARY KEY,
                    discovered_at TEXT NOT NULL
                )
            """)

            conn.execute("""
                INSERT INTO discoveries
                VALUES (1, '2026-01-01T00:00:00+00:00')
            """)

    assert de.upgrade_discovery_progress(
        progress_path=path
    ) == 1

    record = de.get_discoveries(progress_path=path)[0]

    assert record["object_id"] == 1
    assert record["rarity"] == "Rare"
    assert record["discovered_at"] == (
        "2026-01-01T00:00:00+00:00"
    )

    assert de.upgrade_discovery_progress(
        progress_path=path
    ) == 0


def test_saved_rarity_remains_stable(
    catalogue,
    tmp_path,
    monkeypatch,
):

    from src.cosmic_discovery import rarity_engine

    path = tmp_path / "progress.db"

    result = de.discover_next(progress_path=path)

    object_type = result["entity"]["object_type"]

    monkeypatch.setitem(
        rarity_engine.OBJECT_TYPE_RARITY,
        object_type,
        "Cosmic",
    )

    de.upgrade_discovery_progress(progress_path=path)

    saved = de.get_discoveries(progress_path=path)[0]

    assert saved["rarity"] == result["rarity"]


def test_weighted_selection_used(
    catalogue,
    tmp_path,
    monkeypatch,
):

    def select(entities, *, rng=None):

        entity = entities[-1]

        return {
            "entity": entity,
            "rarity": "Mythic",
        }

    monkeypatch.setattr(
        de,
        "select_weighted_entity",
        select,
    )

    result = de.discover_next(
        progress_path=tmp_path / "progress.db"
    )

    assert result["entity"]["object_id"] == 3
    assert result["rarity"] == "Mythic"


def test_scientific_database_read_protected(tmp_path):

    import sqlite3
    from contextlib import closing

    path = tmp_path / "scientific.db"

    with closing(sqlite3.connect(path)) as conn:

        with conn:

            conn.execute("""
                CREATE TABLE astronomical_objects (
                    object_id INTEGER PRIMARY KEY
                )
            """)

    with pytest.raises(ValueError):

        de.get_discoveries(progress_path=path)
