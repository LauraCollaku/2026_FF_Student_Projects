
"""Tests for SIMBAD hierarchical relationship normalization."""

import numpy as np
import pytest

from src.cosmic_discovery.ingestion.relationship_normalizer import (
    normalize_hierarchical_link,
    normalize_hierarchical_relationships
)


SERVER = "simbad.harvard.edu"


@pytest.fixture
def raw_link():

    return {
        "child_oid": np.int64(4485496),
        "child_name": "KHM31 288",
        "child_type": "Cl*",
        "parent_oid": np.int64(1575544),
        "parent_name": "M  31",
        "parent_type": "AGN",
        "membership": np.int16(100),
        "link_bibcode": "2008PASP..120....1K"
    }


def test_complete_normalization(raw_link):

    result = normalize_hierarchical_link(
        raw_link,
        SERVER
    )

    assert result == {
        "child_oid": 4485496,
        "child_name": "KHM31 288",
        "child_type": "Cl*",
        "parent_oid": 1575544,
        "parent_name": "M  31",
        "parent_type": "AGN",
        "membership_probability": 100,
        "link_bibcode": "2008PASP..120....1K",
        "source_server": SERVER
    }


def test_native_python_types(raw_link):

    result = normalize_hierarchical_link(
        raw_link,
        SERVER
    )

    assert type(result["child_oid"]) is int
    assert type(result["parent_oid"]) is int
    assert type(result["membership_probability"]) is int


@pytest.mark.parametrize(
    "membership",
    [0, 1, 25, 50, 75, 99, 100]
)
def test_valid_membership(raw_link, membership):

    raw_link["membership"] = membership

    result = normalize_hierarchical_link(
        raw_link,
        SERVER
    )

    assert result["membership_probability"] == membership


@pytest.mark.parametrize(
    "membership",
    [-1, -100, 101, 200, True, False, 75.5, "75"]
)
def test_invalid_membership(raw_link, membership):

    raw_link["membership"] = membership

    with pytest.raises(ValueError):

        normalize_hierarchical_link(
            raw_link,
            SERVER
        )


@pytest.mark.parametrize(
    "membership",
    [None, np.ma.masked]
)
def test_missing_membership(raw_link, membership):

    raw_link["membership"] = membership

    result = normalize_hierarchical_link(
        raw_link,
        SERVER
    )

    assert result["membership_probability"] is None


@pytest.mark.parametrize(
    "field",
    ["child_oid", "parent_oid"]
)
@pytest.mark.parametrize(
    "value",
    [0, -1, True, False, 1.5, "123", None, np.ma.masked]
)
def test_invalid_endpoint_oid(raw_link, field, value):

    raw_link[field] = value

    with pytest.raises(ValueError):

        normalize_hierarchical_link(
            raw_link,
            SERVER
        )


@pytest.mark.parametrize(
    "server",
    ["", " ", None, 123]
)
def test_invalid_source_server(raw_link, server):

    with pytest.raises(ValueError):

        normalize_hierarchical_link(
            raw_link,
            server
        )


def test_optional_metadata(raw_link):

    fields = [
        "child_name",
        "child_type",
        "parent_name",
        "parent_type",
        "link_bibcode"
    ]

    for field in fields:

        raw_link[field] = np.ma.masked

    result = normalize_hierarchical_link(
        raw_link,
        SERVER
    )

    for field in fields:

        assert result[field] is None


def test_text_normalization(raw_link):

    raw_link["child_name"] = "  KHM31 288  "
    raw_link["link_bibcode"] = "  2008PASP..120....1K  "

    result = normalize_hierarchical_link(
        raw_link,
        "  simbad.harvard.edu  "
    )

    assert result["child_name"] == "KHM31 288"
    assert result["link_bibcode"] == "2008PASP..120....1K"
    assert result["source_server"] == SERVER


def test_preserve_internal_spaces(raw_link):

    result = normalize_hierarchical_link(
        raw_link,
        SERVER
    )

    assert result["parent_name"] == "M  31"


def test_empty_records():

    assert normalize_hierarchical_relationships(
        [],
        SERVER
    ) == []


def test_duplicate_records(raw_link):

    records = [
        raw_link,
        raw_link.copy(),
        raw_link.copy()
    ]

    result = normalize_hierarchical_relationships(
        records,
        SERVER
    )

    assert len(result) == 1


def test_distinct_membership_preserved(raw_link):

    second = raw_link.copy()
    second["membership"] = 75

    result = normalize_hierarchical_relationships(
        [raw_link, second],
        SERVER
    )

    assert len(result) == 2

    assert {
        row["membership_probability"]
        for row in result
    } == {75, 100}


def test_distinct_references_preserved(raw_link):

    second = raw_link.copy()
    second["link_bibcode"] = "Synthetic reference"

    result = normalize_hierarchical_relationships(
        [raw_link, second],
        SERVER
    )

    assert len(result) == 2


def test_zero_distinct_from_missing(raw_link):

    zero = raw_link.copy()
    zero["membership"] = 0

    missing = raw_link.copy()
    missing["membership"] = None

    result = normalize_hierarchical_relationships(
        [zero, missing],
        SERVER
    )

    assert len(result) == 2

    assert {
        row["membership_probability"]
        for row in result
    } == {0, None}


def test_preserve_self_referencing_archive_record(raw_link):

    raw_link["child_oid"] = raw_link["parent_oid"]

    result = normalize_hierarchical_link(
        raw_link,
        SERVER
    )

    assert result["child_oid"] == result["parent_oid"]
