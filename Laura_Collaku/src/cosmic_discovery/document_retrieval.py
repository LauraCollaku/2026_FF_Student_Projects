"""Version-specific retrieval of scientific arXiv documents."""

import json
import re
import os
import time
import tempfile

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.request import (
    Request,
    build_opener,
    HTTPRedirectHandler,
)
from urllib.error import URLError
from urllib.parse import urlsplit

from .research_resolution import research_read_connection
from .research_library import require_library_schema


DOCUMENT_RETRIEVAL_VERSION = "1.0.0"

MAX_DOCUMENT_BYTES = 32 * 1024 * 1024

DEFAULT_CACHE = Path("results/scientific_documents")

ALLOWED_HOSTS = {
    "arxiv.org",
    "export.arxiv.org",
}


class DocumentRetrievalError(ValueError):
    """Invalid or unsuccessful scientific document retrieval."""


# ============================================================
# SCIENTIFIC DOCUMENT IDENTITY
# ============================================================


def validate_versioned_identifier(identifier):

    if not isinstance(identifier, str):

        raise DocumentRetrievalError(
            "Expected an arXiv identifier."
        )

    pattern = (
        r"(?:"
        r"[0-9]{4}\.[0-9]{4,5}"
        r"|"
        r"[a-zA-Z][a-zA-Z0-9.-]*/[0-9]{7}"
        r")v[1-9][0-9]*"
    )

    if not re.fullmatch(pattern, identifier):

        raise DocumentRetrievalError(
            "An exact versioned arXiv identifier is required."
        )

    return identifier


def build_document_url(identifier):

    validate_versioned_identifier(identifier)

    return f"https://export.arxiv.org/pdf/{identifier}"


def validate_document_url(url, identifier):

    parsed = urlsplit(url)

    valid_paths = {
        f"/pdf/{identifier}",
        f"/pdf/{identifier}.pdf",
    }

    if (
        parsed.scheme != "https"
        or parsed.netloc not in ALLOWED_HOSTS
        or parsed.path not in valid_paths
        or parsed.query
        or parsed.fragment
    ):

        raise DocumentRetrievalError(
            "Unexpected document destination."
        )


# ============================================================
# CONTROLLED NETWORK RETRIEVAL
# ============================================================


class ScientificRedirectHandler(HTTPRedirectHandler):

    def __init__(self, identifier):

        self.identifier = identifier

    def redirect_request(
        self, req, fp, code, msg, headers, newurl
    ):

        validate_document_url(
            newurl,
            self.identifier
        )

        # Conservative delay before a redirected request.

        time.sleep(15)

        return super().redirect_request(
            req, fp, code, msg, headers, newurl
        )


def download_document(identifier):

    url = build_document_url(identifier)

    opener = build_opener(
        ScientificRedirectHandler(identifier)
    )

    request = Request(

        url,

        headers={
            "User-Agent": (
                "CosmicDiscovery/0.1 AcademicResearch"
            ),
            "Accept": "application/pdf",
            "Accept-Encoding": "identity",
        },

    )

    try:

        with opener.open(
            request,
            timeout=60
        ) as response:

            final_url = response.geturl()

            validate_document_url(
                final_url,
                identifier
            )

            content_type = (
                response.headers.get_content_type()
            )

            if content_type not in (
                "application/pdf",
                "application/octet-stream",
            ):

                raise DocumentRetrievalError(
                    f"Unexpected content type: {content_type}"
                )

            content = response.read(
                MAX_DOCUMENT_BYTES + 1
            )

            declared_length = response.headers.get(
                "Content-Length"
            )

            if (
                declared_length is not None
                and declared_length.isdecimal()
                and int(declared_length) != len(content)
            ):

                raise DocumentRetrievalError(
                    "Incomplete document response."
                )

    except (URLError, TimeoutError, OSError) as error:

        raise DocumentRetrievalError(
            f"Document retrieval failed: {error}"
        ) from error

    validate_pdf_bytes(content)

    return content, final_url, content_type


# ============================================================
# BASIC PDF INTEGRITY VALIDATION
# ============================================================


def validate_pdf_bytes(content):

    if not isinstance(content, bytes):

        raise DocumentRetrievalError(
            "Expected binary document content."
        )

    if not 0 < len(content) <= MAX_DOCUMENT_BYTES:

        raise DocumentRetrievalError(
            "Invalid scientific document size."
        )

    if not re.match(
        rb"%PDF-[0-9]+\.[0-9]+",
        content
    ):

        raise DocumentRetrievalError(
            "Missing PDF file signature."
        )

    if not content.rstrip().endswith(b"%%EOF"):

        raise DocumentRetrievalError(
            "Missing PDF end-of-file marker."
        )


def calculate_document_hash(content):

    return sha256(content).hexdigest()


