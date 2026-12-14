"""Tests for the internal scientific classification taxonomy."""

import sqlite3

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection,
    add_classification
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.taxonomy import (
    CLASSIFICATION_DIMENSIONS,
    validate_classification_dimension,
    validate_classification_id,
    add_taxonomy_classification,
    get_taxonomy_classification,
    get_taxonomy_classifications,
    add_classification_parent,
    get_classification_parents,
    get_classification_children
)


@pytest.fixture
def taxonomy_db(tmp_path):

    database_path = tmp_path / "taxonomy.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    return database_path


@pytest.fixture
def taxonomy_classes(taxonomy_db):

    definitions = [
        ("Galaxy", "physical_nature"),
        ("Spiral galaxy", "physical_subtype"),
        ("Barred spiral galaxy", "morphology"),
        ("Elliptical galaxy", "morphology"),
        ("Active galaxy", "physical_subtype"),
        ("Infrared source", "observational_characteristic")
    ]

    classifications = {}

    for name, dimension in definitions:

        classifications[name] = add_taxonomy_classification(
            classification_name=name,
            classification_group="Astronomy",
            classification_dimension=dimension,
            database_path=taxonomy_db
        )

    return classifications


@pytest.mark.parametrize(
    "dimension",
    sorted(CLASSIFICATION_DIMENSIONS)
)
def test_valid_dimension(dimension):

    assert validate_classification_dimension(
        dimension
    ) == dimension


@pytest.mark.parametrize(
    "dimension",
    [
        None,
        "",
        "unknown",
        "Physical_nature",
        " physical_nature ",
        1,
        True,
        [],
        {}
    ]
)
def test_invalid_dimension(dimension):

    with pytest.raises(ValueError):

        validate_classification_dimension(dimension)


@pytest.mark.parametrize("value", [1, 10, 100])
def test_valid_classification_id(value):

    assert validate_classification_id(value) == value


@pytest.mark.parametrize(
    "value",
    [0, -1, True, False, None, "1", 1.5]
)
def test_invalid_classification_id(value):

    with pytest.raises(ValueError):

        validate_classification_id(value)


def test_create_classification(taxonomy_db):

    classification_id = add_taxonomy_classification(
        "Galaxy",
        "Extragalactic astronomy",
        "physical_nature",
        description="A gravitationally bound stellar system.",
        database_path=taxonomy_db
    )

    result = get_taxonomy_classification(
        classification_id,
        database_path=taxonomy_db
    )

    assert result["classification_name"] == "Galaxy"

    assert result["classification_group"] == (
        "Extragalactic astronomy"
    )

    assert result["classification_dimension"] == (
        "physical_nature"
    )

    assert result["description"] == (
        "A gravitationally bound stellar system."
    )


def test_whitespace_normalization(taxonomy_db):

    classification_id = add_taxonomy_classification(
        "  Galaxy  ",
        "  Astronomy  ",
        "physical_nature",
        description="  Scientific description  ",
        database_path=taxonomy_db
    )

    result = get_taxonomy_classification(
        classification_id,
        database_path=taxonomy_db
    )

    assert result["classification_name"] == "Galaxy"
    assert result["classification_group"] == "Astronomy"
    assert result["description"] == "Scientific description"


@pytest.mark.parametrize("description", [None, "", "   "])
def test_optional_description(taxonomy_db, description):

    classification_id = add_taxonomy_classification(
        "Galaxy",
        "Astronomy",
        "physical_nature",
        description=description,
        database_path=taxonomy_db
    )

    result = get_taxonomy_classification(
        classification_id,
        database_path=taxonomy_db
    )

    assert result["description"] is None


@pytest.mark.parametrize(
    "name",
    [None, "", "   ", 1, True]
)
def test_invalid_classification_name(taxonomy_db, name):

    with pytest.raises(ValueError):

        add_taxonomy_classification(
            name,
            "Astronomy",
            "physical_nature",
            database_path=taxonomy_db
        )


@pytest.mark.parametrize(
    "group",
    [None, "", "   ", 1, True]
)
def test_invalid_classification_group(taxonomy_db, group):

    with pytest.raises(ValueError):

        add_taxonomy_classification(
            "Galaxy",
            group,
            "physical_nature",
            database_path=taxonomy_db
        )


