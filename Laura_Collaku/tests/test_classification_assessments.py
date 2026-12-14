"""Automated tests for scientific classification assessments."""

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
    get_classification_claim,
    get_classification_assessment_history
)


# ============================================================
# FIXTURES
# ============================================================


@pytest.fixture
def test_db(tmp_path):

    db = tmp_path / "classification_assessment_test.db"

    initialize_database(db)
    apply_migrations(db)
    initialize_scientific_taxonomy(db)

    return db


@pytest.fixture
def object_id(test_db):

    return add_object(
        "Synthetic Galaxy",
        "Unclassified",
        database_path=test_db
    )


@pytest.fixture
def claim_id(test_db, object_id):

    with get_connection(test_db) as connection:

        classification_id = connection.execute(
            """
            SELECT classification_id
            FROM classifications
            WHERE classification_name = 'Galaxy'
            """
        ).fetchone()["classification_id"]

    return propose_classification(
        object_id,
        classification_id,
        database_path=test_db
    )


@pytest.fixture
def evidence(test_db, claim_id):

    return {
        role: add_classification_evidence(
            claim_id,
            source_name="Synthetic observation",
            evidence_description=f"Synthetic {role} evidence.",
            evidence_role=role,
            database_path=test_db
        )

        for role in (
            "supporting",
            "contradicting",
            "neutral"
        )
    }


def perform_assessment(
    db,
    claim_id,
    status,
    evidence_ids=None
):

    return assess_classification(
        claim_id,
        status,
        "Synthetic scientific assessment.",
        "Test assessor",
        evidence_ids=evidence_ids,
        database_path=db
    )


# ============================================================
# SCIENTIFIC STATUS REQUIREMENTS
# ============================================================


@pytest.mark.parametrize(
    "status,roles",
    [
        ("unverified", []),
        ("candidate", ["supporting", "contradicting"]),
        ("supported", ["supporting", "contradicting"]),
        ("disputed", ["supporting", "contradicting"]),
        ("rejected", ["supporting", "contradicting"])
    ]
)
def test_valid_assessments(
    test_db,
    claim_id,
    evidence,
    status,
    roles
):

    evidence_ids = [
        evidence[role]
        for role in roles
    ]

    assessment_id = perform_assessment(
        test_db,
        claim_id,
        status,
        evidence_ids
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == status
    assert claim["review_required"] is False

    history = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )

    assert len(history) == 1
    assert history[0]["assessment_id"] == assessment_id
    assert history[0]["previous_status"] == "unverified"
    assert history[0]["new_status"] == status

    assert set(history[0]["evidence_ids"]) == set(evidence_ids)


@pytest.mark.parametrize(
    "status,roles",
    [
        ("candidate", []),
        ("candidate", ["neutral"]),
        ("candidate", ["contradicting"]),
        ("supported", []),
        ("supported", ["neutral"]),
        ("supported", ["contradicting"]),
        ("rejected", []),
        ("rejected", ["neutral"]),
        ("rejected", ["supporting"]),
        ("disputed", []),
        ("disputed", ["supporting"]),
        ("disputed", ["contradicting"]),
        ("disputed", ["neutral"]),
        ("disputed", ["supporting", "neutral"]),
        ("disputed", ["contradicting", "neutral"])
    ]
)
def test_insufficient_evidence(
    test_db,
    claim_id,
    evidence,
    status,
    roles
):

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            claim_id,
            status,
            [evidence[role] for role in roles]
        )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == "unverified"

    assert get_classification_assessment_history(
        claim_id,
        database_path=test_db
    ) == []


# ============================================================
# SCIENTIFIC STATUS TRANSITIONS
# ============================================================


STATUSES = [
    "unverified",
    "candidate",
    "supported",
    "disputed",
    "rejected"
]


STATUS_ROLES = {
    "unverified": [],
    "candidate": ["supporting", "contradicting"],
    "supported": ["supporting", "contradicting"],
    "disputed": ["supporting", "contradicting"],
    "rejected": ["supporting", "contradicting"]
}


@pytest.mark.parametrize("previous_status", STATUSES)
@pytest.mark.parametrize("new_status", STATUSES)
def test_status_transition_matrix(
    test_db,
    claim_id,
    evidence,
    previous_status,
    new_status
):

    first_id = perform_assessment(
        test_db,
        claim_id,
        previous_status,
        [
            evidence[role]
            for role in STATUS_ROLES[previous_status]
        ]
    )

    second_id = perform_assessment(
        test_db,
        claim_id,
        new_status,
        [
            evidence[role]
            for role in STATUS_ROLES[new_status]
        ]
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == new_status
    assert claim["review_required"] is False

    history = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )

    assert len(history) == 2

    assert history[0]["assessment_id"] == first_id
    assert history[1]["assessment_id"] == second_id

    assert history[1]["previous_status"] == previous_status
    assert history[1]["new_status"] == new_status


