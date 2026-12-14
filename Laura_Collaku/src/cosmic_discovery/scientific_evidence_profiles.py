"""Integrated scientific evidence and measurement profiles."""

import json

from .database import get_connection

from .measurements import (
    validate_positive_id,
    MEASUREMENT_SELECT,
)

from .measurement_profiles import (
    _build_measurement_profile,
)

from .publication_revisions import (
    _effective_profile,
)


def _effective_record(
    connection,
    original,
    revision_view,
    identity,
):

    if original is None:

        return None

    original = dict(original)

    revision = connection.execute(
        f"""
        SELECT *
        FROM {revision_view}
        WHERE {identity} = ?
        """,
        (original[identity],)
    ).fetchone()

    effective = dict(original)

    if revision is not None:

        corrected = json.loads(
            revision["corrected_content"]
        )

        effective.update(corrected)

    return {

        "original": original,

        "effective": effective,

        "latest_revision": (
            None if revision is None
            else dict(revision)
        ),

    }


def get_extended_measurement_profile(
    measurement_id,
    database_path=None,
):

    validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        measurement = connection.execute(
            MEASUREMENT_SELECT
            + " WHERE m.measurement_id = ?",
            (measurement_id,)
        ).fetchone()

        if measurement is None:

            raise ValueError("Unknown measurement")

        profile = _build_measurement_profile(
            connection,
            measurement
        )

        context = connection.execute(
            """
            SELECT *
            FROM measurement_contexts
            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        profile["measurement_context"] = _effective_record(
            connection,
            context,
            "latest_measurement_context_revisions",
            "context_id"
        )

        evidence = []

        rows = connection.execute(
            """
            SELECT *
            FROM measurement_scientific_evidence
            WHERE measurement_id = ?
            ORDER BY evidence_id
            """,
            (measurement_id,)
        ).fetchall()

        for row in rows:

            item = dict(row)

            citation = connection.execute(
                """
                SELECT *
                FROM scientific_citations
                WHERE citation_id = ?
                """,
                (item["citation_id"],)
            ).fetchone()

            item["citation"] = _effective_record(
                connection,
                citation,
                "latest_scientific_citation_revisions",
                "citation_id"
            )

            item["publication"] = _effective_profile(
                connection,
                item["publication_id"]
            )

            item["currently_verified"] = bool(
                item["currently_verified"]
            )

            item["requires_scientific_warning"] = bool(
                item["requires_scientific_warning"]
            )

            evidence.append(item)

        profile["scientific_evidence"] = evidence

        profile["evidence_summary"] = {

            "total": len(evidence),

            "verified_supporting": sum(
                item["currently_verified"]
                and item["evidence_role"] == "supporting"
                for item in evidence
            ),

            "verified_contradicting": sum(
                item["currently_verified"]
                and item["evidence_role"] == "contradicting"
                for item in evidence
            ),

            "requires_evidence_review": any(
                not item["currently_verified"]
                or item["requires_scientific_warning"]
                for item in evidence
            ),

        }

        return profile
