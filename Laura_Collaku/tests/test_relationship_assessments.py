
"""Tests for scientific relationship assessments."""

import sqlite3

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.relationships import (
    initialize_relationship_types,
    add_object_relationship,
    add_relationship_evidence,
    get_object_relationships,
    validate_evidence_ids,
    assess_relationship,
    get_relationship_assessment_history
)


@pytest.fixture
def test_db(tmp_path):
    """Create an isolated scientific assessment database."""

    database_path = tmp_path / "test.db"

    initialize_database(database_path)
    apply_migrations(database_path)
    initialize_relationship_types(database_path)

    with get_connection(database_path) as connection:

        connection.executemany(
            """
            INSERT INTO astronomical_objects (
                object_id,
                canonical_name,
                object_type
            )
            VALUES (?, ?, ?)
            """,
            [
                (1, "Earth", "Planet"),
                (2, "Sun", "Star"),
                (3, "Moon", "Natural satellite")
            ]
        )

    relationship_id = add_object_relationship(
        1, "orbits", 2,
        database_path=database_path
    )

    evidence = {}

    for role in (
        "supporting",
        "contradicting",
        "neutral"
    ):

        evidence[role] = add_relationship_evidence(
            relationship_id,
            "Synthetic test publication",
            f"Test {role} evidence.",
            evidence_role=role,
            database_path=database_path
        )

    return database_path, relationship_id, evidence


def current_status(database_path):
    """Retrieve the current status of the test relationship."""

    return get_object_relationships(
        1,
        database_path=database_path
    )[0]["scientific_status"]


# --------------------------------------------------
# Evidence identifier validation
# --------------------------------------------------

@pytest.mark.parametrize(
    "value,expected",
    [
        (None, []),
        ([], []),
        ((), []),
        ([1, 2], [1, 2]),
        ((1, 2), [1, 2]),
        ([1, 1, 2, 1], [1, 2])
    ]
)
def test_valid_evidence_ids(value, expected):

    assert validate_evidence_ids(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        1,
        "1",
        {},
        {1, 2},
        [0],
        [-1],
        [True],
        [False],
        [None],
        ["1"],
        [1.5]
    ]
)
def test_invalid_evidence_ids(value):

    with pytest.raises(ValueError):

        validate_evidence_ids(value)


# --------------------------------------------------
# Valid scientific assessments
# --------------------------------------------------

def test_candidate_assessment(test_db):

    database_path, relationship_id, _ = test_db

    assessment_id = assess_relationship(
        relationship_id,
        "candidate",
        "Preliminary scientific interpretation.",
        "Test assessor",
        database_path=database_path
    )

    assert assessment_id > 0
    assert current_status(database_path) == "candidate"


def test_supported_assessment(test_db):

    database_path, relationship_id, evidence = test_db

    assess_relationship(
        relationship_id,
        "supported",
        "Supporting measurements were evaluated.",
        "Test assessor",
        evidence_ids=[evidence["supporting"]],
        database_path=database_path
    )

    assert current_status(database_path) == "supported"


def test_rejected_assessment(test_db):

    database_path, relationship_id, evidence = test_db

    assess_relationship(
        relationship_id,
        "rejected",
        "Contradicting measurements were evaluated.",
        "Test assessor",
        evidence_ids=[evidence["contradicting"]],
        database_path=database_path
    )

    assert current_status(database_path) == "rejected"


def test_disputed_assessment(test_db):

    database_path, relationship_id, evidence = test_db

    assess_relationship(
        relationship_id,
        "disputed",
        "Conflicting scientific findings.",
        "Test assessor",
        evidence_ids=[
            evidence["supporting"],
            evidence["contradicting"]
        ],
        database_path=database_path
    )

    assert current_status(database_path) == "disputed"


def test_return_to_unverified(test_db):

    database_path, relationship_id, _ = test_db

    assess_relationship(
        relationship_id,
        "candidate",
        "Initial interpretation.",
        "Test assessor",
        database_path=database_path
    )

    assess_relationship(
        relationship_id,
        "unverified",
        "Previous interpretation requires reassessment.",
        "Test assessor",
        database_path=database_path
    )

    assert current_status(database_path) == "unverified"


# --------------------------------------------------
# Assessment input validation
# --------------------------------------------------

