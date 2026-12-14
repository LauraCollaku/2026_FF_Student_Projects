"""Automated tests for scientific classification evidence."""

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
    get_classification_claim,
    add_classification_evidence,
    get_classification_evidence,
    get_classification_evidence_by_id,
    get_classification_evidence_summary,
    get_claims_requiring_review,
    assess_classification
)


# ============================================================
# FIXTURES
# ============================================================


@pytest.fixture
def test_db(tmp_path):

    db = tmp_path / "classification_evidence_test.db"

    initialize_database(db)
    apply_migrations(db)
    initialize_scientific_taxonomy(db)

    return db


@pytest.fixture
def claim_id(test_db):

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
        ).fetchone()["classification_id"]

    return propose_classification(
        object_id,
        classification_id,
        database_path=test_db
    )


@pytest.fixture
def supporting_id(test_db, claim_id):

    return add_classification_evidence(
        claim_id,
        source_name="Synthetic observation",
        evidence_description="Synthetic supporting evidence.",
        evidence_role="supporting",
        database_path=test_db
    )


# ============================================================
# EVIDENCE CREATION
# ============================================================


@pytest.mark.parametrize(
    "role",
    ["supporting", "contradicting", "neutral"]
)
def test_create_evidence(test_db, claim_id, role):

    evidence_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic source",
        evidence_description="Synthetic observation.",
        evidence_role=role,
        source_url="https://example.org",
        bibcode="SYNTHETIC",
        database_path=test_db
    )

    evidence = get_classification_evidence_by_id(
        evidence_id,
        database_path=test_db
    )

    assert evidence["evidence_id"] == evidence_id
    assert evidence["claim_id"] == claim_id
    assert evidence["source_name"] == "Synthetic source"
    assert evidence["evidence_role"] == role
    assert evidence["source_url"] == "https://example.org"
    assert evidence["bibcode"] == "SYNTHETIC"


def test_duplicate_evidence_is_idempotent(
    test_db,
    claim_id,
    supporting_id
):

    repeated_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic observation",
        evidence_description="Synthetic supporting evidence.",
        evidence_role="supporting",
        database_path=test_db
    )

    assert repeated_id == supporting_id

    evidence = get_classification_evidence(
        claim_id,
        database_path=test_db
    )

    assert len(evidence) == 1


@pytest.mark.parametrize(
    "field,value",
    [
        ("source_name", "Different source"),
        ("source_url", "https://example.org/other"),
        ("bibcode", "OTHER"),
        ("evidence_description", "Different observation."),
        ("evidence_role", "neutral")
    ]
)
def test_distinct_evidence_is_preserved(
    test_db,
    claim_id,
    field,
    value
):

    parameters = {
        "source_name": "Synthetic source",
        "source_url": "https://example.org",
        "bibcode": "SYNTHETIC",
        "evidence_description": "Synthetic observation.",
        "evidence_role": "supporting"
    }

    first_id = add_classification_evidence(
        claim_id,
        database_path=test_db,
        **parameters
    )

    parameters[field] = value

    second_id = add_classification_evidence(
        claim_id,
        database_path=test_db,
        **parameters
    )

    assert first_id != second_id

    assert len(
        get_classification_evidence(
            claim_id,
            database_path=test_db
        )
    ) == 2


def test_optional_fields_are_normalized(
    test_db,
    claim_id
):

    evidence_id = add_classification_evidence(
        claim_id,
        source_name="  Synthetic source  ",
        evidence_description="  Synthetic evidence.  ",
        evidence_role="supporting",
        source_url="   ",
        bibcode="",
        database_path=test_db
    )

    evidence = get_classification_evidence_by_id(
        evidence_id,
        database_path=test_db
    )

    assert evidence["source_name"] == "Synthetic source"
    assert evidence["evidence_description"] == "Synthetic evidence."
    assert evidence["source_url"] is None
    assert evidence["bibcode"] is None


def test_normalized_evidence_is_deduplicated(
    test_db,
    claim_id,
    supporting_id
):

    repeated_id = add_classification_evidence(
        claim_id,
        source_name="  Synthetic observation  ",
        evidence_description="  Synthetic supporting evidence.  ",
        evidence_role="supporting",
        source_url="",
        bibcode="   ",
        database_path=test_db
    )

    assert repeated_id == supporting_id


# ============================================================
# EVIDENCE RETRIEVAL
# ============================================================


def test_claim_without_evidence(test_db, claim_id):

    assert get_classification_evidence(
        claim_id,
        database_path=test_db
    ) == []


def test_nonexistent_evidence(test_db):

    assert get_classification_evidence_by_id(
        999999,
        database_path=test_db
    ) is None


