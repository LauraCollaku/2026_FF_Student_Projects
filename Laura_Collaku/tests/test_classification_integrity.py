"""Regression tests for scientific classification integrity."""

import sqlite3

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object,
    add_classification,
    assign_classification,
    get_connection
)

from src.cosmic_discovery.schema import (
    apply_migrations,
    get_applied_migrations
)

from src.cosmic_discovery.taxonomy_initializer import (
    initialize_scientific_taxonomy
)

from src.cosmic_discovery.classification_engine import (
    propose_classification,
    add_classification_evidence,
    assess_classification
)


# ============================================================
# FIXTURES
# ============================================================


@pytest.fixture
def test_db(tmp_path):

    db = tmp_path / "classification_integrity.db"

    initialize_database(db)
    apply_migrations(db)
    initialize_scientific_taxonomy(db)

    return db


@pytest.fixture
def object_id(test_db):

    return add_object(
        "Synthetic astronomical entity",
        "Unclassified",
        database_path=test_db
    )


@pytest.fixture
def classification_ids(test_db):

    with get_connection(test_db) as connection:

        rows = connection.execute(
            """
            SELECT classification_id, classification_name
            FROM classifications
            """
        ).fetchall()

        return {
            row["classification_name"]:
            row["classification_id"]
            for row in rows
        }


# ============================================================
# HELPERS
# ============================================================


def get_assignments(db, object_id):

    with get_connection(db) as connection:

        return [
            tuple(row)
            for row in connection.execute(
                """
                SELECT classification_id, is_primary
                FROM object_classifications
                WHERE object_id = ?
                ORDER BY classification_id
                """,
                (object_id,)
            ).fetchall()
        ]


def create_claim(
    db,
    object_id,
    classification_id,
    status
):

    claim_id = propose_classification(
        object_id,
        classification_id,
        database_path=db
    )

    roles = {
        "unverified": [],
        "candidate": ["supporting"],
        "supported": ["supporting"],
        "disputed": ["supporting", "contradicting"],
        "rejected": ["contradicting"]
    }

    evidence_ids = []

    for role in roles[status]:

        evidence_id = add_classification_evidence(
            claim_id,
            source_name="Synthetic observation",
            evidence_description=f"Synthetic {role} evidence.",
            evidence_role=role,
            database_path=db
        )

        evidence_ids.append(evidence_id)

    if status != "unverified":

        assess_classification(
            claim_id,
            status,
            "Synthetic scientific assessment.",
            "Test assessor",
            evidence_ids=evidence_ids,
            database_path=db
        )

    return claim_id


# ============================================================
# MIGRATION INSTALLATION
# ============================================================


def test_integrity_migration_is_installed(test_db):

    assert "015" in get_applied_migrations(test_db)


