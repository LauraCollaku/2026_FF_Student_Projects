"""Final scientific revision safeguards."""

import json
import sqlite3

import pytest

from src.cosmic_discovery.database import get_connection
from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.measurement_context import (
    add_measurement_context,
)

from src.cosmic_discovery.measurement_evidence import (
    get_measurement_evidence,
)

from src.cosmic_discovery.scientific_record_revisions import (
    revise_scientific_citation,
    revise_measurement_context,
    get_citation_revision_history,
)

from src.cosmic_discovery.scientific_evidence_profiles import (
    get_extended_measurement_profile,
)

from test_scientific_revision_integrity import (
    revision_records,
)


@pytest.fixture
def final_records(revision_records):

    apply_migrations(
        revision_records[0],
        target_version="040"
    )

    return revision_records


def revise_citation(records, corrections):

    database, _, citation, _, _ = records

    return revise_scientific_citation(
        citation,
        corrections,
        "Synthetic correction",
        "Test curator",
        "https://example.org/source",
        database_path=database
    )


def test_successive_corrections_preserved(
    final_records,
):

    database, _, citation, measurement, _ = final_records

    revise_citation(
        final_records,
        {"locator_value": "Table 2"}
    )

    revise_citation(
        final_records,
        {"source_version": "Published version"}
    )

    history = get_citation_revision_history(
        citation,
        database
    )

    assert len(history) == 2

    assert history[1]["previous_revision_id"] == (
        history[0]["revision_id"]
    )

    assert history[1]["corrected_content"] == {
        "locator_value": "Table 2",
        "source_version": "Published version",
    }

    profile = get_extended_measurement_profile(
        measurement,
        database
    )

    effective = profile[
        "scientific_evidence"
    ][0]["citation"]["effective"]

    assert effective["locator_value"] == "Table 2"

    assert effective["source_version"] == (
        "Published version"
    )


@pytest.mark.parametrize(
    "corrections",
    [
        {},
        {"citation_id": 999},
        {"publication_id": 999},
        {"recorded_by": "Replacement curator"},
        {"locator_type": "invalid"},
        {"locator_value": ""},
        {"evidence_summary": None},
        {"locator_value": 123},
        {"accessed_on": "invalid date"},
    ]
)
def test_invalid_citation_corrections(
    final_records,
    corrections,
):

    with pytest.raises(ValueError):

        revise_citation(
            final_records,
            corrections
        )


def test_noop_correction_rejected(
    final_records,
):

    with pytest.raises(ValueError):

        revise_citation(
            final_records,
            {"locator_value": "Table 1"}
        )


@pytest.mark.parametrize(
    "corrections",
    [
        {"citation_id": 999},
        {"publication_id": 999},
        {"locator_value": None},
        {"locator_type": "invalid"},
        {"evidence_summary": ["invalid"]},
        {},
    ]
)
def test_direct_sql_invalid_correction(
    final_records,
    corrections,
):

    database, _, citation, _, _ = final_records

    with pytest.raises(sqlite3.IntegrityError):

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
                    json.dumps(corrections),
                    "Synthetic correction",
                    "Test curator",
                    "https://example.org/source",
                )
            )


def test_direct_sql_cannot_discard_corrections(
    final_records,
):

    database, _, citation, _, _ = final_records

    revision = revise_citation(
        final_records,
        {"locator_value": "Table 2"}
    )

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(database) as connection:

            connection.execute(
                """
                INSERT INTO scientific_citation_revisions (
                    citation_id,
                    previous_revision_id,
                    corrected_content,
                    revision_reason,
                    revised_by,
                    source_url
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    citation,
                    revision,
                    '{"source_version": "New version"}',
                    "Synthetic correction",
                    "Test curator",
                    "https://example.org/source",
                )
            )


def test_context_correction_reassesses_evidence(
    final_records,
):

    database, _, _, measurement, _ = final_records

    context = add_measurement_context(
        measurement,
        "Synthetic dynamical mass",
        "Test curator",
        database_path=database
    )

    revise_measurement_context(
        context,
        {
            "physical_model": "Corrected synthetic model",
        },
        "Synthetic model correction",
        "Test curator",
        "https://example.org/source",
        database_path=database
    )

    evidence = get_measurement_evidence(
        measurement,
        database
    )[0]

    assert evidence["assessment_status"] == "unverified"

    assert not evidence["currently_verified"]

    profile = get_extended_measurement_profile(
        measurement,
        database
    )

    assert profile["measurement_context"][
        "effective"
    ]["physical_model"] == (
        "Corrected synthetic model"
    )

    assert profile["evidence_summary"][
        "requires_evidence_review"
    ]


@pytest.mark.parametrize(
    "confidence",
    [
        0,
        -0.5,
        1.1,
        True,
        float("nan"),
        float("inf"),
    ]
)
def test_invalid_corrected_confidence(
    final_records,
    confidence,
):

    database, _, _, measurement, _ = final_records

    context = add_measurement_context(
        measurement,
        "Synthetic dynamical mass",
        "Test curator",
        database_path=database
    )

    with pytest.raises(ValueError):

        revise_measurement_context(
            context,
            {"confidence_level": confidence},
            "Synthetic correction",
            "Test curator",
            "https://example.org/source",
            database_path=database
        )


def test_confidence_requires_definition(
    final_records,
):

    database, _, _, measurement, _ = final_records

    context = add_measurement_context(
        measurement,
        "Synthetic mass",
        "Test curator",
        database_path=database
    )

    with pytest.raises(ValueError):

        revise_measurement_context(
            context,
            {"confidence_level": 0.95},
            "Synthetic correction",
            "Test curator",
            "https://example.org/source",
            database_path=database
        )


def test_final_database_integrity(
    final_records,
):

    with get_connection(
        final_records[0]
    ) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
