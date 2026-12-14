"""Tests for scientific literature retrieval."""

import pytest

from src.cosmic_discovery import literature_retrieval as lr


SYNTHETIC_XML = b"""
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:arxiv="http://arxiv.org/schemas/atom">

    <entry>

        <id>
            https://arxiv.org/abs/2611.12345v2
        </id>

        <title>
            Synthetic astronomical publication
        </title>

        <summary>
            Synthetic scientific abstract.
        </summary>

        <published>
            2026-11-01T10:00:00Z
        </published>

        <updated>
            2026-11-02T10:00:00Z
        </updated>

        <author>
            <name>First Test Author</name>
        </author>

        <author>
            <name>Second Test Author</name>
        </author>

        <arxiv:doi>
            10.0000/synthetic-paper
        </arxiv:doi>

        <category term="astro-ph.HE"/>

    </entry>

</feed>
"""


def test_parse_publication():

    records = lr.parse_arxiv_response(
        SYNTHETIC_XML
    )

    assert len(records) == 1

    record = records[0]

    assert record["provider"] == "arxiv"

    assert record["arxiv_id"] == "2611.12345"

    assert record["versioned_arxiv_id"] == (
        "2611.12345v2"
    )

    assert record["source_version"] == "v2"

    assert record["title"] == (
        "Synthetic astronomical publication"
    )

    assert record["doi"] == (
        "10.0000/synthetic-paper"
    )

    assert len(record["authors"]) == 2

    assert record["categories"] == [
        "astro-ph.HE"
    ]


def test_invalid_xml():

    with pytest.raises(lr.LiteratureRetrievalError):

        lr.parse_arxiv_response(
            b"<invalid"
        )


def test_invalid_feed():

    with pytest.raises(lr.LiteratureRetrievalError):

        lr.parse_arxiv_response(
            b"<root/>"
        )


def test_empty_feed():

    assert lr.parse_arxiv_response(
        b'<feed xmlns="http://www.w3.org/2005/Atom"/>'
    ) == []


def test_incomplete_entry():

    with pytest.raises(lr.LiteratureRetrievalError):

        lr.parse_arxiv_response(
            b'<feed xmlns="http://www.w3.org/2005/Atom">'
            b'<entry><title>Incomplete</title></entry>'
            b'</feed>'
        )


def test_object_search_query():

    query = lr.build_object_search_query(
        "Cygnus X-1",
        ["Cyg X-1", "Cygnus X-1"]
    )

    assert query == (
        '(ti:"Cygnus X-1" OR abs:"Cygnus X-1")'
        ' OR '
        '(ti:"Cyg X-1" OR abs:"Cyg X-1")'
    )


@pytest.mark.parametrize(
    "name",
    [
        "",
        "   ",
        None,
        123,
        'Invalid"name',
        "Invalid\\name",
    ]
)
def test_invalid_object_name(name):

    with pytest.raises(ValueError):

        lr.build_object_search_query(name)


@pytest.mark.parametrize(
    "limit",
    [0, -1, 101, True, 2.5]
)
def test_invalid_search_limit(limit):

    with pytest.raises(ValueError):

        lr.search_arxiv_publications(
            "Cygnus X-1",
            max_results=limit
        )


def test_mocked_search(monkeypatch):

    def fake_retrieve(parameters):

        assert parameters["max_results"] == 10

        assert "Cygnus X-1" in (
            parameters["search_query"]
        )

        return SYNTHETIC_XML

    monkeypatch.setattr(
        lr,
        "_retrieve_xml",
        fake_retrieve
    )

    records = lr.search_arxiv_publications(
        "Cygnus X-1",
        max_results=10
    )

    assert len(records) == 1


def test_mocked_exact_retrieval(monkeypatch):

    monkeypatch.setattr(
        lr,
        "_retrieve_xml",
        lambda parameters: SYNTHETIC_XML
    )

    result = lr.retrieve_arxiv_publication(
        "2611.12345v2"
    )

    assert result["source_version"] == "v2"


def test_publication_identity_mismatch(monkeypatch):

    monkeypatch.setattr(
        lr,
        "_retrieve_xml",
        lambda parameters: SYNTHETIC_XML
    )

    with pytest.raises(lr.LiteratureRetrievalError):

        lr.retrieve_arxiv_publication(
            "2611.99999"
        )


def test_publication_version_mismatch(monkeypatch):

    monkeypatch.setattr(
        lr,
        "_retrieve_xml",
        lambda parameters: SYNTHETIC_XML
    )

    with pytest.raises(lr.LiteratureRetrievalError):

        lr.retrieve_arxiv_publication(
            "2611.12345v1"
        )


@pytest.mark.parametrize(
    "identifier",
    [
        "",
        "invalid",
        None,
        "2611.12345,2611.22222",
    ]
)
def test_invalid_arxiv_identifier(identifier):

    with pytest.raises(ValueError):

        lr.retrieve_arxiv_publication(
            identifier
        )
