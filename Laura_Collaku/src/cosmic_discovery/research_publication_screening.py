"""Preliminary screening of scientific research publications."""

import re
import unicodedata

from copy import deepcopy


SCREENING_VERSION = "1.0.0"

SCOPE_GROUP_COUNTS = {
    "scientific_foundations": 1,
    "classification_context": 2,
    "entity_specific": 2,
}


class ResearchPublicationScreeningError(ValueError):
    """Invalid scientific publication screening input."""


# ============================================================
# SCIENTIFIC TEXT NORMALIZATION
# ============================================================


def normalize_scientific_tokens(value):
    """Normalize text for preliminary phrase matching."""

    if not isinstance(value, str):
        raise ResearchPublicationScreeningError(
            "Scientific text must be a string."
        )

    normalized = unicodedata.normalize(
        "NFKC",
        value
    ).casefold()

    return tuple(
        re.findall(
            r"[^\W_]+",
            normalized,
            flags=re.UNICODE
        )
    )


def contains_scientific_phrase(text_tokens, phrase_tokens):
    """Detect complete consecutive token sequences."""

    if not phrase_tokens:
        return False

    length = len(phrase_tokens)

    return any(

        text_tokens[index:index + length] == phrase_tokens

        for index in range(
            len(text_tokens) - length + 1
        )

    )


# ============================================================
# REQUIRED SEARCH GROUP ASSESSMENT
# ============================================================


def assess_term_group(group, title_tokens, abstract_tokens):
    """Record where alternative scientific terms appear."""

    if not isinstance(group, (list, tuple)) or not group:

        raise ResearchPublicationScreeningError(
            "Expected a non-empty search term group."
        )

    matches = []

    for term in group:

        tokens = normalize_scientific_tokens(term)

        if not tokens:

            raise ResearchPublicationScreeningError(
                "Search term contains no matchable tokens."
            )

        fields = []

        if contains_scientific_phrase(
            title_tokens,
            tokens
        ):

            fields.append("title")

        if contains_scientific_phrase(
            abstract_tokens,
            tokens
        ):

            fields.append("abstract")

        if fields:

            matches.append({

                "term": term,

                "matched_fields": fields,

            })

    return {

        "search_terms": list(group),

        "matched": bool(matches),

        "title_match": any(
            "title" in match["matched_fields"]
            for match in matches
        ),

        "abstract_match": any(
            "abstract" in match["matched_fields"]
            for match in matches
        ),

        "matched_terms": matches,

    }


# ============================================================
# PUBLICATION SCREENING
# ============================================================


def assess_publication_for_strategy(publication, strategy):
    """Screen publication metadata against one research strategy.

    Lexical matching does not establish scientific relevance,
    entity identity, physical applicability or claim validity.
    """

    scope = strategy["scope"]

    if scope not in SCOPE_GROUP_COUNTS:

        raise ResearchPublicationScreeningError(
            f"Unknown research scope: {scope}"
        )

    groups = strategy["query_term_groups"]

    if (
        not isinstance(groups, (list, tuple))
        or len(groups) != SCOPE_GROUP_COUNTS[scope]
    ):

        raise ResearchPublicationScreeningError(
            "Invalid scientific search group configuration."
        )

    title = publication["title"]

    identifier = publication["arxiv_id"]

    if not isinstance(title, str) or not title.strip():

        raise ResearchPublicationScreeningError(
            "Missing publication title."
        )

    if (
        not isinstance(identifier, str)
        or not identifier.strip()
    ):

        raise ResearchPublicationScreeningError(
            "Missing publication identifier."
        )

    abstract = publication.get("abstract") or ""

    title_tokens = normalize_scientific_tokens(
        title
    )

    abstract_tokens = normalize_scientific_tokens(
        abstract
    )

    assessments = [

        assess_term_group(
            group,
            title_tokens,
            abstract_tokens
        )

        for group in groups

    ]

    matched_count = sum(

        assessment["matched"]

        for assessment in assessments

    )

    if matched_count == len(groups):

        status = "complete_lexical_match"

    elif matched_count:

        status = "partial_lexical_match"

    else:

        status = "no_lexical_match"

    # Group order is preserved in the strategy:
    # group 0 = scientific topic.
    # group 1 = classification or entity context.

    assessments[0]["group_role"] = "scientific_topic"

    if len(assessments) == 2:

        assessments[1]["group_role"] = (

            "entity_identity"

            if scope == "entity_specific"

            else "classification_context"

        )

    return {

        "screening_version": SCREENING_VERSION,

        "provider": "arxiv",

        "publication_identifier": identifier,

        "versioned_publication_identifier":
            publication.get("versioned_arxiv_id"),

        "title": title,

        "source_url": publication.get("source_url"),

        "strategy_key": strategy["strategy_key"],

        "query_key": strategy["query_key"],

        "topic_key": strategy["topic_key"],

        "research_scope": scope,

        "screening_status": status,

        "required_group_count": len(groups),

        "matched_group_count": matched_count,

        "title_matched_group_count": sum(
            assessment["title_match"]
            for assessment in assessments
        ),

        "abstract_available": bool(
            abstract.strip()
        ),

        "group_assessments": assessments,

        "scientific_relevance_status": "not_assessed",

        "entity_identity_status": (

            "not_verified"

            if scope == "entity_specific"

            else "not_required_for_scope"

        ),

        "entity_applicability_status": "not_assessed",

        "full_text_inspected": False,

        "scientifically_verified": False,

    }


# ============================================================
# DETERMINISTIC SCREENING ORDER
# ============================================================


def rank_publication_screenings(screenings):
    """Prioritize lexical screening candidates for later review."""

    priority = {

        "complete_lexical_match": 0,

        "partial_lexical_match": 1,

        "no_lexical_match": 2,

    }

    return sorted(

        deepcopy(screenings),

        key=lambda item: (

            priority[item["screening_status"]],

            -item["matched_group_count"],

            -item["title_matched_group_count"],

            item["publication_identifier"],

        )

    )


# ============================================================
# SCREEN PUBLICATIONS FROM ONE SCIENTIFIC SEARCH
# ============================================================


def screen_search_publications(publications, strategy):
    """Screen every retrieved publication without discarding any."""

    if not isinstance(publications, list):

        raise ResearchPublicationScreeningError(
            "Publications must be supplied as a list."
        )

    screenings = [

        assess_publication_for_strategy(
            publication,
            strategy
        )

        for publication in publications

    ]

    ranked = rank_publication_screenings(
        screenings
    )

    return {

        "strategy_key": strategy["strategy_key"],

        "query_key": strategy["query_key"],

        "topic_key": strategy["topic_key"],

        "research_scope": strategy["scope"],

        "publication_count": len(ranked),

        "screenings": ranked,

        "summary": {

            status: sum(

                item["screening_status"] == status

                for item in ranked

            )

            for status in (

                "complete_lexical_match",

                "partial_lexical_match",

                "no_lexical_match",

            )

        },

        "scientifically_verified": False,

    }

