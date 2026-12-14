"""Tests for interactive scientific graph visualization."""

from pathlib import Path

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

from src.cosmic_discovery.graph_visualization import (
    visualize_knowledge_graph
)


@pytest.fixture
def visualization_db(tmp_path):

    database_path = tmp_path / "visualization.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    initialize_relationship_types(
        database_path=database_path
    )

    return database_path


@pytest.fixture
def visualization_objects(visualization_db):

    first = add_object(
        "Test Galaxy",
        "Galaxy",
        database_path=visualization_db
    )

    second = add_object(
        "Test Galaxy Group",
        "Galaxy Group",
        database_path=visualization_db
    )

    return first, second


@pytest.fixture
def supported_relationship(
    visualization_db,
    visualization_objects
):

    first, second = visualization_objects

    relationship_id = add_object_relationship(
        first,
        "member_of",
        second,
        database_path=visualization_db
    )

    evidence_id = add_relationship_evidence(
        relationship_id=relationship_id,
        source_name="Synthetic test source",
        evidence_description="Synthetic test evidence.",
        evidence_role="supporting",
        database_path=visualization_db
    )

    assess_relationship(
        relationship_id=relationship_id,
        new_status="supported",
        assessment_reason="Synthetic test assessment.",
        assessed_by="pytest",
        evidence_ids=[evidence_id],
        database_path=visualization_db
    )

    return relationship_id


def test_html_file_creation(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    assert output.exists()
    assert output.is_file()
    assert output.stat().st_size > 0


def test_output_directory_creation(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    output = (
        tmp_path / "nested" / "results" / "graph.html"
    )

    visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    assert output.exists()


def test_returned_output_path(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    result = visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    assert Path(result["output_path"]) == output.resolve()


def test_isolated_node(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    result = visualize_knowledge_graph(
        root_object_id=first,
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["node_count"] == 1
    assert result["edge_count"] == 0
    assert result["root_object_id"] == first


def test_connected_graph(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    result = visualize_knowledge_graph(
        root_object_id=first,
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["node_count"] == 2
    assert result["edge_count"] == 1


def test_entity_names_in_html(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    content = output.read_text(encoding="utf-8")

    assert "Test Galaxy" in content
    assert "Test Galaxy Group" in content


def test_relationship_label_in_html(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    content = output.read_text(encoding="utf-8")

    assert "member of" in content
    assert "supported" in content


def test_depth_zero(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    result = visualize_knowledge_graph(
        root_object_id=first,
        max_depth=0,
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["node_count"] == 1
    assert result["edge_count"] == 0


def test_scientific_status_filter(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, second = visualization_objects

    add_object_relationship(
        first,
        "member_of",
        second,
        database_path=visualization_db
    )

    result = visualize_knowledge_graph(
        root_object_id=first,
        scientific_status="supported",
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["node_count"] == 1
    assert result["edge_count"] == 0


def test_unverified_relationship_visualization(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, second = visualization_objects

    add_object_relationship(
        first,
        "member_of",
        second,
        database_path=visualization_db
    )

    result = visualize_knowledge_graph(
        root_object_id=first,
        scientific_status="unverified",
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["node_count"] == 2
    assert result["edge_count"] == 1


@pytest.mark.parametrize(
    "root_object_id",
    [0, -1, True, None, "1", 1.5, 999999]
)
def test_invalid_root(
    tmp_path,
    visualization_db,
    root_object_id
):

    output = tmp_path / "graph.html"

    with pytest.raises(ValueError):

        visualize_knowledge_graph(
            root_object_id=root_object_id,
            output_path=output,
            database_path=visualization_db
        )

    assert not output.exists()


def test_invalid_depth(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    with pytest.raises(ValueError):

        visualize_knowledge_graph(
            root_object_id=first,
            max_depth=-1,
            output_path=tmp_path / "graph.html",
            database_path=visualization_db
        )


def test_invalid_scientific_status(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    with pytest.raises(ValueError):

        visualize_knowledge_graph(
            root_object_id=first,
            scientific_status="invalid",
            output_path=tmp_path / "graph.html",
            database_path=visualization_db
        )
def test_visualization_node_limit(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    result = visualize_knowledge_graph(
        root_object_id=first,
        max_nodes=1,
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["node_count"] == 1
    assert result["edge_count"] == 0
    assert result["truncated"] is True
    assert result["truncation_reasons"] == ["max_nodes"]


def test_visualization_edge_limit(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    result = visualize_knowledge_graph(
        root_object_id=first,
        max_edges=0,
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["node_count"] == 1
    assert result["edge_count"] == 0
    assert result["truncated"] is True
    assert result["truncation_reasons"] == ["max_edges"]


def test_visualization_combined_limits(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    result = visualize_knowledge_graph(
        root_object_id=first,
        max_nodes=1,
        max_edges=0,
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["truncated"] is True

    assert result["truncation_reasons"] == [
        "max_edges",
        "max_nodes"
    ]


def test_truncation_warning_in_html(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    visualize_knowledge_graph(
        root_object_id=first,
        max_nodes=1,
        output_path=output,
        database_path=visualization_db
    )

    content = output.read_text(encoding="utf-8")

    assert "WARNING: Graph truncated" in content
    assert "maximum node count" in content
    assert "Additional connections may exist" in content


def test_complete_graph_has_no_warning(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    result = visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    content = output.read_text(encoding="utf-8")

    assert result["truncated"] is False
    assert result["truncation_reasons"] == []
    assert "WARNING: Graph truncated" not in content


def test_visualization_limit_metadata(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    result = visualize_knowledge_graph(
        root_object_id=first,
        max_depth=3,
        max_nodes=50,
        max_edges=100,
        output_path=tmp_path / "graph.html",
        database_path=visualization_db
    )

    assert result["max_depth"] == 3
    assert result["max_nodes"] == 50
    assert result["max_edges"] == 100
    assert result["scientific_status"] == "supported"


@pytest.mark.parametrize(
    "parameter,value",
    [
        ("max_nodes", 0),
        ("max_nodes", -1),
        ("max_nodes", True),
        ("max_nodes", None),
        ("max_edges", -1),
        ("max_edges", False),
        ("max_edges", None)
    ]
)
def test_invalid_visualization_limits(
    tmp_path,
    visualization_db,
    visualization_objects,
    parameter,
    value
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    with pytest.raises(ValueError):

        visualize_knowledge_graph(
            root_object_id=first,
            output_path=output,
            database_path=visualization_db,
            **{parameter: value}
        )

    assert not output.exists()


def test_missing_coordinates_display(
    tmp_path,
    visualization_db,
    visualization_objects
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    content = output.read_text(encoding="utf-8")

    assert "RA: Unavailable" in content
    assert "Dec: Unavailable" in content


def test_graph_summary_in_html(
    tmp_path,
    visualization_db,
    visualization_objects,
    supported_relationship
):

    first, _ = visualization_objects

    output = tmp_path / "graph.html"

    visualize_knowledge_graph(
        root_object_id=first,
        output_path=output,
        database_path=visualization_db
    )

    content = output.read_text(encoding="utf-8")

    assert "Cosmic Connections" in content
    assert "Entities: 2" in content
    assert "Relationships: 1" in content
    assert "Exploration depth: 2" in content
