
"""Normalization of scientific data retrieved from archives."""

import math
from numbers import Integral, Real

import numpy as np


def normalize_text(value):
    """Normalize textual archive values."""

    if value is None or np.ma.is_masked(value):
        return None

    if isinstance(value, bytes):
        value = value.decode("utf-8")

    if not isinstance(value, str):
        raise ValueError("Expected a textual value.")

    text = value.strip()

    if not text or text == "--":
        return None

    return text


def normalize_float(value):
    """Convert a scientific numerical value to a Python float."""

    if value is None or np.ma.is_masked(value):
        return None

    if isinstance(value, (bool, np.bool_)):
        raise ValueError("Boolean values are not measurements.")

    if not isinstance(value, Real):
        raise ValueError("Expected a real numerical value.")

    number = float(value)

    if not math.isfinite(number):
        raise ValueError("Numerical value must be finite.")

    return number


def normalize_integer(value):
    """Convert an integer archive value to a Python integer."""

    if value is None or np.ma.is_masked(value):
        return None

    if isinstance(value, (bool, np.bool_)):
        raise ValueError("Boolean values are not integers.")

    if not isinstance(value, Integral):
        raise ValueError("Expected an integer value.")

    return int(value)


def normalize_classification_codes(value):
    """Convert associated classification codes into a list."""

    text = normalize_text(value)

    if text is None:
        return []

    codes = []

    for component in text.split("|"):

        code = component.strip()

        if not code:
            raise ValueError("Empty classification code.")

        if code not in codes:
            codes.append(code)

    return codes

def normalize_astronomical_record(record):
    """Convert a raw SIMBAD record into validated Python data."""

    if not isinstance(record, dict):
        raise ValueError("Astronomical record must be a dictionary.")

    if len(record["identity"]) != 1:
        raise ValueError("Exactly one identity record is required.")

    identity = record["identity"][0]

    simbad_oid = normalize_integer(identity["oid"])
    main_id = normalize_text(identity["main_id"])
    primary_type = normalize_text(identity["otype"])
    source_server = normalize_text(record["source_server"])

    if simbad_oid is None or simbad_oid <= 0:
        raise ValueError("Invalid SIMBAD object ID.")

    if simbad_oid != normalize_integer(record["simbad_oid"]):
        raise ValueError("Inconsistent SIMBAD object identity.")

    if not main_id or not primary_type or not source_server:
        raise ValueError("Missing required identity information.")

    # Normalize astronomical coordinates.

    ra = normalize_float(identity["ra"])
    dec = normalize_float(identity["dec"])

    if (ra is None) != (dec is None):
        raise ValueError("Incomplete coordinate pair.")

    if ra is not None and not 0 <= ra < 360:
        raise ValueError("Right ascension is outside its valid range.")

    if dec is not None and not -90 <= dec <= 90:
        raise ValueError("Declination is outside its valid range.")

    # Normalize coordinate uncertainties.

    error_major = normalize_float(identity["coo_err_maj"])
    error_minor = normalize_float(identity["coo_err_min"])
    error_angle = normalize_float(identity["coo_err_angle"])

    for uncertainty in (error_major, error_minor):

        if uncertainty is not None and uncertainty < 0:
            raise ValueError("Coordinate uncertainty cannot be negative.")

    # Normalize alternative identifiers.

    identifiers = []

    for row in record["identifiers"]:

        identifier = normalize_text(row["identifier"])

        if identifier is not None and identifier not in identifiers:
            identifiers.append(identifier)

    # Normalize associated classifications.

    classifications = []

    for row in record["classifications"]:

        codes = normalize_classification_codes(row["otypes"])

        for code in codes:

            if code not in classifications:
                classifications.append(code)

    # Normalize scientific provenance.

    provenance = []

    for row in record["provenance"]:

        row_oid = normalize_integer(row["oid"])

        if row_oid != simbad_oid:
            raise ValueError("Inconsistent provenance identity.")

        reported_type = normalize_text(row["reported_type"])

        if reported_type is None:
            raise ValueError("Missing reported classification.")

        provenance.append({
            "oid": row_oid,
            "reported_type": reported_type,
            "bibcode": normalize_text(row["bibcode"]),
            "comments": normalize_text(row["comments"])
        })

    return {
        "requested_identifier": normalize_text(
            record["requested_identifier"]
        ),
        "source_server": source_server,
        "simbad_oid": simbad_oid,
        "main_id": main_id,
        "primary_type": primary_type,
        "coordinates": {
            "ra_deg": ra,
            "dec_deg": dec,
            "error_major_mas": error_major,
            "error_minor_mas": error_minor,
            "error_angle_deg": error_angle,
            "wavelength": normalize_text(
                identity["coo_wavelength"]
            ),
            "bibcode": normalize_text(
                identity["coo_bibcode"]
            )
        },
        "identifiers": identifiers,
        "classifications": classifications,
        "provenance": provenance
    }
