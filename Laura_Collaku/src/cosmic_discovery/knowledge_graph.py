"""Scientific knowledge graph extraction."""

from collections import deque

from .database import get_connection

from .relationships import (
    validate_object_id,
    validate_scientific_status
)


DEFAULT_MAX_NODES = 250
DEFAULT_MAX_EDGES = 500


def validate_graph_depth(max_depth):
    """Validate the maximum graph exploration depth."""

    if (
        isinstance(max_depth, bool)
        or not isinstance(max_depth, int)
        or max_depth < 0
    ):
        raise ValueError(
            "Graph depth must be a non-negative integer."
        )

    return max_depth


def validate_graph_limit(value, parameter_name, minimum=1):
    """Validate a configurable graph size limit."""

    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value < minimum
    ):
        raise ValueError(
            f"{parameter_name} must be an integer "
            f"greater than or equal to {minimum}."
        )

    return value


def get_graph_node(connection, object_id):
    """Retrieve an astronomical graph node."""

    row = connection.execute(
        """
        SELECT
            object_id,
            canonical_name,
            object_type,
            entity_kind,
            ra_deg,
            dec_deg
        FROM astronomical_objects
        WHERE object_id = ?
        """,
        (object_id,)
    ).fetchone()

    if row is None:
        raise ValueError(
            f"Astronomical object {object_id} does not exist."
        )

    return dict(row)


def get_graph_edges(
    connection,
    object_id,
    scientific_status
):
    """Iterate over scientific relationships in a stable order."""

    cursor = connection.execute(
        """
        SELECT
            r.relationship_id,
            r.subject_object_id,
            r.target_object_id,
            t.name AS relationship_name,
            t.inverse_name,
            t.is_symmetric,
            r.scientific_status,
            r.notes

        FROM object_relationships AS r

        JOIN relationship_types AS t
            ON r.relationship_type_id =
               t.relationship_type_id

        WHERE (
            r.subject_object_id = ?
            OR r.target_object_id = ?
        )

        AND (
            ? IS NULL
            OR r.scientific_status = ?
        )

        ORDER BY r.relationship_id
        """,
        (
            object_id,
            object_id,
            scientific_status,
            scientific_status
        )
    )

    for row in cursor:

        edge = dict(row)

        edge["is_symmetric"] = bool(
            edge["is_symmetric"]
        )

        yield edge


def extract_knowledge_graph(
    root_object_id,
    max_depth=1,
    scientific_status="supported",
    database_path=None,
    *,
    max_nodes=DEFAULT_MAX_NODES,
    max_edges=DEFAULT_MAX_EDGES
):
    """Extract a bounded scientific knowledge graph."""

    validate_object_id(root_object_id)

    max_depth = validate_graph_depth(
        max_depth
    )

    max_nodes = validate_graph_limit(
        max_nodes,
        "max_nodes",
        minimum=1
    )

    max_edges = validate_graph_limit(
        max_edges,
        "max_edges",
        minimum=0
    )

    if scientific_status is not None:

        validate_scientific_status(
            scientific_status
        )

    nodes = {}
    edges = {}

    visited = {root_object_id}

    truncation_reasons = set()

    queue = deque([
        (root_object_id, 0)
    ])

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        while queue:

            object_id, depth = queue.popleft()

            node = get_graph_node(
                connection,
                object_id
            )

            node["depth"] = depth

            nodes[object_id] = node

            if depth >= max_depth:
                continue

            connected_edges = get_graph_edges(
                connection,
                object_id,
                scientific_status
            )

            for edge in connected_edges:

                relationship_id = edge[
                    "relationship_id"
                ]

                if relationship_id in edges:
                    continue

                if edge["subject_object_id"] == object_id:

                    neighbour_id = edge[
                        "target_object_id"
                    ]

                else:

                    neighbour_id = edge[
                        "subject_object_id"
                    ]

                is_new_node = neighbour_id not in visited

                node_limit_reached = (
                    is_new_node
                    and len(visited) >= max_nodes
                )

                edge_limit_reached = (
                    len(edges) >= max_edges
                )

                if node_limit_reached:

                    truncation_reasons.add(
                        "max_nodes"
                    )

                if edge_limit_reached:

                    truncation_reasons.add(
                        "max_edges"
                    )

                if node_limit_reached or edge_limit_reached:
                    continue

                edges[relationship_id] = edge

                if is_new_node:

                    visited.add(neighbour_id)

                    queue.append(
                        (neighbour_id, depth + 1)
                    )

    return {
        "root_object_id": root_object_id,
        "max_depth": max_depth,
        "max_nodes": max_nodes,
        "max_edges": max_edges,
        "scientific_status": scientific_status,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "truncated": bool(truncation_reasons),
        "truncation_reasons": sorted(
            truncation_reasons
        ),
        "nodes": list(nodes.values()),
        "edges": list(edges.values())
    }
