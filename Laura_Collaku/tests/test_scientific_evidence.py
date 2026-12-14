"""Publication integrity and scientific evidence tests."""

import sqlite3

import pytest

from src.cosmic_discovery.database import get_connection
from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.publications import (
    register_publication,
    get_publication,
)

from src.cosmic_discovery.publication_verification import (
    assess_publication,
)

from src.cosmic_discovery.publication_revisions import (
    revise_publication_metadata,
    get_effective_publication,
    get_publication_revision_history,
)

from src.cosmic_discovery.scientific_citations import (
    add_scientific_citation,
    get_scientific_citation,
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
    get_measurement_context,
)


@pytest.fixture
def evidence_database(scientific_database):

    apply_migrations(
        scientific_database,
        target_version="035"
    )

    return scientific_database


@pytest.fixture
def records(evidence_database):

    database = evidence_database

    publication = register_publication(
        "Synthetic Research Publication",
        "journal_article",
        publication_year=2026,
        identifiers=[
            ("doi", "10.0000/synthetic-evidence")
        ],
        authors=[
            {"author_name": "Synthetic Author"}
        ],
        database_path=database
    )

    citation = add_scientific_citation(
        publication,
        "table",
        "Table 2",
        "Synthetic measurement for testing",
        "Test curator",
        database_path=database
    )

    measurement = add_measurement(
        6,
        "mass",
        21.2,
        "M_sun",
        "Synthetic source",
        uncertainty_lower=2.2,
        uncertainty_upper=2.2,
        database_path=database
    )

    evidence = add_measurement_evidence(
        measurement,
        citation,
        "supporting",
        "Synthetic evidence relationship",
        "Test curator",
        database_path=database
    )

    return {
        "database": database,
        "publication": publication,
        "citation": citation,
        "measurement": measurement,
        "evidence": evidence,
    }


@pytest.mark.parametrize(
    "table",
    [
        "scientific_publications",
        "publication_identifiers",
        "publication_authors",
        "scientific_citations",
        "measurement_citation_evidence",
    ]
)
def test_original_records_immutable(records, table):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            records["database"]
        ) as connection:

            connection.execute(
                f"DELETE FROM {table}"
            )


@pytest.mark.parametrize(
    "recursive_triggers",
    [0, 1]
)
def test_publication_replacement_rejected(
    records,
    recursive_triggers,
):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            records["database"]
        ) as connection:

            connection.execute(
                f"PRAGMA recursive_triggers = "
                f"{recursive_triggers}"
            )

            connection.execute(
                """
                INSERT OR REPLACE
                INTO scientific_publications (
                    publication_id,
                    title,
                    publication_type
                )
                VALUES (?, ?, ?)
                """,
                (
                    records["publication"],
                    "Replacement",
                    "journal_article"
                )
            )


def test_metadata_revision(records):

    database = records["database"]

    publication = records["publication"]

    revise_publication_metadata(
        publication,
        "title",
        "Corrected Synthetic Title",
        "Synthetic bibliographic correction",
        "Test curator",
        "https://example.org/correction",
        database_path=database
    )

    original = get_publication(
        publication,
        database
    )

    profile = get_effective_publication(
        publication,
        database
    )

    assert original["title"] == (
        "Synthetic Research Publication"
    )

    assert profile["effective_publication"]["title"] == (
        "Corrected Synthetic Title"
    )

    history = get_publication_revision_history(
        publication,
        database
    )

    assert len(history) == 1

    assert history[0]["previous_value"] == original["title"]


def test_sequential_metadata_revisions(records):

    for title in (
        "First correction",
        "Second correction"
    ):

        revise_publication_metadata(
            records["publication"],
            "title",
            title,
            "Synthetic correction",
            "Test curator",
            "https://example.org/correction",
            database_path=records["database"]
        )

    history = get_publication_revision_history(
        records["publication"],
        records["database"]
    )

    assert history[1]["previous_value"] == (
        history[0]["revised_value"]
    )


def test_noop_revision_rejected(records):

    with pytest.raises(ValueError):

        revise_publication_metadata(
            records["publication"],
            "title",
            "Synthetic Research Publication",
            "No change",
            "Test curator",
            "https://example.org/correction",
            database_path=records["database"]
        )