@pytest.mark.parametrize(
    "role",
    ["supporting", "contradicting", "neutral"]
)
def test_filter_evidence(test_db, claim_id, role):

    for evidence_role in (
        "supporting",
        "contradicting",
        "neutral"
    ):

        add_classification_evidence(
            claim_id,
            source_name="Synthetic source",
            evidence_description="Synthetic observation.",
            evidence_role=evidence_role,
            database_path=test_db
        )

    evidence = get_classification_evidence(
        claim_id,
        evidence_role=role,
        database_path=test_db
    )

    assert len(evidence) == 1
    assert evidence[0]["evidence_role"] == role


def test_evidence_order(test_db, claim_id):

    ids = []

    for index in range(3):

        evidence_id = add_classification_evidence(
            claim_id,
            source_name="Synthetic source",
            evidence_description=f"Observation {index}.",
            evidence_role="supporting",
            database_path=test_db
        )

        ids.append(evidence_id)

    evidence = get_classification_evidence(
        claim_id,
        database_path=test_db
    )

    assert [
        row["evidence_id"]
        for row in evidence
    ] == ids


# ============================================================
# EVIDENCE SUMMARIES
# ============================================================


def test_empty_evidence_summary(test_db, claim_id):

    summary = get_classification_evidence_summary(
        claim_id,
        database_path=test_db
    )

    assert summary["total_evidence"] == 0
    assert summary["supporting_count"] == 0
    assert summary["contradicting_count"] == 0
    assert summary["neutral_count"] == 0
    assert summary["has_conflicting_evidence"] is False
    assert summary["scientific_status"] == "unverified"
    assert summary["review_required"] is False


def test_conflicting_evidence_summary(
    test_db,
    claim_id
):

    roles = [
        "supporting",
        "supporting",
        "contradicting",
        "neutral"
    ]

    for index, role in enumerate(roles):

        add_classification_evidence(
            claim_id,
            source_name="Synthetic source",
            evidence_description=f"Observation {index}.",
            evidence_role=role,
            database_path=test_db
        )

    summary = get_classification_evidence_summary(
        claim_id,
        database_path=test_db
    )

    assert summary["total_evidence"] == 4
    assert summary["supporting_count"] == 2
    assert summary["contradicting_count"] == 1
    assert summary["neutral_count"] == 1
    assert summary["has_conflicting_evidence"] is True


# ============================================================
# AUTOMATIC CONFLICT DETECTION
# ============================================================


@pytest.mark.parametrize(
    "status",
    [
        "unverified",
        "candidate",
        "supported",
        "disputed",
        "rejected"
    ]
)
@pytest.mark.parametrize(
    "new_role",
    ["supporting", "contradicting", "neutral"]
)
def test_review_trigger_matrix(
    test_db,
    claim_id,
    status,
    new_role
):

    supporting_id = add_classification_evidence(
        claim_id,
        source_name="Initial synthetic observation",
        evidence_description="Initial supporting evidence.",
        evidence_role="supporting",
        database_path=test_db
    )

    contradicting_id = add_classification_evidence(
        claim_id,
        source_name="Initial synthetic observation",
        evidence_description="Initial contradictory evidence.",
        evidence_role="contradicting",
        database_path=test_db
    )

    evidence_ids = {
        "unverified": [],
        "candidate": [supporting_id, contradicting_id],
        "supported": [supporting_id, contradicting_id],
        "disputed": [supporting_id, contradicting_id],
        "rejected": [supporting_id, contradicting_id]
    }

    if status != "unverified":

        assess_classification(
            claim_id,
            status,
            "Synthetic initial assessment.",
            "Test assessor",
            evidence_ids=evidence_ids[status],
            database_path=test_db
        )

    before = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert before["review_required"] is False

    add_classification_evidence(
        claim_id,
        source_name="New synthetic observation",
        evidence_description="New evidence for trigger testing.",
        evidence_role=new_role,
        database_path=test_db
    )

    expected_review = (
        (
            status in ("supported", "candidate")
            and new_role == "contradicting"
        )
        or
        (
            status == "rejected"
            and new_role == "supporting"
        )
    )

    after = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert after["scientific_status"] == status
    assert after["review_required"] is expected_review

    review_claims = get_claims_requiring_review(
        database_path=test_db
    )

    assert len(review_claims) == int(expected_review)

    if expected_review:

        assert review_claims[0]["claim_id"] == claim_id


