"""Scientific registry of physical quantities and measurement units."""

import astropy.units as u

from .database import get_connection


# Reference units for physical dimension validation.

DIMENSION_REFERENCE_UNITS = {
    "mass": u.kg,
    "length": u.m,
    "temperature": u.K,
    "power": u.W,
    "time": u.s,
    "dimensionless": u.dimensionless_unscaled,
    "angle": u.rad,
}


# Physical quantity definitions:
# name, dimension, standard unit symbol, description.

PHYSICAL_QUANTITIES = (
    (
        "mass",
        "mass",
        "kg",
        "Mass of an astronomical entity."
    ),
    (
        "radius",
        "length",
        "m",
        "Characteristic physical radius."
    ),
    (
        "diameter",
        "length",
        "m",
        "Characteristic physical diameter."
    ),
    (
        "distance",
        "length",
        "m",
        "Distance to an astronomical entity."
    ),
    (
        "effective_temperature",
        "temperature",
        "K",
        "Effective radiative temperature."
    ),
    (
        "luminosity",
        "power",
        "W",
        "Radiated power of an astronomical entity."
    ),
    (
        "age",
        "time",
        "yr",
        "Estimated age of an astronomical entity."
    ),
    (
        "orbital_period",
        "time",
        "s",
        "Duration of one complete orbit."
    ),
    (
        "orbital_separation",
        "length",
        "m",
        "Characteristic separation of orbital components."
    ),
    (
        "orbital_eccentricity",
        "dimensionless",
        "1",
        "Dimensionless parameter describing orbital shape."
    ),
    (
        "redshift",
        "dimensionless",
        "1",
        "Relative change in observed wavelength."
    ),
    (
        "parallax",
        "angle",
        "mas",
        "Apparent angular displacement due to observer motion."
    ),
)


# Measurement unit definitions:
# symbol, name, dimension, Astropy unit.

MEASUREMENT_UNITS = (
    # Mass
    ("kg", "Kilogram", "mass", "kg"),
    ("g", "Gram", "mass", "g"),
    ("M_sun", "Solar mass", "mass", "solMass"),
    ("M_earth", "Earth mass", "mass", "earthMass"),
    ("M_jup", "Jupiter mass", "mass", "jupiterMass"),

    # Length
    ("m", "Metre", "length", "m"),
    ("km", "Kilometre", "length", "km"),
    ("AU", "Astronomical unit", "length", "AU"),
    ("ly", "Light-year", "length", "lyr"),
    ("pc", "Parsec", "length", "pc"),
    ("kpc", "Kiloparsec", "length", "kpc"),
    ("Mpc", "Megaparsec", "length", "Mpc"),
    ("Gpc", "Gigaparsec", "length", "Gpc"),
    ("R_sun", "Solar radius", "length", "solRad"),
    ("R_earth", "Earth radius", "length", "earthRad"),
    ("R_jup", "Jupiter radius", "length", "jupiterRad"),

    # Temperature
    ("K", "Kelvin", "temperature", "K"),

    # Power
    ("W", "Watt", "power", "W"),
    ("L_sun", "Solar luminosity", "power", "solLum"),
    ("erg/s", "Erg per second", "power", "erg / s"),

    # Time
    ("s", "Second", "time", "s"),
    ("min", "Minute", "time", "min"),
    ("h", "Hour", "time", "h"),
    ("d", "Day", "time", "d"),
    ("yr", "Year", "time", "yr"),
    ("Myr", "Million years", "time", "Myr"),
    ("Gyr", "Billion years", "time", "Gyr"),

    # Angle
    ("rad", "Radian", "angle", "rad"),
    ("deg", "Degree", "angle", "deg"),
    ("arcmin", "Arcminute", "angle", "arcmin"),
    ("arcsec", "Arcsecond", "angle", "arcsec"),
    ("mas", "Milliarcsecond", "angle", "mas"),

    # Dimensionless
    ("1", "Dimensionless", "dimensionless", ""),
)


def validate_registry():
    """Validate scientific consistency of registry definitions."""

    unit_definitions = {}

    for symbol, name, dimension, astropy_unit in MEASUREMENT_UNITS:

        if symbol in unit_definitions:
            raise ValueError(f"Duplicate unit symbol: {symbol}")

        if dimension not in DIMENSION_REFERENCE_UNITS:
            raise ValueError(f"Unknown physical dimension: {dimension}")

        parsed_unit = u.Unit(astropy_unit)

        reference_unit = DIMENSION_REFERENCE_UNITS[dimension]

        if not parsed_unit.is_equivalent(reference_unit):
            raise ValueError(
                f"Unit {symbol} is incompatible with {dimension}"
            )

        unit_definitions[symbol] = dimension

    quantity_names = set()

    for name, dimension, standard_unit, description in PHYSICAL_QUANTITIES:

        if name in quantity_names:
            raise ValueError(f"Duplicate physical quantity: {name}")

        if dimension not in DIMENSION_REFERENCE_UNITS:
            raise ValueError(f"Unknown physical dimension: {dimension}")

        if standard_unit not in unit_definitions:
            raise ValueError(
                f"Unknown standard unit: {standard_unit}"
            )

        if unit_definitions[standard_unit] != dimension:
            raise ValueError(
                f"Incompatible standard unit for {name}"
            )

        quantity_names.add(name)

    return {
        "quantity_count": len(PHYSICAL_QUANTITIES),
        "unit_count": len(MEASUREMENT_UNITS),
        "dimension_count": len(DIMENSION_REFERENCE_UNITS),
    }


def get_standard_unit(quantity_name):
    """Return the standard computational unit symbol."""

    for name, dimension, standard_unit, description in PHYSICAL_QUANTITIES:

        if name == quantity_name:
            return standard_unit

    raise ValueError(f"Unknown physical quantity: {quantity_name}")


def initialize_measurement_registry(database_path=None):
    """Initialize and verify the scientific measurement registry."""

    summary = validate_registry()

    quantities_inserted = 0
    units_inserted = 0

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        for name, dimension, standard_unit, description in PHYSICAL_QUANTITIES:

            cursor = connection.execute(
                """
                INSERT INTO physical_quantities (
                    quantity_name,
                    physical_dimension,
                    description
                )
                VALUES (?, ?, ?)
                ON CONFLICT(quantity_name) DO NOTHING
                """,
                (name, dimension, description)
            )

            quantities_inserted += cursor.rowcount

            existing = connection.execute(
                """
                SELECT physical_dimension, description
                FROM physical_quantities
                WHERE quantity_name = ?
                """,
                (name,)
            ).fetchone()

            if tuple(existing) != (dimension, description):
                raise ValueError(
                    f"Conflicting quantity definition: {name}"
                )

        for symbol, name, dimension, astropy_unit in MEASUREMENT_UNITS:

            cursor = connection.execute(
                """
                INSERT INTO measurement_units (
                    unit_symbol,
                    unit_name,
                    physical_dimension,
                    astropy_unit
                )
                VALUES (?, ?, ?, ?)
                ON CONFLICT(unit_symbol) DO NOTHING
                """,
                (symbol, name, dimension, astropy_unit)
            )

            units_inserted += cursor.rowcount

            existing = connection.execute(
                """
                SELECT
                    unit_name,
                    physical_dimension,
                    astropy_unit
                FROM measurement_units
                WHERE unit_symbol = ?
                """,
                (symbol,)
            ).fetchone()

            if tuple(existing) != (name, dimension, astropy_unit):
                raise ValueError(
                    f"Conflicting unit definition: {symbol}"
                )

    return {
        **summary,
        "quantities_inserted": quantities_inserted,
        "units_inserted": units_inserted,
    }
