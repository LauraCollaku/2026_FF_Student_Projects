
import math
import sqlite3
from contextlib import contextmanager
from pathlib import Path


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "cosmic_discovery.db"


@contextmanager
def get_connection(database_path=None):
    """
    Create a database connection and ensure it is closed
    after the operation.
    """

    if database_path is None:
        database_path = DATABASE_PATH

    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA recursive_triggers = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database(database_path=None):
    """Create the astronomical objects table if it does not exist."""

    with get_connection(database_path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS astronomical_objects (
                object_id INTEGER PRIMARY KEY,
                canonical_name TEXT NOT NULL UNIQUE,
                object_type TEXT NOT NULL,
                ra_deg REAL,
                dec_deg REAL
            )
        """)


def validate_object(canonical_name, object_type, ra_deg=None, dec_deg=None):
    """Validate astronomical object information before insertion."""

    if not isinstance(canonical_name, str) or not canonical_name.strip():
        raise ValueError("Object name must be a non-empty string.")

    if not isinstance(object_type, str) or not object_type.strip():
        raise ValueError("Object type must be a non-empty string.")

    if (ra_deg is None) != (dec_deg is None):
        raise ValueError(
            "Right ascension and declination must be provided together."
        )

    if ra_deg is not None:
        if isinstance(ra_deg, bool) or not isinstance(ra_deg, (int, float)):
            raise ValueError("Right ascension must be numerical.")

        if not math.isfinite(ra_deg) or not 0 <= ra_deg < 360:
            raise ValueError(
                "Right ascension must be finite and between 0 and 360 degrees."
            )

    if dec_deg is not None:
        if isinstance(dec_deg, bool) or not isinstance(dec_deg, (int, float)):
            raise ValueError("Declination must be numerical.")

        if not math.isfinite(dec_deg) or not -90 <= dec_deg <= 90:
            raise ValueError(
                "Declination must be finite and between -90 and 90 degrees."
            )


def add_object(
    canonical_name,
    object_type,
    ra_deg=None,
    dec_deg=None,
    database_path=None
):
    """Validate and insert an astronomical object."""

    validate_object(canonical_name, object_type, ra_deg, dec_deg)

    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO astronomical_objects (
                canonical_name,
                object_type,
                ra_deg,
                dec_deg
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(canonical_name) DO NOTHING
            """,
            (
                canonical_name.strip(),
                object_type.strip(),
                ra_deg,
                dec_deg
            )
        )

        if cursor.rowcount == 0:
            raise ValueError(
                f"An astronomical object named '{canonical_name}' "
                "already exists."
            )

        return cursor.lastrowid


def get_object(canonical_name, database_path=None):
    """Retrieve one astronomical object by its canonical name."""

    if not isinstance(canonical_name, str) or not canonical_name.strip():
        raise ValueError("Object name must be a non-empty string.")

    with get_connection(database_path) as connection:
        result = connection.execute(
            """
            SELECT *
            FROM astronomical_objects
            WHERE canonical_name = ?
            """,
            (canonical_name.strip(),)
        ).fetchone()

        return result


def get_objects_by_type(object_type, database_path=None):
    """Retrieve all astronomical objects belonging to a given type."""

    if not isinstance(object_type, str) or not object_type.strip():
        raise ValueError("Object type must be a non-empty string.")

    with get_connection(database_path) as connection:
        results = connection.execute(
            """
            SELECT *
            FROM astronomical_objects
            WHERE object_type = ?
            ORDER BY canonical_name
            """,
            (object_type.strip(),)
        ).fetchall()

        return results


def get_all_objects(database_path=None):
    """Retrieve all astronomical objects."""

    with get_connection(database_path) as connection:
        results = connection.execute(
            """
            SELECT *
            FROM astronomical_objects
            ORDER BY canonical_name
            """
        ).fetchall()

        return results


def add_classification(
    classification_name,
    classification_group,
    description=None,
    database_path=None
):
    """Add a new scientific classification to the database."""

    if (
        not isinstance(classification_name, str)
        or not classification_name.strip()
    ):
        raise ValueError("Classification name must be a non-empty string.")

    if (
        not isinstance(classification_group, str)
        or not classification_group.strip()
    ):
        raise ValueError("Classification group must be a non-empty string.")

    if description is not None and not isinstance(description, str):
        raise ValueError("Description must be a string or None.")

    with get_connection(database_path) as connection:
        try:
            cursor = connection.execute(
                """
                INSERT INTO classifications (
                    classification_name,
                    classification_group,
                    description
                )
                VALUES (?, ?, ?)
                """,
                (
                    classification_name.strip(),
                    classification_group.strip(),
                    description.strip() if description else None
                )
            )

            return cursor.lastrowid

        except sqlite3.IntegrityError as error:
            raise ValueError(
                f"Classification '{classification_name}' already exists."
            ) from error


