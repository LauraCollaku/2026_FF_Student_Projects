"""Scientific resolution of fundamental astronomical entity kinds."""

from src.cosmic_discovery.classification_selection import (
    get_ancestor_ids,
    get_supported_classifications
)


# Fundamental scientific concepts and their entity kinds.

ENTITY_KIND_ROOTS = {
    "Astronomical object": "object",
    "Astronomical system": "system",
    "Astronomical structure": "structure",
    "Astronomical event": "event",
    "Astrophysical phenomenon": "phenomenon"
}


ENTITY_KINDS = frozenset(
    ENTITY_KIND_ROOTS.values()
)


def get_entity_kind_root_ids(connection):
    """Retrieve the taxonomy IDs of fundamental entity concepts."""

    placeholders = ", ".join(
        "?" for _ in ENTITY_KIND_ROOTS
    )

    rows = connection.execute(
        f"""
        SELECT
            classification_id,
            classification_name

        FROM classifications

        WHERE classification_name IN ({placeholders})
        """,
        tuple(ENTITY_KIND_ROOTS)
    ).fetchall()

    return {
        row["classification_id"]:
            ENTITY_KIND_ROOTS[row["classification_name"]]

        for row in rows
    }


def get_classification_entity_kinds(
    connection,
    classification_id
):
    """Determine the fundamental kinds inherited by a classification."""

    root_ids = get_entity_kind_root_ids(
        connection
    )

    ancestor_ids = get_ancestor_ids(
        connection,
        classification_id
    )

    # Include the classification itself because it may
    # already be a fundamental entity concept.

    relevant_ids = ancestor_ids | {
        classification_id
    }

    return {
        root_ids[relevant_id]

        for relevant_id in relevant_ids

        if relevant_id in root_ids
    }


def resolve_entity_kind(connection, object_id):
    """Resolve an entity kind from supported scientific claims.

    Resolution does not modify the database.

    A unique fundamental kind produces a resolved result.

    Multiple fundamental kinds produce an ambiguous result.

    No fundamental kinds produce an unresolved result.
    """

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):

        raise ValueError(
            "Object ID must be a positive integer."
        )

    entity = connection.execute(
        """
        SELECT object_id

        FROM astronomical_objects

        WHERE object_id = ?
        """,
        (object_id,)
    ).fetchone()

    if entity is None:

        raise ValueError(
            f"Astronomical object {object_id} does not exist."
        )

    supported = get_supported_classifications(
        connection,
        object_id
    )

    candidate_kinds = set()

    for classification in supported:

        inherited_kinds = get_classification_entity_kinds(
            connection,
            classification["classification_id"]
        )

        candidate_kinds.update(
            inherited_kinds
        )

    candidates = sorted(candidate_kinds)

    if not candidates:

        return {
            "entity_kind": None,
            "resolution_status": "unresolved",
            "candidate_kinds": []
        }

    if len(candidates) == 1:

        return {
            "entity_kind": candidates[0],
            "resolution_status": "resolved",
            "candidate_kinds": candidates
        }

    return {
        "entity_kind": None,
        "resolution_status": "ambiguous",
        "candidate_kinds": candidates
    }
def backfill_entity_kinds(database_path=None):
    """Recalculate entity kinds for all existing entities atomically."""

    from src.cosmic_discovery.database import get_connection

    summary = {
        "total": 0,
        "resolved": 0,
        "unresolved": 0,
        "ambiguous": 0,
        "updated": 0
    }

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        columns = {
            row["name"]

            for row in connection.execute(
                "PRAGMA table_info(astronomical_objects)"
            )
        }

        if "entity_kind_status" not in columns:

            raise RuntimeError(
                "Entity-kind backfill requires migration 018."
            )

        roots = get_entity_kind_root_ids(connection)

        if set(roots.values()) != ENTITY_KINDS:

            raise RuntimeError(
                "Fundamental scientific taxonomy is incomplete."
            )

        entities = connection.execute(
            """
            SELECT
                object_id,
                entity_kind,
                entity_kind_status

            FROM astronomical_objects

            ORDER BY object_id
            """
        ).fetchall()

        for entity in entities:

            result = resolve_entity_kind(
                connection,
                entity["object_id"]
            )

            kind = result["entity_kind"]

            status = result["resolution_status"]

            summary["total"] += 1

            summary[status] += 1

            if (
                entity["entity_kind"] == kind
                and entity["entity_kind_status"] == status
            ):

                continue

            connection.execute(
                """
                UPDATE astronomical_objects

                SET
                    entity_kind = ?,
                    entity_kind_status = ?

                WHERE object_id = ?
                """,
                (
                    kind,
                    status,
                    entity["object_id"]
                )
            )

            summary["updated"] += 1

    return summary