def test_neutral_evidence_does_not_clear_review(
    test_db,
    claim_id,
    supporting_id
):

    assess_classification(
        claim_id,
        "supported",
        "Synthetic assessment.",
        "Test assessor",
        evidence_ids=[supporting_id],
        database_path=test_db
    )

    add_classification_evidence(
        claim_id,
        source_name="Synthetic contradiction",
        evidence_description="Contradictory observation.",
        evidence_role="contradicting",
        database_path=test_db
    )

    add_classification_evidence(
        claim_id,
        source_name="Synthetic context",
        evidence_description="Neutral observation.",
        evidence_role="neutral",
        database_path=test_db
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["review_required"] is True
    assert claim["scientific_status"] == "supported"


def test_duplicate_evidence_does_not_reopen_review(
    test_db,
    claim_id,
    supporting_id
):

    assess_classification(
        claim_id,
        "supported",
        "Synthetic initial assessment.",
        "Test assessor",
        evidence_ids=[supporting_id],
        database_path=test_db
    )

    parameters = {
        "source_name": "Synthetic contradiction",
        "evidence_description": "Contradictory observation.",
        "evidence_role": "contradicting"
    }

    contradiction_id = add_classification_evidence(
        claim_id,
        database_path=test_db,
        **parameters
    )

    assess_classification(
        claim_id,
        "supported",
        "Synthetic conflicting evidence was considered.",
        "Test assessor",
        evidence_ids=[supporting_id, contradiction_id],
        database_path=test_db
    )

    repeated_id = add_classification_evidence(
        claim_id,
        database_path=test_db,
        **parameters
    )

    assert repeated_id == contradiction_id

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["review_required"] is False


# ============================================================
# INPUT VALIDATION
# ============================================================


@pytest.mark.parametrize(
    "invalid_id",
    [None, True, False, 0, -1, 1.5, "1", "", []]
)
def test_invalid_claim_id(test_db, invalid_id):

    with pytest.raises(ValueError):

        add_classification_evidence(
            invalid_id,
            source_name="Synthetic source",
            evidence_description="Synthetic evidence.",
            evidence_role="supporting",
            database_path=test_db
        )


@pytest.mark.parametrize(
    "invalid_id",
    [None, True, False, 0, -1, 1.5, "1", "", []]
)
def test_invalid_evidence_id(test_db, invalid_id):

    with pytest.raises(ValueError):

        get_classification_evidence_by_id(
            invalid_id,
            database_path=test_db
        )


@pytest.mark.parametrize(
    "invalid_role",
    [None, "", "unknown", "SUPPORTING", True, 1, []]
)
def test_invalid_evidence_role(
    test_db,
    claim_id,
    invalid_role
):

    with pytest.raises(ValueError):

        add_classification_evidence(
            claim_id,
            source_name="Synthetic source",
            evidence_description="Synthetic evidence.",
            evidence_role=invalid_role,
            database_path=test_db
        )


@pytest.mark.parametrize(
    "field",
    ["source_name", "evidence_description"]
)
@pytest.mark.parametrize(
    "invalid_value",
    [None, "", "   ", True, 1, [], {}]
)
def test_invalid_required_text(
    test_db,
    claim_id,
    field,
    invalid_value
):

    parameters = {
        "source_name": "Synthetic source",
        "evidence_description": "Synthetic evidence.",
        "evidence_role": "supporting"
    }

    parameters[field] = invalid_value

    with pytest.raises(ValueError):

        add_classification_evidence(
            claim_id,
            database_path=test_db,
            **parameters
        )


@pytest.mark.parametrize(
    "field",
    ["source_url", "bibcode"]
)
@pytest.mark.parametrize(
    "invalid_value",
    [True, 1, 1.5, [], {}]
)
def test_invalid_optional_text(
    test_db,
    claim_id,
    field,
    invalid_value
):

    parameters = {
        "source_name": "Synthetic source",
        "evidence_description": "Synthetic evidence.",
        "evidence_role": "supporting"
    }

    parameters[field] = invalid_value

    with pytest.raises(ValueError):

        add_classification_evidence(
            claim_id,
            database_path=test_db,
            **parameters
        )


def test_nonexistent_claim(test_db):

    with pytest.raises(ValueError):

        add_classification_evidence(
            999999,
            source_name="Synthetic source",
            evidence_description="Synthetic evidence.",
            evidence_role="supporting",
            database_path=test_db
        )


def test_retrieve_evidence_for_nonexistent_claim(test_db):

    with pytest.raises(ValueError):

        get_classification_evidence(
            999999,
            database_path=test_db
        )


def test_summary_for_nonexistent_claim(test_db):

    with pytest.raises(ValueError):

        get_classification_evidence_summary(
            999999,
            database_path=test_db
        )


# ============================================================
# SCIENTIFIC AND DATABASE INTEGRITY
# ============================================================


def test_failed_insertion_preserves_existing_evidence(
    test_db,
    claim_id,
    supporting_id
):

    with pytest.raises(ValueError):

        add_classification_evidence(
            claim_id,
            source_name="",
            evidence_description="Invalid observation.",
            evidence_role="supporting",
            database_path=test_db
        )

    evidence = get_classification_evidence(
        claim_id,
        database_path=test_db
    )

    assert len(evidence) == 1
    assert evidence[0]["evidence_id"] == supporting_id


def test_evidence_does_not_automatically_accept_claim(
    test_db,
    claim_id,
    supporting_id
):

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["scientific_status"] == "unverified"

    with get_connection(test_db) as connection:

        count = connection.execute(
            """
            SELECT COUNT(*)
            FROM object_classifications
            """
        ).fetchone()[0]

        assert count == 0


def test_database_integrity(
    test_db,
    supporting_id
):

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
