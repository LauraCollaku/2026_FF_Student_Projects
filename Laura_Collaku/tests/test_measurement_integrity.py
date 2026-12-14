"""Scientific measurement database integrity tests."""

import sqlite3

from pathlib import Path
from unittest.mock import patch

import pytest

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.measurement_registry import (
    initialize_measurement_registry,
)

from src.cosmic_discovery.measurements import (
    add_measurement,
    get_measurement,
    set_preferred_measurement,
    get_preferred_measurement,
    get_measurement_preference_history,
)

from src.cosmic_discovery.measurement_status import (
    assess_measurement,
    get_measurement_status,
    get_measurement_status_history,
)

from src.cosmic_discovery.measurement_profiles import (
    get_scientific_quantity_profile,
)


PRODUCTION_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "cosmic_discovery.db"
)


@pytest.fixture
def measurement_database(scientific_database):
    """Use the independent scientific test fixture."""

    return scientific_database



def create_measurement(
    database_path,
    quantity="mass",
    value=21.2,
    unit="M_sun",
):

    return add_measurement(
        6,
        quantity,
        value,
        unit,
        "Synthetic integrity test",
        database_path=database_path
    )


def insert_raw_measurement(
    database_path,
    quantity,
    unit,
    value,
    *,
    measurement_id=None,
):

    """Insert a measurement directly through SQL."""

    with get_connection(database_path) as connection:

        quantity_row = connection.execute(
            """
            SELECT *
            FROM physical_quantities
            WHERE quantity_name = ?
            """,
            (quantity,)
        ).fetchone()

        unit_row = connection.execute(
            """
            SELECT *
            FROM measurement_units
            WHERE unit_symbol = ?
            """,
            (unit,)
        ).fetchone()

        cursor = connection.execute(
            """
            INSERT INTO physical_measurements (
                measurement_id,
                object_id,
                quantity_id,
                unit_id,
                physical_dimension,
                measurement_value,
                source_name
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                measurement_id,
                6,
                quantity_row["quantity_id"],
                unit_row["unit_id"],
                quantity_row["physical_dimension"],
                value,
                "Synthetic direct SQL test"
            )
        )

        return cursor.lastrowid


@pytest.mark.parametrize(
    "quantity,unit",
    [
        ("mass", "kg"),
        ("radius", "m"),
        ("diameter", "m"),
        ("distance", "m"),
        ("effective_temperature", "K"),
        ("luminosity", "W"),
        ("age", "yr"),
        ("orbital_period", "s"),
        ("orbital_separation", "m"),
        ("orbital_eccentricity", "1"),
    ]
)
def test_negative_physical_values_rejected(
    measurement_database,
    quantity,
    unit,
):

    with pytest.raises(sqlite3.IntegrityError):

        insert_raw_measurement(
            measurement_database,
            quantity,
            unit,
            -1
        )


@pytest.mark.parametrize(
    "value",
    [-1, -1.01, -10]
)
def test_invalid_redshift_rejected(
    measurement_database,
    value,
):

    with pytest.raises(sqlite3.IntegrityError):

        insert_raw_measurement(
            measurement_database,
            "redshift",
            "1",
            value
        )


@pytest.mark.parametrize(
    "quantity,unit,value",
    [
        ("parallax", "mas", -0.5),
        ("redshift", "1", -0.01),
        ("redshift", "1", 0),
        ("orbital_eccentricity", "1", 1.5),
        ("mass", "kg", 0),
    ]
)
def test_valid_physical_values_preserved(
    measurement_database,
    quantity,
    unit,
    value,
):

    measurement_id = insert_raw_measurement(
        measurement_database,
        quantity,
        unit,
        value
    )

    measurement = get_measurement(
        measurement_id,
        measurement_database
    )

    assert measurement["measurement_value"] == value


@pytest.mark.parametrize(
    "identifier",
    [0, -1, -100]
)
def test_invalid_measurement_identifiers_rejected(
    measurement_database,
    identifier,
):

    with pytest.raises(sqlite3.IntegrityError):

        insert_raw_measurement(
            measurement_database,
            "mass",
            "kg",
            10,
            measurement_id=identifier
        )


@pytest.mark.parametrize(
    "recursive_triggers",
    ["ON", "OFF"]
)
def test_measurement_replacement_rejected(
    measurement_database,
    recursive_triggers,
):

    measurement_id = create_measurement(
        measurement_database
    )

    original = get_measurement(
        measurement_id,
        measurement_database
    )

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            measurement_database
        ) as connection:

            connection.execute(
                f"PRAGMA recursive_triggers = {recursive_triggers}"
            )

            connection.execute(
                """
                INSERT OR REPLACE INTO physical_measurements (
                    measurement_id,
                    object_id,
                    quantity_id,
                    unit_id,
                    physical_dimension,
                    measurement_value,
                    source_name
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    measurement_id,
                    original["object_id"],
                    original["quantity_id"],
                    original["unit_id"],
                    original["physical_dimension"],
                    999,
                    "Attempted provenance replacement"
                )
            )

    assert get_measurement(
        measurement_id,
        measurement_database
    ) == original


