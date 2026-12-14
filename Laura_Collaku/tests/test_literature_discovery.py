"""Tests for automated scientific literature ingestion."""

import pytest

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.literature_relevance import (
    assess_preliminary_relevance,
    contains_entity_name,
)

from src.cosmic_discovery.literature_registration import (
    register_retrieved_publication,
    PublicationIdentityConflict,
)

from src.cosmic_discovery import literature_discovery as ld


@pytest.fixture
def literature_database(scientific_database):

    apply_migrations(
        scientific_database,
        target_version="041"
    )

    return scientific_database


@pytest.fixture
def publication():

    return {

        "provider": "arxiv",

        "arxiv_id": "2611.12345",

        "versioned_arxiv_id": "2611.12345v1",

        "title": "Synthetic astronomical research",

        "abstract": "Synthetic research abstract",

        "doi": "10.0000/synthetic-literature",

        "authors": [
            {"author_name": "Test Author"}
        ],

    }


@pytest.mark.parametrize(
    "title,abstract,expected",
    [
        ("Cygnus X-1", "Cygnus X-1", 100),
        ("Cygnus X-1", "Other object", 60),
        ("Other object", "Cygnus X-1", 30),
        ("Other object", "Other object", 0),
    ]
)
def test_relevance_ranking(
    title,
    abstract,
    expected,
):

    result = assess_preliminary_relevance(
        {
            "title": title,
            "abstract": abstract,
        },
        "Cygnus X-1"
    )

    assert result["score"] == expected

    assert not result["scientifically_verified"]


def test_name_normalization():

    assert contains_entity_name(
        "CYGNUS X\u20131",
        "Cygnus X-1"
    )


def test_name_boundary():

    assert not contains_entity_name(
        "M 310",
        "M 31"
    )


def test_alias_matching():

    result = assess_preliminary_relevance(
        {"title": "Observations of Cyg X-1"},
        "Cygnus X-1",
        ["Cyg X-1"]
    )

    assert result["score"] == 60


def test_publication_registration(
    literature_database,
    publication,
):

    first = register_retrieved_publication(
        publication,
        database_path=literature_database
    )

    second = register_retrieved_publication(
        publication,
        database_path=literature_database
    )

    assert first["status"] == "registered"

    assert second["status"] == "existing"

    assert first["publication_id"] == (
        second["publication_id"]
    )


def test_identity_conflict(
    literature_database,
    publication,
):

    register_retrieved_publication(
        publication,
        database_path=literature_database
    )

    second = dict(publication)

    second["arxiv_id"] = "2611.99999"

    second["doi"] = "10.0000/another-paper"

    register_retrieved_publication(
        second,
        database_path=literature_database
    )

    conflicting = dict(publication)

    conflicting["doi"] = second["doi"]

    with pytest.raises(PublicationIdentityConflict):

        register_retrieved_publication(
            conflicting,
            database_path=literature_database
        )


def test_discovery_and_cache(
    literature_database,
    publication,
    monkeypatch,
):

    calls = []

    def fake_search(*args, **kwargs):

        calls.append(1)

        return [publication]

    monkeypatch.setattr(
        ld,
        "search_arxiv_publications",
        fake_search
    )

    first = ld.discover_scientific_literature(
        3,
        database_path=literature_database
    )

    second = ld.discover_scientific_literature(
        3,
        database_path=literature_database
    )

    assert not first["from_cache"]

    assert second["from_cache"]

    assert len(calls) == 1

    assert first["search"]["search_id"] == (
        second["search"]["search_id"]
    )


def test_shared_publication(
    literature_database,
    publication,
    monkeypatch,
):

    monkeypatch.setattr(
        ld,
        "search_arxiv_publications",
        lambda *args, **kwargs: [publication]
    )

    ld.discover_scientific_literature(
        3,
        database_path=literature_database
    )

    ld.discover_scientific_literature(
        6,
        database_path=literature_database
    )

    with get_connection(
        literature_database
    ) as connection:

        assert connection.execute(
            "SELECT COUNT(*) FROM scientific_publications"
        ).fetchone()[0] == 1

        assert connection.execute(
            "SELECT COUNT(*) FROM entity_publications"
        ).fetchone()[0] == 2

        assert connection.execute(
            """
            SELECT COUNT(*)
            FROM entity_publications
            WHERE relevance_status = 'candidate'
            """
        ).fetchone()[0] == 2


def test_force_refresh(
    literature_database,
    publication,
    monkeypatch,
):

    monkeypatch.setattr(
        ld,
        "search_arxiv_publications",
        lambda *args, **kwargs: [publication]
    )

    first = ld.discover_scientific_literature(
        3,
        database_path=literature_database
    )

    second = ld.discover_scientific_literature(
        3,
        force_refresh=True,
        database_path=literature_database
    )

    assert not second["from_cache"]

    assert first["search"]["search_id"] != (
        second["search"]["search_id"]
    )


def test_unknown_entity(literature_database):

    with pytest.raises(ValueError):

        ld.discover_scientific_literature(
            999999,
            database_path=literature_database
        )


def test_database_integrity(literature_database):

    with get_connection(
        literature_database
    ) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
