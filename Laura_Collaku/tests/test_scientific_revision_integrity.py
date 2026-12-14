"""Scientific revision integrity and evidence reassessment."""

import sqlite3

import pytest

from src.cosmic_discovery.database import get_connection
from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.publications import (
    register_publication,
)

from src.cosmic_discovery.publication_verification import (
    assess_publication,
)

from src.cosmic_discovery.scientific_citations import (
    add_scientific_citation,
)

from src.cosmic_discovery.measurements import (
    add_measurement,
)

from src.cosmic_discovery.measurement_evidence import (
    add_measurement_evidence,
    assess_measurement_evidence,
    get_measurement_evidence,
    get_measurement_evidence_history,
)

from src.cosmic_discovery.measurement_context import (
    add_measurement_context,
)

from src.cosmic_discovery.scientific_evidence_profiles import (
    get_extended_measurement_profile,
)


@pytest.fixture
def revision_records(scientific_database):

    database = scientific_database

    apply_migrations(
        database,
        target_version="039"
    )

    publication = register_publication(
        "Synthetic Publication",
        "journal_article",
        publication_year=2026,
        database_path=database
    )

    citation = add_scientific_citation(
        publication,
        "table",
        "Table 1",
        "Synthetic evidence",
        "Test curator",
        database_path=database
    )

    measurement = add_measurement(
        6,
        "mass",
        21.2,
        "M_sun",
        "Synthetic source",
        database_path=database
    )

    evidence = add_measurement_evidence(
        measurement,
        citation,
        "supporting",
        "Synthetic supporting evidence",
        "Test curator",
        database_path=database
    )

    assess_publication(
        publication,
        "source_inspected",
        "Synthetic inspection",
        "Test curator",
        verification_url="https://example.org/source",
        database_path=database
    )

    assess_measurement_evidence(
        evidence,
        "verified",
        "Synthetic evidence verification",
        "Test curator",
        database_path=database
    )

    return database, publication, citation, measurement, evidence


@pytest.mark.parametrize(
    "status",
    [
        "unverified",
        "metadata_verified",
        "disputed",
        "retracted",
    ]
)
def test_publication_requires_fresh_evidence_review(
    revision_records,
    status,
):

    database, publication, _, measurement, evidence = (
        revision_records
    )

    assess_publication(
        publication,
        status,
        "Synthetic reassessment",
        "Test curator",
        verification_url="https://example.org/reassessment",
        database_path=database
    )

    result = get_measurement_evidence(
        measurement,
        database
    )[0]

    assert result["assessment_status"] == "unverified"

    assert not result["currently_verified"]

    assess_publication(
        publication,
        "source_inspected",
        "Synthetic renewed inspection",
        "Test curator",
        verification_url="https://example.org/source",
        database_path=database
    )

    result = get_measurement_evidence(
        measurement,
        database
    )[0]

    assert not result["currently_verified"]

    assess_measurement_evidence(
        evidence,
        "verified",
        "Fresh synthetic evidence inspection",
        "Test curator",
        database_path=database
    )

    history = get_measurement_evidence_history(
        evidence,
        database
    )

    assert [
        event["new_status"]
        for event in history
    ] == [
        "verified",
        "unverified",
        "verified",
    ]


def test_false_revision_history_rejected(
    revision_records,
):

    database, publication, *_ = revision_records

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(database) as connection:

            connection.execute(
                """
                INSERT INTO publication_metadata_revisions (
                    publication_id,
                    field_name,
                    previous_value,
                    revised_value,
                    revision_reason,
                    revised_by,
                    source_url
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    publication,
                    "title",
                    "Incorrect previous title",
                    "Corrected title",
                    "Synthetic correction",
                    "Test curator",
                    "https://example.org/source"
                )
            )


def test_citation_revision_requires_reassessment(
    revision_records,
):

    database, _, citation, measurement, _ = (
        revision_records
    )

    with get_connection(database) as connection:

        connection.execute(
            """
            INSERT INTO scientific_citation_revisions (
                citation_id,
                corrected_content,
                revision_reason,
                revised_by,
                source_url
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                citation,
                '{"locator_value": "Table 2"}',
                "Synthetic citation correction",
                "Test curator",
                "https://example.org/source"
            )
        )

    result = get_extended_measurement_profile(
        measurement,
        database
    )

    evidence = result["scientific_evidence"][0]

    assert not evidence["currently_verified"]

    assert evidence["citation"]["original"][
        "locator_value"
    ] == "Table 1"

    assert evidence["citation"]["effective"][
        "locator_value"
    ] == "Table 2"


def test_extended_measurement_profile(
    revision_records,
):

    database, _, _, measurement, _ = revision_records

    add_measurement_context(
        measurement,
        "Synthetic dynamical mass",
        "Test curator",
        database_path=database
    )

    profile = get_extended_measurement_profile(
        measurement,
        database
    )

    assert profile["measurement_context"][
        "effective"
    ]["quantity_definition"] == (
        "Synthetic dynamical mass"
    )

    assert profile["evidence_summary"][
        "verified_supporting"
    ] == 1

    assert profile["evidence_summary"]["total"] == 1

    assert not profile["evidence_summary"][
        "requires_evidence_review"
    ]


def test_revision_database_integrity(
    revision_records,
):

    database = revision_records[0]

    with get_connection(database) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
