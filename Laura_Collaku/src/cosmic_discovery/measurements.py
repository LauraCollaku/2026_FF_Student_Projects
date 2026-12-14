"""Scientific physical measurement management."""

import math
from numbers import Real

import astropy.units as u

from .database import get_connection

from .measurement_registry import (
    DIMENSION_REFERENCE_UNITS,
    get_standard_unit,
)


MEASUREMENT_QUALIFIERS = frozenset({
    "estimate",
    "upper_limit",
    "lower_limit",
})


NONNEGATIVE_QUANTITIES = frozenset({
    "mass",
    "radius",
    "diameter",
    "distance",
    "effective_temperature",
    "luminosity",
    "age",
    "orbital_period",
    "orbital_separation",
    "orbital_eccentricity",
})


def validate_positive_id(value, field_name):
    """Validate a positive integer database identifier."""

    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value <= 0
    ):
        raise ValueError(
            f"{field_name} must be a positive integer"
        )

    return value


def validate_text(value, field_name, required=False):
    """Validate required and optional textual metadata."""

    if value is None:

        if required:
            raise ValueError(f"{field_name} is required")

        return None

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")

    value = value.strip()

    if not value:

        if required:
            raise ValueError(f"{field_name} cannot be empty")

        return None

    return value


def validate_numeric(value, field_name):
    """Validate a finite real numerical value."""

    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{field_name} must be a real number")

    try:
        value = float(value)

    except (OverflowError, ValueError):
        raise ValueError(
            f"{field_name} must be finite"
        ) from None

    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be finite")

    return value


def validate_uncertainty(value, field_name):
    """Validate an optional nonnegative uncertainty."""

    if value is None:
        return None

    value = validate_numeric(value, field_name)

    if value < 0:
        raise ValueError(
            f"{field_name} cannot be negative"
        )

    return value


def validate_measurement_value(quantity_name, value):
    """Apply quantity-specific scientific restrictions."""

    value = validate_numeric(
        value,
        "measurement_value"
    )

    if quantity_name in NONNEGATIVE_QUANTITIES:

        if value < 0:
            raise ValueError(
                f"{quantity_name} cannot be negative"
            )

    if quantity_name == "redshift" and value <= -1:

        raise ValueError(
            "Redshift must be greater than -1"
        )

    return value


def get_quantity_definition(connection, quantity_name):
    """Retrieve a registered physical quantity."""

    row = connection.execute(
        """
        SELECT *
        FROM physical_quantities
        WHERE quantity_name = ?
        """,
        (quantity_name,)
    ).fetchone()

    if row is None:
        raise ValueError(
            f"Unknown physical quantity: {quantity_name}"
        )

    return dict(row)


def get_unit_definition(connection, unit_symbol):
    """Retrieve and scientifically validate a registered unit."""

    row = connection.execute(
        """
        SELECT *
        FROM measurement_units
        WHERE unit_symbol = ?
        """,
        (unit_symbol,)
    ).fetchone()

    if row is None:
        raise ValueError(
            f"Unknown measurement unit: {unit_symbol}"
        )

    definition = dict(row)

    dimension = definition["physical_dimension"]

    if dimension not in DIMENSION_REFERENCE_UNITS:

        raise ValueError(
            f"Unknown physical dimension: {dimension}"
        )

    parsed_unit = u.Unit(definition["astropy_unit"])

    if not parsed_unit.is_equivalent(
        DIMENSION_REFERENCE_UNITS[dimension]
    ):
        raise ValueError(
            f"Invalid registered unit definition: {unit_symbol}"
        )

    return definition


