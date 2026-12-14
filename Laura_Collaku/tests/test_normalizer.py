
"""Tests for astronomical data normalization."""

import json

import numpy as np
import pytest

from src.cosmic_discovery.ingestion.normalizer import (
    normalize_text,
    normalize_float,
    normalize_integer,
    normalize_classification_codes,
    normalize_astronomical_record
)


@pytest.fixture
def raw_record():

    return {
        "requested_identifier": "M 31",
        "source_server": "simbad.harvard.edu",
        "simbad_oid": 1575544,

        "identity": [{
            "oid": np.int64(1575544),
            "main_id": "M  31",
            "otype": "AGN",
            "ra": np.float64(10.684708333333333),
            "dec": np.float64(41.26875),
            "coo_err_maj": np.ma.masked,
            "coo_err_min": np.ma.masked,
            "coo_err_angle": np.ma.masked,
            "coo_wavelength": "I",
            "coo_bibcode": "2006AJ....131.1163S"
        }],

        "identifiers": [
            {"identifier": "M  31"},
            {"identifier": "NGC   224"},
            {"identifier": "NAME Andromeda Galaxy"}
        ],

        "classifications": [
            {"otypes": "G|AGN|QSO"}
        ],

        "provenance": [{
            "oid": np.int64(1575544),
            "reported_type": "G",
            "bibcode": "2013ApJS..207...36H",
            "comments": "from bibcode"
        }]
    }


# Text normalization


def test_normalize_text():

    assert normalize_text("  M  31  ") == "M  31"


def test_normalize_bytes():

    assert normalize_text(b"AGN") == "AGN"


def test_missing_text():

    for value in (None, "", "   ", "--", np.ma.masked):

        assert normalize_text(value) is None


def test_invalid_text():

    with pytest.raises(ValueError):

        normalize_text(123)


# Numerical normalization


def test_normalize_numpy_float():

    result = normalize_float(np.float64(10.5))

    assert type(result) is float
    assert result == 10.5


def test_missing_float():

    assert normalize_float(None) is None
    assert normalize_float(np.ma.masked) is None


def test_invalid_float():

    for value in ("10.5", True, np.bool_(False)):

        with pytest.raises(ValueError):

            normalize_float(value)


def test_nonfinite_float():

    for value in (np.nan, np.inf, -np.inf):

        with pytest.raises(ValueError):

            normalize_float(value)


def test_normalize_numpy_integer():

    result = normalize_integer(np.int64(1575544))

    assert type(result) is int
    assert result == 1575544


def test_missing_integer():

    assert normalize_integer(None) is None
    assert normalize_integer(np.ma.masked) is None


def test_invalid_integer():

    for value in (1.5, 1.0, True, "123", np.bool_(True)):

        with pytest.raises(ValueError):

            normalize_integer(value)


# Classification normalization


def test_classification_codes():

    assert normalize_classification_codes(
        "G|AGN|QSO"
    ) == ["G", "AGN", "QSO"]


def test_duplicate_classification_codes():

    assert normalize_classification_codes(
        "G|AGN|G|AGN"
    ) == ["G", "AGN"]


def test_classification_case_sensitivity():

    assert normalize_classification_codes(
        "G|g|AGN"
    ) == ["G", "g", "AGN"]


def test_missing_classifications():

    assert normalize_classification_codes(None) == []


def test_invalid_classification_codes():

    with pytest.raises(ValueError):

        normalize_classification_codes("G||AGN")


# Complete astronomical records


def test_normalize_complete_record(raw_record):

    result = normalize_astronomical_record(raw_record)

    assert result["simbad_oid"] == 1575544
    assert result["main_id"] == "M  31"
    assert result["primary_type"] == "AGN"

    assert len(result["identifiers"]) == 3
    assert len(result["classifications"]) == 3
    assert len(result["provenance"]) == 1


def test_preserve_coordinate_precision(raw_record):

    result = normalize_astronomical_record(raw_record)

    assert result["coordinates"]["ra_deg"] == (
        10.684708333333333
    )

    assert result["coordinates"]["dec_deg"] == 41.26875


def test_missing_coordinate_uncertainties(raw_record):

    result = normalize_astronomical_record(raw_record)

    coordinates = result["coordinates"]

    assert coordinates["error_major_mas"] is None
    assert coordinates["error_minor_mas"] is None
    assert coordinates["error_angle_deg"] is None


def test_missing_coordinate_pair(raw_record):

    raw_record["identity"][0]["ra"] = np.ma.masked
    raw_record["identity"][0]["dec"] = np.ma.masked

    result = normalize_astronomical_record(raw_record)

    assert result["coordinates"]["ra_deg"] is None
    assert result["coordinates"]["dec_deg"] is None


def test_incomplete_coordinate_pair(raw_record):

    raw_record["identity"][0]["ra"] = None

    with pytest.raises(ValueError):

        normalize_astronomical_record(raw_record)


def test_invalid_right_ascension(raw_record):

    for value in (-1.0, 360.0, 400.0):

        raw_record["identity"][0]["ra"] = value

        with pytest.raises(ValueError):

            normalize_astronomical_record(raw_record)


def test_invalid_declination(raw_record):

    for value in (-91.0, 91.0):

        raw_record["identity"][0]["dec"] = value

        with pytest.raises(ValueError):

            normalize_astronomical_record(raw_record)


def test_negative_coordinate_uncertainty(raw_record):

    raw_record["identity"][0]["coo_err_maj"] = -1.0

    with pytest.raises(ValueError):

        normalize_astronomical_record(raw_record)


def test_inconsistent_identity(raw_record):

    raw_record["simbad_oid"] = 999999

    with pytest.raises(ValueError):

        normalize_astronomical_record(raw_record)


def test_inconsistent_provenance_identity(raw_record):

    raw_record["provenance"][0]["oid"] = 999999

    with pytest.raises(ValueError):

        normalize_astronomical_record(raw_record)


def test_missing_reported_classification(raw_record):

    raw_record["provenance"][0]["reported_type"] = ""

    with pytest.raises(ValueError):

        normalize_astronomical_record(raw_record)


def test_duplicate_identifiers(raw_record):

    raw_record["identifiers"].append(
        {"identifier": "M  31"}
    )

    result = normalize_astronomical_record(raw_record)

    assert len(result["identifiers"]) == 3


def test_missing_identity(raw_record):

    raw_record["identity"] = []

    with pytest.raises(ValueError):

        normalize_astronomical_record(raw_record)


def test_multiple_identities(raw_record):

    raw_record["identity"].append(
        raw_record["identity"][0].copy()
    )

    with pytest.raises(ValueError):

        normalize_astronomical_record(raw_record)


def test_empty_provenance(raw_record):

    raw_record["provenance"] = []

    result = normalize_astronomical_record(raw_record)

    assert result["provenance"] == []


def test_json_serialization(raw_record):

    result = normalize_astronomical_record(raw_record)

    serialized = json.dumps(result, allow_nan=False)

    assert json.loads(serialized) == result
