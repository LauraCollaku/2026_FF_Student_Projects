"""Regression tests for the scientific research catalogue."""

import ast
import importlib

from pathlib import Path

import pytest

from src.cosmic_discovery import research_catalogue as catalogue

from src.cosmic_discovery.research_catalogue import (
    RESEARCH_CATALOGUE_VERSION,
    RESEARCH_DOMAINS,
    RESEARCH_TOPICS,
    RESEARCH_TOPIC_GROUPS,
    ResearchCatalogueError,
    build_research_catalogue,
    get_research_catalogue_summary,
    get_research_topic_definition,
    get_research_topics_by_domain,
    validate_research_domains,
)


# ============================================================
# EXPECTED CATALOGUE STRUCTURE
# ============================================================


EXPECTED_GROUP_COUNTS = {
    "mechanics": 25,
    "quantum": 30,
    "nuclear": 25,
    "thermal_plasma": 30,
    "radiation_optics": 35,
    "chemistry": 25,
    "stellar": 35,
    "planetary": 30,
    "cosmology": 35,
    "mathematics": 35,
    "observational": 35,
}


SOURCE_MODULES = (
    ("research_catalogue", "RESEARCH_DOMAINS"),
    ("research_topics_mechanics", "MECHANICS_TOPICS"),
    ("research_topics_quantum", "QUANTUM_TOPICS"),
    ("research_topics_nuclear", "NUCLEAR_TOPICS"),
    ("research_topics_thermal_plasma", "THERMAL_PLASMA_TOPICS"),
    ("research_topics_radiation_optics", "RADIATION_OPTICS_TOPICS"),
    ("research_topics_chemistry", "CHEMISTRY_TOPICS"),
    ("research_topics_stellar", "STELLAR_TOPICS"),
    ("research_topics_planetary", "PLANETARY_TOPICS"),
    ("research_topics_cosmology", "COSMOLOGY_TOPICS"),
    ("research_topics_mathematics", "MATHEMATICS_TOPICS"),
    ("research_topics_observational", "OBSERVATIONAL_TOPICS"),
)


# ============================================================
# SOURCE-LEVEL INTEGRITY
# ============================================================


@pytest.mark.parametrize(
    "module_name, variable_name",
    SOURCE_MODULES
)
def test_no_duplicate_source_keys(module_name, variable_name):

    module = importlib.import_module(
        f"src.cosmic_discovery.{module_name}"
    )

    source = Path(module.__file__).read_text(
        encoding="utf-8"
    )

    tree = ast.parse(source)

    definitions = [

        node.value

        for node in tree.body

        if isinstance(node, ast.Assign)

        and any(
            isinstance(target, ast.Name)
            and target.id == variable_name
            for target in node.targets
        )

    ]

    assert len(definitions) == 1

    definition = definitions[0]

    assert isinstance(definition, ast.Dict)

    seen = set()

    for key in definition.keys:

        assert isinstance(key, ast.Constant)
        assert isinstance(key.value, str)

        assert key.value not in seen, (
            f"Duplicate literal key {key.value!r} "
            f"in {module_name}, line {key.lineno}"
        )

        seen.add(key.value)

    assert seen == set(getattr(module, variable_name))


# ============================================================
# COMPLETE CATALOGUE INTEGRITY
# ============================================================


def test_catalogue_version():

    assert RESEARCH_CATALOGUE_VERSION == "1.0.0"


def test_catalogue_counts():

    assert len(RESEARCH_DOMAINS) == 32
    assert len(RESEARCH_TOPICS) == 340
    assert len(RESEARCH_TOPIC_GROUPS) == 11


@pytest.mark.parametrize(
    "group_key, expected_count",
    EXPECTED_GROUP_COUNTS.items()
)
def test_thematic_group_counts(group_key, expected_count):

    assert len(
        RESEARCH_TOPIC_GROUPS[group_key]
    ) == expected_count


def test_all_groups_present():

    assert set(RESEARCH_TOPIC_GROUPS) == set(
        EXPECTED_GROUP_COUNTS
    )


def test_catalogue_reconstruction():

    reconstructed = build_research_catalogue(
        RESEARCH_TOPIC_GROUPS,
        RESEARCH_DOMAINS
    )

    assert reconstructed == RESEARCH_TOPICS


def test_all_domains_represented():

    used_domains = {
        domain
        for definition in RESEARCH_TOPICS.values()
        for domain in definition[2]
    }

    assert used_domains == set(RESEARCH_DOMAINS)