def ensure_legacy_classification_writes_allowed(connection):
    """Prevent legacy assignment APIs from bypassing scientific assessment."""

    scientific_schema = connection.execute(
        """
        SELECT 1
        FROM sqlite_master
        WHERE type = 'table'
          AND name = 'classification_claims'
        """
    ).fetchone()

    if scientific_schema is not None:

        raise ValueError(
            "Legacy classification writes are disabled. "
            "Use the scientific classification assessment "
            "and primary selection engine."
        )


def assign_classification(
    object_id,
    classification_id,
    is_primary=False,
    database_path=None
):
    """Assign a scientific classification to an astronomical entity."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError("Object ID must be a positive integer.")

    if (
        isinstance(classification_id, bool)
        or not isinstance(classification_id, int)
        or classification_id <= 0
    ):
        raise ValueError("Classification ID must be a positive integer.")

    if not isinstance(is_primary, bool):
        raise ValueError("is_primary must be True or False.")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")
        ensure_legacy_classification_writes_allowed(connection)

        existing = connection.execute(
            """
            SELECT classification_id, is_primary
            FROM object_classifications
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchall()

        already_assigned = any(
            row["classification_id"] == classification_id
            for row in existing
        )

        if already_assigned:
            raise ValueError(
                "This classification is already assigned to the object."
            )

        # The first classification must always be primary.
        if not existing:
            is_primary = True

        # If this classification is primary, demote the previous primary.
        if is_primary:
            connection.execute(
                """
                UPDATE object_classifications
                SET is_primary = 0
                WHERE object_id = ?
                """,
                (object_id,)
            )

        try:
            cursor = connection.execute(
                """
                INSERT INTO object_classifications (
                    object_id,
                    classification_id,
                    is_primary
                )
                VALUES (?, ?, ?)
                """,
                (object_id, classification_id, int(is_primary))
            )

            return cursor.rowcount

        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Could not assign classification. "
                "Check that the object and classification exist."
            ) from error

def get_object_classifications(object_id, database_path=None):
    """Retrieve all classifications assigned to an astronomical entity."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError("Object ID must be a positive integer.")

    with get_connection(database_path) as connection:
        results = connection.execute(
            """
            SELECT
                c.classification_id,
                c.classification_name,
                c.classification_group,
                c.description,
                oc.is_primary,
                oc.assigned_at
            FROM object_classifications AS oc
            JOIN classifications AS c
                ON oc.classification_id = c.classification_id
            WHERE oc.object_id = ?
            ORDER BY oc.is_primary DESC, c.classification_name
            """,
            (object_id,)
        ).fetchall()

        return results


def set_primary_classification(
    object_id,
    classification_id,
    database_path=None
):
    """Change the primary classification of an astronomical entity."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError("Object ID must be a positive integer.")

    if (
        isinstance(classification_id, bool)
        or not isinstance(classification_id, int)
        or classification_id <= 0
    ):
        raise ValueError("Classification ID must be a positive integer.")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")
        ensure_legacy_classification_writes_allowed(connection)

        existing = connection.execute(
            """
            SELECT is_primary
            FROM object_classifications
            WHERE object_id = ? AND classification_id = ?
            """,
            (object_id, classification_id)
        ).fetchone()

        if existing is None:
            raise ValueError(
                "This classification is not assigned to the object."
            )

        if existing["is_primary"] == 1:
            return

        with connection:
            connection.execute(
                """
                UPDATE object_classifications
                SET is_primary = 0
                WHERE object_id = ?
                """,
                (object_id,)
            )

            connection.execute(
                """
                UPDATE object_classifications
                SET is_primary = 1
                WHERE object_id = ? AND classification_id = ?
                """,
                (object_id, classification_id)
            )



