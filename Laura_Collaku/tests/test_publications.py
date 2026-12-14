"""Scientific publication registration and verification tests."""

import sqlite3

import pytest

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.publications import (
    register_publication,
    get_publication,
    find_publication_by_identifier,
    normalize_publication_identifier,
)

from src.cosmic_discovery.publication_verification import (
    assess_publication,
    get_publication_status,
    get_publication_verification_history,
)


@pytest.fixture
def publication_database(scientific_database):

    apply_migrations(
        scientific_database,
        target_version="030"
    )

    return scientific_database


def create_publication(database, **kwargs):

    metadata = {

        "publication_year": 2026,

        "journal_name": "Synthetic Test Journal",

        "identifiers": [
            ("doi", "10.0000/synthetic-test")
        ],

        "authors": [
            {"author_name": "Synthetic Author A"},
            {"author_name": "Synthetic Author B"},
        ],

    }

    metadata.update(kwargs)

    return register_publication(
        "Synthetic Scientific Publication",
        "journal_article",
        database_path=database,
        **metadata
    )


@pytest.mark.parametrize(
    "value",
    [
        "10.0000/synthetic-test",
        "https://doi.org/10.0000/synthetic-test",
        "DOI:10.0000/SYNTHETIC-TEST",
        "http://dx.doi.org/10.0000/synthetic-test",
    ]
)
def test_doi_normalization(value):

    assert normalize_publication_identifier(
        "doi",
        value
    ) == (
        "doi",
        "10.0000/synthetic-test"
    )


def test_publication_registration(publication_database):

    publication_id = create_publication(
        publication_database
    )

    result = get_publication(
        publication_id,
        publication_database
    )

    assert result["publication_year"] == 2026

    assert len(result["authors"]) == 2

    assert result["authors"][0]["author_position"] == 1

    assert result["authors"][1]["author_position"] == 2

    assert result["identifiers"][0][
        "identifier_value"
    ] == "10.0000/synthetic-test"


def test_publication_lookup(publication_database):

    publication_id = create_publication(
        publication_database
    )

    result = find_publication_by_identifier(
        "doi",
        "https://doi.org/10.0000/SYNTHETIC-TEST",
        publication_database
    )

    assert result["publication_id"] == publication_id


def test_unknown_publication_lookup(publication_database):

    assert find_publication_by_identifier(
        "doi",
        "10.0000/unknown",
        publication_database
    ) is None


def test_duplicate_publication_rejected(publication_database):

    create_publication(publication_database)

    with pytest.raises(ValueError):

        create_publication(
            publication_database,
            identifiers=[
                (
                    "doi",
                    "https://doi.org/10.0000/SYNTHETIC-TEST"
                )
            ]
        )

    with get_connection(publication_database) as connection:

        assert connection.execute(
            "SELECT COUNT(*) FROM scientific_publications"
        ).fetchone()[0] == 1

        assert connection.execute(
            "SELECT COUNT(*) FROM publication_authors"
        ).fetchone()[0] == 2


def test_publication_date_validation(publication_database):

    with pytest.raises(ValueError):

        create_publication(
            publication_database,
            publication_date="2025-01-01"
        )


@pytest.mark.parametrize(
    "year",
    [0, -1, 10000, True, "2026"]
)
def test_invalid_publication_year(
    publication_database,
    year,
):

    with pytest.raises(ValueError):

        create_publication(
            publication_database,
            publication_year=year
        )


def test_publication_verification_lifecycle(
    publication_database,
):

    publication_id = create_publication(
        publication_database
    )

    assert get_publication_status(
        publication_id,
        publication_database
    )["current_status"] == "unverified"

    statuses = [
        "metadata_verified",
        "source_inspected",
        "disputed",
        "retracted",
    ]

    for status in statuses:

        result = assess_publication(
            publication_id,
            status,
            "Synthetic verification experiment",
            "Test curator",
            verification_url="https://example.org/test",
            database_path=publication_database
        )

        assert result["current_status"] == status

    assert result["requires_scientific_warning"]

    history = get_publication_verification_history(
        publication_id,
        publication_database
    )

    assert len(history) == 4

    assert history[0]["previous_status"] == "unverified"

    for previous, current in zip(history, history[1:]):

        assert current["previous_status"] == (
            previous["new_status"]
        )


def test_verification_requires_source(
    publication_database,
):

    publication_id = create_publication(
        publication_database
    )

    with pytest.raises(ValueError):

        assess_publication(
            publication_id,
            "source_inspected",
            "Synthetic assessment",
            "Test curator",
            database_path=publication_database
        )


def test_duplicate_verification_rejected(
    publication_database,
):

    publication_id = create_publication(
        publication_database
    )

    with pytest.raises(ValueError):

        assess_publication(
            publication_id,
            "unverified",
            "Repeated assessment",
            "Test curator",
            database_path=publication_database
        )


@pytest.mark.parametrize(
    "statement",
    [
        """
        UPDATE publication_verification_history
        SET verification_reason = 'Altered'
        """,

        """
        DELETE FROM publication_verification_history
        """,
    ]
)
def test_verification_history_immutable(
    publication_database,
    statement,
):

    publication_id = create_publication(
        publication_database
    )

    assess_publication(
        publication_id,
        "metadata_verified",
        "Synthetic verification",
        "Test curator",
        verification_url="https://example.org/test",
        database_path=publication_database
    )

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            publication_database
        ) as connection:

            connection.execute(statement)


def test_publication_database_integrity(
    publication_database,
):

    with get_connection(publication_database) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
