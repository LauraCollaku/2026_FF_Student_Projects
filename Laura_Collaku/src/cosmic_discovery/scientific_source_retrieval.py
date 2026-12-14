"""Version-specific scientific LaTeX source retrieval."""

import gzip
import io
import json
import re
import tarfile
import tempfile

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

from .document_latex import (
    DEFAULT_CACHE,
    MAX_ARCHIVE_BYTES,
    MAX_DECOMPRESSED_BYTES,
    MAX_SOURCE_FILE_BYTES,
    MAX_FILES,
    load_latex_sources,
)


SOURCE_RETRIEVAL_VERSION = "1.0.0"


class ScientificSourceError(RuntimeError):
    """Invalid or unavailable scientific source."""


def validate_identifier(identifier):

    if not re.fullmatch(
        r"\d{4}\.\d{4,5}v[1-9]\d*",
        identifier,
    ):
        raise ScientificSourceError(
            "Expected an exact versioned arXiv identifier."
        )


def validate_source_url(url, identifier):

    parsed = urlparse(url)

    if (
        parsed.scheme != "https"
        or parsed.hostname not in (
            "arxiv.org",
            "export.arxiv.org",
        )
        or parsed.path not in (
            f"/src/{identifier}",
            f"/e-print/{identifier}",
        )
    ):
        raise ScientificSourceError(
            f"Unexpected source URL: {url}"
        )


def inspect_source_archive(content):

    if not 0 < len(content) <= MAX_ARCHIVE_BYTES:

        raise ScientificSourceError(
            "Invalid source archive size."
        )

    if content.startswith(b"\x1f\x8b"):

        with gzip.GzipFile(
            fileobj=io.BytesIO(content)
        ) as compressed:

            decoded = compressed.read(
                MAX_DECOMPRESSED_BYTES + 1
            )

    else:
        decoded = content

    if len(decoded) > MAX_DECOMPRESSED_BYTES:

        raise ScientificSourceError(
            "Source decompression limit exceeded."
        )

    inventory = []

    try:

        archive = tarfile.open(
            fileobj=io.BytesIO(decoded),
            mode="r:",
        )

    except tarfile.ReadError:

        text = decoded.decode(
            "utf-8",
            errors="strict",
        )

        if not any(
            marker in text
            for marker in (
                r"\documentclass",
                r"\documentstyle",
            )
        ):

            raise ScientificSourceError(
                "Unsupported scientific source format."
            )

        source_format = "single_latex_file"

        inventory.append({

            "name": "manuscript.tex",

            "size": len(decoded),

            "file_type": "tex",

            "main_document_candidate": True,
        })

    else:

        source_format = "tar_archive"

        seen = set()

        with archive:

            for index, member in enumerate(archive):

                if index >= MAX_FILES:

                    raise ScientificSourceError(
                        "Archive file limit exceeded."
                    )

                if not member.isfile():
                    continue

                if member.name in seen:

                    raise ScientificSourceError(
                        "Duplicate archive filename."
                    )

                seen.add(member.name)

                suffix = Path(
                    member.name
                ).suffix.lower()

                entry = {

                    "name": member.name,

                    "size": member.size,

                    "file_type": suffix.lstrip("."),

                    "main_document_candidate": False,
                }

                if suffix == ".tex":

                    if member.size > MAX_SOURCE_FILE_BYTES:

                        raise ScientificSourceError(
                            "LaTeX source file too large."
                        )

                    with archive.extractfile(member) as file:

                        text = file.read().decode(
                            "utf-8",
                            errors="replace",
                        )

                    entry["main_document_candidate"] = any(

                        marker in text

                        for marker in (
                            r"\documentclass",
                            r"\documentstyle",
                        )
                    )

                inventory.append(entry)

    latex_files = [

        item for item in inventory

        if item["file_type"] == "tex"
    ]

    if not latex_files:

        raise ScientificSourceError(
            "No LaTeX source files found."
        )

    return {

        "source_format": source_format,

        "decompressed_byte_count": len(decoded),

        "file_count": len(inventory),

        "latex_file_count": len(latex_files),

        "main_document_candidates": [

            item["name"]

            for item in latex_files

            if item["main_document_candidate"]
        ],

        "file_inventory": inventory,
    }


def retrieve_scientific_source(
    identifier,
    *,
    cache_root=DEFAULT_CACHE,
):

    validate_identifier(identifier)

    cache_root = Path(cache_root)

    directory = cache_root / identifier

    url = f"https://arxiv.org/src/{identifier}"

    if directory.exists():

        manifest, files = load_latex_sources(
            identifier,
            cache_root=cache_root,
        )

        validate_source_url(
            manifest["retrieval_url"],
            identifier,
        )

        return {

            "status": "cache_hit",

            "cache_directory": str(directory),

            "manifest": manifest,

            "explicit_download_requests": 0,
        }

    request = Request(

        url,

        headers={
            "User-Agent":
                "CosmicDiscovery/1.0 Scientific Research"
        },
    )

    with urlopen(request, timeout=60) as response:

        final_url = response.geturl()

        validate_source_url(
            final_url,
            identifier,
        )

        content = response.read(
            MAX_ARCHIVE_BYTES + 1
        )

    inspection = inspect_source_archive(content)

    manifest = {

        "source_retrieval_version":
            SOURCE_RETRIEVAL_VERSION,

        "identifier": identifier,

        "provider": "arxiv",

        "source_url": url,

        "retrieval_url": final_url,

        "sha256": sha256(content).hexdigest(),

        "byte_count": len(content),

        "retrieved_at":
            datetime.now(timezone.utc).isoformat(),

        **inspection,

        "scientifically_verified": False,

        "review_required": True,
    }

    cache_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory(
        dir=cache_root
    ) as temporary:

        staging_root = Path(temporary)

        staging = staging_root / identifier

        staging.mkdir()

        (staging / "source.bin").write_bytes(content)

        (staging / "manifest.json").write_text(

            json.dumps(
                manifest,
                indent=2,
                ensure_ascii=False,
            ),

            encoding="utf-8",
        )

        # Validate compatibility with the existing parser
        # before committing the source cache.

        load_latex_sources(
            identifier,
            cache_root=staging_root,
        )

        if directory.exists():

            raise ScientificSourceError(
                "Source cache appeared during retrieval."
            )

        staging.rename(directory)

    return {

        "status": "retrieved",

        "cache_directory": str(directory),

        "manifest": manifest,

        "explicit_download_requests": 1,
    }