def add_identifier(
    object_id,
    identifier_value,
    identifier_type,
    catalogue_name=None,
    source_url=None,
    database_path=None,
    catalogue_id=None
):
    """Add an alternative name or catalogue identifier to an entity."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError("Object ID must be a positive integer.")

    if (
        not isinstance(identifier_value, str)
        or not identifier_value.strip()
    ):
        raise ValueError("Identifier value must be a non-empty string.")

    if identifier_type not in ("alias", "catalogue_id"):
        raise ValueError(
            "Identifier type must be 'alias' or 'catalogue_id'."
        )

    if identifier_type == "alias":
        if catalogue_name is not None or catalogue_id is not None:
            raise ValueError(
                "Catalogue name and ID must be None for aliases."
            )

    else:
        if catalogue_id is not None:
            if (
                isinstance(catalogue_id, bool)
                or not isinstance(catalogue_id, int)
                or catalogue_id <= 0
            ):
                raise ValueError(
                    "Catalogue ID must be a positive integer."
                )

        elif (
            not isinstance(catalogue_name, str)
            or not catalogue_name.strip()
        ):
            raise ValueError(
                "Catalogue name is required for catalogue identifiers."
            )

    if source_url is not None:
        if not isinstance(source_url, str) or not source_url.strip():
            raise ValueError(
                "Source URL must be a non-empty string or None."
            )

    with get_connection(database_path) as connection:
        try:
            resolved_catalogue_name = None

            if identifier_type == "catalogue_id":
                if catalogue_id is not None:
                    catalogue = connection.execute(
                        """
                        SELECT canonical_name
                        FROM catalogues
                        WHERE catalogue_id = ?
                        """,
                        (catalogue_id,)
                    ).fetchone()

                    if catalogue is None:
                        raise ValueError(
                            "The specified catalogue does not exist."
                        )

                    resolved_catalogue_name = catalogue["canonical_name"]

                    if (
                        catalogue_name is not None
                        and catalogue_name.strip().casefold()
                        != resolved_catalogue_name.casefold()
                    ):
                        raise ValueError(
                            "Catalogue name does not match the "
                            "specified catalogue ID."
                        )

                else:
                    # Legacy support for catalogue-name-based identifiers.
                    resolved_catalogue_name = catalogue_name.strip()

            cursor = connection.execute(
                """
                INSERT INTO object_identifiers (
                    object_id,
                    identifier_value,
                    identifier_type,
                    catalogue_name,
                    source_url,
                    catalogue_id
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    object_id,
                    identifier_value.strip(),
                    identifier_type,
                    resolved_catalogue_name,
                    source_url.strip() if source_url else None,
                    catalogue_id
                )
            )

            return cursor.lastrowid

        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Could not add identifier. Check that the object and "
                "catalogue exist and that the identifier is not "
                "already registered."
            ) from error


