"""Preliminary astronomical literature relevance ranking."""

import re
import unicodedata


def normalize_scientific_text(value):

    if value is None:
        return ""

    if not isinstance(value, str):
        raise ValueError("Expected scientific text")

    value = unicodedata.normalize(
        "NFKC",
        value
    ).casefold()

    value = re.sub(
        r"[\u2010-\u2015\u2212]",
        "-",
        value
    )

    value = re.sub(
        r"[-_\s]+",
        " ",
        value
    )

    return value.strip()


def contains_entity_name(text, name):

    text = normalize_scientific_text(text)
    name = normalize_scientific_text(name)

    if not name:
        return False

    pattern = (
        r"(?<!\w)"
        + re.escape(name)
        + r"(?!\w)"
    )

    return re.search(pattern, text) is not None


def assess_preliminary_relevance(
    publication,
    object_name,
    aliases=None,
):

    names = [object_name]
    names.extend(aliases or [])

    title = publication.get("title")
    abstract = publication.get("abstract")

    title_matches = [
        name for name in names
        if contains_entity_name(title, name)
    ]

    abstract_matches = [
        name for name in names
        if contains_entity_name(abstract, name)
    ]

    score = 0

    if title_matches:
        score += 60

    if abstract_matches:
        score += 30

    if title_matches and abstract_matches:
        score += 10

    if score >= 60:
        priority = "high"

    elif score >= 30:
        priority = "medium"

    else:
        priority = "low"

    return {

        "score": score,

        "priority": priority,

        "title_matches": title_matches,

        "abstract_matches": abstract_matches,

        "method": "lexical_entity_matching_v1",

        "scientifically_verified": False,

    }