def extract_global_knowledge_graph(
    scientific_status="supported",
    database_path=None,
    *,
    max_nodes=DEFAULT_MAX_NODES,
    max_edges=DEFAULT_MAX_EDGES
):
    """Extract a bounded global scientific knowledge graph.

    Unlike local graph extraction, this function does not
    require a root object and includes disconnected entities.
    """

    max_nodes = validate_graph_limit(
        max_nodes,
        "max_nodes",
        minimum=1
    )

    max_edges = validate_graph_limit(
        max_edges,
        "max_edges",
        minimum=0
    )

    if scientific_status is not None:

        validate_scientific_status(
            scientific_status
        )

    truncation_reasons = set()

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        # Retrieve astronomical entities in stable order.
        # One additional row detects node truncation.

        node_rows = connection.execute(
            """
            SELECT
                object_id,
                canonical_name,
                object_type,
                entity_kind,
                ra_deg,
                dec_deg
            FROM astronomical_objects
            ORDER BY object_id
            LIMIT ?
            """,
            (max_nodes + 1,)
        ).fetchall()

        if len(node_rows) > max_nodes:

            truncation_reasons.add("max_nodes")

        nodes = [
            dict(row)
            for row in node_rows[:max_nodes]
        ]

        # Retrieve relationships whose endpoints
        # are both included in the selected nodes.

        edge_rows = connection.execute(
            """
            WITH selected_nodes AS (
                SELECT object_id
                FROM astronomical_objects
                ORDER BY object_id
                LIMIT ?
            )

            SELECT
                r.relationship_id,
                r.subject_object_id,
                r.target_object_id,
                t.name AS relationship_name,
                t.inverse_name,
                t.is_symmetric,
                r.scientific_status,
                r.notes

            FROM object_relationships AS r

            JOIN relationship_types AS t
                ON r.relationship_type_id =
                   t.relationship_type_id

            JOIN selected_nodes AS subject
                ON r.subject_object_id =
                   subject.object_id

            JOIN selected_nodes AS target
                ON r.target_object_id =
                   target.object_id

            WHERE (
                ? IS NULL
                OR r.scientific_status = ?
            )

            ORDER BY r.relationship_id

            LIMIT ?
            """,
            (
                max_nodes,
                scientific_status,
                scientific_status,
                max_edges + 1
            )
        ).fetchall()

        if len(edge_rows) > max_edges:

            truncation_reasons.add("max_edges")

        edges = []

        for row in edge_rows[:max_edges]:

            edge = dict(row)

            edge["is_symmetric"] = bool(
                edge["is_symmetric"]
            )

            edges.append(edge)

    return {
        "graph_scope": "global",
        "root_object_id": None,
        "max_depth": None,
        "max_nodes": max_nodes,
        "max_edges": max_edges,
        "scientific_status": scientific_status,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "truncated": bool(truncation_reasons),
        "truncation_reasons": sorted(
            truncation_reasons
        ),
        "nodes": nodes,
        "edges": edges
    }
