"""Tests for bounded scientific knowledge graph extraction."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.relationships import (
    initialize_relationship_types,
    add_object_relationship
)

from src.cosmic_discovery.knowledge_graph import (
    extract_knowledge_graph,
    validate_graph_limit
)


@pytest.fixture
def graph_db(tmp_path):

    database_path = tmp_path / "graph_limits.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    initialize_relationship_types(
        database_path=database_path
    )

    return database_path


@pytest.fixture
def graph_objects(graph_db):

    objects = {}

    for name in ("A", "B", "C", "D", "E", "F", "G"):

        objects[name] = add_object(
            name,
            "Galaxy",
            database_path=graph_db
        )

    return objects


@pytest.fixture
def branching_graph(graph_db, graph_objects):

    connections = [
        ("A", "B"),
        ("A", "C"),
        ("B", "D"),
        ("B", "E"),
        ("C", "F"),
        ("C", "G")
    ]

    for subject, target in connections:

        add_object_relationship(
            graph_objects[subject],
            "member_of",
            graph_objects[target],
            database_path=graph_db
        )

    return graph_objects


def extract(graph_db, root, **kwargs):

    return extract_knowledge_graph(
        root_object_id=root,
        max_depth=10,
        scientific_status=None,
        database_path=graph_db,
        **kwargs
    )


@pytest.mark.parametrize(
    "value",
    [1, 10, 250, 500, 1000]
)
def test_valid_graph_limit(value):

    assert validate_graph_limit(
        value,
        "test_limit"
    ) == value


@pytest.mark.parametrize(
    "value",
    [0, -1, -100, True, False, None, "10", 1.5]
)
def test_invalid_graph_limit(value):

    with pytest.raises(ValueError):

        validate_graph_limit(
            value,
            "test_limit"
        )


def test_zero_edge_limit_validation():

    assert validate_graph_limit(
        0,
        "max_edges",
        minimum=0
    ) == 0


@pytest.mark.parametrize(
    "limit",
    [1, 2, 3, 4, 5, 6, 7]
)
def test_maximum_nodes(
    graph_db,
    branching_graph,
    limit
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=limit
    )

    assert graph["node_count"] == limit
    assert graph["edge_count"] == limit - 1


@pytest.mark.parametrize(
    "limit",
    [0, 1, 2, 3, 4, 5, 6]
)
def test_maximum_edges(
    graph_db,
    branching_graph,
    limit
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_edges=limit
    )

    assert graph["edge_count"] == limit
    assert graph["node_count"] == limit + 1


def test_node_truncation(
    graph_db,
    branching_graph
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=3
    )

    assert graph["truncated"] is True

    assert graph["truncation_reasons"] == [
        "max_nodes"
    ]


def test_edge_truncation(
    graph_db,
    branching_graph
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_edges=2
    )

    assert graph["truncated"] is True

    assert graph["truncation_reasons"] == [
        "max_edges"
    ]


def test_combined_truncation(
    graph_db,
    branching_graph
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=3,
        max_edges=2
    )

    assert graph["truncated"] is True

    assert graph["truncation_reasons"] == [
        "max_edges",
        "max_nodes"
    ]


def test_exact_limits_not_truncated(
    graph_db,
    branching_graph
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=7,
        max_edges=6
    )

    assert graph["truncated"] is False
    assert graph["truncation_reasons"] == []


def test_isolated_node_not_truncated(
    graph_db,
    graph_objects
):

    graph = extract(
        graph_db,
        graph_objects["A"],
        max_nodes=1,
        max_edges=0
    )

    assert graph["node_count"] == 1
    assert graph["edge_count"] == 0
    assert graph["truncated"] is False


def test_zero_edges_preserves_root(
    graph_db,
    branching_graph
):

    root = branching_graph["A"]

    graph = extract(
        graph_db,
        root,
        max_edges=0
    )

    assert graph["node_count"] == 1
    assert graph["edge_count"] == 0
    assert graph["nodes"][0]["object_id"] == root
    assert graph["truncated"] is True


@pytest.mark.parametrize(
    "max_nodes,max_edges",
    [
        (1, 0),
        (2, 1),
        (3, 2),
        (4, 10),
        (10, 3),
        (7, 6)
    ]
)
def test_graph_integrity(
    graph_db,
    branching_graph,
    max_nodes,
    max_edges
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=max_nodes,
        max_edges=max_edges
    )

    node_ids = {
        node["object_id"]
        for node in graph["nodes"]
    }

    assert len(node_ids) == graph["node_count"]

    assert graph["node_count"] <= max_nodes
    assert graph["edge_count"] <= max_edges

    for edge in graph["edges"]:

        assert edge["subject_object_id"] in node_ids
        assert edge["target_object_id"] in node_ids


def test_deterministic_traversal(
    graph_db,
    branching_graph
):

    first = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=4,
        max_edges=3
    )

    second = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=4,
        max_edges=3
    )

    assert first == second


def test_breadth_first_priority(
    graph_db,
    branching_graph
):

    graph = extract(
        graph_db,
        branching_graph["A"],
        max_nodes=3
    )

    returned_ids = {
        node["object_id"]
        for node in graph["nodes"]
    }

    assert returned_ids == {
        branching_graph["A"],
        branching_graph["B"],
        branching_graph["C"]
    }


def test_edges_between_existing_nodes(
    graph_db,
    graph_objects
):

    for subject, target in (
        ("A", "B"),
        ("A", "C"),
        ("B", "C")
    ):

        add_object_relationship(
            graph_objects[subject],
            "member_of",
            graph_objects[target],
            database_path=graph_db
        )

    graph = extract(
        graph_db,
        graph_objects["A"],
        max_nodes=3,
        max_edges=3
    )

    assert graph["node_count"] == 3
    assert graph["edge_count"] == 3
    assert graph["truncated"] is False


@pytest.mark.parametrize(
    "value",
    [0, -1, True, False, None, "10", 1.5]
)
def test_invalid_max_nodes(
    graph_db,
    graph_objects,
    value
):

    with pytest.raises(ValueError):

        extract(
            graph_db,
            graph_objects["A"],
            max_nodes=value
        )


@pytest.mark.parametrize(
    "value",
    [-1, True, False, None, "10", 1.5]
)
def test_invalid_max_edges(
    graph_db,
    graph_objects,
    value
):

    with pytest.raises(ValueError):

        extract(
            graph_db,
            graph_objects["A"],
            max_edges=value
        )


def test_depth_boundary_not_size_truncation(
    graph_db,
    branching_graph
):

    graph = extract_knowledge_graph(
        root_object_id=branching_graph["A"],
        max_depth=0,
        max_nodes=1,
        max_edges=0,
        scientific_status=None,
        database_path=graph_db
    )

    assert graph["node_count"] == 1
    assert graph["edge_count"] == 0
    assert graph["truncated"] is False


def test_default_limits(
    graph_db,
    graph_objects
):

    graph = extract(
        graph_db,
        graph_objects["A"]
    )

    assert graph["max_nodes"] == 250
    assert graph["max_edges"] == 500
