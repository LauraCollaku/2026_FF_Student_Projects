"""Register retrieved literature without duplicating identities."""

from .database import get_connection

from .publications import (
    normalize_publication_identifier,
    register_publication,
)


class PublicationIdentityConflict(ValueError):
    """Retrieved identifiers disagree with stored identities."""


def extract_publication_identifiers(record):

    identifiers = []

    for identifier_type, field in [
        ("arxiv", "arxiv_id"),
        ("doi", "doi"),
    ]:

        value = record.get(field)

        if value:

            identifiers.append(
                normalize_publication_identifier(
                    identifier_type,
                    value
                )
            )

    if not identifiers:

        raise ValueError(
            "Publication has no supported identifier"
        )

    return identifiers


def register_retrieved_publication(
    record,
    *,
    database_path=None,
    connection=None,
):
    """Reconcile publication identities within one transaction."""

    if connection is None:

        with get_connection(database_path) as owned:

            owned.execute("BEGIN IMMEDIATE")

            return register_retrieved_publication(
                record,
                connection=owned
            )

    if database_path is not None:

        raise ValueError(
            "Specify a connection or database path, not both"
        )

    if not connection.in_transaction:

        raise ValueError(
            "Publication reconciliation requires a transaction"
        )

    identifiers = extract_publication_identifiers(record)

    existing_ids = set()
    unmatched = []

    for kind, value in identifiers:

        row = connection.execute(
            """
            SELECT publication_id
            FROM publication_identifiers
            WHERE identifier_type = ?
              AND identifier_value = ?
            """,
            (kind, value)
        ).fetchone()

        if row is None:

            unmatched.append((kind, value))

        else:

            existing_ids.add(row["publication_id"])

    if len(existing_ids) > 1:

        raise PublicationIdentityConflict(
            "Retrieved identifiers resolve to different publications"
        )

    if existing_ids:

        publication_id = next(iter(existing_ids))

        if unmatched:

            raise PublicationIdentityConflict(
                "Known publication has newly reported identifiers "
                "requiring reconciliation: "
                + repr(unmatched)
            )

        return {
            "publication_id": publication_id,
            "status": "existing",
        }

    publication_id = register_publication(

        record["title"],

        "preprint",

        abstract=record.get("abstract"),

        peer_review_status="unknown",

        identifiers=identifiers,

        authors=record.get("authors") or [],

        connection=connection,

    )

    return {
        "publication_id": publication_id,
        "status": "registered",
    }
