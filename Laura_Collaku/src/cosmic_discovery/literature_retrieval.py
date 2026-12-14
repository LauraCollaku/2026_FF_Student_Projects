"""Scientific literature retrieval from arXiv."""

import re
import time
import xml.etree.ElementTree as ET

from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


ARXIV_API_URL = "https://export.arxiv.org/api/query"

ATOM = "{http://www.w3.org/2005/Atom}"

ARXIV = "{http://arxiv.org/schemas/atom}"

USER_AGENT = "CosmicDiscovery/0.1 AcademicResearch"

MAX_RESPONSE_BYTES = 5 * 1024 * 1024


class LiteratureRetrievalError(RuntimeError):
    """Scientific literature retrieval failed."""


def _normalize_text(value):

    if value is None:
        return None

    return " ".join(value.split()) or None


def _element_text(element, tag):

    return _normalize_text(
        element.findtext(tag)
    )


def parse_arxiv_response(xml_content):
    """Convert an arXiv Atom response into structured records."""

    try:
        root = ET.fromstring(xml_content)

    except ET.ParseError as error:

        raise LiteratureRetrievalError(
            "Invalid arXiv XML response"
        ) from error

    if root.tag != ATOM + "feed":

        raise LiteratureRetrievalError(
            "Expected an arXiv Atom feed"
        )

    records = []

    for entry in root.findall(ATOM + "entry"):

        entry_url = _element_text(
            entry,
            ATOM + "id"
        )

        title = _element_text(
            entry,
            ATOM + "title"
        )

        if not entry_url or not title:

            raise LiteratureRetrievalError(
                "Incomplete arXiv publication entry"
            )

        if "/abs/" not in entry_url:

            raise LiteratureRetrievalError(
                "Unexpected arXiv entry identifier"
            )

        versioned_id = entry_url.split(
            "/abs/",
            1
        )[1]

        arxiv_id = re.sub(
            r"v[0-9]+$",
            "",
            versioned_id
        )

        version_match = re.search(
            r"v([0-9]+)$",
            versioned_id
        )

        authors = []

        for author in entry.findall(ATOM + "author"):

            name = _element_text(
                author,
                ATOM + "name"
            )

            if name:

                authors.append({
                    "author_name": name
                })

        categories = [

            category.attrib["term"]

            for category in entry.findall(
                ATOM + "category"
            )

            if "term" in category.attrib

        ]

        records.append({

            "provider": "arxiv",

            "arxiv_id": arxiv_id,

            "versioned_arxiv_id": versioned_id,

            "source_version": (
                version_match.group(0)
                if version_match else None
            ),

            "title": title,

            "abstract": _element_text(
                entry,
                ATOM + "summary"
            ),

            "authors": authors,

            "published": _element_text(
                entry,
                ATOM + "published"
            ),

            "updated": _element_text(
                entry,
                ATOM + "updated"
            ),

            "doi": _element_text(
                entry,
                ARXIV + "doi"
            ),

            "journal_reference": _element_text(
                entry,
                ARXIV + "journal_ref"
            ),

            "categories": categories,

            "source_url": (
                "https://arxiv.org/abs/"
                + versioned_id
            ),

        })

    return records


def build_object_search_query(
    object_name,
    aliases=None,
):
    """Build a scientific literature search query."""

    if not isinstance(object_name, str):

        raise ValueError(
            "Object name must be a string"
        )

    if aliases is not None:

        if not isinstance(aliases, (list, tuple)):

            raise ValueError(
                "Aliases must be a list or tuple"
            )

    names = [object_name]

    names.extend(aliases or [])

    normalized = []

    for name in names:

        if not isinstance(name, str):

            raise ValueError(
                "Invalid astronomical name"
            )

        name = " ".join(name.split())

        if not name or len(name) > 200:

            raise ValueError(
                "Invalid astronomical name length"
            )

        if '"' in name or "\\" in name:

            raise ValueError(
                "Unsupported search character"
            )

        if name not in normalized:

            normalized.append(name)

    if len(normalized) > 10:

        raise ValueError(
            "Too many search aliases"
        )

    terms = []

    for name in normalized:

        terms.append(
            f'(ti:"{name}" OR abs:"{name}")'
        )

    return " OR ".join(terms)


