"""Tests for recursive scientific taxonomy traversal."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database
)

from src.cosmic_discovery.schema import (
    apply_migrations
)

from src.cosmic_discovery.taxonomy import (
    add_taxonomy_classification,
    add_classification_parent,
    get_classification_ancestors,
    get_classification_descendants,
    is_classification_descendant,
    get_classification_paths
)


@pytest.fixture
def hierarchy(tmp_path):

    db = tmp_path / "taxonomy.db"

    initialize_database(db)
    apply_migrations(db)

    names = [
        "Astronomical entity",
        "Stellar object",
        "Compact object",
        "Stellar remnant",
        "Neutron star",
        "White dwarf",
        "Galaxy"
    ]

    ids = {}

    for name in names:

        ids[name] = add_taxonomy_classification(
            name,
            "Astronomy",
            "physical_nature",
            database_path=db
        )

    links = [
        ("Stellar object", "Astronomical entity"),
        ("Compact object", "Astronomical entity"),
        ("Stellar remnant", "Stellar object"),
        ("Neutron star", "Stellar remnant"),
        ("Neutron star", "Compact object"),
        ("White dwarf", "Stellar remnant"),
        ("White dwarf", "Compact object"),
        ("Galaxy", "Astronomical entity")
    ]

    for child, parent in links:

        add_classification_parent(
            ids[child],
            ids[parent],
            database_path=db
        )

    return db, ids


def extract_names(rows):

    return [
        row["classification_name"]
        for row in rows
    ]


def extract_path_names(paths):

    return [
        extract_names(path)
        for path in paths
    ]


def test_recursive_ancestors(hierarchy):

    db, ids = hierarchy

    results = get_classification_ancestors(
        ids["Neutron star"],
        database_path=db
    )

    assert set(extract_names(results)) == {
        "Astronomical entity",
        "Stellar object",
        "Compact object",
        "Stellar remnant"
    }

    assert len(results) == 4


def test_recursive_descendants(hierarchy):

    db, ids = hierarchy

    results = get_classification_descendants(
        ids["Astronomical entity"],
        database_path=db
    )

    assert len(results) == 6

    assert set(extract_names(results)) == {
        "Stellar object",
        "Compact object",
        "Stellar remnant",
        "Neutron star",
        "White dwarf",
        "Galaxy"
    }


def test_root_has_no_ancestors(hierarchy):

    db, ids = hierarchy

    assert get_classification_ancestors(
        ids["Astronomical entity"],
        database_path=db
    ) == []


def test_leaf_has_no_descendants(hierarchy):

    db, ids = hierarchy

    assert get_classification_descendants(
        ids["Neutron star"],
        database_path=db
    ) == []


@pytest.mark.parametrize(
    "child,parent,expected",
    [
        ("Neutron star", "Stellar remnant", True),
        ("Neutron star", "Stellar object", True),
        ("Neutron star", "Compact object", True),
        ("Neutron star", "Astronomical entity", True),
        ("Neutron star", "Galaxy", False),
        ("Galaxy", "Stellar object", False),
        ("Neutron star", "White dwarf", False),
        ("Stellar object", "Neutron star", False),
        ("Neutron star", "Neutron star", False)
    ]
)
def test_descendant_relationship(
    hierarchy,
    child,
    parent,
    expected
):

    db, ids = hierarchy

    assert is_classification_descendant(
        ids[child],
        ids[parent],
        database_path=db
    ) is expected


def test_multiple_classification_paths(hierarchy):

    db, ids = hierarchy

    paths = get_classification_paths(
        ids["Neutron star"],
        database_path=db
    )

    assert extract_path_names(paths) == [
        [
            "Astronomical entity",
            "Compact object",
            "Neutron star"
        ],
        [
            "Astronomical entity",
            "Stellar object",
            "Stellar remnant",
            "Neutron star"
        ]
    ]


def test_single_classification_path(hierarchy):

    db, ids = hierarchy

    paths = get_classification_paths(
        ids["Galaxy"],
        database_path=db
    )

    assert extract_path_names(paths) == [
        [
            "Astronomical entity",
            "Galaxy"
        ]
    ]


def test_root_classification_path(hierarchy):

    db, ids = hierarchy

    paths = get_classification_paths(
        ids["Astronomical entity"],
        database_path=db
    )

    assert extract_path_names(paths) == [
        ["Astronomical entity"]
    ]


def test_path_limit_exceeded(hierarchy):

    db, ids = hierarchy

    with pytest.raises(
        ValueError,
        match="path count"
    ):

        get_classification_paths(
            ids["Neutron star"],
            database_path=db,
            max_paths=1
        )


def test_exact_path_limit(hierarchy):

    db, ids = hierarchy

    paths = get_classification_paths(
        ids["Neutron star"],
        database_path=db,
        max_paths=2
    )

    assert len(paths) == 2


def test_depth_limit_exceeded(hierarchy):

    db, ids = hierarchy

    with pytest.raises(
        ValueError,
        match="path depth"
    ):

        get_classification_paths(
            ids["Neutron star"],
            database_path=db,
            max_depth=3
        )


def test_exact_depth_limit(hierarchy):

    db, ids = hierarchy

    paths = get_classification_paths(
        ids["Neutron star"],
        database_path=db,
        max_depth=4
    )

    assert len(paths) == 2


@pytest.mark.parametrize(
    "value",
    [0, -1, True, None, "10", 1.5]
)
@pytest.mark.parametrize(
    "parameter",
    ["max_paths", "max_depth"]
)
def test_invalid_path_limits(
    hierarchy,
    value,
    parameter
):

    db, ids = hierarchy

    with pytest.raises(ValueError):

        get_classification_paths(
            ids["Neutron star"],
            database_path=db,
            **{parameter: value}
        )


@pytest.mark.parametrize(
    "function",
    [
        get_classification_ancestors,
        get_classification_descendants,
        get_classification_paths
    ]
)
def test_unknown_classification(hierarchy, function):

    db, ids = hierarchy

    with pytest.raises(ValueError):

        function(
            999999,
            database_path=db
        )


def test_unknown_descendant(hierarchy):

    db, ids = hierarchy

    with pytest.raises(ValueError):

        is_classification_descendant(
            999999,
            ids["Galaxy"],
            database_path=db
        )


def test_unknown_ancestor(hierarchy):

    db, ids = hierarchy

    with pytest.raises(ValueError):

        is_classification_descendant(
            ids["Galaxy"],
            999999,
            database_path=db
        )
