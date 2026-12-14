"""Automated tests for global scientific knowledge graph extraction."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.relationships import (
    initialize_relationship_types,
    add_object_relationship,
    add_relationship_evidence,
    assess_relationship
)

from src.cosmic_discovery.knowledge_graph import (
    extract_global_knowledge_graph
)


# ============================================================
# DATABASE FIXTURES
# ============================================================


@pytest.fixture
def graph_db(tmp_path):

    database_path = tmp_path / "test_global_graph.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    initialize_relationship_types(
        database_path=database_path
    )

    return database_path


@pytest.fixture
def graph_objects(graph_db):

    return {
        name: add_object(
            name,
            "Galaxy",
            database_path=graph_db
        )
        for name in ("A", "B", "C", "D", "E")
    }


# ============================================================
# HELPER FUNCTIONS
# ============================================================


def create_edge(
    database_path,
    subject,
    target,
    relationship_name="member_of",
    supported=True
):

    relationship_id = add_object_relationship(
        subject,
        relationship_name,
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


def extract(database_path, **kwargs):

    return extract_global_knowledge_graph(
        database_path=database_path,
        **kwargs
    )


# ============================================================
# BASIC EXTRACTION
# ============================================================


def test_empty_database(graph_db):

    graph = extract(graph_db)

    assert graph["graph_scope"] == "global"
    assert graph["root_object_id"] is None
    assert graph["max_depth"] is None
    assert graph["node_count"] == 0
    assert graph["edge_count"] == 0
    assert graph["nodes"] == []
    assert graph["edges"] == []
    assert graph["truncated"] is False


def test_single_entity(graph_db):

    object_id = add_object(
        "Isolated galaxy",
        "Galaxy",
        database_path=graph_db
    )

    graph = extract(graph_db)

    assert graph["node_count"] == 1
    assert graph["edge_count"] == 0
    assert graph["nodes"][0]["object_id"] == object_id


def test_all_isolated_entities(graph_db, graph_objects):

    graph = extract(graph_db)

    assert graph["node_count"] == 5
    assert graph["edge_count"] == 0
    assert graph["truncated"] is False


def test_disconnected_networks(graph_db, graph_objects):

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

    graph = extract(graph_db)

    assert graph["node_count"] == 5
    assert graph["edge_count"] == 2

    assert {
        node["object_id"]
        for node in graph["nodes"]
    } == set(graph_objects.values())


# ============================================================
# SCIENTIFIC RELATIONSHIPS
# ============================================================


def test_multiple_relationships(graph_db, graph_objects):

    for relationship_name in (
        "member_of",
        "gravitationally_bound_to"
    ):

        create_edge(
            graph_db,
            graph_objects["A"],
            graph_objects["B"],
            relationship_name=relationship_name
        )

    graph = extract(graph_db)

    assert graph["edge_count"] == 2

    assert {
        edge["relationship_name"]
        for edge in graph["edges"]
    } == {
        "member_of",
        "gravitationally_bound_to"
    }


def test_directional_relationship(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["B"],
        graph_objects["A"]
    )

    edge = extract(graph_db)["edges"][0]

    assert edge["subject_object_id"] == graph_objects["B"]
    assert edge["target_object_id"] == graph_objects["A"]
    assert edge["relationship_name"] == "member_of"
    assert edge["inverse_name"] == "has_member"
    assert edge["is_symmetric"] is False


def test_symmetric_relationship(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"],
        relationship_name="gravitationally_bound_to"
    )

    edge = extract(graph_db)["edges"][0]

    assert edge["is_symmetric"] is True

    assert {
        edge["subject_object_id"],
        edge["target_object_id"]
    } == {
        graph_objects["A"],
        graph_objects["B"]
    }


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

    graph = extract(graph_db)

    assert graph["node_count"] == 5
    assert graph["edge_count"] == 3

    edge_ids = [
        edge["relationship_id"]
        for edge in graph["edges"]
    ]

    assert len(edge_ids) == len(set(edge_ids))


# ============================================================
# SCIENTIFIC STATUS FILTERING
# ============================================================


@pytest.mark.parametrize(
    "status, expected_edges",
    [
        ("supported", 1),
        ("unverified", 1),
        ("candidate", 0),
        ("disputed", 0),
        ("rejected", 0),
        (None, 2)
    ]
)
def test_status_filter(
    graph_db,
    graph_objects,
    status,
    expected_edges
):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    create_edge(
        graph_db,
        graph_objects["C"],
        graph_objects["D"],
        supported=False
    )

    graph = extract(
        graph_db,
        scientific_status=status
    )

    assert graph["node_count"] == 5
    assert graph["edge_count"] == expected_edges

    if status is not None:

        assert all(
            edge["scientific_status"] == status
            for edge in graph["edges"]
        )


def test_default_supported_filter(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"],
        supported=False
    )

    graph = extract(graph_db)

    assert graph["scientific_status"] == "supported"
    assert graph["edge_count"] == 0
    assert graph["node_count"] == 5


# ============================================================
# GRAPH SIZE LIMITS
# ============================================================


def test_node_limit(graph_db, graph_objects):

    graph = extract(
        graph_db,
        max_nodes=2
    )

    assert graph["node_count"] == 2
    assert graph["truncated"] is True
    assert graph["truncation_reasons"] == ["max_nodes"]


def test_edge_limit(graph_db, graph_objects):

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

    graph = extract(
        graph_db,
        max_edges=1
    )

    assert graph["node_count"] == 5
    assert graph["edge_count"] == 1
    assert graph["truncated"] is True
    assert graph["truncation_reasons"] == ["max_edges"]


def test_zero_edge_limit(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    graph = extract(
        graph_db,
        max_edges=0
    )

    assert graph["node_count"] == 5
    assert graph["edge_count"] == 0
    assert graph["truncated"] is True
    assert graph["truncation_reasons"] == ["max_edges"]


def test_zero_edge_limit_without_edges(
    graph_db,
    graph_objects
):

    graph = extract(
        graph_db,
        max_edges=0
    )

    assert graph["edge_count"] == 0
    assert graph["truncated"] is False


def test_exact_limits(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    graph = extract(
        graph_db,
        max_nodes=5,
        max_edges=1
    )

    assert graph["node_count"] == 5
    assert graph["edge_count"] == 1
    assert graph["truncated"] is False


def test_combined_limits(graph_db, graph_objects):

    for subject, target in (
        ("A", "B"),
        ("B", "C")
    ):

        create_edge(
            graph_db,
            graph_objects[subject],
            graph_objects[target]
        )

    graph = extract(
        graph_db,
        max_nodes=3,
        max_edges=1
    )

    assert graph["node_count"] == 3
    assert graph["edge_count"] == 1

    assert graph["truncation_reasons"] == [
        "max_edges",
        "max_nodes"
    ]


def test_no_dangling_edges(graph_db, graph_objects):

    for subject, target in (
        ("A", "B"),
        ("A", "E"),
        ("C", "D")
    ):

        create_edge(
            graph_db,
            graph_objects[subject],
            graph_objects[target]
        )

    graph = extract(
        graph_db,
        max_nodes=2
    )

    node_ids = {
        node["object_id"]
        for node in graph["nodes"]
    }

    assert graph["edge_count"] == 1

    for edge in graph["edges"]:

        assert edge["subject_object_id"] in node_ids
        assert edge["target_object_id"] in node_ids


# ============================================================
# INPUT VALIDATION
# ============================================================


@pytest.mark.parametrize(
    "value",
    [0, -1, True, False, None, "5", 1.5]
)
def test_invalid_node_limit(graph_db, value):

    with pytest.raises(ValueError):

        extract(
            graph_db,
            max_nodes=value
        )


@pytest.mark.parametrize(
    "value",
    [-1, True, False, None, "5", 1.5]
)
def test_invalid_edge_limit(graph_db, value):

    with pytest.raises(ValueError):

        extract(
            graph_db,
            max_edges=value
        )


def test_invalid_status(graph_db):

    with pytest.raises(ValueError):

        extract(
            graph_db,
            scientific_status="invalid"
        )


# ============================================================
# NODE METADATA AND DETERMINISM
# ============================================================


def test_node_metadata(graph_db):

    object_id = add_object(
        "Synthetic galaxy",
        "Galaxy",
        ra_deg=120.5,
        dec_deg=-25.3,
        database_path=graph_db
    )

    node = extract(graph_db)["nodes"][0]

    assert node["object_id"] == object_id
    assert node["canonical_name"] == "Synthetic galaxy"
    assert node["object_type"] == "Galaxy"
    assert node["ra_deg"] == 120.5
    assert node["dec_deg"] == -25.3
    assert "entity_kind" in node


def test_missing_coordinates(graph_db, graph_objects):

    graph = extract(graph_db)

    for node in graph["nodes"]:

        assert node["ra_deg"] is None
        assert node["dec_deg"] is None


def test_deterministic_ordering(graph_db, graph_objects):

    for subject, target in (
        ("D", "E"),
        ("A", "C"),
        ("B", "D")
    ):

        create_edge(
            graph_db,
            graph_objects[subject],
            graph_objects[target]
        )

    first = extract(graph_db)
    second = extract(graph_db)

    assert first == second

    node_ids = [
        node["object_id"]
        for node in first["nodes"]
    ]

    edge_ids = [
        edge["relationship_id"]
        for edge in first["edges"]
    ]

    assert node_ids == sorted(node_ids)
    assert edge_ids == sorted(edge_ids)


# ============================================================
# AUTOMATIC GRAPH EXPANSION
# ============================================================


def test_automatic_entity_expansion(graph_db):

    before = extract(graph_db)

    object_id = add_object(
        "New astronomical entity",
        "Galaxy",
        database_path=graph_db
    )

    after = extract(graph_db)

    assert before["node_count"] == 0
    assert after["node_count"] == 1
    assert after["nodes"][0]["object_id"] == object_id


def test_automatic_relationship_expansion(
    graph_db,
    graph_objects
):

    before = extract(graph_db)

    relationship_id = create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    after = extract(graph_db)

    assert before["edge_count"] == 0
    assert after["edge_count"] == 1

    assert (
        after["edges"][0]["relationship_id"]
        == relationship_id
    )


def test_automatic_status_update(graph_db, graph_objects):

    relationship_id = create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"],
        supported=False
    )

    before = extract(graph_db)

    evidence_id = add_relationship_evidence(
        relationship_id=relationship_id,
        source_name="Synthetic test source",
        evidence_description="New supporting evidence.",
        evidence_role="supporting",
        database_path=graph_db
    )

    assess_relationship(
        relationship_id=relationship_id,
        new_status="supported",
        assessment_reason="Synthetic scientific review.",
        assessed_by="pytest",
        evidence_ids=[evidence_id],
        database_path=graph_db
    )

    after = extract(graph_db)

    assert before["edge_count"] == 0
    assert after["edge_count"] == 1


# ============================================================
# DATABASE PRESERVATION
# ============================================================


def test_database_preservation(graph_db, graph_objects):

    create_edge(
        graph_db,
        graph_objects["A"],
        graph_objects["B"]
    )

    with get_connection(graph_db) as connection:

        before = list(connection.iterdump())

    extract(graph_db)
    extract(graph_db, max_nodes=1)
    extract(graph_db, max_edges=0)
    extract(graph_db, scientific_status=None)

    with get_connection(graph_db) as connection:

        after = list(connection.iterdump())

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert before == after
