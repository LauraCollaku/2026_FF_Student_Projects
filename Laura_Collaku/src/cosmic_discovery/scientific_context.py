"""Structured scientific context for astronomical entities."""

import json
import sqlite3

from collections.abc import Mapping

from . import database
from . import classification_engine
from . import measurements
from . import relationships


CONTEXT_VERSION = "1.1.0"

MAX_CONTEXT_CHARACTERS = 30000


class ScientificContextError(RuntimeError):
    """Scientific context could not be constructed."""


class ContextTooLargeError(ScientificContextError):
    """Scientific context exceeds the configured limit."""


def normalize_context_value(value):
    """Convert database records into JSON-compatible values."""

    if isinstance(value, sqlite3.Row):
        return normalize_context_value(dict(value))

    if isinstance(value, Mapping):
        return {
            key: normalize_context_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [
            normalize_context_value(item)
            for item in value
        ]

    if value is None or isinstance(
        value, (str, int, float, bool)
    ):
        return value

    raise TypeError(
        f"Unsupported context value: {type(value).__name__}"
    )


def serialize_scientific_context(
    context,
    *,
    max_characters=MAX_CONTEXT_CHARACTERS,
):
    """Serialize context without silently discarding evidence."""

    if type(max_characters) is not int or max_characters <= 0:
        raise ValueError("Invalid context size limit.")

    serialized = json.dumps(
        normalize_context_value(context),
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    )

    if len(serialized) > max_characters:
        raise ContextTooLargeError(
            f"Context contains {len(serialized)} characters; "
            f"limit is {max_characters}."
        )

    return serialized



def attach_scientific_evidence(
    records,
    parent_id_field,
    evidence_loader,
    database_path=None,
):
    """Attach evidence while preserving scientific provenance."""

    enriched = []

    for original in records:

        record = normalize_context_value(original)

        parent_id = record.get(parent_id_field)

        if type(parent_id) is not int or parent_id <= 0:
            raise ScientificContextError(
                f"Invalid scientific record ID: {parent_id_field}"
            )

        evidence = normalize_context_value(
            evidence_loader(
                parent_id,
                database_path=database_path,
            )
        )

        if not isinstance(evidence, list):
            raise ScientificContextError(
                "Invalid scientific evidence collection."
            )

        for item in evidence:

            if (
                not isinstance(item, dict)
                or item.get(parent_id_field) != parent_id
            ):
                raise ScientificContextError(
                    "Scientific evidence parent mismatch."
                )

        enriched.append({
            **record,
            "evidence": evidence,
        })

    return enriched


def build_scientific_context(
    canonical_name,
    database_path=None,
    *,
    max_characters=MAX_CONTEXT_CHARACTERS,
):
    """Collect existing scientific records for one entity."""

    if (
        not isinstance(canonical_name, str)
        or not canonical_name.strip()
    ):
        raise ValueError("Invalid canonical name.")

    entity = database.get_object(
        canonical_name.strip(),
        database_path=database_path,
    )

    if entity is None:
        raise ScientificContextError(
            f"Astronomical entity not found: {canonical_name}"
        )

    entity = normalize_context_value(entity)

    object_id = entity["object_id"]

    context = {
        "context_version": CONTEXT_VERSION,

        "entity": entity,

        "identifiers": database.get_object_identifiers(
            object_id,
            database_path=database_path,
        ),

        "classification_claims":
            classification_engine.get_object_classification_claims(
                object_id,
                database_path=database_path,
            ),

        "measurements": measurements.get_measurements(
            object_id,
            database_path=database_path,
        ),

        "preferred_measurements":
            measurements.get_preferred_measurements(
                object_id,
                database_path=database_path,
            ),

        "relationships": relationships.get_object_relationships(
            object_id,
            database_path=database_path,
        ),

        "scientific_policy": {
            "missing_information_is_unknown": True,
            "classification_claims_require_status_review": True,
            "measurements_require_units_and_provenance": True,
            "unsupported_relationships_are_not_established_facts": True,
            "invented_citations_are_prohibited": True,
        },
    }


    context["classification_claims"] = (
        attach_scientific_evidence(
            context["classification_claims"],
            "claim_id",
            classification_engine.get_classification_evidence,
            database_path=database_path,
        )
    )

    context["relationships"] = (
        attach_scientific_evidence(
            context["relationships"],
            "relationship_id",
            relationships.get_relationship_evidence,
            database_path=database_path,
        )
    )

    context = normalize_context_value(context)

    serialize_scientific_context(
        context,
        max_characters=max_characters,
    )

    return context