def test_citation_location(records):

    citation = get_scientific_citation(
        records["citation"],
        records["database"]
    )

    assert citation["locator_type"] == "table"

    assert citation["locator_value"] == "Table 2"

    assert citation["publication"]["publication_id"] == (
        records["publication"]
    )


def test_unverified_evidence(records):

    evidence = get_measurement_evidence(
        records["measurement"],
        records["database"]
    )[0]

    assert evidence["assessment_status"] == "unverified"

    assert not evidence["currently_verified"]


def test_uninspected_publication_rejected(records):

    with pytest.raises(ValueError):

        assess_measurement_evidence(
            records["evidence"],
            "verified",
            "Synthetic verification",
            "Test curator",
            database_path=records["database"]
        )


def inspect_publication(records):

    assess_publication(
        records["publication"],
        "source_inspected",
        "Synthetic source inspection",
        "Test curator",
        verification_url="https://example.org/source",
        database_path=records["database"]
    )


def verify_evidence(records):

    inspect_publication(records)

    return assess_measurement_evidence(
        records["evidence"],
        "verified",
        "Synthetic evidence inspection",
        "Test curator",
        database_path=records["database"]
    )


def test_evidence_verification(records):

    result = verify_evidence(records)

    assert result["currently_verified"]

    assert result["assessment_status"] == "verified"

    assert not result["requires_scientific_warning"]


@pytest.mark.parametrize(
    "status",
    ["disputed", "retracted"]
)
def test_publication_warning_propagation(
    records,
    status,
):

    verify_evidence(records)

    assess_publication(
        records["publication"],
        status,
        "Synthetic publication reassessment",
        "Test curator",
        verification_url="https://example.org/reassessment",
        database_path=records["database"]
    )

    result = get_measurement_evidence(
        records["measurement"],
        records["database"]
    )[0]

    assert result["assessment_status"] == "verified"

    assert not result["currently_verified"]

    assert result["requires_scientific_warning"]


def test_evidence_assessment_history(records):

    verify_evidence(records)

    assess_measurement_evidence(
        records["evidence"],
        "disputed",
        "Synthetic conflicting interpretation",
        "Test curator",
        database_path=records["database"]
    )

    history = get_measurement_evidence_history(
        records["evidence"],
        records["database"]
    )

    assert len(history) == 2

    assert history[0]["new_status"] == "verified"

    assert history[1]["previous_status"] == "verified"

    assert history[1]["new_status"] == "disputed"


def test_measurement_context(records):

    add_measurement_context(
        records["measurement"],
        "Synthetic dynamical mass",
        "Test curator",
        measurement_method="Synthetic orbital analysis",
        physical_model="Synthetic binary model",
        uncertainty_definition="Synthetic confidence interval",
        confidence_level=0.95,
        database_path=records["database"]
    )

    context = get_measurement_context(
        records["measurement"],
        records["database"]
    )

    assert context["quantity_definition"] == (
        "Synthetic dynamical mass"
    )

    assert context["confidence_level"] == 0.95


@pytest.mark.parametrize(
    "confidence",
    [0, -0.5, 1.01, float("inf"), float("nan"), True]
)
def test_invalid_confidence_level(
    records,
    confidence,
):

    with pytest.raises(ValueError):

        add_measurement_context(
            records["measurement"],
            "Synthetic mass",
            "Test curator",
            uncertainty_definition="Synthetic interval",
            confidence_level=confidence,
            database_path=records["database"]
        )


def test_context_initially_absent(records):

    assert get_measurement_context(
        records["measurement"],
        records["database"]
    ) is None


def test_duplicate_context_rejected(records):

    for attempt in range(2):

        if attempt == 0:

            add_measurement_context(
                records["measurement"],
                "Synthetic mass",
                "Test curator",
                database_path=records["database"]
            )

        else:

            with pytest.raises(sqlite3.IntegrityError):

                add_measurement_context(
                    records["measurement"],
                    "Replacement context",
                    "Test curator",
                    database_path=records["database"]
                )


def test_database_integrity(records):

    with get_connection(
        records["database"]
    ) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