def get_object_identifiers(object_id, database_path=None):
    """Retrieve all identifiers associated with an astronomical entity."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError("Object ID must be a positive integer.")

    with get_connection(database_path) as connection:
        results = connection.execute(
            """
            SELECT
                identifier_id,
                object_id,
                identifier_value,
                identifier_type,
                catalogue_name,
                catalogue_id,
                source_url,
                added_at
            FROM object_identifiers
            WHERE object_id = ?
            ORDER BY identifier_type, catalogue_name, identifier_value
            """,
            (object_id,)
        ).fetchall()

        return results




def get_object_by_identifier(
    identifier_value,
    catalogue_name=None,
    database_path=None,
    catalogue_id=None
):
    """
    Find an astronomical entity using its canonical name,
    an alternative name, or a catalogue identifier.

    Catalogue identifiers can be filtered using a catalogue's
    canonical name, registered alias, or internal catalogue ID.

    Returns:
        sqlite3.Row: If exactly one entity matches.
        None: If no entity matches.

    Raises:
        ValueError: If the input is invalid or multiple entities match.
    """

    if (
        not isinstance(identifier_value, str)
        or not identifier_value.strip()
    ):
        raise ValueError("Identifier must be a non-empty string.")

    if catalogue_name is not None:
        if (
            not isinstance(catalogue_name, str)
            or not catalogue_name.strip()
        ):
            raise ValueError("Catalogue name must be a non-empty string.")

    if catalogue_id is not None:
        if (
            isinstance(catalogue_id, bool)
            or not isinstance(catalogue_id, int)
            or catalogue_id <= 0
        ):
            raise ValueError("Catalogue ID must be a positive integer.")

    if catalogue_name is not None and catalogue_id is not None:
        raise ValueError(
            "Specify either catalogue name or catalogue ID, not both."
        )

    identifier_value = identifier_value.strip()

    catalogue_name = (
        catalogue_name.strip() if catalogue_name else None
    )

    with get_connection(database_path) as connection:

        results = connection.execute(
            """
            SELECT DISTINCT ao.*
            FROM astronomical_objects AS ao
            WHERE
                ao.canonical_name = ? COLLATE NOCASE

                OR EXISTS (
                    SELECT 1
                    FROM object_identifiers AS oi
                    WHERE oi.object_id = ao.object_id
                    AND oi.identifier_type = 'alias'
                    AND LOWER(TRIM(oi.identifier_value)) =
                        LOWER(?)
                )

                OR EXISTS (
                    SELECT 1
                    FROM object_identifiers AS oi
                    WHERE oi.object_id = ao.object_id
                    AND oi.identifier_type = 'catalogue_id'
                    AND oi.identifier_value = ? COLLATE NOCASE
                    AND (
                        (
                            ? IS NULL
                            AND ? IS NULL
                        )

                        OR (
                            ? IS NOT NULL
                            AND oi.catalogue_id = ?
                        )

                        OR (
                            ? IS NOT NULL
                            AND (
                                oi.catalogue_name = ? COLLATE NOCASE

                                OR EXISTS (
                                    SELECT 1
                                    FROM catalogues AS c
                                    LEFT JOIN catalogue_aliases AS ca
                                        ON ca.catalogue_id = c.catalogue_id
                                    WHERE c.catalogue_id = oi.catalogue_id
                                    AND (
                                        c.canonical_name = ? COLLATE NOCASE
                                        OR ca.alias = ? COLLATE NOCASE
                                    )
                                )
                            )
                        )
                    )
                )
            """,
            (
                identifier_value,
                identifier_value,
                identifier_value,
                catalogue_name,
                catalogue_id,
                catalogue_id,
                catalogue_id,
                catalogue_name,
                catalogue_name,
                catalogue_name,
                catalogue_name
            )
        ).fetchall()

        if len(results) == 0:
            return None

        if len(results) > 1:
            raise ValueError(
                f"Identifier '{identifier_value}' is ambiguous. "
                "Specify a catalogue name or catalogue ID, "
                "or use a more specific identifier."
            )

        return results[0]



def add_catalogue(
    canonical_name,
    full_name=None,
    official_url=None,
    description=None,
    database_path=None
):
    """Register a new astronomical catalogue."""

    if (
        not isinstance(canonical_name, str)
        or not canonical_name.strip()
    ):
        raise ValueError("Catalogue name must be a non-empty string.")

    if full_name is not None and not isinstance(full_name, str):
        raise ValueError("Full name must be a string or None.")

    if official_url is not None:
        if not isinstance(official_url, str) or not official_url.strip():
            raise ValueError("Official URL must be a non-empty string or None.")

    if description is not None and not isinstance(description, str):
        raise ValueError("Description must be a string or None.")

    with get_connection(database_path) as connection:
        try:
            cursor = connection.execute(
                """
                INSERT INTO catalogues (
                    canonical_name,
                    full_name,
                    official_url,
                    description
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    canonical_name.strip(),
                    full_name.strip() if full_name and full_name.strip() else None,
                    official_url.strip() if official_url else None,
                    description.strip() if description and description.strip() else None
                )
            )

            return cursor.lastrowid

        except sqlite3.IntegrityError as error:
            raise ValueError(
                f"Catalogue '{canonical_name}' already exists."
            ) from error


def add_catalogue_alias(
    catalogue_id,
    alias,
    database_path=None
):
    """Add an alternative name to an astronomical catalogue."""

    if (
        isinstance(catalogue_id, bool)
        or not isinstance(catalogue_id, int)
        or catalogue_id <= 0
    ):
        raise ValueError("Catalogue ID must be a positive integer.")

    if not isinstance(alias, str) or not alias.strip():
        raise ValueError("Catalogue alias must be a non-empty string.")

    with get_connection(database_path) as connection:
        try:
            cursor = connection.execute(
                """
                INSERT INTO catalogue_aliases (
                    catalogue_id,
                    alias
                )
                VALUES (?, ?)
                """,
                (catalogue_id, alias.strip())
            )

            return cursor.lastrowid

        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Could not add catalogue alias. Check that the "
                "catalogue exists and the alias is not already registered."
            ) from error



def get_catalogue_aliases(catalogue_id, database_path=None):
    """Retrieve all alternative names registered for a catalogue."""

    if (
        isinstance(catalogue_id, bool)
        or not isinstance(catalogue_id, int)
        or catalogue_id <= 0
    ):
        raise ValueError("Catalogue ID must be a positive integer.")

    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT
                alias_id,
                catalogue_id,
                alias,
                added_at
            FROM catalogue_aliases
            WHERE catalogue_id = ?
            ORDER BY alias_id
            """,
            (catalogue_id,)
        ).fetchall()

        return [dict(row) for row in rows]

if __name__ == "__main__":
    initialize_database()

    print("Cosmic Discovery database initialized.")
    print(f"Database location: {DATABASE_PATH}")

