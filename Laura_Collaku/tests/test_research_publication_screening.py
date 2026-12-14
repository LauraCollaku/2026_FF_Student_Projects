"""Regression tests for preliminary scientific publication screening."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.research_publication_screening import (
    ResearchPublicationScreeningError,
    normalize_scientific_tokens,
    contains_scientific_phrase,
    assess_publication_for_strategy,
    screen_search_publications,
)


def make_publication(
    title="Hot corona in Cygnus X-1",
    abstract="A synthetic study of accretion corona physics.",
    identifier="synthetic-001"
):

    return {

        "arxiv_id": identifier,

        "versioned_arxiv_id": identifier + "v1",

        "title": title,

        "abstract": abstract,

        "source_url": None,

    }


def make_strategy(scope="entity_specific"):

    groups = [
        ["hot corona", "accretion corona"]
    ]

    if scope == "entity_specific":

        groups.append(["Cygnus X-1"])

    elif scope == "classification_context":

        groups.append(["X-ray binary"])

    return {

        "strategy_key": f"accretion_corona:{scope}",

        "query_key": "synthetic-query",

        "topic_key": "accretion_corona",

        "scope": scope,

        "query_term_groups": groups,

    }


def test_complete_lexical_match():

    result = assess_publication_for_strategy(
        make_publication(),
        make_strategy()
    )

    assert result["screening_status"] == (
        "complete_lexical_match"
    )

    assert result["matched_group_count"] == 2

    assert result["title_matched_group_count"] == 2


def test_partial_lexical_match():

    publication = make_publication(

        title="Hot corona around a black hole",

        abstract="A general theoretical model."

    )

    result = assess_publication_for_strategy(
        publication,
        make_strategy()
    )

    assert result["screening_status"] == (
        "partial_lexical_match"
    )

    assert result["matched_group_count"] == 1

    assert result["entity_identity_status"] == (
        "not_verified"
    )


def test_no_lexical_match():

    result = assess_publication_for_strategy(

        make_publication(
            title="Galaxy evolution",
            abstract="A study of galactic morphology."
        ),

        make_strategy()

    )

    assert result["screening_status"] == (
        "no_lexical_match"
    )


def test_title_and_abstract_combination():

    result = assess_publication_for_strategy(

        make_publication(
            title="Hot corona physics",
            abstract="The object studied is Cygnus X-1."
        ),

        make_strategy()

    )

    assert result["matched_group_count"] == 2

    assert result["title_matched_group_count"] == 1


def test_alternative_terms():

    result = assess_publication_for_strategy(

        make_publication(
            title="Accretion corona in Cygnus X-1",
            abstract=""
        ),

        make_strategy()

    )

    assert result["matched_group_count"] == 2


def test_unicode_and_hyphen_normalization():

    assert normalize_scientific_tokens(
        "CYGNUS X–1"
    ) == normalize_scientific_tokens(
        "Cygnus X-1"
    )


def test_complete_word_matching():

    assert not contains_scientific_phrase(

        normalize_scientific_tokens("coronagraph"),

        normalize_scientific_tokens("corona")

    )


def test_phrase_order_preserved():

    assert not contains_scientific_phrase(

        normalize_scientific_tokens("corona is hot"),

        normalize_scientific_tokens("hot corona")

    )


def test_foundations_do_not_require_entity():

    result = assess_publication_for_strategy(

        make_publication(
            title="Hot corona in an active galactic nucleus",
            abstract="A theoretical study."
        ),

        make_strategy("scientific_foundations")

    )

    assert result["screening_status"] == (
        "complete_lexical_match"
    )

    assert result["required_group_count"] == 1

    assert result["entity_applicability_status"] == (
        "not_assessed"
    )


def test_classification_context():

    result = assess_publication_for_strategy(

        make_publication(
            title="Hot corona in an X-ray binary",
            abstract="A synthetic simulation."
        ),

        make_strategy("classification_context")

    )

    assert result["matched_group_count"] == 2

    assert result["group_assessments"][1][
        "group_role"
    ] == "classification_context"


def test_missing_abstract():

    publication = make_publication()

    publication.pop("abstract")

    result = assess_publication_for_strategy(
        publication,
        make_strategy()
    )

    assert not result["abstract_available"]

    assert result["matched_group_count"] == 2


def test_lexical_match_does_not_verify_science():

    result = assess_publication_for_strategy(
        make_publication(),
        make_strategy()
    )

    assert not result["scientifically_verified"]

    assert not result["full_text_inspected"]

    assert result["scientific_relevance_status"] == (
        "not_assessed"
    )

    assert result["entity_identity_status"] == (
        "not_verified"
    )


def test_screening_order():

    publications = [

        make_publication(
            "Unrelated galaxy",
            "",
            "synthetic-003"
        ),

        make_publication(
            "Hot corona",
            "",
            "synthetic-002"
        ),

        make_publication(
            "Hot corona in Cygnus X-1",
            "",
            "synthetic-001"
        ),

    ]

    result = screen_search_publications(
        publications,
        make_strategy()
    )

    assert [

        item["publication_identifier"]

        for item in result["screenings"]

    ] == [

        "synthetic-001",

        "synthetic-002",

        "synthetic-003",

    ]

    assert result["summary"] == {

        "complete_lexical_match": 1,

        "partial_lexical_match": 1,

        "no_lexical_match": 1,

    }


def test_no_results():

    result = screen_search_publications(
        [],
        make_strategy()
    )

    assert result["publication_count"] == 0

    assert not result["screenings"]


def test_invalid_scope_rejected():

    strategy = make_strategy()

    strategy["scope"] = "unknown"

    with pytest.raises(
        ResearchPublicationScreeningError
    ):

        assess_publication_for_strategy(
            make_publication(),
            strategy
        )


def test_invalid_group_configuration_rejected():

    strategy = make_strategy()

    strategy["query_term_groups"].pop()

    with pytest.raises(
        ResearchPublicationScreeningError
    ):

        assess_publication_for_strategy(
            make_publication(),
            strategy
        )


@pytest.mark.parametrize(
    "term",
    ["", "   ", "***", None, 123]
)
def test_invalid_term_rejected(term):

    strategy = make_strategy()

    strategy["query_term_groups"][0] = [term]

    with pytest.raises(
        ResearchPublicationScreeningError
    ):

        assess_publication_for_strategy(
            make_publication(),
            strategy
        )


def test_determinism_and_input_preservation():

    publication = make_publication()

    strategy = make_strategy()

    original = deepcopy(
        (publication, strategy)
    )

    first = assess_publication_for_strategy(
        publication,
        strategy
    )

    second = assess_publication_for_strategy(
        publication,
        strategy
    )

    assert first == second

    first["group_assessments"].clear()

    assert (publication, strategy) == original

    assert assess_publication_for_strategy(
        publication,
        strategy
    ) == second

