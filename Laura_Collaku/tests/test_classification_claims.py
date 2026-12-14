"""Automated tests for scientific classification claims."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object,
    get_connection
)

from src.cosmic_discovery.schema import (
    apply_migrations
)

from src.cosmic_discovery.taxonomy_initializer import (
    initialize_scientific_taxonomy
)

from src.cosmic_discovery.classification_engine import (
    propose_classification,
    get_classification_claim,
    get_object_classification_claims,
    get_claims_requiring_review
)


# ============================================================
# TEST FIXTURES
# ============================================================


@pytest.fixture
def test_db(tmp_path):

    database_path = tmp_path / "classification_test.db"

    initialize_database(database_path)
    apply_migrations(database_path)
    initialize_scientific_taxonomy(database_path)

    return database_path


@pytest.fixture
def object_id(test_db):

    return add_object(
        "Synthetic Galaxy",
        "Unclassified",
        ra_deg=10.5,
        dec_deg=41.2,
        database_path=test_db
    )


@pytest.fixture
def classification_ids(test_db):

    with get_connection(test_db) as connection:

        rows = connection.execute(
            """
            SELECT
                classification_id,
                classification_name

            FROM classifications
            """
        ).fetchall()

        return {
            row["classification_name"]:
            row["classification_id"]

            for row in rows
        }


@pytest.fixture
def claim_id(
    test_db,
    object_id,
    classification_ids
):

    return propose_classification(
        object_id,
        classification_ids["Galaxy"],
        database_path=test_db
    )


# ============================================================
# CLAIM CREATION
# ============================================================


def test_create_classification_claim(
    test_db,
    object_id,
    classification_ids
):

    claim_id = propose_classification(
        object_id,
        classification_ids["Galaxy"],
        notes="Synthetic classification proposal.",
        database_path=test_db
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["claim_id"] == claim_id

    assert claim["object_id"] == object_id

    assert claim["classification_name"] == "Galaxy"

    assert claim["scientific_status"] == "unverified"

    assert claim["review_required"] is False

    assert claim["notes"] == (
        "Synthetic classification proposal."
    )


def test_duplicate_claim_is_idempotent(
    test_db,
    object_id,
    classification_ids
):

    first_id = propose_classification(
        object_id,
        classification_ids["Galaxy"],
        notes="Original notes.",
        database_path=test_db
    )

    second_id = propose_classification(
        object_id,
        classification_ids["Galaxy"],
        notes="Replacement notes.",
        database_path=test_db
    )

    assert first_id == second_id

    claim = get_classification_claim(
        first_id,
        database_path=test_db
    )

    assert claim["notes"] == "Original notes."

    claims = get_object_classification_claims(
        object_id,
        database_path=test_db
    )

    assert len(claims) == 1


def test_multiple_classifications(
    test_db,
    object_id,
    classification_ids
):

    for name in (
        "Galaxy",
        "Spiral galaxy",
        "X-ray source"
    ):

        propose_classification(
            object_id,
            classification_ids[name],
            database_path=test_db
        )

    claims = get_object_classification_claims(
        object_id,
        database_path=test_db
    )

    assert len(claims) == 3

    assert {
        claim["classification_name"]
        for claim in claims
    } == {
        "Galaxy",
        "Spiral galaxy",
        "X-ray source"
    }


def test_same_classification_for_different_objects(
    test_db,
    object_id,
    classification_ids
):

    second_object = add_object(
        "Second Synthetic Galaxy",
        "Unclassified",
        database_path=test_db
    )

    first_claim = propose_classification(
        object_id,
        classification_ids["Galaxy"],
        database_path=test_db
    )

    second_claim = propose_classification(
        second_object,
        classification_ids["Galaxy"],
        database_path=test_db
    )

    assert first_claim != second_claim


# ============================================================
# CLAIM RETRIEVAL
# ============================================================


def test_retrieve_existing_claim(
    test_db,
    claim_id
):

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim is not None

    assert claim["classification_name"] == "Galaxy"


def test_retrieve_nonexistent_claim(test_db):

    result = get_classification_claim(
        999999,
        database_path=test_db
    )

    assert result is None


def test_object_without_claims(
    test_db,
    object_id
):

    claims = get_object_classification_claims(
        object_id,
        database_path=test_db
    )

    assert claims == []


@pytest.mark.parametrize(
    "status,expected_count",
    [
        ("unverified", 1),
        ("candidate", 0),
        ("supported", 0),
        ("disputed", 0),
        ("rejected", 0)
    ]
)
def test_filter_claims_by_status(
    test_db,
    object_id,
    claim_id,
    status,
    expected_count
):

    claims = get_object_classification_claims(
        object_id,
        scientific_status=status,
        database_path=test_db
    )

    assert len(claims) == expected_count


def test_new_claim_requires_no_review(
    test_db,
    claim_id
):

    claims = get_claims_requiring_review(
        database_path=test_db
    )

    assert claims == []


# ============================================================
# INPUT VALIDATION
# ============================================================


@pytest.mark.parametrize(
    "invalid_id",
    [
        None,
        True,
        False,
        0,
        -1,
        1.5,
        "1",
        "",
        []
    ]
)
def test_invalid_object_id(
    test_db,
    classification_ids,
    invalid_id
):

    with pytest.raises(ValueError):

        propose_classification(
            invalid_id,
            classification_ids["Galaxy"],
            database_path=test_db
        )


@pytest.mark.parametrize(
    "invalid_id",
    [
        None,
        True,
        False,
        0,
        -1,
        1.5,
        "1",
        "",
        []
    ]
)
def test_invalid_classification_id(
    test_db,
    object_id,
    invalid_id
):

    with pytest.raises(ValueError):

        propose_classification(
            object_id,
            invalid_id,
            database_path=test_db
        )


@pytest.mark.parametrize(
    "invalid_id",
    [
        None,
        True,
        False,
        0,
        -1,
        1.5,
        "1",
        "",
        []
    ]
)
def test_invalid_claim_id(
    test_db,
    invalid_id
):

    with pytest.raises(ValueError):

        get_classification_claim(
            invalid_id,
            database_path=test_db
        )


@pytest.mark.parametrize(
    "invalid_status",
    [
        "",
        "confirmed",
        "SUPPORTED",
        "unknown",
        1,
        True,
        []
    ]
)
def test_invalid_scientific_status(
    test_db,
    object_id,
    invalid_status
):

    with pytest.raises(ValueError):

        get_object_classification_claims(
            object_id,
            scientific_status=invalid_status,
            database_path=test_db
        )


def test_nonexistent_object(
    test_db,
    classification_ids
):

    with pytest.raises(ValueError):

        propose_classification(
            999999,
            classification_ids["Galaxy"],
            database_path=test_db
        )


def test_nonexistent_classification(
    test_db,
    object_id
):

    with pytest.raises(ValueError):

        propose_classification(
            object_id,
            999999,
            database_path=test_db
        )


def test_retrieve_claims_for_nonexistent_object(
    test_db
):

    with pytest.raises(ValueError):

        get_object_classification_claims(
            999999,
            database_path=test_db
        )


@pytest.mark.parametrize(
    "invalid_notes",
    [
        1,
        1.5,
        True,
        [],
        {}
    ]
)
def test_invalid_notes(
    test_db,
    object_id,
    classification_ids,
    invalid_notes
):

    with pytest.raises(ValueError):

        propose_classification(
            object_id,
            classification_ids["Galaxy"],
            notes=invalid_notes,
            database_path=test_db
        )


@pytest.mark.parametrize(
    "notes,expected",
    [
        (None, None),
        ("", None),
        ("   ", None),
        ("  Scientific notes.  ", "Scientific notes.")
    ]
)
def test_notes_normalization(
    test_db,
    object_id,
    classification_ids,
    notes,
    expected
):

    claim_id = propose_classification(
        object_id,
        classification_ids["Galaxy"],
        notes=notes,
        database_path=test_db
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["notes"] == expected


# ============================================================
# SCIENTIFIC INTEGRITY
# ============================================================


def test_legacy_classification_cannot_be_proposed(
    test_db,
    object_id
):

    with get_connection(test_db) as connection:

        cursor = connection.execute(
            """
            INSERT INTO classifications (
                classification_name,
                classification_group,
                description
            )

            VALUES (?, ?, ?)
            """,
            (
                "Synthetic legacy classification",
                "Legacy",
                "Classification without a scientific dimension."
            )
        )

        classification_id = cursor.lastrowid

    with pytest.raises(ValueError):

        propose_classification(
            object_id,
            classification_id,
            database_path=test_db
        )


def test_proposal_does_not_create_accepted_assignment(
    test_db,
    object_id,
    claim_id
):

    with get_connection(test_db) as connection:

        count = connection.execute(
            """
            SELECT COUNT(*)

            FROM object_classifications

            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()[0]

        assert count == 0


def test_proposal_does_not_change_object_type(
    test_db,
    object_id,
    claim_id
):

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


def test_failed_proposal_does_not_modify_database(
    test_db,
    object_id,
    claim_id
):

    with pytest.raises(ValueError):

        propose_classification(
            object_id,
            999999,
            database_path=test_db
        )

    claims = get_object_classification_claims(
        object_id,
        database_path=test_db
    )

    assert len(claims) == 1

    assert claims[0]["claim_id"] == claim_id


def test_database_integrity(
    test_db,
    claim_id
):

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