@pytest.mark.parametrize(
    "statement",
    [
        """
        UPDATE physical_quantities
        SET description = 'Altered definition'
        WHERE quantity_name = 'age'
        """,

        """
        DELETE FROM physical_quantities
        WHERE quantity_name = 'age'
        """,

        """
        UPDATE measurement_units
        SET astropy_unit = 'km'
        WHERE unit_symbol = 'kg'
        """,

        """
        DELETE FROM measurement_units
        WHERE unit_symbol = 'kg'
        """,

        """
        INSERT OR REPLACE INTO physical_quantities (
            quantity_name,
            physical_dimension,
            description
        )
        VALUES ('mass', 'length', 'Invalid definition')
        """,

        """
        INSERT OR REPLACE INTO measurement_units (
            unit_symbol,
            unit_name,
            physical_dimension,
            astropy_unit
        )
        VALUES ('kg', 'kilogram', 'mass', 'km')
        """,
    ]
)
def test_registry_modification_rejected(
    measurement_database,
    statement,
):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            measurement_database
        ) as connection:

            connection.execute(statement)


def test_registry_initialization_remains_idempotent(
    measurement_database,
):

    result = initialize_measurement_registry(
        measurement_database
    )

    assert result["quantities_inserted"] == 0

    assert result["units_inserted"] == 0


def test_measurement_assessment_atomicity(
    measurement_database,
):

    measurement_id = create_measurement(
        measurement_database
    )

    set_preferred_measurement(
        measurement_id,
        "Synthetic initial preference",
        "Test curator",
        measurement_database
    )

    original_status = get_measurement_status(
        measurement_id,
        measurement_database
    )

    original_status_history = get_measurement_status_history(
        measurement_id,
        measurement_database
    )

    original_preference = get_preferred_measurement(
        6,
        "mass",
        measurement_database
    )

    original_preference_history = (
        get_measurement_preference_history(
            6,
            "mass",
            measurement_database
        )
    )

    original_profile = get_scientific_quantity_profile(
        6,
        "mass",
        measurement_database
    )

    # Force failure during the automatic preference withdrawal.

    with get_connection(
        measurement_database
    ) as connection:

        connection.execute(
            """
            CREATE TRIGGER synthetic_withdrawal_failure

            BEFORE INSERT ON measurement_preference_history

            WHEN NEW.action = 'cleared'

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Synthetic transaction failure'
                );

            END
            """
        )

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Synthetic transaction failure"
    ):

        assess_measurement(
            measurement_id,
            "invalidated",
            "Synthetic invalidation",
            "Test curator",
            database_path=measurement_database
        )

    assert get_measurement_status(
        measurement_id,
        measurement_database
    ) == original_status

    assert get_measurement_status_history(
        measurement_id,
        measurement_database
    ) == original_status_history

    assert get_preferred_measurement(
        6,
        "mass",
        measurement_database
    ) == original_preference

    assert get_measurement_preference_history(
        6,
        "mass",
        measurement_database
    ) == original_preference_history

    assert get_scientific_quantity_profile(
        6,
        "mass",
        measurement_database
    ) == original_profile

    # Remove the injected failure and verify recovery.

    with get_connection(
        measurement_database
    ) as connection:

        connection.execute(
            "DROP TRIGGER synthetic_withdrawal_failure"
        )

    result = assess_measurement(
        measurement_id,
        "invalidated",
        "Synthetic invalidation after recovery",
        "Test curator",
        database_path=measurement_database
    )

    assert result["current_status"] == "invalidated"

    assert get_preferred_measurement(
        6,
        "mass",
        measurement_database
    ) is None


def test_database_integrity(
    measurement_database,
):

    with get_connection(
        measurement_database
    ) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()