def _retrieve_xml(
    parameters,
    *,
    timeout=30,
    attempts=3,
):
    """Retrieve an arXiv response with bounded retries."""

    url = ARXIV_API_URL + "?" + urlencode(parameters)

    request = Request(

        url,

        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/atom+xml",
        },

    )

    last_error = None

    for attempt in range(attempts):

        try:

            with urlopen(
                request,
                timeout=timeout
            ) as response:

                content = response.read(
                    MAX_RESPONSE_BYTES + 1
                )

                if len(content) > MAX_RESPONSE_BYTES:

                    raise LiteratureRetrievalError(
                        "arXiv response exceeds size limit"
                    )

                return content

        except HTTPError as error:

            last_error = error

            if error.code not in (
                429, 500, 502, 503, 504
            ):

                raise LiteratureRetrievalError(
                    f"arXiv HTTP error: {error.code}"
                ) from error

        except (URLError, TimeoutError) as error:

            last_error = error

        if attempt + 1 < attempts:

            time.sleep(3 * (2 ** attempt))

    raise LiteratureRetrievalError(
        "arXiv retrieval failed after retries"
    ) from last_error


def search_arxiv_publications(
    object_name,
    *,
    aliases=None,
    max_results=20,
    start=0,
):
    """Search scientific literature for an astronomical entity."""

    if (
        type(max_results) is not int
        or not 1 <= max_results <= 100
    ):

        raise ValueError(
            "max_results must be between 1 and 100"
        )

    if type(start) is not int or start < 0:

        raise ValueError(
            "Invalid result offset"
        )

    query = build_object_search_query(
        object_name,
        aliases
    )

    content = _retrieve_xml({

        "search_query": query,

        "start": start,

        "max_results": max_results,

        "sortBy": "relevance",

        "sortOrder": "descending",

    })

    return parse_arxiv_response(content)


def retrieve_arxiv_publication(arxiv_id):
    """Retrieve one publication by its arXiv identifier."""

    if not isinstance(arxiv_id, str):

        raise ValueError(
            "Invalid arXiv identifier"
        )

    arxiv_id = arxiv_id.strip()

    if not re.fullmatch(
        r"(?:[0-9]{4}\.[0-9]{4,5}|"
        r"[a-zA-Z.-]+/[0-9]{7})(?:v[0-9]+)?",
        arxiv_id
    ):

        raise ValueError(
            "Invalid arXiv identifier"
        )

    content = _retrieve_xml({

        "id_list": arxiv_id,

        "max_results": 1,

    })

    records = parse_arxiv_response(content)

    if not records:

        return None

    record = records[0]

    expected_id = re.sub(
        r"v[0-9]+$",
        "",
        arxiv_id
    )

    if record["arxiv_id"] != expected_id:

        raise LiteratureRetrievalError(
            "Returned publication identity mismatch"
        )

    if re.search(r"v[0-9]+$", arxiv_id):

        if record["versioned_arxiv_id"] != arxiv_id:

            raise LiteratureRetrievalError(
                "Returned publication version mismatch"
            )

    return record


def search_arxiv_query(query, *, max_results=20, start=0):
    """Retrieve arXiv publications using compiled search syntax."""
    from urllib.parse import urlencode
    if not isinstance(query, str) or not query.strip():
        raise ValueError('Scientific query must be non-empty.')
    if query != query.strip():
        raise ValueError('Unexpected surrounding whitespace.')
    if any((ord(character) < 32 for character in query)):
        raise ValueError('Invalid query control character.')
    if len(urlencode({'search_query': query})) > 7500:
        raise ValueError('Scientific query is too long.')
    if type(max_results) is not int or not 1 <= max_results <= 100:
        raise ValueError('max_results must be between 1 and 100')
    if type(start) is not int or start < 0:
        raise ValueError('Invalid result offset')
    content = _retrieve_xml({'search_query': query, 'start': start, 'max_results': max_results, 'sortBy': 'relevance', 'sortOrder': 'descending'})
    return parse_arxiv_response(content)
