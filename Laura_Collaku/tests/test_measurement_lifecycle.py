"""Integrated scientific measurement lifecycle tests."""

import math
import sqlite3

import pytest

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.measurements import (
    add_measurement,
    get_measurement,
    get_measurements,
    convert_measurement,
    convert_to_standard_unit,
    set_preferred_measurement,
    get_preferred_measurement,
    clear_preferred_measurement,
    get_measurement_preference_history,
)

from src.cosmic_discovery.measurement_status import (
    assess_measurement,
    get_measurement_status,
    get_measurement_status_history,
)

from src.cosmic_discovery.measurement_corrections import (
    add_measurement_correction,
    get_measurement_lineage,
)

from src.cosmic_discovery.measurement_correction_status import (
    assess_measurement_correction,
    get_correction_status_history,
)

from src.cosmic_discovery.measurement_lineage import (
    get_scientific_measurement_lineage,
)

from src.cosmic_discovery.measurement_profiles import (
    get_scientific_measurement_profile,
    get_scientific_quantity_profile,
    get_entity_measurement_profile,
)

from src.cosmic_discovery.measurement_presentation import (
    present_measurement,
    get_presented_quantity_profile,
    get_presented_entity_profile,
)


def create_measurement(
    database,
    value=21.2,
    quantity="mass",
    unit="M_sun",
    object_id=6,
    **kwargs,
):

    return add_measurement(
        object_id,
        quantity,
        value,
        unit,
        "Synthetic scientific publication",
        database_path=database,
        **kwargs
    )


def select_measurement(database, measurement_id):

    return set_preferred_measurement(
        measurement_id,
        "Synthetic scientific preference",
        "Test curator",
        database
    )


def connect_measurements(database, original, replacement):

    return add_measurement_correction(
        original,
        replacement,
        "superseded_by",
        "Synthetic scientific correction",
        "Test curator",
        database_path=database
    )


def test_measurement_provenance(scientific_database):

    measurement_id = create_measurement(
        scientific_database,
        uncertainty_lower=1.2,
        uncertainty_upper=2.2,
        source_url="https://example.org/test",
        bibcode="SYNTHETIC",
        doi="10.0000/synthetic",
        measurement_method="Synthetic modelling"
    )

    measurement = get_measurement(
        measurement_id,
        scientific_database
    )

    assert measurement["measurement_value"] == 21.2

    assert measurement["uncertainty_lower"] == 1.2

    assert measurement["uncertainty_upper"] == 2.2

    assert measurement["unit_symbol"] == "M_sun"

    assert measurement["bibcode"] == "SYNTHETIC"

    assert measurement["doi"] == "10.0000/synthetic"

    assert measurement["measurement_method"] == (
        "Synthetic modelling"
    )


@pytest.mark.parametrize(
    "quantity,value,source,target,expected",
    [
        ("mass", 1000, "g", "kg", 1),
        ("radius", 1000, "m", "km", 1),
        ("distance", 1000, "pc", "kpc", 1),
        ("distance", 1000, "kpc", "Mpc", 1),
        ("age", 1e9, "yr", "Gyr", 1),
        ("orbital_period", 3600, "s", "h", 1),
        ("orbital_period", 86400, "s", "d", 1),
        ("parallax", 1, "arcsec", "mas", 1000),
        ("redshift", 0.1, "1", "1", 0.1),
    ]
)
def test_unit_conversion(
    scientific_database,
    quantity,
    value,
    source,
    target,
    expected,
):

    measurement_id = create_measurement(
        scientific_database,
        value=value,
        quantity=quantity,
        unit=source
    )

    original = get_measurement(
        measurement_id,
        scientific_database
    )

    converted = convert_measurement(
        measurement_id,
        target,
        scientific_database
    )

    assert math.isclose(
        converted["measurement_value"],
        expected,
        rel_tol=1e-10
    )

    assert converted["unit_symbol"] == target

    assert get_measurement(
        measurement_id,
        scientific_database
    ) == original


def test_standard_unit_conversion(scientific_database):

    measurement_id = create_measurement(
        scientific_database,
        value=100,
        quantity="radius",
        unit="km"
    )

    converted = convert_to_standard_unit(
        measurement_id,
        scientific_database
    )

    assert converted["unit_symbol"] == "m"

    assert converted["measurement_value"] == 100000


def test_uncertainty_conversion(scientific_database):

    measurement_id = create_measurement(
        scientific_database,
        value=1000,
        quantity="distance",
        unit="pc",
        uncertainty_lower=100,
        uncertainty_upper=200
    )

    converted = convert_measurement(
        measurement_id,
        "kpc",
        scientific_database
    )

    assert math.isclose(
        converted["uncertainty_lower"],
        0.1
    )

    assert math.isclose(
        converted["uncertainty_upper"],
        0.2
    )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        -1,
        True,
        "21.2",
    ]
)
def test_invalid_mass_rejected(
    scientific_database,
    value,
):

    with pytest.raises(ValueError):

        create_measurement(
            scientific_database,
            value=value
        )


