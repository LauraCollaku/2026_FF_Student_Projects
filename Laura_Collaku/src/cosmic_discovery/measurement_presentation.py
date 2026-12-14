"""Scientific measurement conversion and presentation."""

import math

from decimal import Decimal, localcontext

from astropy import units as u

from .measurement_registry import MEASUREMENT_UNITS

from .measurements import (
    validate_numeric,
    validate_text,
)

from .measurement_profiles import (
    get_scientific_measurement_profile,
    get_scientific_quantity_profile,
    get_entity_measurement_profile,
)


DISPLAY_UNIT_CANDIDATES = {

    "mass": (
        "kg", "M_earth", "M_jup", "M_sun"
    ),

    "radius": (
        "m", "km", "R_earth", "R_jup", "R_sun"
    ),

    "diameter": (
        "m", "km", "R_earth", "R_jup", "R_sun"
    ),

    "distance": (
        "m", "km", "AU", "pc", "kpc", "Mpc", "Gpc"
    ),

    "orbital_separation": (
        "m", "km", "AU", "pc"
    ),

    "effective_temperature": (
        "K",
    ),

    "luminosity": (
        "W", "L_sun"
    ),

    "age": (
        "yr", "Myr", "Gyr"
    ),

    "orbital_period": (
        "s", "min", "h", "d", "yr"
    ),

    "orbital_eccentricity": (
        "1",
    ),

    "redshift": (
        "1",
    ),

    "parallax": (
        "mas",
    ),
}


UNIT_LABELS = {

    "M_sun": "M☉",

    "M_earth": "M⊕",

    "M_jup": "M♃",

    "R_sun": "R☉",

    "R_earth": "R⊕",

    "R_jup": "R♃",

    "L_sun": "L☉",

    "1": "",
}


REGISTERED_UNITS = {

    symbol: u.Unit(astropy_unit)

    for symbol, name, dimension, astropy_unit
    in MEASUREMENT_UNITS
}


def get_display_unit_label(unit_symbol):
    """Return a human-readable scientific unit label."""

    return UNIT_LABELS.get(
        unit_symbol,
        unit_symbol
    )


def convert_profile_measurement(
    measurement,
    target_unit_symbol,
):
    """Convert a retrieved measurement without changing its source."""

    target_unit_symbol = validate_text(
        target_unit_symbol,
        "target_unit_symbol",
        required=True
    )

    if target_unit_symbol not in REGISTERED_UNITS:

        raise ValueError(
            f"Unknown display unit: {target_unit_symbol}"
        )

    source_unit = u.Unit(
        measurement["astropy_unit"]
    )

    target_unit = REGISTERED_UNITS[
        target_unit_symbol
    ]

    if not source_unit.is_equivalent(target_unit):

        raise ValueError(
            "Incompatible scientific display unit"
        )

    factor = validate_numeric(
        source_unit.to(target_unit),
        "conversion_factor"
    )

    if factor <= 0:

        raise ValueError(
            "Conversion factor must be positive"
        )

    def convert(value):

        if value is None:

            return None

        converted = validate_numeric(
            value * factor,
            "converted_value"
        )

        if value != 0 and converted == 0:

            raise ValueError(
                "Scientific conversion underflow"
            )

        return converted

    return {

        "measurement_id": measurement["measurement_id"],

        "quantity_name": measurement["quantity_name"],

        "measurement_value": convert(
            measurement["measurement_value"]
        ),

        "uncertainty_lower": convert(
            measurement["uncertainty_lower"]
        ),

        "uncertainty_upper": convert(
            measurement["uncertainty_upper"]
        ),

        "measurement_qualifier": measurement[
            "measurement_qualifier"
        ],

        "unit_symbol": target_unit_symbol,

        "unit_label": get_display_unit_label(
            target_unit_symbol
        ),

        "original_unit_symbol": measurement[
            "unit_symbol"
        ],

        "conversion_factor": factor,
    }


def select_display_unit(measurement):
    """Select a readable unit according to physical magnitude."""

    quantity_name = measurement["quantity_name"]

    original_symbol = measurement["unit_symbol"]

    candidates = DISPLAY_UNIT_CANDIDATES.get(
        quantity_name
    )

    if not candidates:

        return original_symbol

    value = abs(
        measurement["measurement_value"]
    )

    if value == 0:

        return original_symbol

    source_unit = u.Unit(
        measurement["astropy_unit"]
    )

    selected = candidates[0]

    for candidate in candidates:

        target = REGISTERED_UNITS[candidate]

        if not source_unit.is_equivalent(target):

            continue

        factor = source_unit.to(target)

        magnitude = value * factor

        if math.isfinite(magnitude) and magnitude >= 1:

            selected = candidate

    return selected


def _decimal(value):
    """Convert a finite numerical value to Decimal."""

    value = validate_numeric(
        value,
        "formatting_value"
    )

    return Decimal(str(value))


def _significant_quantum(value, digits):
    """Determine the decimal place for significant-digit rounding."""

    if value == 0:

        return Decimal("1")

    exponent = value.copy_abs().adjusted()

    return Decimal("1").scaleb(
        exponent - digits + 1
    )


def _format_decimal(value, quantum):
    """Round and format a decimal value."""

    with localcontext() as context:

        context.prec = 1000

        rounded = value.quantize(quantum)

        if rounded == 0:

            rounded = rounded.copy_abs()

        if rounded != 0 and (
            rounded.copy_abs().adjusted() >= 6
            or rounded.copy_abs().adjusted() <= -4
        ):

            return format(rounded, "E")

        return format(rounded, "f")


