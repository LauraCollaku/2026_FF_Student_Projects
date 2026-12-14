"""Management of the internal scientific classification taxonomy."""

import sqlite3

from .database import get_connection


CLASSIFICATION_DIMENSIONS = frozenset({
    "physical_nature",
    "physical_subtype",
    "morphology",
    "evolutionary_stage",
    "observational_characteristic",
    "system_configuration"
})


def validate_classification_dimension(dimension):
    """Validate a controlled scientific classification dimension."""

    if (
        not isinstance(dimension, str)
        or dimension not in CLASSIFICATION_DIMENSIONS
    ):
        raise ValueError(
            "Invalid scientific classification dimension."
        )

    return dimension


def validate_classification_id(classification_id):
    """Validate an internal classification identifier."""

    if (
        isinstance(classification_id, bool)
        or not isinstance(classification_id, int)
        or classification_id <= 0
    ):
        raise ValueError(
            "Classification ID must be a positive integer."
        )

    return classification_id


def validate_required_text(value, field_name):
    """Validate and normalize required textual information."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            f"{field_name} must be a non-empty string."
        )

    return value.strip()


def ensure_classification_exists(
    connection,
    classification_id
):
    """Ensure that a classification exists."""

    validate_classification_id(classification_id)

    row = connection.execute(
        """
        SELECT *
        FROM classifications
        WHERE classification_id = ?
        """,
        (classification_id,)
    ).fetchone()

    if row is None:
        raise ValueError(
            f"Classification {classification_id} does not exist."
        )

    return row


def add_taxonomy_classification(
    classification_name,
    classification_group,
    classification_dimension,
    description=None,
    database_path=None
):
    """Register a scientific classification concept."""

    classification_name = validate_required_text(
        classification_name,
        "Classification name"
    )

    classification_group = validate_required_text(
        classification_group,
        "Classification group"
    )

    classification_dimension = (
        validate_classification_dimension(
            classification_dimension
        )
    )

    if description is not None:

        if not isinstance(description, str):
            raise ValueError(
                "Description must be a string or None."
            )

        description = description.strip() or None

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        existing = connection.execute(
            """
            SELECT classification_id
            FROM classifications
            WHERE classification_name = ? COLLATE NOCASE
            """,
            (classification_name,)
        ).fetchone()

        if existing is not None:
            raise ValueError(
                f"Classification '{classification_name}' "
                "already exists."
            )

        cursor = connection.execute(
            """
            INSERT INTO classifications (
                classification_name,
                classification_group,
                classification_dimension,
                description
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                classification_name,
                classification_group,
                classification_dimension,
                description
            )
        )

        return cursor.lastrowid


