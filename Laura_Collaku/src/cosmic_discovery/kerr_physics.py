"""Idealized Kerr black hole physics.

SI units unless explicitly stated otherwise.

Signed spin convention:
    positive: prograde equatorial orbit
    negative: retrograde equatorial orbit

Reference:
Bardeen, Press & Teukolsky (1972), ApJ 178, 347.
"""

import math

from .computational_physics import (
    SPEED_OF_LIGHT,
    positive,
)

KERR_ENGINE_VERSION = "1.0.0"

GRAVITATIONAL_CONSTANT = 6.67430e-11
SOLAR_MASS_KG = 1.98847e30


def validate_spin(spin):

    if isinstance(spin, bool):
        raise ValueError("Spin cannot be boolean.")

    try:
        spin = float(spin)
    except (ValueError, TypeError) as error:
        raise ValueError("Invalid spin.") from error

    if not math.isfinite(spin) or abs(spin) > 1:
        raise ValueError("Spin must be within [-1, 1].")

    return spin


def gravitational_radius(mass_kg):
    """Gravitational radius GM/c^2 in metres."""

    mass = positive(mass_kg, "Mass")

    return (
        GRAVITATIONAL_CONSTANT * mass
        / SPEED_OF_LIGHT**2
    )


def gravitational_timescale(mass_kg):
    """Gravitational timescale GM/c^3 in seconds."""

    return (
        gravitational_radius(mass_kg)
        / SPEED_OF_LIGHT
    )


def dimensionless_spin(mass_kg, angular_momentum):
    """Signed dimensionless spin from SI angular momentum."""

    mass = positive(mass_kg, "Mass")

    if isinstance(angular_momentum, bool):
        raise ValueError("Invalid angular momentum.")

    J = float(angular_momentum)

    if not math.isfinite(J):
        raise ValueError("Angular momentum must be finite.")

    spin = (
        SPEED_OF_LIGHT * J
        / (GRAVITATIONAL_CONSTANT * mass**2)
    )

    return validate_spin(spin)


def angular_momentum(mass_kg, spin):
    """Signed angular momentum in kg m^2 s^-1."""

    mass = positive(mass_kg, "Mass")
    a = validate_spin(spin)

    return (
        a * GRAVITATIONAL_CONSTANT * mass**2
        / SPEED_OF_LIGHT
    )


def horizon_radius_rg(spin):
    """Outer horizon Boyer-Lindquist radius in GM/c^2."""

    a = validate_spin(spin)

    return 1 + math.sqrt(1 - a*a)


def horizon_radius(mass_kg, spin):
    """Outer horizon coordinate radius in metres."""

    return (
        gravitational_radius(mass_kg)
        * horizon_radius_rg(spin)
    )


def isco_radius_rg(spin):
    """Equatorial test-particle ISCO radius in GM/c^2."""

    a = validate_spin(spin)

    if a == 0:
        return 6.0

    z1 = (
        1
        + (1-a*a)**(1/3)
        * (
            (1+a)**(1/3)
            + (1-a)**(1/3)
        )
    )

    z2 = math.sqrt(
        3*a*a + z1*z1
    )

    radical = math.sqrt(
        max(
            0.0,
            (3-z1)*(3+z1+2*z2),
        )
    )

    return (
        3 + z2
        - math.copysign(radical, a)
    )


def isco_radius(mass_kg, spin):
    """ISCO coordinate radius in metres."""

    return (
        gravitational_radius(mass_kg)
        * isco_radius_rg(spin)
    )


def spin_from_isco(radius_rg):
    """Invert the signed equatorial Kerr ISCO relation.

    Input is dimensionless radius in GM/c^2.
    Uses bounded numerical bisection.
    """

    radius = positive(radius_rg, "ISCO radius")

    if not 1 <= radius <= 9:
        raise ValueError(
            "Kerr ISCO radius must be within [1, 9]."
        )

    if radius == 1:
        return 1.0

    if radius == 9:
        return -1.0

    if radius == 6:
        return 0.0

    lower = -1.0
    upper = 1.0

    for _ in range(64):

        midpoint = (lower + upper) / 2

        calculated = isco_radius_rg(midpoint)

        if calculated > radius:
            lower = midpoint
        else:
            upper = midpoint

    return (lower + upper) / 2
