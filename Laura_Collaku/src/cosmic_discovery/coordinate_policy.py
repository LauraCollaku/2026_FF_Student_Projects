"""Management of astronomical coordinate synchronization policies."""

from .database import get_connection


COORDINATE_SYNC_POLICIES = frozenset({
    "automatic",
    "manual"
})


def validate_coordinate_sync_policy(policy):
    """Validate a coordinate synchronization policy."""

    if (
        not isinstance(policy, str)
        or policy not in COORDINATE_SYNC_POLICIES
    ):
        raise ValueError(
            "Coordinate synchronization policy must be "
            "'automatic' or 'manual'."
        )

    return policy


def validate_object_id(object_id):
    """Validate an internal astronomical entity ID."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError(
            "Object ID must be a positive integer."
        )

    return object_id


def coordinate_policy_available(connection):
    """Check whether the database supports coordinate policies."""

    columns = {
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(astronomical_objects)"
        )
    }

    return "coordinate_sync_policy" in columns


def require_coordinate_policy_schema(connection):
    """Require a database supporting synchronization policies."""

    if not coordinate_policy_available(connection):

        raise RuntimeError(
            "Coordinate synchronization policies "
            "require migration 019."
        )


def get_coordinate_sync_policy(
    object_id,
    database_path=None
):
    """Retrieve the synchronization policy of an entity."""

    object_id = validate_object_id(object_id)

    with get_connection(database_path) as connection:

        require_coordinate_policy_schema(connection)

        row = connection.execute(
            """
            SELECT coordinate_sync_policy
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if row is None:

            raise ValueError(
                f"Astronomical entity {object_id} does not exist."
            )

        return row["coordinate_sync_policy"]


def set_coordinate_sync_policy(
    object_id,
    policy,
    database_path=None
):
    """Set an entity's coordinate synchronization policy."""

    object_id = validate_object_id(object_id)

    policy = validate_coordinate_sync_policy(policy)

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_coordinate_policy_schema(connection)

        cursor = connection.execute(
            """
            UPDATE astronomical_objects
            SET coordinate_sync_policy = ?
            WHERE object_id = ?
            """,
            (policy, object_id)
        )

        if cursor.rowcount != 1:

            raise ValueError(
                f"Astronomical entity {object_id} does not exist."
            )

    return policy


def should_synchronize_coordinates(
    connection,
    object_id
):
    """Determine whether archive coordinates may update an entity."""

    object_id = validate_object_id(object_id)

    # Preserve compatibility with historical database schemas.

    if not coordinate_policy_available(connection):

        row = connection.execute(
            """
            SELECT object_id
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if row is None:

            raise ValueError(
                f"Astronomical entity {object_id} does not exist."
            )

        return True

    row = connection.execute(
        """
        SELECT coordinate_sync_policy
        FROM astronomical_objects
        WHERE object_id = ?
        """,
        (object_id,)
    ).fetchone()

    if row is None:

        raise ValueError(
            f"Astronomical entity {object_id} does not exist."
        )

    policy = validate_coordinate_sync_policy(
        row["coordinate_sync_policy"]
    )

    return policy == "automatic"
