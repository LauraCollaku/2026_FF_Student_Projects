"""Auditable bibliographic metadata corrections."""

from datetime import date

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
)

from .publications import (
    PUBLICATION_TYPES,
    PEER_REVIEW_STATUSES,
    _build_publication_profile,
    normalize_publication_identifier,
)


REVISION_FIELDS = frozenset({
    "title",
    "publication_year",
    "publication_date",
    "journal_name",
    "publisher",
    "volume",
    "issue",
    "pages",
    "abstract",
    "publication_type",
    "peer_review_status",
})


def _effective_profile(connection, publication_id):

    original = _build_publication_profile(
        connection,
        publication_id
    )

    effective = dict(original)

    revisions = connection.execute(
        """
        SELECT *
        FROM latest_publication_metadata_revisions
        WHERE publication_id = ?
        ORDER BY revision_id
        """,
        (publication_id,)
    ).fetchall()

    for revision in revisions:

        field = revision["field_name"]

        value = revision["revised_value"]

        if field == "publication_year" and value is not None:

            value = int(value)

        effective[field] = value

    return {
        "original_publication": original,
        "effective_publication": effective,
        "latest_revisions": [
            dict(row) for row in revisions
        ],
    }


def get_effective_publication(
    publication_id,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        return _effective_profile(
            connection,
            publication_id
        )


def revise_publication_metadata(
    publication_id,
    field_name,
    revised_value,
    revision_reason,
    revised_by,
    source_url,
    *,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    if field_name not in REVISION_FIELDS:

        raise ValueError("Unsupported revision field")

    revision_reason = validate_text(
        revision_reason,
        "revision_reason",
        required=True
    )

    revised_by = validate_text(
        revised_by,
        "revised_by",
        required=True
    )

    _, source_url = normalize_publication_identifier(
        "url",
        source_url
    )

    if field_name == "publication_year":

        if revised_value is not None:

            if (
                isinstance(revised_value, bool)
                or not isinstance(revised_value, int)
                or not 1 <= revised_value <= 9999
            ):

                raise ValueError(
                    "Invalid publication year"
                )

    else:

        revised_value = validate_text(
            revised_value,
            field_name,
            required=field_name in {
                "title",
                "publication_type",
                "peer_review_status"
            }
        )

    if field_name == "publication_type":

        if revised_value not in PUBLICATION_TYPES:

            raise ValueError("Invalid publication type")

    if field_name == "peer_review_status":

        if revised_value not in PEER_REVIEW_STATUSES:

            raise ValueError("Invalid peer-review status")

    if (
        field_name == "publication_date"
        and revised_value is not None
    ):

        revised_value = date.fromisoformat(
            revised_value
        ).isoformat()

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        profile = _effective_profile(
            connection,
            publication_id
        )

        effective = profile["effective_publication"]

        previous = effective[field_name]

        if previous == revised_value:

            raise ValueError(
                "Revision does not change the metadata"
            )

        candidate = dict(effective)

        candidate[field_name] = revised_value

        year = candidate["publication_year"]

        publication_date = candidate["publication_date"]

        if year is not None and publication_date is not None:

            if date.fromisoformat(
                publication_date
            ).year != year:

                raise ValueError(
                    "Publication date and year disagree"
                )

        cursor = connection.execute(
            """
            INSERT INTO publication_metadata_revisions (
                publication_id,
                field_name,
                previous_value,
                revised_value,
                revision_reason,
                revised_by,
                source_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                publication_id,
                field_name,
                None if previous is None else str(previous),
                None if revised_value is None
                else str(revised_value),
                revision_reason,
                revised_by,
                source_url
            )
        )

        return cursor.lastrowid


def get_publication_revision_history(
    publication_id,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        _build_publication_profile(
            connection,
            publication_id
        )

        return [

            dict(row)

            for row in connection.execute(
                """
                SELECT *
                FROM publication_metadata_revisions
                WHERE publication_id = ?
                ORDER BY revision_id
                """,
                (publication_id,)
            )

        ]
