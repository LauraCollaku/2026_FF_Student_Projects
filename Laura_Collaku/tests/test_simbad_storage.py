
"""Tests for SIMBAD classification dictionary storage."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.archives.simbad_storage import (
    store_classification_dictionary,
    normalize_optional_text
)


@pytest.fixture
def test_db(tmp_path):
    """Create an isolated temporary scientific database."""

    database_path = tmp_path / "test_simbad.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    return database_path


@pytest.fixture
def sample_record():
    """Example SIMBAD classification record."""

    return {
        "otype": "BH",
        "label": "BlackHole",
        "description": "Black Hole",
        "comment": None,
        "is_candidate": 0,
        "otype_shortname": "BH",
        "otype_longname": "Black Hole",
        "path": "grv > BH"
    }


def test_store_classification(test_db, sample_record):

    count = store_classification_dictionary(
        [sample_record],
        test_db
    )

    assert count == 1

    with get_connection(test_db) as connection:
        row = connection.execute(
            "SELECT * FROM simbad_object_types"
        ).fetchone()

    assert row["otype"] == "BH"
    assert row["description"] == "Black Hole"
    assert row["is_candidate"] == 0
    assert row["path"] == "grv > BH"
    assert row["retrieved_at"] is not None


def test_store_multiple_classifications(
    test_db, sample_record
):
    candidate = sample_record.copy()
    candidate["otype"] = "BH?"
    candidate["is_candidate"] = 1

    count = store_classification_dictionary(
        [sample_record, candidate],
        test_db
    )

    assert count == 2

    with get_connection(test_db) as connection:
        rows = connection.execute(
            "SELECT * FROM simbad_object_types"
        ).fetchall()

    assert len(rows) == 2


def test_update_existing_classification(
    test_db, sample_record
):
    store_classification_dictionary(
        [sample_record], test_db
    )

    sample_record["description"] = "Updated definition"

    store_classification_dictionary(
        [sample_record], test_db
    )

    with get_connection(test_db) as connection:
        rows = connection.execute(
            "SELECT * FROM simbad_object_types"
        ).fetchall()

    assert len(rows) == 1
    assert rows[0]["description"] == "Updated definition"


def test_reject_empty_dictionary(test_db):

    with pytest.raises(ValueError):
        store_classification_dictionary([], test_db)


def test_reject_missing_code(test_db, sample_record):

    sample_record["otype"] = ""

    with pytest.raises(ValueError):
        store_classification_dictionary(
            [sample_record], test_db
        )


def test_reject_missing_description(
    test_db, sample_record
):
    sample_record["description"] = None

    with pytest.raises(ValueError):
        store_classification_dictionary(
            [sample_record], test_db
        )


def test_reject_invalid_candidate_flag(
    test_db, sample_record
):
    sample_record["is_candidate"] = 2

    with pytest.raises(ValueError):
        store_classification_dictionary(
            [sample_record], test_db
        )


def test_reject_duplicate_codes(test_db, sample_record):

    with pytest.raises(ValueError):
        store_classification_dictionary(
            [sample_record, sample_record.copy()],
            test_db
        )


def test_normalize_optional_text():

    assert normalize_optional_text(None) is None
    assert normalize_optional_text("") is None
    assert normalize_optional_text("   ") is None
    assert normalize_optional_text("--") is None
    assert normalize_optional_text(" Galaxy ") == "Galaxy"


def test_invalid_batch_leaves_database_empty(
    test_db, sample_record
):
    invalid_record = sample_record.copy()
    invalid_record["otype"] = "BH?"
    invalid_record["is_candidate"] = 5

    with pytest.raises(ValueError):
        store_classification_dictionary(
            [sample_record, invalid_record],
            test_db
        )

    with get_connection(test_db) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM simbad_object_types"
        ).fetchone()[0]

    assert count == 0

from src.cosmic_discovery.archives.simbad_storage import (
    get_simbad_object_type,
    get_all_simbad_object_types,
    get_simbad_types_by_candidate_status
)


def test_get_simbad_object_type(test_db, sample_record):

    store_classification_dictionary(
        [sample_record], test_db
    )

    result = get_simbad_object_type("BH", test_db)

    assert result is not None
    assert result["otype"] == "BH"
    assert result["description"] == "Black Hole"


def test_get_nonexistent_object_type(test_db):

    assert get_simbad_object_type(
        "INVALID", test_db
    ) is None


def test_reject_invalid_object_type(test_db):

    for invalid_code in ("", "   ", None, 123):

        with pytest.raises(ValueError):
            get_simbad_object_type(invalid_code, test_db)


def test_object_type_case_sensitivity(
    test_db, sample_record
):
    store_classification_dictionary(
        [sample_record], test_db
    )

    assert get_simbad_object_type("BH", test_db) is not None
    assert get_simbad_object_type("bh", test_db) is None


def test_get_all_object_types(test_db, sample_record):

    candidate = sample_record.copy()
    candidate["otype"] = "BH?"
    candidate["is_candidate"] = 1

    store_classification_dictionary(
        [sample_record, candidate], test_db
    )

    results = get_all_simbad_object_types(test_db)

    assert len(results) == 2
    assert results[0]["otype"] == "BH"
    assert results[1]["otype"] == "BH?"


def test_get_all_object_types_empty(test_db):

    assert get_all_simbad_object_types(test_db) == []


def test_get_types_by_candidate_status(
    test_db, sample_record
):
    candidate = sample_record.copy()
    candidate["otype"] = "BH?"
    candidate["is_candidate"] = 1

    store_classification_dictionary(
        [sample_record, candidate], test_db
    )

    candidates = get_simbad_types_by_candidate_status(
        True, test_db
    )

    non_candidates = get_simbad_types_by_candidate_status(
        False, test_db
    )

    assert len(candidates) == 1
    assert candidates[0]["otype"] == "BH?"

    assert len(non_candidates) == 1
    assert non_candidates[0]["otype"] == "BH"


def test_reject_invalid_candidate_status(test_db):

    for invalid_status in (0, 1, None, "True"):

        with pytest.raises(ValueError):
            get_simbad_types_by_candidate_status(
                invalid_status, test_db
            )