def test_unique_scientific_names():

    names = [
        definition[0].casefold()
        for definition in RESEARCH_TOPICS.values()
    ]

    assert len(names) == len(set(names))


@pytest.mark.parametrize(
    "topic_key",
    sorted(RESEARCH_TOPICS)
)
def test_individual_topic_integrity(topic_key):

    name, description, domains, keywords = (
        RESEARCH_TOPICS[topic_key]
    )

    assert name.strip()
    assert description.strip()

    assert isinstance(domains, tuple)
    assert isinstance(keywords, tuple)

    assert domains
    assert keywords

    assert len(domains) == len(set(domains))

    assert len(keywords) == len({
        keyword.casefold()
        for keyword in keywords
    })

    assert all(
        domain in RESEARCH_DOMAINS
        for domain in domains
    )

    assert all(
        isinstance(keyword, str)
        and keyword.strip()
        for keyword in keywords
    )


# ============================================================
# PUBLIC CATALOGUE INTERFACE
# ============================================================


def test_catalogue_summary():

    summary = get_research_catalogue_summary()

    assert summary["version"] == RESEARCH_CATALOGUE_VERSION

    assert summary["domain_count"] == 32
    assert summary["topic_count"] == 340
    assert summary["group_count"] == 11

    assert summary["groups"] == EXPECTED_GROUP_COUNTS

    assert summary["domain_connection_count"] == sum(
        len(definition[2])
        for definition in RESEARCH_TOPICS.values()
    )

    assert summary["keyword_count"] == sum(
        len(definition[3])
        for definition in RESEARCH_TOPICS.values()
    )


def test_get_research_topic():

    topic = get_research_topic_definition(
        "kerr_spacetime"
    )

    assert topic["topic_key"] == "kerr_spacetime"

    assert topic["topic_name"] == "Kerr spacetime"

    assert "general_relativity" in topic["domains"]

    assert "Kerr metric" in topic["keywords"]


def test_unknown_topic_rejected():

    with pytest.raises(ResearchCatalogueError):

        get_research_topic_definition(
            "nonexistent_scientific_topic"
        )


def test_unknown_domain_rejected():

    with pytest.raises(ResearchCatalogueError):

        get_research_topics_by_domain(
            "nonexistent_domain"
        )


@pytest.mark.parametrize(
    "domain_key",
    sorted(RESEARCH_DOMAINS)
)
def test_retrieve_topics_by_domain(domain_key):

    topics = get_research_topics_by_domain(
        domain_key
    )

    expected_keys = sorted(
        key

        for key, definition in RESEARCH_TOPICS.items()

        if domain_key in definition[2]
    )

    assert topics

    assert [
        topic["topic_key"]
        for topic in topics
    ] == expected_keys

    assert all(
        domain_key in topic["domains"]
        for topic in topics
    )


def test_returned_topic_is_independent():

    first = get_research_topic_definition(
        "radiative_transfer"
    )

    original = get_research_topic_definition(
        "radiative_transfer"
    )

    first["domains"].clear()
    first["keywords"].append("temporary mutation")
    first["topic_name"] = "Temporary name"

    assert get_research_topic_definition(
        "radiative_transfer"
    ) == original


def test_returned_summary_is_independent():

    summary = get_research_catalogue_summary()

    summary["groups"].clear()

    assert get_research_catalogue_summary()[
        "groups"
    ] == EXPECTED_GROUP_COUNTS


# ============================================================
# VALIDATION OF MALFORMED DEFINITIONS
# ============================================================


SYNTHETIC_DOMAINS = {

    "physics": (
        "Physics",
        "Scientific investigation of physical systems."
    ),

}


VALID_TOPIC = (
    "Synthetic topic",
    "A synthetic definition for regression testing.",
    ("physics",),
    ("synthetic research",),
)


def test_valid_synthetic_catalogue():

    groups = {
        "test_group": {
            "test_topic": VALID_TOPIC
        }
    }

    result = build_research_catalogue(
        groups,
        SYNTHETIC_DOMAINS
    )

    assert result == {
        "test_topic": VALID_TOPIC
    }


def test_duplicate_topic_keys_rejected():

    groups = {

        "first_group": {
            "test_topic": VALID_TOPIC
        },

        "second_group": {
            "test_topic": VALID_TOPIC
        },

    }

    with pytest.raises(
        ResearchCatalogueError,
        match="Duplicate topic key"
    ):

        build_research_catalogue(
            groups,
            SYNTHETIC_DOMAINS
        )