@pytest.mark.parametrize(
    "description",
    [1, True, [], {}]
)
def test_invalid_description(taxonomy_db, description):

    with pytest.raises(ValueError):

        add_taxonomy_classification(
            "Galaxy",
            "Astronomy",
            "physical_nature",
            description=description,
            database_path=taxonomy_db
        )


@pytest.mark.parametrize(
    "duplicate",
    ["Galaxy", "galaxy", "GALAXY", " Galaxy "]
)
def test_duplicate_classification(
    taxonomy_db,
    taxonomy_classes,
    duplicate
):

    with pytest.raises(ValueError):

        add_taxonomy_classification(
            duplicate,
            "Astronomy",
            "physical_nature",
            database_path=taxonomy_db
        )


def test_unknown_classification(taxonomy_db):

    assert get_taxonomy_classification(
        999999,
        database_path=taxonomy_db
    ) is None


def test_retrieve_all_classifications(
    taxonomy_db,
    taxonomy_classes
):

    results = get_taxonomy_classifications(
        database_path=taxonomy_db
    )

    assert len(results) == 6

    names = [
        row["classification_name"]
        for row in results
    ]

    assert names == sorted(names)


def test_filter_by_dimension(
    taxonomy_db,
    taxonomy_classes
):

    results = get_taxonomy_classifications(
        classification_dimension="morphology",
        database_path=taxonomy_db
    )

    assert len(results) == 2

    assert {
        row["classification_name"]
        for row in results
    } == {
        "Barred spiral galaxy",
        "Elliptical galaxy"
    }


def test_empty_dimension(
    taxonomy_db,
    taxonomy_classes
):

    results = get_taxonomy_classifications(
        classification_dimension="evolutionary_stage",
        database_path=taxonomy_db
    )

    assert results == []


def test_legacy_classification_compatibility(taxonomy_db):

    classification_id = add_classification(
        "Legacy galaxy",
        "Astronomy",
        database_path=taxonomy_db
    )

    result = get_taxonomy_classification(
        classification_id,
        database_path=taxonomy_db
    )

    assert result["classification_dimension"] is None


def test_add_parent(taxonomy_db, taxonomy_classes):

    child = taxonomy_classes["Spiral galaxy"]
    parent = taxonomy_classes["Galaxy"]

    created = add_classification_parent(
        child,
        parent,
        database_path=taxonomy_db
    )

    assert created is True


def test_duplicate_parent(taxonomy_db, taxonomy_classes):

    child = taxonomy_classes["Spiral galaxy"]
    parent = taxonomy_classes["Galaxy"]

    assert add_classification_parent(
        child,
        parent,
        database_path=taxonomy_db
    ) is True

    assert add_classification_parent(
        child,
        parent,
        database_path=taxonomy_db
    ) is False


def test_retrieve_parents(taxonomy_db, taxonomy_classes):

    child = taxonomy_classes["Spiral galaxy"]
    parent = taxonomy_classes["Galaxy"]

    add_classification_parent(
        child,
        parent,
        database_path=taxonomy_db
    )

    results = get_classification_parents(
        child,
        database_path=taxonomy_db
    )

    assert len(results) == 1
    assert results[0]["classification_id"] == parent


def test_retrieve_children(taxonomy_db, taxonomy_classes):

    parent = taxonomy_classes["Galaxy"]

    for name in ("Spiral galaxy", "Elliptical galaxy"):

        add_classification_parent(
            taxonomy_classes[name],
            parent,
            database_path=taxonomy_db
        )

    results = get_classification_children(
        parent,
        database_path=taxonomy_db
    )

    assert {
        row["classification_name"]
        for row in results
    } == {
        "Spiral galaxy",
        "Elliptical galaxy"
    }


def test_multiple_parents(taxonomy_db):

    definitions = [
        "Stellar remnant",
        "Compact object",
        "Neutron star"
    ]

    ids = {}

    for name in definitions:

        ids[name] = add_taxonomy_classification(
            name,
            "Stellar astrophysics",
            "physical_nature",
            database_path=taxonomy_db
        )

    child = ids["Neutron star"]

    for parent_name in (
        "Stellar remnant",
        "Compact object"
    ):

        add_classification_parent(
            child,
            ids[parent_name],
            database_path=taxonomy_db
        )

    results = get_classification_parents(
        child,
        database_path=taxonomy_db
    )

    assert {
        row["classification_name"]
        for row in results
    } == {
        "Stellar remnant",
        "Compact object"
    }