# ============================================================
# EVIDENCE OWNERSHIP
# ============================================================


def test_evidence_from_another_claim_is_rejected(
    test_db,
    claim_id
):

    second_object = add_object(
        "Second Synthetic Galaxy",
        "Unclassified",
        database_path=test_db
    )

    original = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    second_claim = propose_classification(
        second_object,
        original["classification_id"],
        database_path=test_db
    )

    foreign_evidence = add_classification_evidence(
        second_claim,
        source_name="Synthetic observation",
        evidence_description="Evidence for another entity.",
        evidence_role="supporting",
        database_path=test_db
    )

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            claim_id,
            "supported",
            [foreign_evidence]
        )

    assert get_classification_assessment_history(
        claim_id,
        database_path=test_db
    ) == []


def test_nonexistent_evidence_is_rejected(
    test_db,
    claim_id
):

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            claim_id,
            "supported",
            [999999]
        )


def test_duplicate_evidence_ids_are_deduplicated(
    test_db,
    claim_id,
    evidence
):

    supporting_id = evidence["supporting"]

    perform_assessment(
        test_db,
        claim_id,
        "supported",
        [
            supporting_id,
            supporting_id,
            supporting_id,
            evidence["contradicting"]
        ]
    )

    history = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )

    assert history[0]["evidence_ids"] == [
        supporting_id,
        evidence["contradicting"]
    ]


# ============================================================
# REVIEW AND REASSESSMENT
# ============================================================


@pytest.mark.parametrize(
    "status,conflict_role",
    [
        ("candidate", "contradicting"),
        ("supported", "contradicting"),
        ("rejected", "supporting")
    ]
)
def test_pending_conflicts_must_be_reviewed(
    test_db,
    claim_id,
    evidence,
    status,
    conflict_role
):

    original_ids = [
        evidence[role]
        for role in STATUS_ROLES[status]
    ]

    perform_assessment(
        test_db,
        claim_id,
        status,
        original_ids
    )

    pending_ids = []

    for index in range(2):

        evidence_id = add_classification_evidence(
            claim_id,
            source_name="New synthetic observation",
            evidence_description=f"New conflict {index}.",
            evidence_role=conflict_role,
            database_path=test_db
        )

        pending_ids.append(evidence_id)

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["review_required"] is True

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            claim_id,
            status,
            original_ids + pending_ids[:1]
        )

    assert len(
        get_classification_assessment_history(
            claim_id,
            database_path=test_db
        )
    ) == 1

    # Include every previously unreviewed conflicting record.

    conflict_ids = pending_ids

    perform_assessment(
        test_db,
        claim_id,
        status,
        original_ids + conflict_ids
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == status
    assert claim["review_required"] is False


def test_previously_reviewed_conflict_need_not_be_repeated(
    test_db,
    claim_id,
    evidence
):

    perform_assessment(
        test_db,
        claim_id,
        "supported",
        [
            evidence["supporting"],
            evidence["contradicting"]
        ]
    )

    new_conflict = add_classification_evidence(
        claim_id,
        source_name="New synthetic source",
        evidence_description="New contradictory observation.",
        evidence_role="contradicting",
        database_path=test_db
    )

    perform_assessment(
        test_db,
        claim_id,
        "supported",
        [
            evidence["supporting"],
            new_conflict
        ]
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["review_required"] is False


# ============================================================
# ASSESSMENT HISTORY
# ============================================================


def test_empty_assessment_history(test_db, claim_id):

    assert get_classification_assessment_history(
        claim_id,
        database_path=test_db
    ) == []


def test_assessment_metadata(
    test_db,
    claim_id,
    evidence
):

    assessment_id = assess_classification(
        claim_id,
        "supported",
        "  Synthetic assessment justification.  ",
        "  Test assessor  ",
        evidence_ids=[
            evidence["supporting"],
            evidence["contradicting"]
        ],
        database_path=test_db
    )

    history = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )

    assessment = history[0]

    assert assessment["assessment_id"] == assessment_id

    assert assessment["assessment_reason"] == (
        "Synthetic assessment justification."
    )

    assert assessment["assessed_by"] == "Test assessor"

    assert assessment["assessed_at"]

    assert len(assessment["evidence"]) == 2

    assert {
        item["evidence_role"]
        for item in assessment["evidence"]
    } == {"supporting", "contradicting"}


def test_previous_assessment_is_preserved(
    test_db,
    claim_id,
    evidence
):

    perform_assessment(
        test_db,
        claim_id,
        "supported",
        [evidence["supporting"], evidence["contradicting"]]
    )

    original = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )[0]

    perform_assessment(
        test_db,
        claim_id,
        "rejected",
        [evidence["supporting"], evidence["contradicting"]]
    )

    history = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )

    assert len(history) == 2
    assert history[0] == original