def test_duplicate_topic_names_rejected():

    groups = {

        "test_group": {

            "first_topic": VALID_TOPIC,

            "second_topic": (
                "SYNTHETIC TOPIC",
                "Another description.",
                ("physics",),
                ("another keyword",),
            ),

        }

    }

    with pytest.raises(
        ResearchCatalogueError,
        match="Duplicate topic name"
    ):

        build_research_catalogue(
            groups,
            SYNTHETIC_DOMAINS
        )


@pytest.mark.parametrize(
    "invalid_key",
    [
        "",
        "Invalid Key",
        "UPPERCASE",
        "123topic",
        "invalid-key",
        None,
        123,
    ]
)
def test_invalid_topic_keys_rejected(invalid_key):

    groups = {
        "test_group": {
            invalid_key: VALID_TOPIC
        }
    }

    with pytest.raises(ResearchCatalogueError):

        build_research_catalogue(
            groups,
            SYNTHETIC_DOMAINS
        )


@pytest.mark.parametrize(
    "definition",
    [
        None,

        (),

        ("Incomplete definition",),

        (
            "",
            "Description",
            ("physics",),
            ("keyword",),
        ),

        (
            "Topic",
            "   ",
            ("physics",),
            ("keyword",),
        ),

        (
            "Topic",
            "Description",
            (),
            ("keyword",),
        ),

        (
            "Topic",
            "Description",
            ("unknown_domain",),
            ("keyword",),
        ),

        (
            "Topic",
            "Description",
            ("physics", "physics"),
            ("keyword",),
        ),

        (
            "Topic",
            "Description",
            ("physics",),
            (),
        ),

        (
            "Topic",
            "Description",
            ("physics",),
            ("keyword", "KEYWORD"),
        ),

        (
            "Topic",
            "Description",
            ("physics",),
            ("",),
        ),

        (
            "Topic",
            "Description",
            ("physics",),
            (" keyword ",),
        ),

        (
            "Topic",
            "Description",
            ["physics"],
            ("keyword",),
        ),

        (
            "Topic",
            "Description",
            ("physics",),
            ["keyword"],
        ),

    ]
)
def test_invalid_topic_definitions_rejected(definition):

    groups = {
        "test_group": {
            "test_topic": definition
        }
    }

    with pytest.raises(ResearchCatalogueError):

        build_research_catalogue(
            groups,
            SYNTHETIC_DOMAINS
        )


@pytest.mark.parametrize(
    "domains",
    [
        None,

        {},

        {"invalid-key": ("Physics", "Description")},

        {"physics": ("Physics",)},

        {"physics": ("", "Description")},

        {"physics": ("Physics", "")},

        {
            "physics": ("Physics", "Description"),
            "other": ("PHYSICS", "Another description"),
        },

    ]
)
def test_invalid_domain_definitions_rejected(domains):

    with pytest.raises(ResearchCatalogueError):

        validate_research_domains(domains)


@pytest.mark.parametrize(
    "groups",
    [
        None,
        {},
        {"empty_group": {}},
        {"invalid-group": {"topic": VALID_TOPIC}},
        {"test_group": []},
    ]
)
def test_invalid_groups_rejected(groups):

    with pytest.raises(ResearchCatalogueError):

        build_research_catalogue(
            groups,
            SYNTHETIC_DOMAINS
        )


def test_unrepresented_domain_rejected():

    domains = {

        **SYNTHETIC_DOMAINS,

        "chemistry": (
            "Chemistry",
            "Scientific study of chemical systems."
        ),

    }

    groups = {
        "test_group": {
            "test_topic": VALID_TOPIC
        }
    }

    with pytest.raises(
        ResearchCatalogueError,
        match="Unrepresented scientific domains"
    ):

        build_research_catalogue(
            groups,
            domains
        )


def test_partial_catalogue_explicitly_permitted():

    domains = {

        **SYNTHETIC_DOMAINS,

        "chemistry": (
            "Chemistry",
            "Scientific study of chemical systems."
        ),

    }

    groups = {
        "test_group": {
            "test_topic": VALID_TOPIC
        }
    }

    result = build_research_catalogue(
        groups,
        domains,
        require_all_domains=False
    )

    assert result == {
        "test_topic": VALID_TOPIC
    }