def test_no_parents(taxonomy_db, taxonomy_classes):

    assert get_classification_parents(
        taxonomy_classes["Galaxy"],
        database_path=taxonomy_db
    ) == []


def test_no_children(taxonomy_db, taxonomy_classes):

    assert get_classification_children(
        taxonomy_classes["Galaxy"],
        database_path=taxonomy_db
    ) == []


def test_self_parent_rejected(
    taxonomy_db,
    taxonomy_classes
):

    classification_id = taxonomy_classes["Galaxy"]

    with pytest.raises(ValueError):

        add_classification_parent(
            classification_id,
            classification_id,
            database_path=taxonomy_db
        )


def test_direct_cycle_rejected(
    taxonomy_db,
    taxonomy_classes
):

    galaxy = taxonomy_classes["Galaxy"]
    spiral = taxonomy_classes["Spiral galaxy"]

    add_classification_parent(
        spiral,
        galaxy,
        database_path=taxonomy_db
    )

    with pytest.raises(ValueError):

        add_classification_parent(
            galaxy,
            spiral,
            database_path=taxonomy_db
        )


def test_indirect_cycle_rejected(
    taxonomy_db,
    taxonomy_classes
):

    galaxy = taxonomy_classes["Galaxy"]
    spiral = taxonomy_classes["Spiral galaxy"]
    barred = taxonomy_classes["Barred spiral galaxy"]

    add_classification_parent(
        spiral,
        galaxy,
        database_path=taxonomy_db
    )

    add_classification_parent(
        barred,
        spiral,
        database_path=taxonomy_db
    )

    with pytest.raises(ValueError):

        add_classification_parent(
            galaxy,
            barred,
            database_path=taxonomy_db
        )


def test_cycle_rejection_preserves_existing_links(
    taxonomy_db,
    taxonomy_classes
):

    galaxy = taxonomy_classes["Galaxy"]
    spiral = taxonomy_classes["Spiral galaxy"]

    add_classification_parent(
        spiral,
        galaxy,
        database_path=taxonomy_db
    )

    with pytest.raises(ValueError):

        add_classification_parent(
            galaxy,
            spiral,
            database_path=taxonomy_db
        )

    parents = get_classification_parents(
        spiral,
        database_path=taxonomy_db
    )

    assert len(parents) == 1
    assert parents[0]["classification_id"] == galaxy


@pytest.mark.parametrize(
    "child,parent",
    [(999999, 1), (1, 999999)]
)
def test_unknown_hierarchy_endpoint(
    taxonomy_db,
    taxonomy_classes,
    child,
    parent
):

    with pytest.raises(ValueError):

        add_classification_parent(
            child,
            parent,
            database_path=taxonomy_db
        )


@pytest.mark.parametrize(
    "function",
    [
        get_classification_parents,
        get_classification_children
    ]
)
def test_unknown_classification_traversal(
    taxonomy_db,
    function
):

    with pytest.raises(ValueError):

        function(
            999999,
            database_path=taxonomy_db
        )


def test_database_rejects_cycle(
    taxonomy_db,
    taxonomy_classes
):

    galaxy = taxonomy_classes["Galaxy"]
    spiral = taxonomy_classes["Spiral galaxy"]

    add_classification_parent(
        spiral,
        galaxy,
        database_path=taxonomy_db
    )

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(taxonomy_db) as connection:

            connection.execute(
                """
                INSERT INTO classification_hierarchy (
                    parent_classification_id,
                    child_classification_id
                )
                VALUES (?, ?)
                """,
                (spiral, galaxy)
            )


def test_database_rejects_hierarchy_update(
    taxonomy_db,
    taxonomy_classes
):

    galaxy = taxonomy_classes["Galaxy"]
    spiral = taxonomy_classes["Spiral galaxy"]
    barred = taxonomy_classes["Barred spiral galaxy"]

    add_classification_parent(
        spiral,
        galaxy,
        database_path=taxonomy_db
    )

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(taxonomy_db) as connection:

            connection.execute(
                """
                UPDATE classification_hierarchy
                SET child_classification_id = ?
                WHERE parent_classification_id = ?
                """,
                (barred, galaxy)
            )


def test_database_rejects_invalid_dimension(taxonomy_db):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(taxonomy_db) as connection:

            connection.execute(
                """
                INSERT INTO classifications (
                    classification_name,
                    classification_group,
                    classification_dimension
                )
                VALUES (?, ?, ?)
                """,
                ("Galaxy", "Astronomy", "invalid")
            )