# ============================================================
# INPUT VALIDATION
# ============================================================


@pytest.mark.parametrize(
    "invalid_id",
    [None, True, False, 0, -1, 1.5, "1", "", []]
)
def test_invalid_claim_id(test_db, invalid_id):

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            invalid_id,
            "unverified"
        )


@pytest.mark.parametrize(
    "invalid_status",
    [None, "", "unknown", "SUPPORTED", True, 1, []]
)
def test_invalid_status(
    test_db,
    claim_id,
    invalid_status
):

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            claim_id,
            invalid_status
        )


@pytest.mark.parametrize(
    "field",
    ["assessment_reason", "assessed_by"]
)
@pytest.mark.parametrize(
    "invalid_value",
    [None, "", "   ", True, 1, [], {}]
)
def test_invalid_assessment_metadata(
    test_db,
    claim_id,
    field,
    invalid_value
):

    parameters = {
        "assessment_reason": "Synthetic justification.",
        "assessed_by": "Test assessor"
    }

    parameters[field] = invalid_value

    with pytest.raises(ValueError):

        assess_classification(
            claim_id,
            "unverified",
            database_path=test_db,
            **parameters
        )


@pytest.mark.parametrize(
    "invalid_ids",
    [
        1,
        "1",
        True,
        {},
        {1, 2},
        [None],
        [True],
        [False],
        [0],
        [-1],
        [1.5],
        ["1"],
        [[]]
    ]
)
def test_invalid_evidence_ids(
    test_db,
    claim_id,
    invalid_ids
):

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            claim_id,
            "unverified",
            invalid_ids
        )


def test_tuple_evidence_ids_are_accepted(
    test_db,
    claim_id,
    evidence
):

    perform_assessment(
        test_db,
        claim_id,
        "supported",
        (evidence["supporting"], evidence["contradicting"])
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == "supported"


def test_nonexistent_claim(test_db):

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            999999,
            "unverified"
        )


def test_history_for_nonexistent_claim(test_db):

    with pytest.raises(ValueError):

        get_classification_assessment_history(
            999999,
            database_path=test_db
        )


# ============================================================
# TRANSACTION ATOMICITY
# ============================================================


def database_snapshot(db):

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


def test_invalid_assessment_preserves_database(
    test_db,
    claim_id,
    evidence
):

    before = database_snapshot(test_db)

    with pytest.raises(ValueError):

        perform_assessment(
            test_db,
            claim_id,
            "supported",
            [evidence["neutral"]]
        )

    assert database_snapshot(test_db) == before


@pytest.mark.parametrize(
    "table,operation",
    [
        ("classification_assessments", "INSERT"),
        ("classification_assessment_evidence", "INSERT"),
        ("classification_claims", "UPDATE"),
        ("object_classifications", "INSERT"),
        ("astronomical_objects", "UPDATE")
    ]
)
def test_transaction_rolls_back_on_database_failure(
    test_db,
    claim_id,
    evidence,
    table,
    operation
):

    # Deliberately simulate a database failure at different
    # stages of the scientific assessment transaction.

    with get_connection(test_db) as connection:

        connection.execute(
            f"""
            CREATE TRIGGER synthetic_assessment_failure

            BEFORE {operation} ON {table}

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Synthetic transaction failure'
                );

            END
            """
        )

    before = database_snapshot(test_db)

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Synthetic transaction failure"
    ):

        perform_assessment(
            test_db,
            claim_id,
            "supported",
            [evidence["supporting"], evidence["contradicting"]]
        )

    after = database_snapshot(test_db)

    assert after == before


def test_database_integrity_after_assessment(
    test_db,
    claim_id,
    evidence
):

    perform_assessment(
        test_db,
        claim_id,
        "supported",
        [evidence["supporting"], evidence["contradicting"]]
    )

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
# ============================================================
# SCIENTIFIC CONFLICT PREVENTION
# ============================================================


