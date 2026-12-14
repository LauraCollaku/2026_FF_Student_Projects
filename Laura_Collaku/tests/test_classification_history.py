"""Regression tests for scientific assessment history preservation."""

import sqlite3

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.taxonomy_initializer import (
    initialize_scientific_taxonomy
)

from src.cosmic_discovery.classification_engine import (
    propose_classification,
    add_classification_evidence,
    assess_classification,
    get_classification_assessment_history
)


# ============================================================
# FIXTURES
# ============================================================


@pytest.fixture
def test_db(tmp_path):

    db = tmp_path / "classification_history.db"

    initialize_database(db)
    apply_migrations(db)
    initialize_scientific_taxonomy(db)

    return db


@pytest.fixture
def history(test_db):

    object_id = add_object(
        "Synthetic Galaxy",
        "Unclassified",
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        classification_id = connection.execute(
            """
            SELECT classification_id
            FROM classifications
            WHERE classification_name = 'Galaxy'
            """
        ).fetchone()[0]

    claim_id = propose_classification(
        object_id,
        classification_id,
        database_path=test_db
    )

    evidence_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic observation",
        evidence_description="Original supporting evidence.",
        evidence_role="supporting",
        database_path=test_db
    )

    assessment_id = assess_classification(
        claim_id,
        "supported",
        "Original scientific assessment.",
        "Test assessor",
        evidence_ids=[evidence_id],
        database_path=test_db
    )

    return {
        "object_id": object_id,
        "classification_id": classification_id,
        "claim_id": claim_id,
        "evidence_id": evidence_id,
        "assessment_id": assessment_id
    }


# ============================================================
# HELPERS
# ============================================================


def snapshot(db):

    tables = (
        "astronomical_objects",
        "classification_claims",
        "classification_evidence",
        "classification_assessments",
        "classification_assessment_evidence",
        "object_classifications",
        "primary_classification_preferences"
    )

    with get_connection(db) as connection:

        return {
            table: [
                tuple(row)
                for row in connection.execute(
                    f"SELECT * FROM {table} ORDER BY rowid"
                ).fetchall()
            ]
            for table in tables
        }


def assert_blocked(db, sql, parameters):

    before = snapshot(db)

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(db) as connection:

            connection.execute(sql, parameters)

    assert snapshot(db) == before


# ============================================================
# CONNECTION CONFIGURATION
# ============================================================


@pytest.mark.parametrize(
    "pragma",
    ["foreign_keys", "recursive_triggers"]
)
def test_connection_protection(test_db, pragma):

    with get_connection(test_db) as connection:

        assert connection.execute(
            f"PRAGMA {pragma}"
        ).fetchone()[0] == 1


# ============================================================
# ASSESSMENT FINALIZATION
# ============================================================


