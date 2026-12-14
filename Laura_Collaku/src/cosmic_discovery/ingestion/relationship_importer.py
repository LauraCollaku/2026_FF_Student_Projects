
"""Transactional ingestion of SIMBAD hierarchical associations."""

from ..database import get_connection

from ..archives.simbad import (
    DEFAULT_SIMBAD_SERVER,
    query_hierarchical_relationships
)

from .relationship_normalizer import (
    normalize_hierarchical_relationships
)


def write_hierarchical_links(connection, records):
    """Write normalized archive relationships."""

    cursor = connection.executemany(
        """
        INSERT INTO simbad_hierarchical_links (
            child_oid,
            child_name,
            child_type,
            parent_oid,
            parent_name,
            parent_type,
            membership_probability,
            link_bibcode,
            source_server
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT DO NOTHING
        """,
        [
            (
                record["child_oid"],
                record["child_name"],
                record["child_type"],
                record["parent_oid"],
                record["parent_name"],
                record["parent_type"],
                record["membership_probability"],
                record["link_bibcode"],
                record["source_server"]
            )
            for record in records
        ]
    )

    return cursor.rowcount


def import_hierarchical_relationships(
    records,
    source_server,
    database_path=None
):
    """Normalize and transactionally import archive relationships."""

    normalized = normalize_hierarchical_relationships(
        records,
        source_server
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        inserted_count = write_hierarchical_links(
            connection,
            normalized
        )

    return {
        "retrieved_count": len(records),
        "normalized_count": len(normalized),
        "inserted_count": inserted_count,
        "existing_count": (
            len(normalized) - inserted_count
        )
    }


def import_simbad_relationships(
    simbad_oid,
    direction="both",
    limit=100,
    server=DEFAULT_SIMBAD_SERVER,
    database_path=None
):
    """Retrieve and import SIMBAD hierarchical relationships."""

    records = query_hierarchical_relationships(
        simbad_oid=simbad_oid,
        direction=direction,
        limit=limit,
        server=server
    )

    return import_hierarchical_relationships(
        records,
        source_server=server,
        database_path=database_path
    )
