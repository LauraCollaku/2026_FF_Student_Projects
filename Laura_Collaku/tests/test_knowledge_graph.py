"""Automated tests for scientific knowledge graph extraction."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.relationships import (
    initialize_relationship_types,
    add_object_relationship,
    add_relationship_evidence,
    assess_relationship
)

from src.cosmic_discovery.knowledge_graph import (
    extract_knowledge_graph,
    validate_graph_depth
)


@pytest.fixture
def graph_db(tmp_path):

    database_path = tmp_path / "test_graph.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    initialize_relationship_types(
        database_path=database_path
    )

    return database_path


@pytest.fixture
def graph_objects(graph_db):

    objects = {}

    for name in ("A", "B", "C", "D", "E"):

        objects[name] = add_object(
            name,
            "Galaxy",
            database_path=graph_db
        )

    return objects


def create_edge(
    database_path,
    subject,
    target,
    supported=True
):

    relationship_id = add_object_relationship(
        subject,
        "member_of",
        target,
        database_path=database_path
    )

    if supported:

        evidence_id = add_relationship_evidence(
            relationship_id=relationship_id,
            source_name="Synthetic test source",
            evidence_description="Synthetic test evidence.",
            evidence_role="supporting",
            database_path=database_path
        )

        assess_relationship(
            relationship_id=relationship_id,
            new_status="supported",
            assessment_reason="Synthetic test assessment.",
            assessed_by="pytest",
            evidence_ids=[evidence_id],
            database_path=database_path
        )

    return relationship_id


@pytest.mark.parametrize(
    "depth",
    [0, 1, 2, 10, 100]
)
def test_valid_depth(depth):

    assert validate_graph_depth(depth) == depth


@pytest.mark.parametrize(
    "depth",
    [-1, -10, 1.5, "2", None, True, False]
)
def test_invalid_depth(depth):

    with pytest.raises(ValueError):

        validate_graph_depth(depth)


@pytest.mark.parametrize(
    "object_id",
    [0, -1, True, False, None, "1", 1.5]
)
def test_invalid_root(graph_db, object_id):

    with pytest.raises(ValueError):

        extract_knowledge_graph(
            object_id,
            database_path=graph_db
        )


def test_nonexistent_root(graph_db):

    with pytest.raises(ValueError):

        extract_knowledge_graph(
            999999,
            database_path=graph_db
        )


def test_isolated_node(graph_db, graph_objects):

    graph = extract_knowledge_graph(
        graph_objects["A"],
        database_path=graph_db
    )

    assert graph["node_count"] == 1
    assert graph["edge_count"] == 0
    assert graph["nodes"][0]["depth"] == 0


def test_depth_zero(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        max_depth=0,
        database_path=graph_db
    )

    assert graph["node_count"] == 1
    assert graph["edge_count"] == 0


def test_direct_relationship(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        database_path=graph_db
    )

    assert graph["node_count"] == 2
    assert graph["edge_count"] == 1


def test_reverse_exploration(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    graph = extract_knowledge_graph(
        graph_objects["B"],
        database_path=graph_db
    )

    edge = graph["edges"][0]

    assert graph["node_count"] == 2
    assert edge["subject_object_id"] == graph_objects["A"]
    assert edge["target_object_id"] == graph_objects["B"]
    assert edge["relationship_name"] == "member_of"
    assert edge["inverse_name"] == "has_member"


@pytest.mark.parametrize(
    "depth, expected_nodes, expected_edges",
    [
        (0, 1, 0),
        (1, 2, 1),
        (2, 3, 2),
        (3, 4, 3),
        (10, 4, 3)
    ]
)
def test_chain_depth(
    graph_db,
    graph_objects,
    depth,
    expected_nodes,
    expected_edges
):

    for subject, target in (
        ("A", "B"),
        ("B", "C"),
        ("C", "D")
    ):

        create_edge(
            graph_db,
            graph_objects[subject],
            graph_objects[target]
        )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        max_depth=depth,
        database_path=graph_db
    )

    assert graph["node_count"] == expected_nodes
    assert graph["edge_count"] == expected_edges


def test_circular_relationships(graph_db, graph_objects):

    for subject, target in (
        ("A", "B"),
        ("B", "C"),
        ("C", "A")
    ):

        create_edge(
            graph_db,
            graph_objects[subject],
            graph_objects[target]
        )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        max_depth=100,
        database_path=graph_db
    )

    assert graph["node_count"] == 3
    assert graph["edge_count"] == 3

    node_ids = [
        node["object_id"]
        for node in graph["nodes"]
    ]

    edge_ids = [
        edge["relationship_id"]
        for edge in graph["edges"]
    ]

    assert len(node_ids) == len(set(node_ids))
    assert len(edge_ids) == len(set(edge_ids))


def test_shortest_graph_distance(graph_db, graph_objects):

    for subject, target in (
        ("A", "B"),
        ("B", "C"),
        ("C", "D"),
        ("A", "D")
    ):

        create_edge(
            graph_db,
            graph_objects[subject],
            graph_objects[target]
        )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        max_depth=5,
        database_path=graph_db
    )

    depths = {
        node["object_id"]: node["depth"]
        for node in graph["nodes"]
    }

    assert depths[graph_objects["A"]] == 0
    assert depths[graph_objects["B"]] == 1
    assert depths[graph_objects["C"]] == 2
    assert depths[graph_objects["D"]] == 1


def test_supported_filter(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"],
        supported=True
    )

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["C"],
        supported=False
    )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        database_path=graph_db
    )

    assert graph["node_count"] == 2
    assert graph["edge_count"] == 1
    assert graph["edges"][0]["scientific_status"] == "supported"


def test_unverified_filter(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"],
        supported=False
    )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        scientific_status="unverified",
        database_path=graph_db
    )

    assert graph["node_count"] == 2
    assert graph["edge_count"] == 1
    assert graph["edges"][0]["scientific_status"] == "unverified"


def test_all_statuses(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"],
        supported=True
    )

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["C"],
        supported=False
    )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        scientific_status=None,
        database_path=graph_db
    )

    assert graph["node_count"] == 3
    assert graph["edge_count"] == 2


def test_invalid_status(graph_db, graph_objects):

    with pytest.raises(ValueError):

        extract_knowledge_graph(
            graph_objects["A"],
            scientific_status="invalid",
            database_path=graph_db
        )


def test_missing_coordinates(graph_db, graph_objects):

    graph = extract_knowledge_graph(
        graph_objects["A"],
        database_path=graph_db
    )

    node = graph["nodes"][0]

    assert node["ra_deg"] is None
    assert node["dec_deg"] is None


def test_disconnected_entities(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    create_edge(
        graph_db,
        graph_objects["C"],
        graph_objects["D"]
    )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        max_depth=100,
        database_path=graph_db
    )

    assert graph["node_count"] == 2
    assert graph["edge_count"] == 1


def test_boundary_edges(graph_db, graph_objects):

    for subject, target in (
        ("A", "B"),
        ("A", "C"),
        ("B", "C")
    ):

        create_edge(
            graph_db,
            graph_objects[subject],
            graph_objects[target]
        )

    graph = extract_knowledge_graph(
        graph_objects["A"],
        max_depth=1,
        database_path=graph_db
    )

    assert graph["node_count"] == 3
    assert graph["edge_count"] == 2