@pytest.mark.parametrize(
    "trigger_name",
    [
        "require_supported_classification_insert",
        "require_supported_classification_update"
    ]
)
def test_integrity_trigger_exists(test_db, trigger_name):

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'trigger'
              AND name = ?
            """,
            (trigger_name,)
        ).fetchone()

        assert row is not None


# ============================================================
# UNSUPPORTED INSERTION PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "status",
    [
        None,
        "unverified",
        "candidate",
        "disputed",
        "rejected"
    ]
)
@pytest.mark.parametrize("is_primary", [0, 1])
def test_unsupported_assignment_is_rejected(
    test_db,
    object_id,
    classification_ids,
    status,
    is_primary
):

    classification_id = classification_ids["Galaxy"]

    if status is not None:

        create_claim(
            test_db,
            object_id,
            classification_id,
            status
        )

    before = get_assignments(test_db, object_id)

    with pytest.raises(
        sqlite3.IntegrityError,
        match="supported scientific claim"
    ):

        with get_connection(test_db) as connection:

            connection.execute(
                """
                INSERT INTO object_classifications (
                    object_id,
                    classification_id,
                    is_primary
                )
                VALUES (?, ?, ?)
                """,
                (
                    object_id,
                    classification_id,
                    is_primary
                )
            )

    assert get_assignments(test_db, object_id) == before


# ============================================================
# SUPPORTED SCIENTIFIC ASSIGNMENTS
# ============================================================


def test_supported_claim_creates_assignment(
    test_db,
    object_id,
    classification_ids
):

    classification_id = classification_ids["Galaxy"]

    create_claim(
        test_db,
        object_id,
        classification_id,
        "supported"
    )

    assert get_assignments(test_db, object_id) == [
        (classification_id, 1)
    ]


def test_multiple_supported_claims_are_permitted(
    test_db,
    object_id,
    classification_ids
):

    galaxy_id = classification_ids["Galaxy"]
    spiral_id = classification_ids["Spiral galaxy"]

    create_claim(
        test_db,
        object_id,
        galaxy_id,
        "supported"
    )

    create_claim(
        test_db,
        object_id,
        spiral_id,
        "supported"
    )

    assignments = dict(
        get_assignments(test_db, object_id)
    )

    assert assignments == {
        galaxy_id: 0,
        spiral_id: 1
    }


# ============================================================
# UNSUPPORTED IDENTITY UPDATE PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "status",
    [
        None,
        "unverified",
        "candidate",
        "disputed",
        "rejected"
    ]
)
def test_assignment_cannot_change_to_unsupported_classification(
    test_db,
    object_id,
    classification_ids,
    status
):

    galaxy_id = classification_ids["Galaxy"]
    spiral_id = classification_ids["Spiral galaxy"]

    create_claim(
        test_db,
        object_id,
        galaxy_id,
        "supported"
    )

    if status is not None:

        create_claim(
            test_db,
            object_id,
            spiral_id,
            status
        )

    before = get_assignments(test_db, object_id)

    with pytest.raises(
        sqlite3.IntegrityError,
        match="supported scientific claim"
    ):

        with get_connection(test_db) as connection:

            connection.execute(
                """
                UPDATE object_classifications
                SET classification_id = ?
                WHERE object_id = ?
                  AND classification_id = ?
                """,
                (
                    spiral_id,
                    object_id,
                    galaxy_id
                )
            )

    assert get_assignments(test_db, object_id) == before


def test_assignment_cannot_move_to_unsupported_object(
    test_db,
    object_id,
    classification_ids
):

    classification_id = classification_ids["Galaxy"]

    create_claim(
        test_db,
        object_id,
        classification_id,
        "supported"
    )

    second_object_id = add_object(
        "Second synthetic entity",
        "Unclassified",
        database_path=test_db
    )

    before = get_assignments(test_db, object_id)

    with pytest.raises(
        sqlite3.IntegrityError,
        match="supported scientific claim"
    ):

        with get_connection(test_db) as connection:

            connection.execute(
                """
                UPDATE object_classifications
                SET object_id = ?
                WHERE object_id = ?
                  AND classification_id = ?
                """,
                (
                    second_object_id,
                    object_id,
                    classification_id
                )
            )

    assert get_assignments(test_db, object_id) == before

    assert get_assignments(
        test_db,
        second_object_id
    ) == []


# ============================================================
# SCIENTIFIC REASSESSMENT COMPATIBILITY
# ============================================================


@pytest.mark.parametrize(
    "new_status",
    [
        "unverified",
        "candidate",
        "disputed",
        "rejected"
    ]
)
def test_reassessment_can_remove_accepted_assignment(
    test_db,
    object_id,
    classification_ids,
    new_status
):

    classification_id = classification_ids["Galaxy"]

    claim_id = create_claim(
        test_db,
        object_id,
        classification_id,
        "supported"
    )

    supporting_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic observation",
        evidence_description="Synthetic supporting evidence.",
        evidence_role="supporting",
        database_path=test_db
    )

    contradicting_id = add_classification_evidence(
        claim_id,
        source_name="New synthetic observation",
        evidence_description="New contradictory evidence.",
        evidence_role="contradicting",
        database_path=test_db
    )

    assess_classification(
        claim_id,
        new_status,
        "Scientific reassessment.",
        "Test assessor",
        evidence_ids=[
            supporting_id,
            contradicting_id
        ],
        database_path=test_db
    )

    assert get_assignments(test_db, object_id) == []

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT object_type
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        assert row["object_type"] == "Unclassified"


# ============================================================
# HISTORICAL DATA PRESERVATION
# ============================================================


@pytest.mark.parametrize("assignment_count", [1, 3])
def test_migration_preserves_unsupported_legacy_assignments(
    tmp_path,
    assignment_count
):

    db = tmp_path / "historical_integrity.db"

    initialize_database(db)

    apply_migrations(
        db,
        target_version="012"
    )

    object_id = add_object(
        "Historical entity",
        "Galaxy",
        database_path=db
    )

    for number in range(assignment_count):

        classification_id = add_classification(
            f"Historical classification {number}",
            "Historical group",
            database_path=db
        )

        assign_classification(
            object_id,
            classification_id,
            database_path=db
        )

    apply_migrations(
        db,
        target_version="014"
    )

    with get_connection(db) as connection:

        before = [
            tuple(row)
            for row in connection.execute(
                """
                SELECT *
                FROM object_classifications
                ORDER BY classification_id
                """
            ).fetchall()
        ]

    versions_before = get_applied_migrations(db)

    assert len(before) == assignment_count

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Migration blocked"
    ):

        apply_migrations(db)

    assert get_applied_migrations(db) == versions_before

    assert "015" not in get_applied_migrations(db)

    with get_connection(db) as connection:

        after = [
            tuple(row)
            for row in connection.execute(
                """
                SELECT *
                FROM object_classifications
                ORDER BY classification_id
                """
            ).fetchall()
        ]

        assert before == after

        trigger = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'trigger'
              AND name = 'require_supported_classification_insert'
            """
        ).fetchone()

        assert trigger is None

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()


# ============================================================
# GENERAL DATABASE INTEGRITY
# ============================================================


def test_database_integrity_after_scientific_assignment(
    test_db,
    object_id,
    classification_ids
):

    create_claim(
        test_db,
        object_id,
        classification_ids["Galaxy"],
        "supported"
    )

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