def add_measurement(
    object_id,
    quantity_name,
    measurement_value,
    unit_symbol,
    source_name,
    *,
    uncertainty_lower=None,
    uncertainty_upper=None,
    measurement_qualifier="estimate",
    source_url=None,
    bibcode=None,
    doi=None,
    measurement_method=None,
    observation_date=None,
    notes=None,
    database_path=None,
):
    """Store an individual scientific measurement."""

    object_id = validate_positive_id(
        object_id,
        "object_id"
    )

    quantity_name = validate_text(
        quantity_name,
        "quantity_name",
        required=True
    )

    unit_symbol = validate_text(
        unit_symbol,
        "unit_symbol",
        required=True
    )

    source_name = validate_text(
        source_name,
        "source_name",
        required=True
    )

    measurement_value = validate_measurement_value(
        quantity_name,
        measurement_value
    )

    uncertainty_lower = validate_uncertainty(
        uncertainty_lower,
        "uncertainty_lower"
    )

    uncertainty_upper = validate_uncertainty(
        uncertainty_upper,
        "uncertainty_upper"
    )

    if (
        not isinstance(measurement_qualifier, str)
        or measurement_qualifier not in MEASUREMENT_QUALIFIERS
    ):
        raise ValueError("Invalid measurement qualifier")

    if measurement_qualifier != "estimate":

        if (
            uncertainty_lower is not None
            or uncertainty_upper is not None
        ):
            raise ValueError(
                "Measurement limits cannot contain uncertainties"
            )

    source_url = validate_text(source_url, "source_url")
    bibcode = validate_text(bibcode, "bibcode")
    doi = validate_text(doi, "doi")

    measurement_method = validate_text(
        measurement_method,
        "measurement_method"
    )

    observation_date = validate_text(
        observation_date,
        "observation_date"
    )

    notes = validate_text(notes, "notes")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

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
                f"Unknown astronomical object: {object_id}"
            )

        quantity = get_quantity_definition(
            connection,
            quantity_name
        )

        unit = get_unit_definition(
            connection,
            unit_symbol
        )

        dimension = quantity["physical_dimension"]

        if dimension != unit["physical_dimension"]:

            raise ValueError(
                f"Unit {unit_symbol} is incompatible "
                f"with quantity {quantity_name}"
            )

        cursor = connection.execute(
            """
            INSERT INTO physical_measurements (
                object_id,
                quantity_id,
                unit_id,
                physical_dimension,
                measurement_value,
                uncertainty_lower,
                uncertainty_upper,
                measurement_qualifier,
                source_name,
                source_url,
                bibcode,
                doi,
                measurement_method,
                observation_date,
                notes
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (
                object_id,
                quantity["quantity_id"],
                unit["unit_id"],
                dimension,
                measurement_value,
                uncertainty_lower,
                uncertainty_upper,
                measurement_qualifier,
                source_name,
                source_url,
                bibcode,
                doi,
                measurement_method,
                observation_date,
                notes
            )
        )

        return cursor.lastrowid


MEASUREMENT_SELECT = """
    SELECT
        m.*,
        q.quantity_name,
        u.unit_symbol,
        u.unit_name,
        u.astropy_unit
    FROM physical_measurements AS m
    JOIN physical_quantities AS q
        ON q.quantity_id = m.quantity_id
    JOIN measurement_units AS u
        ON u.unit_id = m.unit_id
"""


def get_measurement(measurement_id, database_path=None):
    """Retrieve an individual scientific measurement."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    with get_connection(database_path) as connection:

        row = connection.execute(
            MEASUREMENT_SELECT
            + " WHERE m.measurement_id = ?",
            (measurement_id,)
        ).fetchone()

        if row is None:
            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        return dict(row)


def get_measurements(
    object_id,
    quantity_name=None,
    database_path=None,
):
    """Retrieve all measurements associated with an entity."""

    object_id = validate_positive_id(
        object_id,
        "object_id"
    )

    with get_connection(database_path) as connection:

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
                f"Unknown astronomical object: {object_id}"
            )

        query = MEASUREMENT_SELECT + """
            WHERE m.object_id = ?
        """

        parameters = [object_id]

        if quantity_name is not None:

            quantity_name = validate_text(
                quantity_name,
                "quantity_name",
                required=True
            )

            quantity = get_quantity_definition(
                connection,
                quantity_name
            )

            query += " AND m.quantity_id = ?"

            parameters.append(
                quantity["quantity_id"]
            )

        query += " ORDER BY m.measurement_id"

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in rows]
def convert_measurement(
    measurement_id,
    target_unit_symbol,
    database_path=None,
):
    """Convert a stored measurement without modifying its record."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    target_unit_symbol = validate_text(
        target_unit_symbol,
        "target_unit_symbol",
        required=True
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        row = connection.execute(
            MEASUREMENT_SELECT
            + " WHERE m.measurement_id = ?",
            (measurement_id,)
        ).fetchone()

        if row is None:
            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        measurement = dict(row)

        source_definition = get_unit_definition(
            connection,
            measurement["unit_symbol"]
        )

        target_definition = get_unit_definition(
            connection,
            target_unit_symbol
        )

        dimension = measurement["physical_dimension"]

        if (
            source_definition["physical_dimension"] != dimension
            or target_definition["physical_dimension"] != dimension
        ):
            raise ValueError(
                f"Cannot convert {measurement['unit_symbol']} "
                f"to {target_unit_symbol}"
            )

        source_unit = u.Unit(
            source_definition["astropy_unit"]
        )

        target_unit = u.Unit(
            target_definition["astropy_unit"]
        )

        conversion_factor = validate_numeric(
            source_unit.to(target_unit),
            "conversion_factor"
        )

        if conversion_factor <= 0:
            raise ValueError(
                "Conversion factor must be positive"
            )

        converted_value = validate_numeric(
            measurement["measurement_value"]
            * conversion_factor,
            "converted_value"
        )

        def convert_uncertainty(value):

            if value is None:
                return None

            return validate_uncertainty(
                value * abs(conversion_factor),
                "converted_uncertainty"
            )

        return {
            **measurement,

            "original_measurement_value":
                measurement["measurement_value"],

            "original_unit_symbol":
                measurement["unit_symbol"],

            "original_uncertainty_lower":
                measurement["uncertainty_lower"],

            "original_uncertainty_upper":
                measurement["uncertainty_upper"],

            "measurement_value":
                converted_value,

            "uncertainty_lower":
                convert_uncertainty(
                    measurement["uncertainty_lower"]
                ),

            "uncertainty_upper":
                convert_uncertainty(
                    measurement["uncertainty_upper"]
                ),

            "unit_id":
                target_definition["unit_id"],

            "unit_symbol":
                target_definition["unit_symbol"],

            "unit_name":
                target_definition["unit_name"],

            "astropy_unit":
                target_definition["astropy_unit"],

            "conversion_factor":
                conversion_factor,

            "is_converted":
                measurement["unit_symbol"]
                != target_unit_symbol,
        }


def convert_to_standard_unit(
    measurement_id,
    database_path=None,
):
    """Convert a measurement to its standard computational unit."""

    measurement = get_measurement(
        measurement_id,
        database_path
    )

    standard_unit = get_standard_unit(
        measurement["quantity_name"]
    )

    return convert_measurement(
        measurement_id,
        standard_unit,
        database_path
    )
def clear_preferred_measurement(
    object_id,
    quantity_name,
    database_path=None,
    *,
    selection_reason,
    selected_by,
):
    """Withdraw a preference while preserving scientific history."""

    object_id = validate_positive_id(
        object_id,
        "object_id"
    )

    quantity_name = validate_text(
        quantity_name,
        "quantity_name",
        required=True
    )

    selection_reason = validate_text(
        selection_reason,
        "selection_reason",
        required=True
    )

    selected_by = validate_text(
        selected_by,
        "selected_by",
        required=True
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_measurement_entity(
            connection,
            object_id
        )

        quantity = get_quantity_definition(
            connection,
            quantity_name
        )

        quantity_id = quantity["quantity_id"]

        previous = connection.execute(
            """
            SELECT measurement_id
            FROM preferred_measurements
            WHERE object_id = ?
              AND quantity_id = ?
            """,
            (object_id, quantity_id)
        ).fetchone()

        if previous is None:

            return False

        event_sourced = (
            measurement_event_sourcing_available(connection)
        )

        if not event_sourced:

            connection.execute(
                """
                DELETE FROM preferred_measurements
                WHERE object_id = ?
                  AND quantity_id = ?
                """,
                (object_id, quantity_id)
            )

        history_id = record_preference_history(
            connection,
            object_id,
            quantity_id,
            previous["measurement_id"],
            None,
            selection_reason,
            selected_by
        )

        if event_sourced and history_id is None:

            raise RuntimeError(
                "Event-sourced withdrawal requires a history event"
            )

        remaining = connection.execute(
            """
            SELECT measurement_id
            FROM preferred_measurements
            WHERE object_id = ?
              AND quantity_id = ?
            """,
            (object_id, quantity_id)
        ).fetchone()

        if remaining is not None:

            raise RuntimeError(
                "Scientific preference withdrawal failed"
            )

        return True
PREFERRED_MEASUREMENT_SELECT = """
    SELECT
        m.*,
        q.quantity_name,
        u.unit_symbol,
        u.unit_name,
        u.astropy_unit,
        p.selection_reason,
        p.selected_by,
        p.selected_at

    FROM preferred_measurements AS p

    JOIN physical_measurements AS m
        ON m.measurement_id = p.measurement_id
        AND m.object_id = p.object_id
        AND m.quantity_id = p.quantity_id

    JOIN physical_quantities AS q
        ON q.quantity_id = m.quantity_id

    JOIN measurement_units AS u
        ON u.unit_id = m.unit_id
