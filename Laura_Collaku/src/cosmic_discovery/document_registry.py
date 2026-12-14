"""Persistent registration of versioned scientific documents."""

import json

from .database import get_connection

from .research_resolution import research_read_connection

from .document_retrieval import (
    DEFAULT_CACHE,
    document_directory,
    read_cached_document,
    validate_versioned_identifier,
)


DOCUMENT_REGISTRY_VERSION = "1.0.0"


class DocumentRegistryError(ValueError):
    """Invalid scientific document registration."""


def require_document_schema(connection):

    row = connection.execute(
        """
        SELECT 1
        FROM schema_migrations
        WHERE version = '047'
        """
    ).fetchone()

    if row is None:

        raise DocumentRegistryError(
            "Migration 047 is required."
        )


# ============================================================
# SCIENTIFIC PUBLICATION IDENTITY
# ============================================================


def resolve_document_publication(
    connection,
    object_id,
    identifier
):

    rows = connection.execute(
        """
        SELECT
            result.result_id,
            result.publication_id,
            result.provider_identifier

        FROM specialized_literature_results AS result

        JOIN specialized_literature_searches AS search
            ON search.search_id = result.search_id

        WHERE search.object_id = ?

          AND search.provider = 'arxiv'

          AND result.versioned_identifier = ?

        ORDER BY result.result_id
        """,
        (object_id, identifier)
    ).fetchall()

    if not rows:

        raise DocumentRegistryError(
            "Document was not discovered in this entity's library."
        )

    identities = {
        row["publication_id"]
        for row in rows
    }

    if len(identities) != 1:

        raise DocumentRegistryError(
            "Ambiguous scientific publication identity."
        )

    return dict(rows[0])


# ============================================================
# CACHED DOCUMENT REGISTRATION
# ============================================================