def format_scientific_measurement(
    converted,
    *,
    significant_digits=4,
    uncertainty_digits=2,
):
    """Format estimates, uncertainties and scientific limits."""

    for name, digits in [

        ("significant_digits", significant_digits),

        ("uncertainty_digits", uncertainty_digits),

    ]:

        if (
            isinstance(digits, bool)
            or not isinstance(digits, int)
            or not 1 <= digits <= 15
        ):

            raise ValueError(
                f"{name} must be an integer from 1 to 15"
            )

    value = _decimal(
        converted["measurement_value"]
    )

    lower = converted["uncertainty_lower"]

    upper = converted["uncertainty_upper"]

    qualifier = converted["measurement_qualifier"]

    unit_label = converted["unit_label"]

    if qualifier not in {
        "estimate",
        "upper_limit",
        "lower_limit",
    }:

        raise ValueError(
            "Unknown scientific measurement qualifier"
        )

    lower = (
        _decimal(lower)
        if lower is not None
        else None
    )

    upper = (
        _decimal(upper)
        if upper is not None
        else None
    )

    uncertainties = [
        uncertainty
        for uncertainty in (lower, upper)
        if uncertainty is not None
    ]

    if any(error < 0 for error in uncertainties):

        raise ValueError(
            "Scientific uncertainties cannot be negative"
        )

    if qualifier != "estimate" and uncertainties:

        raise ValueError(
            "Scientific limits cannot contain estimate uncertainties"
        )

    positive_uncertainties = [

        uncertainty

        for uncertainty in uncertainties

        if uncertainty > 0
    ]

    if positive_uncertainties:

        quantum = _significant_quantum(
            min(positive_uncertainties),
            uncertainty_digits
        )

    else:

        quantum = _significant_quantum(
            value,
            significant_digits
        )

    value_text = _format_decimal(
        value,
        quantum
    )

    lower_text = (

        _format_decimal(lower, quantum)

        if lower is not None

        else None
    )

    upper_text = (

        _format_decimal(upper, quantum)

        if upper is not None

        else None
    )

    if qualifier == "upper_limit":

        formatted = f"≤ {value_text}"

    elif qualifier == "lower_limit":

        formatted = f"≥ {value_text}"

    elif lower is None and upper is None:

        formatted = value_text

    elif lower is not None and lower == upper:

        formatted = (
            f"{value_text} ± {lower_text}"
        )

    else:

        formatted = (

            f"{value_text} "

            f"+{upper_text if upper_text is not None else '?'} "

            f"−{lower_text if lower_text is not None else '?'}"
        )

    if unit_label:

        formatted += f" {unit_label}"

    return {

        "formatted_value": formatted,

        "value_text": value_text,

        "uncertainty_lower_text": lower_text,

        "uncertainty_upper_text": upper_text,

        "uncertainty_available": bool(uncertainties),

        "uncertainty_complete": (
            lower is not None and upper is not None
        ),

        "measurement_qualifier": qualifier,

        "unit_label": unit_label,
    }


def present_measurement(
    measurement,
    *,
    target_unit_symbol=None,
    significant_digits=4,
    uncertainty_digits=2,
):
    """Generate a complete scientific display representation."""

    if target_unit_symbol is None:

        target_unit_symbol = select_display_unit(
            measurement
        )

    converted = convert_profile_measurement(
        measurement,
        target_unit_symbol
    )

    formatted = format_scientific_measurement(
        converted,
        significant_digits=significant_digits,
        uncertainty_digits=uncertainty_digits
    )

    return {

        **converted,

        **formatted,
    }


def _present_profile(
    profile,
    target_unit_symbol=None,
):
    """Add presentation metadata to a scientific profile."""

    result = dict(profile)

    result["presentation"] = present_measurement(

        profile["measurement"],

        target_unit_symbol=target_unit_symbol
    )

    status = profile["scientific_status"]

    result["presentation"]["scientific_status"] = (
        status["current_status"]
    )

    result["presentation"]["requires_scientific_warning"] = (
        status["requires_scientific_warning"]
    )

    result["presentation"]["assessment_reason"] = (
        status["assessment_reason"]
    )

    return result


def get_presented_measurement_profile(
    measurement_id,
    database_path=None,
    *,
    target_unit_symbol=None,
):
    """Retrieve a formatted individual scientific profile."""

    profile = get_scientific_measurement_profile(
        measurement_id,
        database_path
    )

    return _present_profile(
        profile,
        target_unit_symbol
    )


def _present_quantity(profile, target_unit_symbol=None):
    """Present all measurements of one physical quantity."""

    result = dict(profile)

    measurements = [

        _present_profile(
            measurement,
            target_unit_symbol
        )

        for measurement in profile["measurements"]
    ]

    result["measurements"] = measurements

    result["preferred_measurement"] = next(

        (
            measurement
            for measurement in measurements
            if measurement["is_preferred"]
        ),

        None
    )

    return result


def get_presented_quantity_profile(
    object_id,
    quantity_name,
    database_path=None,
    *,
    target_unit_symbol=None,
):
    """Retrieve formatted measurements of one quantity."""

    profile = get_scientific_quantity_profile(
        object_id,
        quantity_name,
        database_path
    )

    return _present_quantity(
        profile,
        target_unit_symbol
    )


def get_presented_entity_profile(
    object_id,
    database_path=None,
):
    """Retrieve all formatted scientific properties of an entity."""

    profile = get_entity_measurement_profile(
        object_id,
        database_path
    )

    result = dict(profile)

    result["quantities"] = [

        _present_quantity(quantity)

        for quantity in profile["quantities"]
    ]

    return result