@pytest.mark.parametrize(
    "uncertainty",
    [-1, float("nan"), float("inf"), True]
)
def test_invalid_uncertainty_rejected(
    scientific_database,
    uncertainty,
):

    with pytest.raises(ValueError):

        create_measurement(
            scientific_database,
            uncertainty_lower=uncertainty
        )


def test_incompatible_unit_rejected(scientific_database):

    with pytest.raises(ValueError):

        create_measurement(
            scientific_database,
            quantity="mass",
            unit="km"
        )


def test_incompatible_conversion_rejected(scientific_database):

    measurement_id = create_measurement(
        scientific_database
    )

    with pytest.raises(ValueError):

        convert_measurement(
            measurement_id,
            "km",
            scientific_database
        )


@pytest.mark.parametrize(
    "qualifier",
    ["upper_limit", "lower_limit"]
)
def test_limit_uncertainty_rejected(
    scientific_database,
    qualifier,
):

    with pytest.raises(ValueError):

        create_measurement(
            scientific_database,
            measurement_qualifier=qualifier,
            uncertainty_lower=0
        )


def test_preference_lifecycle(scientific_database):

    first = create_measurement(
        scientific_database,
        value=14.8
    )

    second = create_measurement(
        scientific_database,
        value=21.2
    )

    original = get_measurements(
        6,
        database_path=scientific_database
    )

    select_measurement(scientific_database, first)

    select_measurement(scientific_database, second)

    select_measurement(scientific_database, second)

    assert clear_preferred_measurement(
        6,
        "mass",
        scientific_database,
        selection_reason="Synthetic withdrawal",
        selected_by="Test curator"
    )

    assert not clear_preferred_measurement(
        6,
        "mass",
        scientific_database,
        selection_reason="Repeated withdrawal",
        selected_by="Test curator"
    )

    history = get_measurement_preference_history(
        6,
        "mass",
        scientific_database
    )

    assert [
        event["action"]
        for event in history
    ] == [
        "selected",
        "replaced",
        "reaffirmed",
        "cleared",
    ]

    assert get_preferred_measurement(
        6,
        "mass",
        scientific_database
    ) is None

    assert get_measurements(
        6,
        database_path=scientific_database
    ) == original


@pytest.mark.parametrize(
    "status",
    ["superseded", "invalidated", "retracted"]
)
def test_ineligible_status_withdraws_preference(
    scientific_database,
    status,
):

    measurement_id = create_measurement(
        scientific_database
    )

    select_measurement(
        scientific_database,
        measurement_id
    )

    result = assess_measurement(
        measurement_id,
        status,
        "Synthetic reassessment",
        "Test curator",
        database_path=scientific_database
    )

    assert result["preference_eligible"] is False

    assert get_preferred_measurement(
        6,
        "mass",
        scientific_database
    ) is None

    with pytest.raises(
        (ValueError, sqlite3.IntegrityError)
    ):

        select_measurement(
            scientific_database,
            measurement_id
        )


def test_disputed_preference_retained(scientific_database):

    measurement_id = create_measurement(
        scientific_database
    )

    select_measurement(
        scientific_database,
        measurement_id
    )

    assess_measurement(
        measurement_id,
        "disputed",
        "Synthetic scientific disagreement",
        "Test curator",
        database_path=scientific_database
    )

    profile = get_scientific_measurement_profile(
        measurement_id,
        scientific_database
    )

    assert profile["is_preferred"]

    assert profile["scientific_status"][
        "requires_scientific_warning"
    ]

    assert profile["scientific_status"][
        "preference_eligible"
    ]


def test_reinstatement_does_not_restore_preference(
    scientific_database,
):

    measurement_id = create_measurement(
        scientific_database
    )

    select_measurement(
        scientific_database,
        measurement_id
    )

    for status in ["invalidated", "active"]:

        assess_measurement(
            measurement_id,
            status,
            "Synthetic reassessment",
            "Test curator",
            database_path=scientific_database
        )

    assert get_preferred_measurement(
        6,
        "mass",
        scientific_database
    ) is None

    assert get_measurement_status(
        measurement_id,
        scientific_database
    )["current_status"] == "active"

    history = get_measurement_status_history(
        measurement_id,
        scientific_database
    )

    assert len(history) == 2


def test_correction_cycle_rejected(scientific_database):

    first = create_measurement(
        scientific_database,
        value=14.8
    )

    second = create_measurement(
        scientific_database,
        value=21.2
    )

    third = create_measurement(
        scientific_database,
        value=20.9
    )

    connect_measurements(
        scientific_database,
        first,
        second
    )

    connect_measurements(
        scientific_database,
        second,
        third
    )

    with pytest.raises(
        (ValueError, sqlite3.IntegrityError)
    ):

        connect_measurements(
            scientific_database,
            third,
            first
        )


def test_cross_entity_correction_rejected(
    scientific_database,
):

    first = create_measurement(
        scientific_database,
        object_id=6
    )

    second = create_measurement(
        scientific_database,
        object_id=5
    )

    with pytest.raises(ValueError):

        connect_measurements(
            scientific_database,
            first,
            second
        )