def get_taxonomy_classification(
    classification_id,
    database_path=None
):
    """Retrieve a classification by its internal ID."""

    validate_classification_id(classification_id)

    with get_connection(database_path) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM classifications
            WHERE classification_id = ?
            """,
            (classification_id,)
        ).fetchone()

        return dict(row) if row is not None else None


def get_taxonomy_classifications(
    classification_dimension=None,
    database_path=None
):
    """Retrieve classifications, optionally filtered by dimension."""

    query = """
        SELECT *
        FROM classifications
    """

    parameters = ()

    if classification_dimension is not None:

        validate_classification_dimension(
            classification_dimension
        )

        query += """
            WHERE classification_dimension = ?
        """

        parameters = (classification_dimension,)

    query += """
        ORDER BY classification_name, classification_id
    """

    with get_connection(database_path) as connection:

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in rows]


def add_classification_parent(
    child_classification_id,
    parent_classification_id,
    database_path=None
):
    """Establish a parent-child classification relationship."""

    validate_classification_id(child_classification_id)
    validate_classification_id(parent_classification_id)

    if child_classification_id == parent_classification_id:
        raise ValueError(
            "A classification cannot be its own parent."
        )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        ensure_classification_exists(
            connection,
            child_classification_id
        )

        ensure_classification_exists(
            connection,
            parent_classification_id
        )

        try:

            cursor = connection.execute(
                """
                INSERT INTO classification_hierarchy (
                    parent_classification_id,
                    child_classification_id
                )
                VALUES (?, ?)
                ON CONFLICT (
                    parent_classification_id,
                    child_classification_id
                )
                DO NOTHING
                """,
                (
                    parent_classification_id,
                    child_classification_id
                )
            )

            return cursor.rowcount == 1

        except sqlite3.IntegrityError as error:

            raise ValueError(
                f"Invalid classification hierarchy: {error}"
            ) from error


def get_classification_parents(
    classification_id,
    database_path=None
):
    """Retrieve all direct parents of a classification."""

    validate_classification_id(classification_id)

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_classification_exists(
            connection,
            classification_id
        )

        rows = connection.execute(
            """
            SELECT c.*

            FROM classification_hierarchy AS h

            JOIN classifications AS c
                ON c.classification_id
                = h.parent_classification_id

            WHERE h.child_classification_id = ?

            ORDER BY c.classification_name,
                     c.classification_id
            """,
            (classification_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_classification_children(
    classification_id,
    database_path=None
):
    """Retrieve all direct children of a classification."""

    validate_classification_id(classification_id)

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_classification_exists(
            connection,
            classification_id
        )

        rows = connection.execute(
            """
            SELECT c.*

            FROM classification_hierarchy AS h

            JOIN classifications AS c
                ON c.classification_id
                = h.child_classification_id

            WHERE h.parent_classification_id = ?

            ORDER BY c.classification_name,
                     c.classification_id
            """,
            (classification_id,)
        ).fetchall()

        return [dict(row) for row in rows]
def get_classification_ancestors(
    classification_id,
    database_path=None
):
    """Retrieve all direct and indirect ancestors."""

    validate_classification_id(classification_id)

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_classification_exists(
            connection,
            classification_id
        )

        rows = connection.execute(
            """
            WITH RECURSIVE ancestors(classification_id) AS (

                SELECT parent_classification_id

                FROM classification_hierarchy

                WHERE child_classification_id = ?

                UNION

                SELECT h.parent_classification_id

                FROM classification_hierarchy AS h

                JOIN ancestors AS a
                    ON h.child_classification_id
                    = a.classification_id
            )

            SELECT c.*

            FROM classifications AS c

            JOIN ancestors AS a
                ON c.classification_id
                = a.classification_id

            ORDER BY c.classification_name,
                     c.classification_id
            """,
            (classification_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_classification_descendants(
    classification_id,
    database_path=None
):
    """Retrieve all direct and indirect descendants."""

    validate_classification_id(classification_id)

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_classification_exists(
            connection,
            classification_id
        )

        rows = connection.execute(
            """
            WITH RECURSIVE descendants(classification_id) AS (

                SELECT child_classification_id

                FROM classification_hierarchy

                WHERE parent_classification_id = ?

                UNION

                SELECT h.child_classification_id

                FROM classification_hierarchy AS h

                JOIN descendants AS d
                    ON h.parent_classification_id
                    = d.classification_id
            )

            SELECT c.*

            FROM classifications AS c

            JOIN descendants AS d
                ON c.classification_id
                = d.classification_id

            ORDER BY c.classification_name,
                     c.classification_id
            """,
            (classification_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def is_classification_descendant(
    classification_id,
    ancestor_classification_id,
    database_path=None
):
    """Determine whether a classification descends from another."""

    validate_classification_id(classification_id)

    validate_classification_id(
        ancestor_classification_id
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_classification_exists(
            connection,
            classification_id
        )

        ensure_classification_exists(
            connection,
            ancestor_classification_id
        )

        result = connection.execute(
            """
            WITH RECURSIVE ancestors(classification_id) AS (

                SELECT parent_classification_id

                FROM classification_hierarchy

                WHERE child_classification_id = ?

                UNION

                SELECT h.parent_classification_id

                FROM classification_hierarchy AS h

                JOIN ancestors AS a
                    ON h.child_classification_id
                    = a.classification_id
            )

            SELECT EXISTS (

                SELECT 1

                FROM ancestors

                WHERE classification_id = ?
            ) AS is_descendant
            """,
            (
                classification_id,
                ancestor_classification_id
            )
        ).fetchone()

        return bool(result["is_descendant"])
def get_classification_paths(
    classification_id,
    database_path=None,
    *,
    max_paths=100,
    max_depth=100
):
    """Retrieve ordered root-to-classification paths."""

    validate_classification_id(classification_id)

    for value, name in (
        (max_paths, "max_paths"),
        (max_depth, "max_depth")
    ):
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value <= 0
        ):
            raise ValueError(
                f"{name} must be a positive integer."
            )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_classification_exists(
            connection,
            classification_id
        )

        classifications = {
            row["classification_id"]: dict(row)
            for row in connection.execute(
                "SELECT * FROM classifications"
            )
        }

        parents = {}

        rows = connection.execute(
            """
            SELECT
                child_classification_id,
                parent_classification_id
            FROM classification_hierarchy
            ORDER BY parent_classification_id
            """
        )

        for row in rows:

            parents.setdefault(
                row["child_classification_id"],
                []
            ).append(
                row["parent_classification_id"]
            )

        paths = []

        stack = [
            (classification_id, [classification_id])
        ]

        while stack:

            current_id, path = stack.pop()

            current_parents = parents.get(
                current_id,
                []
            )

            if not current_parents:

                if len(paths) >= max_paths:
                    raise ValueError(
                        "Maximum classification path "
                        "count exceeded."
                    )

                paths.append(list(reversed(path)))

                continue

            if len(path) >= max_depth:
                raise ValueError(
                    "Maximum classification path "
                    "depth exceeded."
                )

            for parent_id in reversed(current_parents):

                if parent_id in path:
                    raise ValueError(
                        "Circular classification "
                        "hierarchy detected."
                    )

                stack.append(
                    (parent_id, path + [parent_id])
                )

        paths.sort(
            key=lambda path: tuple(
                (
                    classifications[item][
                        "classification_name"
                    ],
                    item
                )
                for item in path
            )
        )

        return [
            [
                classifications[item].copy()
                for item in path
            ]
            for path in paths
        ]