# ============================================================
# LOCAL SCIENTIFIC DOCUMENT CACHE
# ============================================================


def document_directory(cache_root, identifier):

    validate_versioned_identifier(identifier)

    safe_identifier = identifier.replace("/", "__")

    return Path(cache_root) / safe_identifier


def read_cached_document(directory, identifier):

    pdf_path = directory / "document.pdf"

    manifest_path = directory / "manifest.json"

    if not pdf_path.is_file() or not manifest_path.is_file():

        raise DocumentRetrievalError(
            "Incomplete cached scientific document."
        )

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    with pdf_path.open("rb") as file:

        content = file.read(
            MAX_DOCUMENT_BYTES + 1
        )

    validate_pdf_bytes(content)

    if (
        manifest["versioned_identifier"] != identifier
        or manifest["byte_count"] != len(content)
        or manifest["sha256"]
            != calculate_document_hash(content)
    ):

        raise DocumentRetrievalError(
            "Cached document integrity mismatch."
        )

    validate_document_url(
        manifest["retrieval_url"],
        identifier
    )

    return {

        "status": "cache_hit",

        "pdf_path": str(pdf_path),

        "manifest_path": str(manifest_path),

        "manifest": manifest,

    }


# ============================================================
# VERSION-PRESERVING DOCUMENT RETRIEVAL
# ============================================================


def retrieve_arxiv_document(
    identifier,
    *,
    cache_root=DEFAULT_CACHE
):
    """Retrieve or reuse an exact scientific document version."""

    validate_versioned_identifier(identifier)

    directory = document_directory(
        cache_root,
        identifier
    )

    if directory.exists():

        return read_cached_document(
            directory,
            identifier
        )

    content, final_url, content_type = download_document(
        identifier
    )

    validate_pdf_bytes(content)

    validate_document_url(
        final_url,
        identifier
    )

    manifest = {

        "retrieval_version":
            DOCUMENT_RETRIEVAL_VERSION,

        "provider": "arxiv",

        "versioned_identifier": identifier,

        "abstract_url":
            f"https://arxiv.org/abs/{identifier}",

        "retrieval_url": final_url,

        "retrieved_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "content_type": content_type,

        "byte_count": len(content),

        "sha256": calculate_document_hash(content),

        "document_format": "pdf",

        "full_text_inspected": False,

        "scientifically_verified": False,

    }

    directory.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Prepare the complete document and manifest before
    # exposing either as a completed cached retrieval.

    with tempfile.TemporaryDirectory(
        dir=directory.parent,
        prefix=".document_"
    ) as temporary:

        staging = Path(temporary) / "complete"

        staging.mkdir()

        with (staging / "document.pdf").open("xb") as file:

            file.write(content)

            file.flush()

            os.fsync(file.fileno())

        with (staging / "manifest.json").open(
            "x",
            encoding="utf-8"
        ) as file:

            json.dump(
                manifest,
                file,
                indent=2,
                ensure_ascii=False
            )

            file.flush()

            os.fsync(file.fileno())

        os.rename(staging, directory)

    result = read_cached_document(
        directory,
        identifier
    )

    result["status"] = "downloaded"

    return result


# ============================================================
# SCIENTIFIC RESEARCH LIBRARY INTEGRATION
# ============================================================


def retrieve_library_document(
    object_id,
    identifier,
    *,
    cache_root=DEFAULT_CACHE,
    database_path=None
):
    """Retrieve a publication version discovered by our library."""

    validate_versioned_identifier(identifier)

    if type(object_id) is not int or object_id <= 0:

        raise DocumentRetrievalError(
            "Invalid astronomical entity identifier."
        )

    with research_read_connection(
        database_path
    ) as connection:

        require_library_schema(connection)

        rows = connection.execute(
            """
            SELECT DISTINCT

                result.publication_id,

                result.provider_identifier,

                publication.title

            FROM specialized_literature_results AS result

            JOIN specialized_literature_searches AS search
                ON search.search_id = result.search_id

            JOIN scientific_publications AS publication
                ON publication.publication_id =
                   result.publication_id

            WHERE search.object_id = ?

              AND search.provider = 'arxiv'

              AND result.versioned_identifier = ?
            """,
            (object_id, identifier)
        ).fetchall()

        if len(rows) != 1:

            raise DocumentRetrievalError(
                "Unknown or ambiguous library publication."
            )

        publication = dict(rows[0])

        base_identifier = re.sub(
            r"v[1-9][0-9]*$",
            "",
            identifier
        )

        if publication["provider_identifier"] != base_identifier:

            raise DocumentRetrievalError(
                "Inconsistent library publication identity."
            )

    result = retrieve_arxiv_document(

        identifier,

        cache_root=cache_root,

    )

    result["publication"] = publication

    result["object_id"] = object_id

    return result

