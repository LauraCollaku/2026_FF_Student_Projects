import math

import numpy as np
import pytest

from cosmic_discovery.kerr_physics import (
    SOLAR_MASS_KG,
    gravitational_radius,
    gravitational_timescale,
    dimensionless_spin,
    angular_momentum,
    horizon_radius_rg,
    horizon_radius,
    isco_radius_rg,
    isco_radius,
    spin_from_isco,
)


def test_solar_mass_gravitational_radius():

    assert gravitational_radius(
        SOLAR_MASS_KG
    ) == pytest.approx(
        1476.67,
        rel=1e-4,
    )


def test_solar_mass_timescale():

    assert gravitational_timescale(
        SOLAR_MASS_KG
    ) == pytest.approx(
        4.9255e-6,
        rel=1e-4,
    )


def test_mass_scaling():

    assert gravitational_radius(
        10 * SOLAR_MASS_KG
    ) / gravitational_radius(
        SOLAR_MASS_KG
    ) == pytest.approx(10)


@pytest.mark.parametrize(
    "spin, expected",
    [
        (-1.0, 9.0),
        (-0.5, 7.5545847145),
        (0.0, 6.0),
        (0.5, 4.2330025295),
        (0.9, 2.3208830418),
        (1.0, 1.0),
    ],
)
def test_isco_reference_values(spin, expected):

    assert isco_radius_rg(spin) == pytest.approx(
        expected,
        abs=1e-8,
    )


@pytest.mark.parametrize(
    "spin, expected",
    [
        (-1, 1),
        (0, 2),
        (0.6, 1.8),
        (1, 1),
    ],
)
def test_horizon_reference_values(spin, expected):

    assert horizon_radius_rg(spin) == pytest.approx(
        expected
    )


@pytest.mark.parametrize(
    "spin",
    np.linspace(-1, 1, 41),
)
def test_isco_outside_horizon(spin):

    assert isco_radius_rg(spin) >= (
        horizon_radius_rg(spin) - 1e-12
    )


def test_isco_monotonically_decreases():

    spins = np.linspace(-1, 1, 1001)

    radii = [
        isco_radius_rg(spin)
        for spin in spins
    ]

    assert np.all(np.diff(radii) < 0)


@pytest.mark.parametrize(
    "spin",
    np.linspace(-1, 1, 41),
)
def test_isco_stability_equation(spin):

    r = isco_radius_rg(spin)

    # Independent marginal-stability condition.

    residual = (
        r*r
        - 6*r
        + 8*spin*math.sqrt(r)
        - 3*spin*spin
    )

    assert residual == pytest.approx(
        0,
        abs=1e-10,
    )


@pytest.mark.parametrize(
    "spin",
    np.linspace(-1, 1, 41),
)
def test_inverse_isco(spin):

    assert spin_from_isco(
        isco_radius_rg(spin)
    ) == pytest.approx(
        spin,
        abs=1e-8,
    )


@pytest.mark.parametrize(
    "spin",
    [-0.9, -0.5, 0, 0.5, 0.9],
)
def test_angular_momentum_round_trip(spin):

    mass = 10 * SOLAR_MASS_KG

    J = angular_momentum(mass, spin)

    assert dimensionless_spin(
        mass, J
    ) == pytest.approx(spin)


def test_physical_isco_radius():

    mass = 10 * SOLAR_MASS_KG

    assert isco_radius(mass, 0) == pytest.approx(
        6 * gravitational_radius(mass)
    )


def test_physical_horizon_radius():

    mass = 10 * SOLAR_MASS_KG

    assert horizon_radius(mass, 0) == pytest.approx(
        2 * gravitational_radius(mass)
    )


@pytest.mark.parametrize(
    "spin",
    [
        -1.01, 1.01, float("nan"),
        float("inf"), True, None,
    ],
)
def test_invalid_spin(spin):

    with pytest.raises(ValueError):
        isco_radius_rg(spin)


@pytest.mark.parametrize(
    "radius",
    [0.9, 9.1, 0, -1, float("nan"), True],
)
def test_invalid_isco(radius):

    with pytest.raises(ValueError):
        spin_from_isco(radius)


@pytest.mark.parametrize(
    "mass",
    [0, -1, float("nan"), float("inf"), True],
)
def test_invalid_mass(mass):

    with pytest.raises(ValueError):
        gravitational_radius(mass)
