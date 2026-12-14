import math

import numpy as np
import pytest

from cosmic_discovery.computational_physics import (
    planck_frequency,
    colour_corrected_flux,
    bolometric_flux,
    transform_specific_intensity,
    radius_from_colour_correction,
    independent_standard_uncertainty,
    normalization_uncertainty,
    STEFAN_BOLTZMANN_CONSTANT,
)


def test_zero_frequency():
    assert planck_frequency(0, 10000) == 0


def test_planck_numerical_reference():
    assert planck_frequency(
        2e18, 1.7e7
    ) == pytest.approx(
        417.99499038,
        rel=1e-8,
    )


def test_colour_corrected_flux_reference():
    assert colour_corrected_flux(
        2e18, 1e7, 1.7
    ) == pytest.approx(
        157.22632524,
        rel=1e-8,
    )


def test_rayleigh_jeans_limit():
    nu = 1e6
    T = 6000

    expected = (
        2 * 1.380649e-23
        * T * nu**2
        / 299792458.0**2
    )

    assert planck_frequency(
        nu, T
    ) == pytest.approx(
        expected,
        rel=1e-7,
    )


def test_high_frequency_stability():
    assert planck_frequency(1e20, 1000) == 0


def test_stefan_boltzmann_constant():
    assert STEFAN_BOLTZMANN_CONSTANT == pytest.approx(
        5.670374419e-8,
        rel=1e-9,
    )


def test_temperature_fourth_power():
    assert bolometric_flux(2000) / bolometric_flux(
        1000
    ) == pytest.approx(16)


@pytest.mark.parametrize(
    "f",
    [1.0, 1.5, 1.7, 2.0, 2.4],
)
def test_colour_correction_preserves_bolometric_flux(f):

    T = 1e7

    frequencies = np.geomspace(
        1e10,
        1e21,
        20000,
    )

    spectrum = np.array([
        colour_corrected_flux(nu, T, f)
        for nu in frequencies
    ])

    integrated = np.trapezoid(
        spectrum,
        frequencies,
    )

    assert integrated == pytest.approx(
        bolometric_flux(T),
        rel=1e-5,
    )


def test_uncorrected_blackbody():
    assert colour_corrected_flux(
        1e15, 10000, 1
    ) == pytest.approx(
        math.pi * planck_frequency(1e15, 10000)
    )


def test_redshift():
    assert transform_specific_intensity(
        5e-6, 0.8
    ) == pytest.approx(2.56e-6)


def test_blueshift():
    assert transform_specific_intensity(
        8e-7, 1.2
    ) == pytest.approx(1.3824e-6)


def test_no_frequency_shift():
    assert transform_specific_intensity(10, 1) == 10


def test_radius_sensitivity():
    assert radius_from_colour_correction(
        3, 1.6, 1.8
    ) == pytest.approx(3.796875)


def test_radius_monotonicity():
    assert radius_from_colour_correction(
        3, 1.6, 2.0
    ) > 3


def test_independent_mass_distance_uncertainty():
    assert independent_standard_uncertainty(
        [0.1, 0.1]
    ) == pytest.approx(math.sqrt(0.02))


def test_corrected_chapter_uncertainty():
    result = normalization_uncertainty(
        0.05, 0.10, 0.08, 0.06, 45, 3
    )

    assert result == pytest.approx(
        0.46123915356,
        rel=1e-8,
    )


@pytest.mark.parametrize(
    "temperature",
    [0, -1, float("nan"), float("inf"), True],
)
def test_invalid_temperature(temperature):
    with pytest.raises(ValueError):
        planck_frequency(1e15, temperature)


@pytest.mark.parametrize(
    "frequency",
    [-1, float("nan"), float("inf"), True],
)
def test_invalid_frequency(frequency):
    with pytest.raises(ValueError):
        planck_frequency(frequency, 10000)


def test_invalid_colour_factor():
    with pytest.raises(ValueError):
        colour_corrected_flux(1e15, 10000, 0)


def test_invalid_frequency_ratio():
    with pytest.raises(ValueError):
        transform_specific_intensity(1, -1)


def test_invalid_uncertainty():
    with pytest.raises(ValueError):
        independent_standard_uncertainty([0.1, -0.2])


def test_edge_on_singularity():
    with pytest.raises(ValueError):
        normalization_uncertainty(
            0.05, 0.1, 0.08, 0.06, 90, 3
        )
