"""Interactive visualization of scientific knowledge graphs."""

from collections import Counter, defaultdict
from pathlib import Path
from html import escape

from pyvis.network import Network

from .knowledge_graph import (
    extract_knowledge_graph,
    extract_global_knowledge_graph,
    DEFAULT_MAX_NODES,
    DEFAULT_MAX_EDGES
)


def build_graph_summary(graph):
    """Build a visible summary of the extracted graph."""

    summary = (
        f"Entities: {graph['node_count']} | "
        f"Relationships: {graph['edge_count']}"
    )

    if graph.get("graph_scope") == "global":

        summary += " | Scope: Global"

    else:

        summary += (
            f" | Exploration depth: {graph['max_depth']}"
        )

    if graph["truncated"]:

        reasons = {
            "max_nodes": "maximum node count",
            "max_edges": "maximum relationship count"
        }

        readable_reasons = [
            reasons.get(reason, reason)
            for reason in graph["truncation_reasons"]
        ]

        summary += (
            " | WARNING: Graph truncated due to "
            + ", ".join(readable_reasons)
            + ". Additional connections may exist."
        )

    return summary


def render_knowledge_graph(graph, output_path):
    """Render a local or global scientific knowledge graph."""

    root_object_id = graph["root_object_id"]

    network = Network(
        height="850px",
        width="100%",
        bgcolor="#050816",
        font_color="#FFFFFF",
        directed=True,
        cdn_resources="in_line"
    )

    network.heading = (
        "Cosmic Connections | "
        + build_graph_summary(graph)
    )

    # ========================================================
    # ASTRONOMICAL ENTITIES
    # ========================================================

    for node in graph["nodes"]:

        object_id = node["object_id"]

        name = escape(node["canonical_name"])
        object_type = escape(node["object_type"])

        entity_kind = escape(
            node["entity_kind"]
            if node["entity_kind"] is not None
            else "Not resolved"
        )

        is_root = object_id == root_object_id

        ra = (
            "Unavailable"
            if node["ra_deg"] is None
            else f"{node['ra_deg']:.6f}°"
        )

        dec = (
            "Unavailable"
            if node["dec_deg"] is None
            else f"{node['dec_deg']:.6f}°"
        )

        tooltip = (
            f"Name: {name}<br>"
            f"Object ID: {object_id}<br>"
            f"Classification: {object_type}<br>"
            f"Entity kind: {entity_kind}<br>"
        )

        if "depth" in node:

            tooltip += (
                f"Graph depth: {node['depth']}<br>"
            )

        tooltip += (
            f"RA: {ra}<br>"
            f"Dec: {dec}"
        )

        network.add_node(
            object_id,
            label=node["canonical_name"],
            title=tooltip,
            color="#A78BFA" if is_root else "#60A5FA",
            size=35 if is_root else 25,
            shape="dot",
            borderWidth=2
        )

    # ========================================================
    # SCIENTIFIC RELATIONSHIPS
    # ========================================================

    status_colors = {
        "supported": "#34D399",
        "candidate": "#FBBF24",
        "unverified": "#94A3B8",
        "disputed": "#FB923C",
        "rejected": "#EF4444"
    }

    pair_counts = Counter(
        tuple(sorted((
            edge["subject_object_id"],
            edge["target_object_id"]
        )))
        for edge in graph["edges"]
    )

    pair_positions = defaultdict(int)

    for edge in graph["edges"]:

        status = edge["scientific_status"]

        subject = edge["subject_object_id"]
        target = edge["target_object_id"]

        relationship_name = edge[
            "relationship_name"
        ].replace("_", " ")

        inverse_name = edge[
            "inverse_name"
        ].replace("_", " ")

        notes = escape(edge["notes"] or "")

        tooltip = (
            f"Relationship: {escape(relationship_name)}<br>"
            f"Inverse: {escape(inverse_name)}<br>"
            f"Scientific status: {escape(status)}<br>"
            f"Notes: {notes}"
        )

        # Separate multiple relationships between
        # the same pair of astronomical entities.

        pair = tuple(sorted((subject, target)))

        position = pair_positions[pair]
        pair_positions[pair] += 1

        if pair_counts[pair] == 1:

            smooth = False

        else:

            offset = (
                position - (pair_counts[pair] - 1) / 2
            )

            if offset == 0:

                smooth = False

            else:

                clockwise = offset > 0

                if subject != pair[0]:

                    clockwise = not clockwise

                smooth = {
                    "enabled": True,
                    "type": (
                        "curvedCW"
                        if clockwise
                        else "curvedCCW"
                    ),
                    "roundness": min(
                        0.8,
                        0.3 * abs(offset)
                    )
                }

        network.add_edge(
            subject,
            target,
            id=edge["relationship_id"],
            label=relationship_name,
            title=tooltip,
            color=status_colors.get(
                status,
                "#94A3B8"
            ),
            width=2,
            smooth=smooth,
            arrows={
                "to": {
                    "enabled": not edge["is_symmetric"]
                }
            }
        )

    # ========================================================
    # NETWORK PHYSICS
    # ========================================================

    network.force_atlas_2based(
        gravity=-50,
        central_gravity=0.01,
        spring_length=200,
        spring_strength=0.08,
        damping=0.4
    )

    # ========================================================
    # HTML GENERATION
    # ========================================================

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    network.write_html(
        str(output_path),
        notebook=False,
        open_browser=False
    )

    return {
        "output_path": str(output_path.resolve()),
        "root_object_id": root_object_id,
        "max_depth": graph["max_depth"],
        "max_nodes": graph["max_nodes"],
        "max_edges": graph["max_edges"],
        "scientific_status": graph["scientific_status"],
        "node_count": graph["node_count"],
        "edge_count": graph["edge_count"],
        "truncated": graph["truncated"],
        "truncation_reasons": graph["truncation_reasons"]
    }


def visualize_knowledge_graph(
    root_object_id,
    max_depth=2,
    scientific_status="supported",
    output_path="results/cosmic_connections.html",
    database_path=None,
    *,
    max_nodes=DEFAULT_MAX_NODES,
    max_edges=DEFAULT_MAX_EDGES
):
    """Generate an interactive local scientific graph."""

    graph = extract_knowledge_graph(
        root_object_id=root_object_id,
        max_depth=max_depth,
        scientific_status=scientific_status,
        database_path=database_path,
        max_nodes=max_nodes,
        max_edges=max_edges
    )

    return render_knowledge_graph(
        graph,
        output_path
    )


def visualize_global_knowledge_graph(
    scientific_status="supported",
    output_path="results/cosmic_connections_global.html",
    database_path=None,
    *,
    max_nodes=DEFAULT_MAX_NODES,
    max_edges=DEFAULT_MAX_EDGES
):
    """Generate a unified interactive scientific graph."""

    graph = extract_global_knowledge_graph(
        scientific_status=scientific_status,
        database_path=database_path,
        max_nodes=max_nodes,
        max_edges=max_edges
    )

    result = render_knowledge_graph(
        graph,
        output_path
    )

    result["graph_scope"] = "global"

    return result