def test_cross_quantity_correction_rejected(
    scientific_database,
):

    first = create_measurement(
        scientific_database
    )

    second = create_measurement(
        scientific_database,
        quantity="radius",
        unit="km"
    )

    with pytest.raises(ValueError):

        connect_measurements(
            scientific_database,
            first,
            second
        )


def test_status_aware_lineage(scientific_database):

    first = create_measurement(
        scientific_database,
        value=14.8
    )

    second = create_measurement(
        scientific_database,
        value=21.2
    )

    third = create_measurement(
        scientific_database,
        value=20.9
    )

    connect_measurements(
        scientific_database,
        first,
        second
    )

    correction = connect_measurements(
        scientific_database,
        second,
        third
    )

    def lineage(mode="current"):

        return get_scientific_measurement_lineage(
            first,
            scientific_database,
            mode=mode
        )

    assert lineage()["measurement_count"] == 3

    assess_measurement_correction(
        correction,
        "disputed",
        "Synthetic dispute",
        "Test curator",
        database_path=scientific_database
    )

    assert lineage()["correction_count"] == 2

    assert any(
        edge["requires_scientific_warning"]
        for edge in lineage()["corrections"]
    )

    assess_measurement_correction(
        correction,
        "withdrawn",
        "Synthetic withdrawal",
        "Test curator",
        database_path=scientific_database
    )

    assert lineage()["measurement_count"] == 2

    assert lineage()["correction_count"] == 1

    assert lineage(
        "historical"
    )["measurement_count"] == 3

    assert get_measurement_lineage(
        first,
        scientific_database
    )["correction_count"] == 2

    assess_measurement_correction(
        correction,
        "active",
        "Synthetic reinstatement",
        "Test curator",
        database_path=scientific_database
    )

    assert lineage()["measurement_count"] == 3

    assert len(
        get_correction_status_history(
            correction,
            scientific_database
        )
    ) == 3


def test_lineage_resource_limits(scientific_database):

    first = create_measurement(
        scientific_database,
        value=14.8
    )

    second = create_measurement(
        scientific_database,
        value=21.2
    )

    connect_measurements(
        scientific_database,
        first,
        second
    )

    with pytest.raises(ValueError):

        get_scientific_measurement_lineage(
            first,
            scientific_database,
            max_measurements=1
        )


def test_empty_quantity_profile(scientific_database):

    profile = get_scientific_quantity_profile(
        6,
        "mass",
        scientific_database
    )

    assert profile["measurement_count"] == 0

    assert profile["preferred_measurement"] is None

    assert profile["measurements"] == []


def test_empty_entity_profile(scientific_database):

    profile = get_entity_measurement_profile(
        6,
        scientific_database
    )

    assert profile["quantity_count"] == 0

    assert profile["measurement_count"] == 0


@pytest.mark.parametrize(
    "lower,upper,expected",
    [
        (2.2, 2.2, "21.2 ± 2.2 M☉"),
        (1.2, 2.2, "21.2 +2.2 −1.2 M☉"),
    ]
)
def test_uncertainty_presentation(
    scientific_database,
    lower,
    upper,
    expected,
):

    measurement_id = create_measurement(
        scientific_database,
        uncertainty_lower=lower,
        uncertainty_upper=upper
    )

    measurement = get_measurement(
        measurement_id,
        scientific_database
    )

    result = present_measurement(measurement)

    assert result["formatted_value"] == expected


@pytest.mark.parametrize(
    "qualifier,prefix",
    [
        ("upper_limit", "≤"),
        ("lower_limit", "≥"),
    ]
)
def test_limit_presentation(
    scientific_database,
    qualifier,
    prefix,
):

    measurement_id = create_measurement(
        scientific_database,
        measurement_qualifier=qualifier
    )

    result = present_measurement(
        get_measurement(
            measurement_id,
            scientific_database
        )
    )

    assert result["formatted_value"].startswith(
        prefix
    )

    assert not result["uncertainty_available"]


def test_presented_scientific_profile(
    scientific_database,
):

    mass = create_measurement(
        scientific_database,
        uncertainty_lower=2.2,
        uncertainty_upper=2.2
    )

    radius = create_measurement(
        scientific_database,
        quantity="radius",
        unit="km",
        value=100
    )

    select_measurement(
        scientific_database,
        mass
    )

    select_measurement(
        scientific_database,
        radius
    )

    assess_measurement(
        mass,
        "disputed",
        "Synthetic disagreement",
        "Test curator",
        database_path=scientific_database
    )

    profile = get_presented_entity_profile(
        6,
        scientific_database
    )

    assert profile["quantity_count"] == 2

    assert profile["preferred_measurement_count"] == 2

    assert profile["disputed_preference_count"] == 1

    quantity = get_presented_quantity_profile(
        6,
        "mass",
        scientific_database
    )

    presentation = quantity[
        "preferred_measurement"
    ]["presentation"]

    assert presentation["formatted_value"] == (
        "21.2 ± 2.2 M☉"
    )

    assert presentation[
        "requires_scientific_warning"
    ]

    assert presentation["assessment_reason"] == (
        "Synthetic disagreement"
    )


def test_final_database_integrity(scientific_database):

    with get_connection(
        scientific_database
    ) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