@pytest.mark.parametrize(
    "field,value",
    [
        ("relationship_id", 0),
        ("relationship_id", True),
        ("relationship_id", "1"),
        ("new_status", "confirmed"),
        ("new_status", None),
        ("assessment_reason", ""),
        ("assessment_reason", " "),
        ("assessment_reason", None),
        ("assessment_reason", 123),
        ("assessed_by", ""),
        ("assessed_by", None),
        ("assessed_by", 123)
    ]
)
def test_invalid_assessment_inputs(test_db, field, value):

    database_path, relationship_id, _ = test_db

    arguments = {
        "relationship_id": relationship_id,
        "new_status": "candidate",
        "assessment_reason": "Test reasoning.",
        "assessed_by": "Test assessor",
        "database_path": database_path
    }

    arguments[field] = value

    with pytest.raises(ValueError):

        assess_relationship(**arguments)

    assert current_status(database_path) == "unverified"

    assert get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    ) == []


def test_nonexistent_relationship(test_db):

    database_path, _, _ = test_db

    with pytest.raises(ValueError):

        assess_relationship(
            999,
            "candidate",
            "Test reasoning.",
            "Test assessor",
            database_path=database_path
        )


def test_same_status_rejected(test_db):

    database_path, relationship_id, _ = test_db

    with pytest.raises(ValueError):

        assess_relationship(
            relationship_id,
            "unverified",
            "Repeated status.",
            "Test assessor",
            database_path=database_path
        )

    assert get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    ) == []


# --------------------------------------------------
# Scientific evidence requirements
# --------------------------------------------------

@pytest.mark.parametrize(
    "status",
    ["supported", "rejected", "disputed"]
)
def test_status_requires_evidence(test_db, status):

    database_path, relationship_id, _ = test_db

    with pytest.raises(ValueError):

        assess_relationship(
            relationship_id,
            status,
            "Test reasoning.",
            "Test assessor",
            database_path=database_path
        )

    assert current_status(database_path) == "unverified"


@pytest.mark.parametrize(
    "status,roles",
    [
        ("supported", ["neutral"]),
        ("supported", ["contradicting"]),
        ("rejected", ["neutral"]),
        ("rejected", ["supporting"]),
        ("disputed", ["supporting"]),
        ("disputed", ["contradicting"]),
        ("disputed", ["neutral"])
    ]
)
def test_insufficient_evidence_roles(
    test_db,
    status,
    roles
):

    database_path, relationship_id, evidence = test_db

    with pytest.raises(ValueError):

        assess_relationship(
            relationship_id,
            status,
            "Insufficient evidence.",
            "Test assessor",
            evidence_ids=[
                evidence[role]
                for role in roles
            ],
            database_path=database_path
        )

    assert current_status(database_path) == "unverified"

    assert get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    ) == []


def test_nonexistent_evidence(test_db):

    database_path, relationship_id, _ = test_db

    with pytest.raises(ValueError):

        assess_relationship(
            relationship_id,
            "supported",
            "Test reasoning.",
            "Test assessor",
            evidence_ids=[999],
            database_path=database_path
        )


def test_evidence_ownership(test_db):

    database_path, relationship_id, _ = test_db

    other_relationship = add_object_relationship(
        1, "has_satellite", 3,
        database_path=database_path
    )

    other_evidence = add_relationship_evidence(
        other_relationship,
        "Synthetic publication",
        "Evidence for another relationship.",
        evidence_role="supporting",
        database_path=database_path
    )

    with pytest.raises(ValueError):

        assess_relationship(
            relationship_id,
            "supported",
            "Incorrect evidence assignment.",
            "Test assessor",
            evidence_ids=[other_evidence],
            database_path=database_path
        )

    assert current_status(database_path) == "unverified"

    assert get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    ) == []


def test_duplicate_evidence_ids(test_db):

    database_path, relationship_id, evidence = test_db

    evidence_id = evidence["supporting"]

    assess_relationship(
        relationship_id,
        "supported",
        "Supporting evidence.",
        "Test assessor",
        evidence_ids=[
            evidence_id,
            evidence_id,
            evidence_id
        ],
        database_path=database_path
    )

    history = get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    )

    assert len(history[0]["evidence"]) == 1


# --------------------------------------------------
# Assessment history
# --------------------------------------------------

def test_empty_assessment_history(test_db):

    database_path, relationship_id, _ = test_db

    assert get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    ) == []


def test_complete_assessment_record(test_db):

    database_path, relationship_id, evidence = test_db

    assessment_id = assess_relationship(
        relationship_id,
        "supported",
        "  Scientific reasoning.  ",
        "  Test assessor  ",
        evidence_ids=[evidence["supporting"]],
        database_path=database_path
    )

    history = get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    )

    result = history[0]

    assert result["assessment_id"] == assessment_id
    assert result["relationship_id"] == relationship_id
    assert result["previous_status"] == "unverified"
    assert result["new_status"] == "supported"

    assert result["assessment_reason"] == (
        "Scientific reasoning."
    )

    assert result["assessed_by"] == "Test assessor"
    assert result["assessed_at"] is not None

    assert len(result["evidence"]) == 1

    assert result["evidence"][0]["evidence_id"] == (
        evidence["supporting"]
    )


