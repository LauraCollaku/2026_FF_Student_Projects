
"""Normalization of archive-reported astronomical relationships."""

from .normalizer import (
    normalize_text,
    normalize_integer
)


def normalize_hierarchical_link(row, source_server):
    """Normalize one SIMBAD hierarchical relationship record."""

    source_server = normalize_text(source_server)

    if source_server is None:
        raise ValueError(
            "Source server is required."
        )

    child_oid = normalize_integer(row["child_oid"])
    parent_oid = normalize_integer(row["parent_oid"])

    if child_oid is None or child_oid <= 0:
        raise ValueError(
            "Child OID must be a positive integer."
        )

    if parent_oid is None or parent_oid <= 0:
        raise ValueError(
            "Parent OID must be a positive integer."
        )

    membership = normalize_integer(row["membership"])

    if membership is not None:

        if not 0 <= membership <= 100:
            raise ValueError(
                "Membership probability must be between 0 and 100."
            )

    return {
        "child_oid": child_oid,
        "child_name": normalize_text(
            row["child_name"]
        ),
        "child_type": normalize_text(
            row["child_type"]
        ),
        "parent_oid": parent_oid,
        "parent_name": normalize_text(
            row["parent_name"]
        ),
        "parent_type": normalize_text(
            row["parent_type"]
        ),
        "membership_probability": membership,
        "link_bibcode": normalize_text(
            row["link_bibcode"]
        ),
        "source_server": source_server
    }


def normalize_hierarchical_relationships(
    records,
    source_server
):
    """Normalize and deduplicate SIMBAD relationship records."""

    source_server = normalize_text(source_server)

    if source_server is None:
        raise ValueError(
            "Source server is required."
        )

    normalized_records = []
    seen = set()

    for row in records:

        record = normalize_hierarchical_link(
            row,
            source_server
        )

        identity = (
            record["child_oid"],
            record["parent_oid"],
            record["membership_probability"],
            record["link_bibcode"],
            record["source_server"]
        )

        if identity in seen:
            continue

        seen.add(identity)
        normalized_records.append(record)

    return normalized_records
