"""Tests for versioned scientific document retrieval."""

from unittest.mock import patch

import pytest

from src.cosmic_discovery import document_retrieval as dr


# Synthetic bytes for testing the preliminary signature
# checks. This is not a structurally complete PDF.

SYNTHETIC_PDF = b"%PDF-1.7\nsynthetic content\n%%EOF\n"


@pytest.mark.parametrize(
    "identifier",
    [
        "1812.09907v1",
        "2406.01226v2",
        "astro-ph/0003275v1",
        "math.GT/0309136v2",
    ]
)
def test_valid_identifiers(identifier):

    assert dr.validate_versioned_identifier(
        identifier
    ) == identifier


@pytest.mark.parametrize(
    "identifier",
    [
        None,
        "",
        "1812.09907",
        "1812.09907v0",
        "../document.pdf",
        "https://example.com/paper.pdf",
        "1812.09907v1?other=value",
    ]
)
def test_invalid_identifiers(identifier):

    with pytest.raises(dr.DocumentRetrievalError):

        dr.validate_versioned_identifier(identifier)


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"<html>Network error</html>",
        b"%PDF-1.7\nincomplete content",
        "not binary",
    ]
)
def test_invalid_pdf_content(content):

    with pytest.raises(dr.DocumentRetrievalError):

        dr.validate_pdf_bytes(content)


def test_pdf_signature_validation():

    dr.validate_pdf_bytes(SYNTHETIC_PDF)


def test_document_size_limit(monkeypatch):

    monkeypatch.setattr(
        dr,
        "MAX_DOCUMENT_BYTES",
        10
    )

    with pytest.raises(dr.DocumentRetrievalError):

        dr.validate_pdf_bytes(SYNTHETIC_PDF)


@pytest.mark.parametrize(
    "url",
    [
        "http://arxiv.org/pdf/1812.09907v1",
        "https://example.com/pdf/1812.09907v1",
        "https://arxiv.org/pdf/1812.09907v2",
        "https://arxiv.org/abs/1812.09907v1",
    ]
)
def test_invalid_document_destination(url):

    with pytest.raises(dr.DocumentRetrievalError):

        dr.validate_document_url(
            url,
            "1812.09907v1"
        )


def test_retrieval_and_cache_reuse(tmp_path):

    identifier = "1812.09907v1"

    response = (
        SYNTHETIC_PDF,
        dr.build_document_url(identifier),
        "application/pdf",
    )

    with patch.object(
        dr,
        "download_document",
        return_value=response
    ) as download:

        first = dr.retrieve_arxiv_document(
            identifier,
            cache_root=tmp_path
        )

        second = dr.retrieve_arxiv_document(
            identifier,
            cache_root=tmp_path
        )

        assert download.call_count == 1

    assert first["status"] == "downloaded"

    assert second["status"] == "cache_hit"

    assert first["manifest"] == second["manifest"]

    assert not first["manifest"]["scientifically_verified"]


def test_corrupted_cache_rejected(tmp_path):

    identifier = "1812.09907v1"

    with patch.object(
        dr,
        "download_document",
        return_value=(
            SYNTHETIC_PDF,
            dr.build_document_url(identifier),
            "application/pdf",
        )
    ):

        dr.retrieve_arxiv_document(
            identifier,
            cache_root=tmp_path
        )

    directory = dr.document_directory(
        tmp_path,
        identifier
    )

    (directory / "document.pdf").write_bytes(
        b"%PDF-1.7\nchanged content\n%%EOF"
    )

    with pytest.raises(
        dr.DocumentRetrievalError,
        match="integrity mismatch"
    ):

        dr.retrieve_arxiv_document(
            identifier,
            cache_root=tmp_path
        )


def test_failed_download_does_not_create_cache(tmp_path):

    with patch.object(
        dr,
        "download_document",
        side_effect=dr.DocumentRetrievalError(
            "Synthetic network failure"
        )
    ):

        with pytest.raises(dr.DocumentRetrievalError):

            dr.retrieve_arxiv_document(
                "1812.09907v1",
                cache_root=tmp_path
            )

    assert not list(tmp_path.iterdir())

