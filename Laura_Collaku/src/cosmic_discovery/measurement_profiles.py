"""Integrated scientific measurement profiles."""

from .database import get_connection

from .measurements import (
    MEASUREMENT_SELECT,
    validate_positive_id,
    validate_text,
    require_measurement_entity,
    get_quantity_definition,
)

from .measurement_status import (
    require_measurement_status_schema,
    PREFERENCE_ELIGIBLE_STATUSES,
)

from .measurement_correction_status import (
    require_correction_status_schema,
)


def _require_profile_schema(connection):
    """Require the scientific measurement profile infrastructure."""

    require_measurement_status_schema(connection)

    require_correction_status_schema(connection)


def _build_measurement_profile(connection, measurement):
    """Assemble a measurement profile within an existing transaction."""

    measurement = dict(measurement)

    measurement_id = measurement["measurement_id"]

    status_row = connection.execute(
        """
        SELECT *
        FROM measurement_current_status
        WHERE measurement_id = ?
        """,
        (measurement_id,)
    ).fetchone()

    if status_row is None:

        raise RuntimeError(
            "Measurement status could not be established"
        )

    status = dict(status_row)

    status["preference_eligible"] = (
        status["current_status"]
        in PREFERENCE_ELIGIBLE_STATUSES
    )

    status["requires_scientific_warning"] = (
        status["current_status"] == "disputed"
    )

    preference_row = connection.execute(
        """
        SELECT *
        FROM preferred_measurements
        WHERE measurement_id = ?
        """,
        (measurement_id,)
    ).fetchone()

    preference = (
        dict(preference_row)
        if preference_row is not None
        else None
    )

    if preference is not None and not status["preference_eligible"]:

        raise RuntimeError(
            "Ineligible measurement has a scientific preference"
        )

    status_history = connection.execute(
        """
        SELECT *
        FROM measurement_status_history
        WHERE measurement_id = ?
        ORDER BY status_event_id
        """,
        (measurement_id,)
    ).fetchall()

    preference_history = connection.execute(
        """
        SELECT *
        FROM measurement_preference_history
        WHERE previous_measurement_id = ?
           OR new_measurement_id = ?
        ORDER BY history_id
        """,
        (
            measurement_id,
            measurement_id
        )
    ).fetchall()

    correction_rows = connection.execute(
        """
        SELECT

            c.*,

            s.current_status,

            s.status_event_id,

            s.assessment_reason,

            s.assessed_by,

            s.assessed_at,

            s.source_url AS assessment_source_url,

            s.bibcode AS assessment_bibcode,

            s.doi AS assessment_doi

        FROM measurement_corrections AS c

        JOIN measurement_correction_current_status AS s

            ON s.correction_id = c.correction_id

        WHERE c.original_measurement_id = ?

           OR c.replacement_measurement_id = ?

        ORDER BY c.correction_id
        """,
        (
            measurement_id,
            measurement_id
        )
    ).fetchall()

    corrections = []

    for row in correction_rows:

        correction = dict(row)

        correction["direction"] = (
            "outgoing"
            if correction["original_measurement_id"] == measurement_id
            else "incoming"
        )

        correction["currently_eligible"] = (
            correction["current_status"]
            in {"active", "disputed"}
        )

        correction["requires_scientific_warning"] = (
            correction["current_status"] == "disputed"
        )

        corrections.append(correction)

    return {
        "measurement": measurement,

        "scientific_status": status,

        "is_preferred": preference is not None,

        "preference": preference,

        "status_history": [
            dict(row)
            for row in status_history
        ],

        "preference_history": [
            dict(row)
            for row in preference_history
        ],

        "corrections": corrections,

        "current_corrections": [
            correction
            for correction in corrections
            if correction["currently_eligible"]
        ],
    }


def get_scientific_measurement_profile(
    measurement_id,
    database_path=None,
):
    """Retrieve the integrated profile of one measurement."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        _require_profile_schema(connection)

        row = connection.execute(
            MEASUREMENT_SELECT + """
                WHERE m.measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if row is None:

            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        return _build_measurement_profile(
            connection,
            row
        )


def _build_quantity_profile(
    connection,
    object_id,
    quantity,
):
    """Assemble all measurements of one physical quantity."""

    rows = connection.execute(
        MEASUREMENT_SELECT + """
            WHERE m.object_id = ?
              AND m.quantity_id = ?
            ORDER BY m.measurement_id
        """,
        (
            object_id,
            quantity["quantity_id"]
        )
    ).fetchall()

    profiles = [
        _build_measurement_profile(connection, row)
        for row in rows
    ]

    preferred_profiles = [
        profile
        for profile in profiles
        if profile["is_preferred"]
    ]

    if len(preferred_profiles) > 1:

        raise RuntimeError(
            "Multiple preferred measurements for one quantity"
        )

    status_counts = {
        "active": 0,
        "disputed": 0,
        "superseded": 0,
        "invalidated": 0,
        "retracted": 0,
    }

    for profile in profiles:

        current_status = (
            profile["scientific_status"]["current_status"]
        )

        status_counts[current_status] += 1

    preferred = (
        preferred_profiles[0]
        if preferred_profiles
        else None
    )

    return {
        "object_id": object_id,

        "quantity": dict(quantity),

        "measurement_count": len(profiles),

        "status_counts": status_counts,

        "has_preferred_measurement": preferred is not None,

        "preferred_measurement": preferred,

        "requires_scientific_warning": (
            preferred is not None
            and preferred["scientific_status"][
                "requires_scientific_warning"
            ]
        ),

        "measurements": profiles,
    }


def get_scientific_quantity_profile(
    object_id,
    quantity_name,
    database_path=None,
):
    """Retrieve all scientific measurements of one quantity."""

    object_id = validate_positive_id(
        object_id,
        "object_id"
    )

    quantity_name = validate_text(
        quantity_name,
        "quantity_name",
        required=True
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        _require_profile_schema(connection)

        require_measurement_entity(
            connection,
            object_id
        )

        quantity = get_quantity_definition(
            connection,
            quantity_name
        )

        return _build_quantity_profile(
            connection,
            object_id,
            quantity
        )


def get_entity_measurement_profile(
    object_id,
    database_path=None,
):
    """Retrieve the scientific physical properties of an entity."""

    object_id = validate_positive_id(
        object_id,
        "object_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        _require_profile_schema(connection)

        require_measurement_entity(
            connection,
            object_id
        )

        entity = connection.execute(
            """
            SELECT *
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        quantities = connection.execute(
            """
            SELECT DISTINCT q.*

            FROM physical_quantities AS q

            JOIN physical_measurements AS m

                ON m.quantity_id = q.quantity_id

            WHERE m.object_id = ?

            ORDER BY q.quantity_name
            """,
            (object_id,)
        ).fetchall()

        profiles = [
            _build_quantity_profile(
                connection,
                object_id,
                quantity
            )
            for quantity in quantities
        ]

        return {
            "entity": dict(entity),

            "quantity_count": len(profiles),

            "measurement_count": sum(
                profile["measurement_count"]
                for profile in profiles
            ),

            "preferred_measurement_count": sum(
                profile["has_preferred_measurement"]
                for profile in profiles
            ),

            "disputed_preference_count": sum(
                profile["requires_scientific_warning"]
                for profile in profiles
            ),

            "quantities": profiles,
        }
