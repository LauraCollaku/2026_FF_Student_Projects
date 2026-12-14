
"""Tests for SIMBAD hierarchical classification processing."""

import pytest

from src.cosmic_discovery.database import initialize_database
from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.archives.simbad_storage import (
    store_classification_dictionary
)

from src.cosmic_discovery.archives.simbad_taxonomy import (
    parse_classification_path,
    get_classification_hierarchy,
    get_classification_descendants
)


@pytest.fixture
def test_db(tmp_path):

    database_path = tmp_path / "test_taxonomy.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    definitions = [
        ("G", "Galaxy", 0, "G"),
        ("AGN", "Active Galactic Nucleus", 0, "G > AGN"),
        ("QSO", "Quasar", 0, "G > AGN > QSO"),
        ("Q?", "Quasar Candidate", 1, "G > AGN > QSO"),
        ("G?", "Galaxy Candidate", 1, "G"),
        ("*", "Star", 0, "*"),
        ("N*", "Neutron Star", 0, "* > Ma* > N*")
    ]

    records = []

    for code, name, candidate, path in definitions:

        records.append({
            "otype": code,
            "label": name,
            "description": name,
            "comment": None,
            "is_candidate": candidate,
            "otype_shortname": code,
            "otype_longname": name,
            "path": path
        })

    store_classification_dictionary(
        records, database_path
    )

    return database_path


def test_parse_classification_path():

    assert parse_classification_path(
        "G > AGN > QSO"
    ) == ["G", "AGN", "QSO"]


def test_parse_single_classification():

    assert parse_classification_path("G") == ["G"]


def test_parse_empty_path():

    assert parse_classification_path(None) == []
    assert parse_classification_path("") == []
    assert parse_classification_path("   ") == []


def test_parse_path_whitespace():

    assert parse_classification_path(
        " G  >  AGN > QSO "
    ) == ["G", "AGN", "QSO"]


def test_reject_invalid_path_type():

    with pytest.raises(ValueError):
        parse_classification_path(123)


def test_reject_empty_path_component():

    with pytest.raises(ValueError):
        parse_classification_path("G >> QSO")


def test_reject_repeated_codes():

    with pytest.raises(ValueError):
        parse_classification_path("G > AGN > G")


def test_get_classification_hierarchy(test_db):

    assert get_classification_hierarchy(
        "QSO", test_db
    ) == ["G", "AGN", "QSO"]


def test_unknown_classification(test_db):

    with pytest.raises(ValueError):
        get_classification_hierarchy(
            "INVALID", test_db
        )


def test_get_descendants(test_db):

    results = get_classification_descendants(
        "G", database_path=test_db
    )

    codes = {row["otype"] for row in results}

    assert codes == {"AGN", "QSO"}


def test_get_descendants_with_candidates(test_db):

    results = get_classification_descendants(
        "G",
        include_candidates=True,
        database_path=test_db
    )

    codes = {row["otype"] for row in results}

    assert codes == {"AGN", "QSO", "Q?"}


def test_leaf_classification(test_db):

    results = get_classification_descendants(
        "QSO", database_path=test_db
    )

    assert results == []


def test_reject_candidate_as_parent(test_db):

    with pytest.raises(ValueError):
        get_classification_descendants(
            "G?", database_path=test_db
        )


def test_reject_invalid_candidate_option(test_db):

    with pytest.raises(ValueError):
        get_classification_descendants(
            "G",
            include_candidates="yes",
            database_path=test_db
        )


def test_unknown_parent_classification(test_db):

    with pytest.raises(ValueError):
        get_classification_descendants(
            "INVALID", database_path=test_db
        )
