
"""Transactional ingestion of astronomical archive records."""

from ..database import get_connection
from ..coordinate_policy import should_synchronize_coordinates

from ..archives.simbad import retrieve_astronomical_record

from .normalizer import normalize_astronomical_record


def resolve_internal_identity(connection, record):
    """Resolve or create an internal astronomical identity."""

    simbad_oid = record["simbad_oid"]

    existing = connection.execute(
        """
        SELECT object_id
        FROM simbad_objects
        WHERE simbad_oid = ?
        """,
        (simbad_oid,)
    ).fetchone()

    if existing is not None:

        return existing["object_id"], False

    coordinates = record["coordinates"]

    name_collision = connection.execute(
        """
        SELECT object_id
        FROM astronomical_objects
        WHERE canonical_name = ?
        """,
        (record["main_id"],)
    ).fetchone()

    if name_collision is not None:

        raise ValueError(
            "An internal object with this name already exists "
            "without a matching SIMBAD identity."
        )

    cursor = connection.execute(
        """
        INSERT INTO astronomical_objects (
            canonical_name,
            object_type,
            ra_deg,
            dec_deg
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            record["main_id"],
            "Unclassified",
            coordinates["ra_deg"],
            coordinates["dec_deg"]
        )
    )

    return cursor.lastrowid, True


def write_simbad_identity(connection, object_id, record):
    """Store the archive identity within an existing transaction."""

    connection.execute(
        """
        INSERT INTO simbad_objects (
            simbad_oid,
            object_id,
            main_id,
            primary_type,
            source_server
        )
        VALUES (?, ?, ?, ?, ?)

        ON CONFLICT(simbad_oid) DO UPDATE SET

            main_id = excluded.main_id,
            primary_type = excluded.primary_type,
            source_server = excluded.source_server,
            retrieved_at = CURRENT_TIMESTAMP
        """,
        (
            record["simbad_oid"],
            object_id,
            record["main_id"],
            record["primary_type"],
            record["source_server"]
        )
    )

def write_astrometry(connection, record):
    """Store the latest SIMBAD astrometric solution."""

    coordinates = record["coordinates"]

    connection.execute(
        """
        INSERT INTO simbad_astrometry (
            simbad_oid,
            ra_deg,
            dec_deg,
            error_major_mas,
            error_minor_mas,
            error_angle_deg,
            wavelength,
            bibcode
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(simbad_oid) DO UPDATE SET

            ra_deg = excluded.ra_deg,
            dec_deg = excluded.dec_deg,
            error_major_mas = excluded.error_major_mas,
            error_minor_mas = excluded.error_minor_mas,
            error_angle_deg = excluded.error_angle_deg,
            wavelength = excluded.wavelength,
            bibcode = excluded.bibcode,
            retrieved_at = CURRENT_TIMESTAMP
        """,
        (
            record["simbad_oid"],
            coordinates["ra_deg"],
            coordinates["dec_deg"],
            coordinates["error_major_mas"],
            coordinates["error_minor_mas"],
            coordinates["error_angle_deg"],
            coordinates["wavelength"],
            coordinates["bibcode"]
        )
    )

def write_identifiers(connection, record):
    """Store identifiers reported by SIMBAD."""

    connection.executemany(
        """
        INSERT INTO simbad_identifiers (
            simbad_oid,
            identifier
        )
        VALUES (?, ?)

        ON CONFLICT(simbad_oid, identifier) DO UPDATE SET

            retrieved_at = CURRENT_TIMESTAMP
        """,
        [
            (record["simbad_oid"], identifier)
            for identifier in record["identifiers"]
        ]
    )

def write_associated_classifications(connection, record):
    """Preserve associated SIMBAD classification codes."""

    connection.executemany(
        """
        INSERT INTO simbad_associated_classifications (
            simbad_oid,
            otype
        )
        VALUES (?, ?)

        ON CONFLICT(simbad_oid, otype) DO UPDATE SET

            retrieved_at = CURRENT_TIMESTAMP
        """,
        [
            (record["simbad_oid"], code)
            for code in record["classifications"]
        ]
    )

def write_provenance(connection, record):
    """Store classification provenance within the transaction."""

    prepared_records = []

    for row in record["provenance"]:

        if row["oid"] != record["simbad_oid"]:
            raise ValueError(
                "Inconsistent provenance identity."
            )

        prepared_records.append((
            record["simbad_oid"],
            row["reported_type"],
            row["bibcode"],
            row["comments"]
        ))

    connection.executemany(
        """
        INSERT INTO simbad_classification_provenance (
            simbad_oid,
            reported_type,
            bibcode,
            comments
        )
        VALUES (?, ?, ?, ?)

        ON CONFLICT DO NOTHING
        """,
        prepared_records
    )

def import_astronomical_record(raw_record, database_path=None):
    """Normalize and atomically import an astronomical record."""

    record = normalize_astronomical_record(raw_record)

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        object_id, created = resolve_internal_identity(
            connection, record
        )

        write_simbad_identity(
            connection, object_id, record
        )

        write_astrometry(connection, record)

        write_identifiers(connection, record)

        write_associated_classifications(
            connection, record
        )

        write_provenance(connection, record)

        if should_synchronize_coordinates(
            connection,
            object_id
        ):

            coordinates = record["coordinates"]

            connection.execute(
                """
                UPDATE astronomical_objects
                SET ra_deg = ?,
                    dec_deg = ?
                WHERE object_id = ?
                """,
                (
                    coordinates["ra_deg"],
                    coordinates["dec_deg"],
                    object_id
                )
            )

    return {
        "object_id": object_id,
        "simbad_oid": record["simbad_oid"],
        "main_id": record["main_id"],
        "created": created,
        "identifier_count": len(record["identifiers"]),
        "classification_count": len(
            record["classifications"]
        ),
        "provenance_count": len(record["provenance"])
    }

def import_simbad_object(identifier, database_path=None):
    """Retrieve, normalize and import an object from SIMBAD."""

    raw_record = retrieve_astronomical_record(identifier)

    if raw_record is None:
        return None

    return import_astronomical_record(
        raw_record,
        database_path
    )

def import_simbad_object_by_oid(
    simbad_oid,
    database_path=None
):
    """Import an astronomical entity using its SIMBAD OID."""

    from ..archives.simbad import (
        retrieve_astronomical_record_by_oid
    )

    raw_record = retrieve_astronomical_record_by_oid(
        simbad_oid
    )

    if raw_record is None:
        return None

    return import_astronomical_record(
        raw_record,
        database_path=database_path
    )