@pytest.mark.parametrize(
    "status,included_role,omitted_role",
    [
        ("candidate", "supporting", "contradicting"),
        ("supported", "supporting", "contradicting"),
        ("rejected", "contradicting", "supporting")
    ]
)
def test_initial_conflicting_evidence_cannot_be_ignored(
    test_db,
    claim_id,
    evidence,
    status,
    included_role,
    omitted_role
):

    before = database_snapshot(test_db)

    with pytest.raises(
        ValueError,
        match="Assessment must consider all pending"
    ) as error:

        perform_assessment(
            test_db,
            claim_id,
            status,
            [evidence[included_role]]
        )

    assert str([evidence[omitted_role]]) in str(error.value)

    assert database_snapshot(test_db) == before

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == "unverified"
    assert claim["review_required"] is False


@pytest.mark.parametrize(
    "status",
    ["candidate", "supported", "disputed", "rejected"]
)
def test_conflicting_evidence_can_be_explicitly_considered(
    test_db,
    claim_id,
    evidence,
    status
):

    included_ids = [
        evidence["supporting"],
        evidence["contradicting"]
    ]

    assessment_id = perform_assessment(
        test_db,
        claim_id,
        status,
        included_ids
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == status
    assert claim["review_required"] is False

    history = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )

    assert len(history) == 1
    assert history[0]["assessment_id"] == assessment_id
    assert history[0]["is_finalized"] == 1

    assert set(history[0]["evidence_ids"]) == set(
        included_ids
    )

    assert evidence["neutral"] not in history[0]["evidence_ids"]


@pytest.mark.parametrize(
    "status,conflict_role,required_role",
    [
        ("candidate", "contradicting", "supporting"),
        ("supported", "contradicting", "supporting"),
        ("rejected", "supporting", "contradicting")
    ]
)
def test_multiple_initial_conflicts_must_be_considered(
    test_db,
    claim_id,
    evidence,
    status,
    conflict_role,
    required_role
):

    additional_conflict = add_classification_evidence(
        claim_id,
        source_name="Additional synthetic observation",
        evidence_description="Additional conflicting evidence.",
        evidence_role=conflict_role,
        database_path=test_db
    )

    included_ids = [
        evidence[required_role],
        evidence[conflict_role]
    ]

    before = database_snapshot(test_db)

    with pytest.raises(
        ValueError,
        match="Assessment must consider all pending"
    ):

        perform_assessment(
            test_db,
            claim_id,
            status,
            included_ids
        )

    assert database_snapshot(test_db) == before

    perform_assessment(
        test_db,
        claim_id,
        status,
        included_ids + [additional_conflict]
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == status
    assert claim["review_required"] is False


@pytest.mark.parametrize(
    "status,required_role",
    [
        ("candidate", "supporting"),
        ("supported", "supporting"),
        ("rejected", "contradicting")
    ]
)
def test_reviewed_conflicts_need_not_be_repeated(
    test_db,
    claim_id,
    evidence,
    status,
    required_role
):

    perform_assessment(
        test_db,
        claim_id,
        status,
        [
            evidence["supporting"],
            evidence["contradicting"]
        ]
    )

    original = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )[0]

    perform_assessment(
        test_db,
        claim_id,
        status,
        [evidence[required_role]]
    )

    history = get_classification_assessment_history(
        claim_id,
        database_path=test_db
    )

    assert len(history) == 2
    assert history[0] == original

    assert history[1]["evidence_ids"] == [
        evidence[required_role]
    ]


@pytest.mark.parametrize(
    "previous_status,new_status,required_role",
    [
        ("candidate", "supported", "supporting"),
        ("supported", "candidate", "supporting"),
        ("supported", "rejected", "contradicting"),
        ("rejected", "supported", "supporting"),
        ("disputed", "supported", "supporting"),
        ("disputed", "rejected", "contradicting")
    ]
)
def test_status_change_requires_conflict_reconsideration(
    test_db,
    claim_id,
    evidence,
    previous_status,
    new_status,
    required_role
):

    perform_assessment(
        test_db,
        claim_id,
        previous_status,
        [
            evidence["supporting"],
            evidence["contradicting"]
        ]
    )

    before = database_snapshot(test_db)

    with pytest.raises(
        ValueError,
        match="Assessment must consider all pending"
    ):

        perform_assessment(
            test_db,
            claim_id,
            new_status,
            [evidence[required_role]]
        )

    assert database_snapshot(test_db) == before

    perform_assessment(
        test_db,
        claim_id,
        new_status,
        [
            evidence["supporting"],
            evidence["contradicting"]
        ]
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == new_status
    assert claim["review_required"] is False