def test_assessment_is_finalized(test_db, history):

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT is_finalized
            FROM classification_assessments
            WHERE assessment_id = ?
            """,
            (history["assessment_id"],)
        ).fetchone()

        assert row["is_finalized"] == 1


@pytest.mark.parametrize(
    "column,value",
    [
        ("assessment_reason", "Modified reasoning"),
        ("assessed_by", "Different assessor"),
        ("previous_status", "rejected"),
        ("new_status", "disputed"),
        ("assessed_at", "2000-01-01"),
        ("is_finalized", 0)
    ]
)
def test_finalized_assessment_cannot_be_modified(
    test_db,
    history,
    column,
    value
):

    assert_blocked(
        test_db,
        f"""
        UPDATE classification_assessments
        SET {column} = ?
        WHERE assessment_id = ?
        """,
        (value, history["assessment_id"])
    )


def test_finalized_assessment_cannot_be_deleted(
    test_db,
    history
):

    assert_blocked(
        test_db,
        """
        DELETE FROM classification_assessments
        WHERE assessment_id = ?
        """,
        (history["assessment_id"],)
    )


# ============================================================
# ASSESSED EVIDENCE PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "column,value",
    [
        ("source_name", "Different source"),
        ("source_url", "https://example.com"),
        ("bibcode", "Synthetic bibcode"),
        ("evidence_description", "Modified evidence"),
        ("evidence_role", "contradicting"),
        ("retrieved_at", "2000-01-01")
    ]
)
def test_assessed_evidence_cannot_be_modified(
    test_db,
    history,
    column,
    value
):

    assert_blocked(
        test_db,
        f"""
        UPDATE classification_evidence
        SET {column} = ?
        WHERE evidence_id = ?
        """,
        (value, history["evidence_id"])
    )


def test_assessed_evidence_cannot_be_deleted(
    test_db,
    history
):

    assert_blocked(
        test_db,
        """
        DELETE FROM classification_evidence
        WHERE evidence_id = ?
        """,
        (history["evidence_id"],)
    )


# ============================================================
# ASSESSMENT EVIDENCE ASSOCIATIONS
# ============================================================


def test_cannot_add_evidence_to_finalized_assessment(
    test_db,
    history
):

    new_evidence_id = add_classification_evidence(
        history["claim_id"],
        source_name="Additional observation",
        evidence_description="Additional evidence.",
        evidence_role="supporting",
        database_path=test_db
    )

    assert_blocked(
        test_db,
        """
        INSERT INTO classification_assessment_evidence (
            assessment_id,
            evidence_id,
            claim_id
        )
        VALUES (?, ?, ?)
        """,
        (
            history["assessment_id"],
            new_evidence_id,
            history["claim_id"]
        )
    )


def test_cannot_modify_finalized_evidence_link(
    test_db,
    history
):

    new_evidence_id = add_classification_evidence(
        history["claim_id"],
        source_name="Additional observation",
        evidence_description="Additional evidence.",
        evidence_role="supporting",
        database_path=test_db
    )

    assert_blocked(
        test_db,
        """
        UPDATE classification_assessment_evidence
        SET evidence_id = ?
        WHERE assessment_id = ?
          AND evidence_id = ?
        """,
        (
            new_evidence_id,
            history["assessment_id"],
            history["evidence_id"]
        )
    )


def test_cannot_delete_finalized_evidence_link(
    test_db,
    history
):

    assert_blocked(
        test_db,
        """
        DELETE FROM classification_assessment_evidence
        WHERE assessment_id = ?
        """,
        (history["assessment_id"],)
    )


# ============================================================
# ASSESSED CLAIM PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "column",
    ["claim_id", "object_id", "classification_id"]
)
def test_assessed_claim_identity_is_protected(
    test_db,
    history,
    column
):

    # Even a no-op identity update must be rejected
    # by the current history protection policy.

    assert_blocked(
        test_db,
        f"""
        UPDATE classification_claims
        SET {column} = {column}
        WHERE claim_id = ?
        """,
        (history["claim_id"],)
    )


def test_assessed_claim_cannot_be_deleted(
    test_db,
    history
):

    assert_blocked(
        test_db,
        """
        DELETE FROM classification_claims
        WHERE claim_id = ?
        """,
        (history["claim_id"],)
    )


def test_assessed_object_cannot_be_deleted(
    test_db,
    history
):

    assert_blocked(
        test_db,
        """
        DELETE FROM astronomical_objects
        WHERE object_id = ?
        """,
        (history["object_id"],)
    )


# ============================================================
# IMPLICIT REPLACEMENT PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "table,id_column",
    [
        ("astronomical_objects", "object_id"),
        ("classification_claims", "claim_id"),
        ("classification_evidence", "evidence_id"),
        ("classification_assessments", "assessment_id")
    ]
)
def test_implicit_replacement_is_blocked(
    test_db,
    history,
    table,
    id_column
):

    assert_blocked(
        test_db,
        f"""
        INSERT OR REPLACE INTO {table}
        SELECT *
        FROM {table}
        WHERE {id_column} = ?
        """,
        (history[id_column],)
    )


# ============================================================
# LEGITIMATE DELETION
# ============================================================


@pytest.mark.parametrize(
    "scenario",
    [
        "without_claim",
        "unassessed_claim",
        "unassessed_evidence"
    ]
)
def test_unassessed_object_can_be_deleted(
    test_db,
    scenario
):

    object_id = add_object(
        "Unassessed synthetic entity",
        "Unclassified",
        database_path=test_db
    )

    claim_id = None

    if scenario != "without_claim":

        with get_connection(test_db) as connection:

            classification_id = connection.execute(
                """
                SELECT classification_id
                FROM classifications
                WHERE classification_name = 'Galaxy'
                """
            ).fetchone()[0]

        claim_id = propose_classification(
            object_id,
            classification_id,
            database_path=test_db
        )

    if scenario == "unassessed_evidence":

        add_classification_evidence(
            claim_id,
            source_name="Synthetic observation",
            evidence_description="Unassessed evidence.",
            evidence_role="supporting",
            database_path=test_db
        )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            DELETE FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        )

        assert connection.execute(
            """
            SELECT COUNT(*)
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()[0] == 0

        assert connection.execute(
            """
            SELECT COUNT(*)
            FROM classification_claims
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()[0] == 0

        if claim_id is not None:

            assert connection.execute(
                """
                SELECT COUNT(*)
                FROM classification_evidence
                WHERE claim_id = ?
                """,
                (claim_id,)
            ).fetchone()[0] == 0

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()


# ============================================================
# LEGITIMATE SCIENTIFIC REASSESSMENT
# ============================================================


def test_reassessment_preserves_original_history(
    test_db,
    history
):

    original = get_classification_assessment_history(
        history["claim_id"],
        database_path=test_db
    )

    contradictory_id = add_classification_evidence(
        history["claim_id"],
        source_name="New observation",
        evidence_description="Contradictory evidence.",
        evidence_role="contradicting",
        database_path=test_db
    )

    second_id = assess_classification(
        history["claim_id"],
        "disputed",
        "Scientific reconsideration.",
        "Test assessor",
        evidence_ids=[
            history["evidence_id"],
            contradictory_id
        ],
        database_path=test_db
    )

    updated = get_classification_assessment_history(
        history["claim_id"],
        database_path=test_db
    )

    assert len(updated) == 2

    assert updated[0] == original[0]

    assert updated[1]["assessment_id"] == second_id

    assert updated[1]["previous_status"] == "supported"

    assert updated[1]["new_status"] == "disputed"

    assert updated[1]["is_finalized"] == 1


# ============================================================
# TRANSACTION ROLLBACK
# ============================================================


def test_failed_finalization_rolls_back_assessment(
    test_db,
    history
):

    with get_connection(test_db) as connection:

        connection.execute(
            """
            CREATE TRIGGER simulate_finalization_failure

            BEFORE UPDATE OF is_finalized
            ON classification_assessments

            WHEN NEW.is_finalized = 1

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Simulated finalization failure.'
                );

            END
            """
        )

    before = snapshot(test_db)

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Simulated finalization failure"
    ):

        assess_classification(
            history["claim_id"],
            "supported",
            "Attempted reassessment.",
            "Test assessor",
            evidence_ids=[history["evidence_id"]],
            database_path=test_db
        )

    assert snapshot(test_db) == before


# ============================================================
# GENERAL DATABASE INTEGRITY
# ============================================================


def test_database_integrity(test_db, history):

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert connection.execute(
            """
            SELECT COUNT(*)
            FROM classification_assessments
            WHERE is_finalized = 0
            """
        ).fetchone()[0] == 0
