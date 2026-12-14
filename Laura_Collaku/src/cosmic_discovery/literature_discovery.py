"""Automatic astronomical literature discovery workflow."""

import json

from .database import get_connection

from .measurements import validate_positive_id

from .literature_retrieval import (
    build_object_search_query,
    search_arxiv_publications,
)

from .literature_relevance import (
    assess_preliminary_relevance,
)

from .literature_registration import (
    register_retrieved_publication,
    PublicationIdentityConflict,
)


def get_literature_search(
    search_id,
    database_path=None,
):

    validate_positive_id(
        search_id,
        "search_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        search = connection.execute(
            """
            SELECT *
            FROM literature_searches
            WHERE search_id = ?
            """,
            (search_id,)
        ).fetchone()

        if search is None:
            raise ValueError("Unknown literature search")

        results = []

        for row in connection.execute(
            """
            SELECT *
            FROM literature_search_results
            WHERE search_id = ?
            ORDER BY relevance_score DESC,
                     result_position
            """,
            (search_id,)
        ):

            result = dict(row)

            result["raw_metadata"] = json.loads(
                result["raw_metadata"]
            )

            results.append(result)

        return {

            "search": dict(search),

            "results": results,

        }


def discover_scientific_literature(
    object_id,
    *,
    aliases=None,
    max_results=20,
    cache_hours=24,
    force_refresh=False,
    database_path=None,
):

    validate_positive_id(
        object_id,
        "object_id"
    )

    if (
        type(max_results) is not int
        or not 1 <= max_results <= 100
    ):
        raise ValueError("Invalid result limit")

    if (
        type(cache_hours) is not int
        or not 0 <= cache_hours <= 8760
    ):
        raise ValueError("Invalid cache duration")

    with get_connection(database_path) as connection:

        entity = connection.execute(
            """
            SELECT canonical_name
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if entity is None:
            raise ValueError("Unknown astronomical entity")

        object_name = entity["canonical_name"]

        query = build_object_search_query(
            object_name,
            aliases
        )

        cached = None

        if not force_refresh and cache_hours > 0:

            cached = connection.execute(
                """
                SELECT search_id
                FROM literature_searches

                WHERE object_id = ?
                  AND provider = 'arxiv'
                  AND search_query = ?
                  AND requested_limit = ?

                  AND retrieved_at >= datetime(
                      'now', ?
                  )

                ORDER BY search_id DESC
                LIMIT 1
                """,
                (
                    object_id,
                    query,
                    max_results,
                    f"-{cache_hours} hours",
                )
            ).fetchone()

    if cached is not None:

        result = get_literature_search(
            cached["search_id"],
            database_path
        )

        result["from_cache"] = True

        return result

    publications = search_arxiv_publications(

        object_name,

        aliases=aliases,

        max_results=max_results,

    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        processed = []

        for position, publication in enumerate(
            publications,
            start=1
        ):

            relevance = assess_preliminary_relevance(
                publication,
                object_name,
                aliases
            )

            notes = None

            try:

                registration = (
                    register_retrieved_publication(
                        publication,
                        connection=connection
                    )
                )

            except PublicationIdentityConflict as error:

                registration = {

                    "publication_id": None,

                    "status": "conflict",

                }

                notes = str(error)

            processed.append({

                "position": position,

                "publication": publication,

                "relevance": relevance,

                "registration": registration,

                "notes": notes,

            })


        cursor = connection.execute(
            """
            INSERT INTO literature_searches (
                object_id,
                provider,
                search_query,
                requested_limit,
                result_count
            )
            VALUES (?, 'arxiv', ?, ?, ?)
            """,
            (
                object_id,
                query,
                max_results,
                len(processed),
            )
        )

        search_id = cursor.lastrowid

        for item in processed:

            publication = item["publication"]

            registration = item["registration"]

            publication_id = registration[
                "publication_id"
            ]

            connection.execute(
                """
                INSERT INTO literature_search_results (
                    search_id,
                    result_position,
                    provider_identifier,
                    publication_id,
                    raw_metadata,
                    relevance_score,
                    ingestion_status,
                    ingestion_notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    search_id,
                    item["position"],
                    publication["versioned_arxiv_id"],
                    publication_id,
                    json.dumps(
                        publication,
                        ensure_ascii=False,
                        allow_nan=False
                    ),
                    item["relevance"]["score"],
                    registration["status"],
                    item["notes"],
                )
            )

            if publication_id is not None:

                connection.execute(
                    """
                    INSERT INTO entity_publications (
                        object_id,
                        publication_id
                    )
                    VALUES (?, ?)

                    ON CONFLICT (
                        object_id,
                        publication_id
                    )
                    DO NOTHING
                    """,
                    (
                        object_id,
                        publication_id,
                    )
                )

    result = get_literature_search(
        search_id,
        database_path
    )

    result["from_cache"] = False

    return result