def register_cached_document(
    object_id,
    identifier,
    *,
    cache_root=DEFAULT_CACHE,
    database_path=None
):
    """Register a locally retrieved PDF without network access."""

    validate_versioned_identifier(identifier)

    if type(object_id) is not int or object_id <= 0:

        raise DocumentRegistryError(
            "Invalid astronomical entity ID."
        )

    directory = document_directory(
        cache_root,
        identifier
    )

    cached = read_cached_document(
        directory,
        identifier
    )

    manifest = cached["manifest"]

    if (
        manifest["provider"] != "arxiv"
        or manifest["document_format"] != "pdf"
        or manifest["scientifically_verified"] is not False
        or manifest["full_text_inspected"] is not False
    ):

        raise DocumentRegistryError(
            "Invalid original retrieval manifest."
        )

    relative_path = (
        directory.name + "/document.pdf"
    )

    manifest_json = json.dumps(

        manifest,

        sort_keys=True,

        ensure_ascii=False,

        separators=(",", ":"),

        allow_nan=False,

    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_document_schema(connection)

        publication = resolve_document_publication(
            connection,
            object_id,
            identifier
        )

        expected = {

            "publication_id":
                publication["publication_id"],

            "provider": "arxiv",

            "versioned_identifier": identifier,

            "document_format": "pdf",

            "sha256": manifest["sha256"],

            "byte_count": manifest["byte_count"],

            "relative_path": relative_path,

            "retrieval_url": manifest["retrieval_url"],

            "retrieved_at": manifest["retrieved_at"],

            "retrieval_manifest": manifest_json,

        }

        existing = connection.execute(
            """
            SELECT *
            FROM scientific_documents
            WHERE provider = 'arxiv'
              AND versioned_identifier = ?
              AND document_format = 'pdf'
            """,
            (identifier,)
        ).fetchone()

        if existing is not None:

            for key, value in expected.items():

                if existing[key] != value:

                    raise DocumentRegistryError(
                        f"Registered document mismatch: {key}"
                    )

            document_id = existing["document_id"]

            status = "already_registered"

        else:

            values = {

                **expected,

                "origin_result_id":
                    publication["result_id"],

            }

            columns = ", ".join(values)

            placeholders = ", ".join(
                "?" for _ in values
            )

            cursor = connection.execute(

                f"""
                INSERT INTO scientific_documents (
                    {columns}
                )
                VALUES ({placeholders})
                """,

                tuple(values.values())

            )

            document_id = cursor.lastrowid

            status = "registered"

    return {

        "registry_version":
            DOCUMENT_REGISTRY_VERSION,

        "document_id": document_id,

        "publication_id":
            publication["publication_id"],

        "versioned_identifier": identifier,

        "sha256": manifest["sha256"],

        "status": status,

        "scientifically_verified": False,

    }


# ============================================================
# DOCUMENT PROFILE RETRIEVAL
# ============================================================


def get_scientific_document(
    document_id,
    *,
    cache_root=DEFAULT_CACHE,
    database_path=None
):
    """Retrieve a registered document and verify its local file."""

    if type(document_id) is not int or document_id <= 0:

        raise DocumentRegistryError(
            "Invalid scientific document ID."
        )

    with research_read_connection(
        database_path
    ) as connection:

        require_document_schema(connection)

        row = connection.execute(
            """
            SELECT
                document.*,

                publication.title AS publication_title

            FROM scientific_documents AS document

            JOIN scientific_publications AS publication
                ON publication.publication_id =
                   document.publication_id

            WHERE document.document_id = ?
            """,
            (document_id,)
        ).fetchone()

        if row is None:

            raise DocumentRegistryError(
                "Unknown scientific document."
            )

        result = dict(row)

    manifest = json.loads(
        result["retrieval_manifest"]
    )

    identifier = result["versioned_identifier"]

    directory = document_directory(
        cache_root,
        identifier
    )

    cached = read_cached_document(
        directory,
        identifier
    )

    if (

        cached["manifest"] != manifest

        or manifest["sha256"] != result["sha256"]

        or manifest["byte_count"] != result["byte_count"]

        or result["relative_path"]
            != directory.name + "/document.pdf"

    ):

        raise DocumentRegistryError(
            "Registered document integrity mismatch."
        )

    result["retrieval_manifest"] = manifest

    result["pdf_path"] = cached["pdf_path"]

    result["file_integrity_verified"] = True

    result["scientifically_verified"] = False

    return result


# ============================================================
# ENTITY DOCUMENT COVERAGE
# ============================================================


def get_entity_document_inventory(
    object_id,
    *,
    database_path=None
):
    """List retrieved publication versions and registration status."""

    if type(object_id) is not int or object_id <= 0:

        raise DocumentRegistryError(
            "Invalid astronomical entity ID."
        )

    with research_read_connection(
        database_path
    ) as connection:

        require_document_schema(connection)

        entity = connection.execute(
            """
            SELECT object_id, canonical_name
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if entity is None:

            raise DocumentRegistryError(
                "Unknown astronomical entity."
            )

        rows = connection.execute(
            """
            SELECT DISTINCT

                result.publication_id,

                publication.title,

                result.versioned_identifier,

                document.document_id,

                document.sha256

            FROM specialized_literature_results AS result

            JOIN specialized_literature_searches AS search
                ON search.search_id = result.search_id

            JOIN scientific_publications AS publication
                ON publication.publication_id =
                   result.publication_id

            LEFT JOIN scientific_documents AS document

                ON document.publication_id =
                   result.publication_id

               AND document.versioned_identifier =
                   result.versioned_identifier

               AND document.provider =
                   search.provider

               AND document.document_format = 'pdf'

            WHERE search.object_id = ?

            ORDER BY
                result.publication_id,
                result.versioned_identifier
            """,
            (object_id,)
        ).fetchall()

    documents = []

    for row in rows:

        entry = dict(row)

        entry["registration_status"] = (

            "registered"

            if entry["document_id"] is not None

            else "not_registered"

        )

        documents.append(entry)

    registered = sum(

        item["document_id"] is not None

        for item in documents

    )

    return {

        "entity": dict(entity),

        "publication_version_count": len(documents),

        "registered_document_count": registered,

        "unregistered_document_count":
            len(documents) - registered,

        "documents": documents,

        "file_integrity_assessed": False,

        "scientifically_verified": False,

    }

