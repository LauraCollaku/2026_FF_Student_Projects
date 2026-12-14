"""Computational physics models using SI units.

These functions implement idealized physical models.
Their outputs are calculations, not astronomical measurements.
"""

import math


PHYSICS_ENGINE_VERSION = "1.0.0"

PLANCK_CONSTANT = 6.62607015e-34
BOLTZMANN_CONSTANT = 1.380649e-23
SPEED_OF_LIGHT = 299792458.0

STEFAN_BOLTZMANN_CONSTANT = (
    2 * math.pi**5 * BOLTZMANN_CONSTANT**4
    / (
        15
        * PLANCK_CONSTANT**3
        * SPEED_OF_LIGHT**2
    )
)


def positive(value, name):
    """Validate a positive, finite real input."""

    if isinstance(value, bool):
        raise ValueError(f"{name} cannot be boolean.")

    try:
        value = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{name} must be numerical."
        ) from error

    if not math.isfinite(value) or value <= 0:
        raise ValueError(
            f"{name} must be positive and finite."
        )

    return value


def nonnegative(value, name):
    """Validate a nonnegative, finite real input."""

    if isinstance(value, bool):
        raise ValueError(f"{name} cannot be boolean.")

    try:
        value = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{name} must be numerical."
        ) from error

    if not math.isfinite(value) or value < 0:
        raise ValueError(
            f"{name} must be nonnegative and finite."
        )

    return value


def planck_frequency(frequency_hz, temperature_k):
    """Blackbody spectral radiance.

    Returns W m^-2 sr^-1 Hz^-1.
    """

    nu = nonnegative(frequency_hz, "Frequency")
    T = positive(temperature_k, "Temperature")

    if nu == 0:
        return 0.0

    h = PLANCK_CONSTANT
    k = BOLTZMANN_CONSTANT
    c = SPEED_OF_LIGHT

    x = h * nu / (k * T)

    if x == 0:
        # Rayleigh-Jeans limit.
        return 2 * k * T * (nu / c)**2

    if x > 50:
        # Stable form in the Wien regime.
        occupation = (
            math.exp(-x)
            / (-math.expm1(-x))
        )
    else:
        occupation = 1 / math.expm1(x)

    return (
        2 * h * nu**3 / c**2
        * occupation
    )


def colour_corrected_flux(
    frequency_hz,
    effective_temperature_k,
    colour_factor,
):
    """Local spectral surface flux.

    Assumes isotropic colour-corrected emission.
    Returns W m^-2 Hz^-1.
    """

    T = positive(
        effective_temperature_k,
        "Effective temperature",
    )

    f = positive(
        colour_factor,
        "Colour correction",
    )

    return (
        math.pi / f**4
        * planck_frequency(
            frequency_hz,
            f * T,
        )
    )


def bolometric_flux(temperature_k):
    """Blackbody surface flux in W m^-2."""

    T = positive(temperature_k, "Temperature")

    return STEFAN_BOLTZMANN_CONSTANT * T**4


def transform_specific_intensity(
    emitted_intensity,
    frequency_ratio,
):
    """Transform intensity at corresponding frequencies.

    frequency_ratio = observed frequency / emitted frequency.
    Assumes collisionless photon propagation.
    """

    intensity = nonnegative(
        emitted_intensity,
        "Specific intensity",
    )

    chi = positive(
        frequency_ratio,
        "Frequency ratio",
    )

    return intensity * chi**3


def radius_from_colour_correction(
    initial_radius,
    initial_colour_factor,
    final_colour_factor,
):
    """Simplified continuum-fitting sensitivity.

    Assumes fixed flux normalization and correction factors.
    Output uses the same radius units as the input.
    """

    radius = positive(
        initial_radius,
        "Initial radius",
    )

    f1 = positive(
        initial_colour_factor,
        "Initial colour correction",
    )

    f2 = positive(
        final_colour_factor,
        "Final colour correction",
    )

    return radius * (f2 / f1)**2


def independent_standard_uncertainty(
    contributions,
):
    """Root-sum-square of uncertainty contributions.

    Assumes independent inputs and first-order propagation.
    Does not represent a worst-case uncertainty bound.
    """

    values = [
        nonnegative(value, "Uncertainty contribution")
        for value in contributions
    ]

    return math.hypot(*values)


def normalization_uncertainty(
    radius_fraction,
    colour_fraction,
    distance_fraction,
    mass_fraction,
    inclination_deg,
    inclination_uncertainty_deg,
):
    """Approximate fractional standard uncertainty in K.

    K proportional to r^2 f^-4 D^-2 M^2 cos(i).

    Assumes independent input uncertainties and fixed
    relativistic and atmosphere correction factors.
    """

    i = nonnegative(
        inclination_deg,
        "Inclination",
    )

    if i >= 90:
        raise ValueError(
            "Inclination must be below 90 degrees."
        )

    di = nonnegative(
        inclination_uncertainty_deg,
        "Inclination uncertainty",
    )

    contributions = [

        2 * nonnegative(
            radius_fraction,
            "Radius uncertainty",
        ),

        4 * nonnegative(
            colour_fraction,
            "Colour uncertainty",
        ),

        2 * nonnegative(
            distance_fraction,
            "Distance uncertainty",
        ),

        2 * nonnegative(
            mass_fraction,
            "Mass uncertainty",
        ),

        math.tan(math.radians(i))
        * math.radians(di),
    ]

    return independent_standard_uncertainty(
        contributions
    )