"""


def require_measurement_entity(connection, object_id):
    """Ensure the requested astronomical entity exists."""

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
            f"Unknown astronomical object: {object_id}"
        )


def get_preferred_measurement(
    object_id,
    quantity_name,
    database_path=None,
):
    """Retrieve the preferred measurement for one quantity."""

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

        require_measurement_entity(
            connection,
            object_id
        )

        quantity = get_quantity_definition(
            connection,
            quantity_name
        )

        row = connection.execute(
            PREFERRED_MEASUREMENT_SELECT
            + """
            WHERE p.object_id = ?
              AND p.quantity_id = ?
            """,
            (
                object_id,
                quantity["quantity_id"]
            )
        ).fetchone()

        if row is None:
            return None

        return dict(row)


def get_preferred_measurements(
    object_id,
    database_path=None,
):
    """Retrieve all preferred measurements for an entity."""

    object_id = validate_positive_id(
        object_id,
        "object_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_measurement_entity(
            connection,
            object_id
        )

        rows = connection.execute(
            PREFERRED_MEASUREMENT_SELECT
            + """
            WHERE p.object_id = ?
            ORDER BY q.quantity_name
            """,
            (object_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def measurement_history_available(connection):
    """Check whether migration 021 is available."""

    row = connection.execute(
        """
        SELECT 1
        FROM sqlite_master
        WHERE type = 'table'
          AND name = 'measurement_preference_history'
        """
    ).fetchone()

    return row is not None


def record_preference_history(
    connection,
    object_id,
    quantity_id,
    previous_measurement_id,
    new_measurement_id,
    selection_reason,
    selected_by,
):
    """Record a preference event within the caller's transaction."""

    if not measurement_history_available(connection):
        return None

    if previous_measurement_id is None:

        if new_measurement_id is None:
            raise ValueError("Invalid empty preference transition")

        action = "selected"

    elif new_measurement_id is None:

        action = "cleared"

    elif previous_measurement_id == new_measurement_id:

        action = "reaffirmed"

    else:

        action = "replaced"

    cursor = connection.execute(
        """
        INSERT INTO measurement_preference_history (
            object_id,
            quantity_id,
            previous_measurement_id,
            new_measurement_id,
            action,
            selection_reason,
            selected_by
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            object_id,
            quantity_id,
            previous_measurement_id,
            new_measurement_id,
            action,
            selection_reason,
            selected_by
        )
    )

    return cursor.lastrowid
def get_measurement_preference_history(
    object_id,
    quantity_name=None,
    database_path=None,
):
    """Retrieve chronological scientific preference decisions."""

    object_id = validate_positive_id(
        object_id,
        "object_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        if not measurement_history_available(connection):

            raise RuntimeError(
                "Measurement preference history requires migration 021"
            )

        require_measurement_entity(
            connection,
            object_id
        )

        query = """
            SELECT
                h.*,
                q.quantity_name
            FROM measurement_preference_history AS h
            JOIN physical_quantities AS q
                ON q.quantity_id = h.quantity_id
            WHERE h.object_id = ?
        """

        parameters = [object_id]

        if quantity_name is not None:

            quantity_name = validate_text(
                quantity_name,
                "quantity_name",
                required=True
            )

            quantity = get_quantity_definition(
                connection,
                quantity_name
            )

            query += " AND h.quantity_id = ?"

            parameters.append(
                quantity["quantity_id"]
            )

        query += " ORDER BY h.history_id"

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in rows]



def set_preferred_measurement(
    measurement_id,
    selection_reason,
    selected_by,
    database_path=None,
):
    """Select a preferred measurement and preserve its history."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    selection_reason = validate_text(
        selection_reason,
        "selection_reason",
        required=True
    )

    selected_by = validate_text(
        selected_by,
        "selected_by",
        required=True
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        measurement = connection.execute(
            """
            SELECT object_id, quantity_id
            FROM physical_measurements
            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if measurement is None:

            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        object_id = measurement["object_id"]

        quantity_id = measurement["quantity_id"]

        previous = connection.execute(
            """
            SELECT measurement_id
            FROM preferred_measurements
            WHERE object_id = ?
              AND quantity_id = ?
            """,
            (object_id, quantity_id)
        ).fetchone()

        previous_measurement_id = (
            previous["measurement_id"]
            if previous is not None
            else None
        )

        event_sourced = (
            measurement_event_sourcing_available(connection)
        )

        if not event_sourced:

            connection.execute(
                """
                INSERT INTO preferred_measurements (
                    object_id,
                    quantity_id,
                    measurement_id,
                    selection_reason,
                    selected_by
                )
                VALUES (?, ?, ?, ?, ?)

                ON CONFLICT(object_id, quantity_id)

                DO UPDATE SET
                    measurement_id = excluded.measurement_id,
                    selection_reason = excluded.selection_reason,
                    selected_by = excluded.selected_by,
                    selected_at = CURRENT_TIMESTAMP
                """,
                (
                    object_id,
                    quantity_id,
                    measurement_id,
                    selection_reason,
                    selected_by
                )
            )

        history_id = record_preference_history(
            connection,
            object_id,
            quantity_id,
            previous_measurement_id,
            measurement_id,
            selection_reason,
            selected_by
        )

        if event_sourced and history_id is None:

            raise RuntimeError(
                "Event-sourced preference requires a history event"
            )

        preference = connection.execute(
            """
            SELECT *
            FROM preferred_measurements
            WHERE object_id = ?
              AND quantity_id = ?
            """,
            (object_id, quantity_id)
        ).fetchone()

        if preference is None:

            raise RuntimeError(
                "Scientific preference was not established"
            )

        if preference["measurement_id"] != measurement_id:

            raise RuntimeError(
                "Derived scientific preference is inconsistent"
            )

        return dict(preference)


def measurement_event_sourcing_available(connection):
    """Check whether event-sourced preferences are available."""

    row = connection.execute(
        """
        SELECT type
        FROM sqlite_master
        WHERE name = 'preferred_measurements'
        """
    ).fetchone()

    return row is not None and row["type"] == "view"