def test_scientific_status_evolution(test_db):

    database_path, relationship_id, evidence = test_db

    transitions = [
        ("candidate", []),
        ("supported", [evidence["supporting"]]),
        (
            "disputed",
            [
                evidence["supporting"],
                evidence["contradicting"]
            ]
        ),
        ("supported", [evidence["supporting"]])
    ]

    for status, evidence_ids in transitions:

        assess_relationship(
            relationship_id,
            status,
            f"Assessment resulting in {status}.",
            "Test assessor",
            evidence_ids=evidence_ids,
            database_path=database_path
        )

    history = get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    )

    assert len(history) == 4

    assert [
        row["previous_status"]
        for row in history
    ] == [
        "unverified",
        "candidate",
        "supported",
        "disputed"
    ]

    assert [
        row["new_status"]
        for row in history
    ] == [
        "candidate",
        "supported",
        "disputed",
        "supported"
    ]

    assert current_status(database_path) == "supported"


def test_history_preserves_evidence_selection(test_db):

    database_path, relationship_id, evidence = test_db

    assess_relationship(
        relationship_id,
        "supported",
        "Initial supporting evidence.",
        "Test assessor",
        evidence_ids=[evidence["supporting"]],
        database_path=database_path
    )

    assess_relationship(
        relationship_id,
        "disputed",
        "Conflicting findings.",
        "Test assessor",
        evidence_ids=[
            evidence["supporting"],
            evidence["contradicting"]
        ],
        database_path=database_path
    )

    history = get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    )

    assert len(history[0]["evidence"]) == 1
    assert len(history[1]["evidence"]) == 2


def test_history_isolation(test_db):

    database_path, relationship_id, _ = test_db

    other_relationship = add_object_relationship(
        1, "has_satellite", 3,
        database_path=database_path
    )

    assess_relationship(
        other_relationship,
        "candidate",
        "Separate relationship assessment.",
        "Test assessor",
        database_path=database_path
    )

    assert get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    ) == []


def test_history_nonexistent_relationship(test_db):

    database_path, _, _ = test_db

    with pytest.raises(ValueError):

        get_relationship_assessment_history(
            999,
            database_path=database_path
        )


# --------------------------------------------------
# Transaction atomicity
# --------------------------------------------------

@pytest.mark.parametrize(
    "table,event",
    [
        ("relationship_assessment_evidence", "INSERT"),
        ("object_relationships", "UPDATE")
    ]
)
def test_assessment_transaction_rollback(
    test_db,
    table,
    event
):

    database_path, relationship_id, evidence = test_db

    # Deliberately simulate a database failure.

    with get_connection(database_path) as connection:

        connection.execute(
            f"""
            CREATE TRIGGER simulated_assessment_failure

            BEFORE {event} ON {table}

            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Simulated assessment failure'
                );
            END;
            """
        )

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Simulated assessment failure"
    ):

        assess_relationship(
            relationship_id,
            "supported",
            "Test transaction atomicity.",
            "Test assessor",
            evidence_ids=[evidence["supporting"]],
            database_path=database_path
        )

    assert current_status(database_path) == "unverified"

    assert get_relationship_assessment_history(
        relationship_id,
        database_path=database_path
    ) == []

    with get_connection(database_path) as connection:

        assessment_count = connection.execute(
            "SELECT COUNT(*) FROM relationship_assessments"
        ).fetchone()[0]

        evidence_link_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM relationship_assessment_evidence
            """
        ).fetchone()[0]

    assert assessment_count == 0
    assert evidence_link_count == 0


# --------------------------------------------------
# Database integrity
# --------------------------------------------------

def test_assessment_cascade_deletion(test_db):

    database_path, relationship_id, evidence = test_db

    assess_relationship(
        relationship_id,
        "supported",
        "Supporting evidence.",
        "Test assessor",
        evidence_ids=[evidence["supporting"]],
        database_path=database_path
    )

    with get_connection(database_path) as connection:

        connection.execute(
            """
            DELETE FROM object_relationships
            WHERE relationship_id = ?
            """,
            (relationship_id,)
        )

        for table in (
            "relationship_assessments",
            "relationship_assessment_evidence",
            "relationship_evidence"
        ):

            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            assert count == 0


def test_assessment_database_integrity(test_db):

    database_path, relationship_id, evidence = test_db

    assess_relationship(
        relationship_id,
        "supported",
        "Supporting evidence.",
        "Test assessor",
        evidence_ids=[evidence["supporting"]],
        database_path=database_path
    )

    with get_connection(database_path) as connection:

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert integrity == "ok"
    assert violations == []
