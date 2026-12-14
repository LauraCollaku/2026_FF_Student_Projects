
"""Database storage operations for SIMBAD scientific data."""

from ..database import get_connection


def normalize_optional_text(value):
    """Convert missing or empty archive values to None."""

    if value is None:
        return None

    text = str(value).strip()

    if not text or text == "--":
        return None

    return text


def store_classification_dictionary(
    records,
    database_path=None
):
    """Store or update SIMBAD classification definitions."""

    if len(records) == 0:
        raise ValueError(
            "The classification dictionary cannot be empty."
        )

    prepared_records = []
    seen_codes = set()

    for row in records:

        otype = normalize_optional_text(row["otype"])
        label = normalize_optional_text(row["label"])
        description = normalize_optional_text(
            row["description"]
        )

        candidate = row["is_candidate"]

        if not otype or not label or not description:
            raise ValueError(
                "Missing required classification information."
            )

        if candidate not in (0, 1):
            raise ValueError(
                f"Invalid candidate flag for {otype}."
            )

        if otype in seen_codes:
            raise ValueError(
                f"Duplicate classification code: {otype}"
            )

        seen_codes.add(otype)

        prepared_records.append((
            otype,
            label,
            description,
            normalize_optional_text(row["comment"]),
            int(candidate),
            normalize_optional_text(row["otype_shortname"]),
            normalize_optional_text(row["otype_longname"]),
            normalize_optional_text(row["path"])
        ))

    with get_connection(database_path) as connection:

        connection.executemany(
            """
            INSERT INTO simbad_object_types (
                otype,
                label,
                description,
                comment,
                is_candidate,
                otype_shortname,
                otype_longname,
                path,
                retrieved_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)

            ON CONFLICT(otype) DO UPDATE SET
                label = excluded.label,
                description = excluded.description,
                comment = excluded.comment,
                is_candidate = excluded.is_candidate,
                otype_shortname = excluded.otype_shortname,
                otype_longname = excluded.otype_longname,
                path = excluded.path,
                retrieved_at = CURRENT_TIMESTAMP
            """,
            prepared_records
        )

    return len(prepared_records)

def get_simbad_object_type(otype, database_path=None):
    """Retrieve a classification by its exact SIMBAD code."""

    if not isinstance(otype, str) or not otype.strip():
        raise ValueError(
            "Classification code must be a non-empty string."
        )

    with get_connection(database_path) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM simbad_object_types
            WHERE otype = ?
            """,
            (otype.strip(),)
        ).fetchone()

    return dict(row) if row is not None else None


def get_all_simbad_object_types(database_path=None):
    """Retrieve all locally stored SIMBAD classifications."""

    with get_connection(database_path) as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM simbad_object_types
            ORDER BY otype
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_simbad_types_by_candidate_status(
    is_candidate,
    database_path=None
):
    """Retrieve classifications by candidate status."""

    if not isinstance(is_candidate, bool):
        raise ValueError(
            "Candidate status must be a boolean."
        )

    with get_connection(database_path) as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM simbad_object_types
            WHERE is_candidate = ?
            ORDER BY otype
            """,
            (int(is_candidate),)
        ).fetchall()

    return [dict(row) for row in rows]

def store_simbad_identity(
    object_id,
    simbad_oid,
    main_id,
    primary_type,
    source_server,
    database_path=None
):
    """Associate an internal object with a SIMBAD identity."""

    for name, value in (
        ("object_id", object_id),
        ("simbad_oid", simbad_oid)
    ):
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value <= 0
        ):
            raise ValueError(
                f"{name} must be a positive integer."
            )

    for name, value in (
        ("main_id", main_id),
        ("primary_type", primary_type),
        ("source_server", source_server)
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{name} must be a non-empty string."
            )

    with get_connection(database_path) as connection:

        existing_object = connection.execute(
            """
            SELECT object_id
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if existing_object is None:
            raise ValueError(
                "The internal astronomical object does not exist."
            )

        existing_identity = connection.execute(
            """
            SELECT object_id
            FROM simbad_objects
            WHERE simbad_oid = ?
            """,
            (simbad_oid,)
        ).fetchone()

        if (
            existing_identity is not None
            and existing_identity["object_id"] != object_id
        ):
            raise ValueError(
                "This SIMBAD identity belongs to another object."
            )

        existing_mapping = connection.execute(
            """
            SELECT simbad_oid
            FROM simbad_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if (
            existing_mapping is not None
            and existing_mapping["simbad_oid"] != simbad_oid
        ):
            raise ValueError(
                "This object already has another SIMBAD identity."
            )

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
            WHERE simbad_objects.object_id = excluded.object_id
            """,
            (
                simbad_oid,
                object_id,
                main_id.strip(),
                primary_type.strip(),
                source_server.strip()
            )
        )

    return simbad_oid

def get_simbad_identity(
    simbad_oid,
    database_path=None
):
    """Retrieve an astronomical object's SIMBAD identity."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD object ID must be a positive integer."
        )

    with get_connection(database_path) as connection:

        record = connection.execute(
            """
            SELECT *
            FROM simbad_objects
            WHERE simbad_oid = ?
            """,
            (simbad_oid,)
        ).fetchone()

    return dict(record) if record is not None else None


def get_simbad_identity_by_object(
    object_id,
    database_path=None
):
    """Retrieve the SIMBAD identity of an internal object."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError(
            "Object ID must be a positive integer."
        )

    with get_connection(database_path) as connection:

        record = connection.execute(
            """
            SELECT *
            FROM simbad_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

    return dict(record) if record is not None else None

def store_classification_provenance(
    simbad_oid,
    records,
    database_path=None
):
    """Store scientific classification provenance records."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD object ID must be a positive integer."
        )

    prepared_records = []

    for row in records:

        if int(row["oid"]) != simbad_oid:
            raise ValueError(
                "Provenance record belongs to another object."
            )

        reported_type = normalize_optional_text(
            row["reported_type"]
        )

        bibcode = normalize_optional_text(
            row["bibcode"]
        )

        comments = normalize_optional_text(
            row["comments"]
        )

        if reported_type is None:
            raise ValueError(
                "Reported classification cannot be empty."
            )

        prepared_records.append((
            simbad_oid,
            reported_type,
            bibcode,
            comments
        ))

    with get_connection(database_path) as connection:

        identity = connection.execute(
            """
            SELECT simbad_oid
            FROM simbad_objects
            WHERE simbad_oid = ?
            """,
            (simbad_oid,)
        ).fetchone()

        if identity is None:
            raise ValueError(
                "The SIMBAD identity does not exist."
            )

        cursor = connection.executemany(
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

        inserted_count = cursor.rowcount

    return inserted_count

def get_classification_provenance(
    simbad_oid,
    database_path=None
):
    """Retrieve stored scientific classification provenance."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD object ID must be a positive integer."
        )

    with get_connection(database_path) as connection:

        records = connection.execute(
            """
            SELECT *
            FROM simbad_classification_provenance
            WHERE simbad_oid = ?
            ORDER BY reported_type, bibcode, provenance_id
            """,
            (simbad_oid,)
        ).fetchall()

    return [dict(record) for record in records]
