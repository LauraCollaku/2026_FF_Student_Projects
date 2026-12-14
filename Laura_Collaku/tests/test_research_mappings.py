"""Regression tests for the scientific research mapping catalogue."""

import ast
import importlib

from pathlib import Path

import pytest

from src.cosmic_discovery.research_catalogue import (
    RESEARCH_TOPICS,
)

from src.cosmic_discovery.research_mappings import (
    ResearchMappingError,
    VALID_CLASSIFICATIONS,
    ALL_MAPPING_GROUPS,
    CLASSIFICATION_RESEARCH_MAPPINGS,
    RESEARCH_MAPPING_REFINEMENTS,
    build_mapping_catalogue,
    apply_mapping_refinements,
    get_research_mapping_summary,
    get_classification_research_mappings,
    get_classifications_for_research_topic,
)


ALL_RULES = [

    (classification, *rule)

    for classification, rules
    in CLASSIFICATION_RESEARCH_MAPPINGS.items()

    for rule in rules

]


# ============================================================
# COMPLETE CATALOGUE INTEGRITY
# ============================================================


def test_mapping_catalogue_counts():

    summary = get_research_mapping_summary()

    assert summary["version"] == "1.0.0"
    assert summary["group_count"] == 11

    assert summary["classification_count"] == 164
    assert summary["mapped_classification_count"] == 164

    assert summary["available_topic_count"] == 340
    assert summary["mapped_topic_count"] == 291

    assert summary["mapping_count"] == 815
    assert summary["inclusion_count"] == 814
    assert summary["exclusion_count"] == 1

    assert summary["inheritable_mapping_count"] == 814
    assert summary["non_inheritable_mapping_count"] == 1

    assert len(summary["unused_topics"]) == 49

    assert summary["classification_coverage_percent"] == 100


def test_complete_classification_coverage():

    assert set(CLASSIFICATION_RESEARCH_MAPPINGS) == (
        VALID_CLASSIFICATIONS
    )


def test_unique_mapping_identities():

    identities = [

        (classification, topic_key)

        for classification, topic_key, *_ in ALL_RULES

    ]

    assert len(identities) == len(set(identities))


def test_catalogue_reconstruction():

    reconstructed = build_mapping_catalogue(
        ALL_MAPPING_GROUPS,
        VALID_CLASSIFICATIONS,
        RESEARCH_TOPICS
    )

    assert reconstructed == CLASSIFICATION_RESEARCH_MAPPINGS


def test_catalogue_is_read_only():

    with pytest.raises(TypeError):

        CLASSIFICATION_RESEARCH_MAPPINGS["Star"] = ()


def test_refinement_count():

    assert sum(
        len(rules)
        for rules in RESEARCH_MAPPING_REFINEMENTS.values()
    ) == 25


def test_refinements_preserved():

    for classification, rules in (
        RESEARCH_MAPPING_REFINEMENTS.items()
    ):

        assert set(rules).issubset(
            CLASSIFICATION_RESEARCH_MAPPINGS[classification]
        )


# ============================================================
# INDIVIDUAL SCIENTIFIC MAPPING VALIDATION
# ============================================================


@pytest.mark.parametrize(
    "classification,topic_key,action,inherited,rationale",
    ALL_RULES,
    ids=[
        f"{rule[0]}::{rule[1]}"
        for rule in ALL_RULES
    ]
)
def test_individual_mapping(
    classification,
    topic_key,
    action,
    inherited,
    rationale
):

    assert classification in VALID_CLASSIFICATIONS

    assert topic_key in RESEARCH_TOPICS

    assert action in ("include", "exclude")

    assert type(inherited) is int

    assert inherited in (0, 1)

    assert isinstance(rationale, str)

    assert rationale.strip()

    assert rationale == rationale.strip()


# ============================================================
# SOURCE-LEVEL INTEGRITY
# ============================================================


SOURCE_MODULES = (

    "research_mapping_catalogue",
    "research_mappings_planetary",
    "research_mappings_galactic",
    "research_mappings_interstellar",
    "research_mappings_structures",
    "research_mappings_events",
    "research_mappings_phenomena",
    "research_mappings_observational",
    "research_mappings",

)


@pytest.mark.parametrize("module_name", SOURCE_MODULES)
def test_no_duplicate_literal_dictionary_keys(module_name):

    module = importlib.import_module(
        f"src.cosmic_discovery.{module_name}"
    )

    source = Path(module.__file__).read_text(
        encoding="utf-8"
    )

    tree = ast.parse(source)

    for node in ast.walk(tree):

        if not isinstance(node, ast.Dict):

            continue

        seen = set()

        for key in node.keys:

            # Dynamic keys and dictionary unpacking
            # are validated separately at runtime.

            if not isinstance(key, ast.Constant):

                continue

            if not isinstance(key.value, str):

                continue

            assert key.value not in seen, (
                f"Duplicate literal dictionary key "
                f"{key.value!r} in {module_name}, "
                f"line {key.lineno}"
            )

            seen.add(key.value)


# ============================================================
# DIRECT AND REVERSE MAPPING RETRIEVAL
# ============================================================


@pytest.mark.parametrize(
    "classification",
    sorted(VALID_CLASSIFICATIONS)
)
def test_direct_mapping_retrieval(classification):

    mappings = get_classification_research_mappings(
        classification
    )

    expected = CLASSIFICATION_RESEARCH_MAPPINGS[
        classification
    ]

    assert len(mappings) == len(expected)

    assert mappings

    actual = tuple(

        (
            mapping["topic_key"],
            mapping["mapping_action"],
            int(mapping["applies_to_descendants"]),
            mapping["scientific_rationale"],
        )

        for mapping in mappings

    )

    assert actual == expected

    for mapping in mappings:

        assert mapping["classification_name"] == classification

        assert mapping["topic_name"] == RESEARCH_TOPICS[
            mapping["topic_key"]
        ][0]

        assert type(
            mapping["applies_to_descendants"]
        ) is bool


@pytest.mark.parametrize(
    "topic_key",
    sorted(RESEARCH_TOPICS)
)
def test_reverse_mapping_retrieval(topic_key):

    mappings = get_classifications_for_research_topic(
        topic_key
    )

    expected = sorted(

        classification

        for classification, rules
        in CLASSIFICATION_RESEARCH_MAPPINGS.items()

        if any(
            rule[0] == topic_key
            for rule in rules
        )

    )

    assert [
        mapping["classification_name"]
        for mapping in mappings
    ] == expected

    assert all(
        mapping["topic_key"] == topic_key
        for mapping in mappings
    )


def test_direct_profiles_are_independent():

    original = get_classification_research_mappings(
        "Black hole"
    )

    modified = get_classification_research_mappings(
        "Black hole"
    )

    modified[0]["topic_name"] = "Temporary mutation"

    modified[0]["scientific_rationale"] = (
        "Temporary rationale"
    )

    modified.clear()

    assert get_classification_research_mappings(
        "Black hole"
    ) == original


def test_reverse_profiles_are_independent():

    original = get_classifications_for_research_topic(
        "radiative_transfer"
    )

    modified = get_classifications_for_research_topic(
        "radiative_transfer"
    )

    modified[0]["mapping_action"] = "exclude"

    assert get_classifications_for_research_topic(
        "radiative_transfer"
    ) == original


def test_summary_is_independent():

    original = get_research_mapping_summary()

    modified = get_research_mapping_summary()

    modified["groups"].clear()

    modified["unused_topics"].clear()

    assert get_research_mapping_summary() == original


@pytest.mark.parametrize(
    "classification",
    [None, "", 42, "Nonexistent classification"]
)
def test_unknown_classification_rejected(classification):

    with pytest.raises(ResearchMappingError):

        get_classification_research_mappings(
            classification
        )


@pytest.mark.parametrize(
    "topic_key",
    [None, "", 42, "nonexistent_topic"]
)
def test_unknown_topic_rejected(topic_key):

    with pytest.raises(ResearchMappingError):

        get_classifications_for_research_topic(
            topic_key
        )


# ============================================================
# SCIENTIFIC REGRESSION EXAMPLES
# ============================================================


@pytest.mark.parametrize(
    "classification,topic_key,expected_action",
    [

        (
            "Black hole",
            "kerr_spacetime",
            "include"
        ),

        (
            "Black hole",
            "equations_of_state",
            "exclude"
        ),

        (
            "High-mass X-ray binary",
            "stellar_winds",
            "include"
        ),

        (
            "H II region",
            "atomic_recombination",
            "include"
        ),

        (
            "Spiral galaxy",
            "galactic_rotation_curves",
            "include"
        ),

        (
            "Binary neutron star merger",
            "r_process",
            "include"
        ),

        (
            "Galaxy group",
            "galaxy_group_dynamics",
            "include"
        ),

        (
            "Molecular cloud",
            "chemical_reaction_networks",
            "include"
        ),

        (
            "Star",
            "optical_interferometry",
            "include"
        ),

        (
            "Cosmic microwave background",
            "friedmann_equations",
            "include"
        ),

        (
            "Polarized radiation source",
            "zeeman_effect",
            "include"
        ),

    ]
)
def test_important_scientific_mappings(
    classification,
    topic_key,
    expected_action
):

    mappings = get_classification_research_mappings(
        classification
    )

    assert any(

        mapping["topic_key"] == topic_key

        and mapping["mapping_action"] == expected_action

        for mapping in mappings

    )


def test_non_inheritable_rule_preserved():

    mappings = get_classification_research_mappings(
        "Primordial black hole"
    )

    mapping = next(

        item

        for item in mappings

        if item["topic_key"] == "dark_matter_candidates"

    )

    assert mapping["applies_to_descendants"] is False


def test_unused_topics_accounting():

    summary = get_research_mapping_summary()

    mapped = {
        rule[1]
        for rule in ALL_RULES
    }

    included = {
        rule[1]
        for rule in ALL_RULES
        if rule[2] == "include"
    }

    assert set(summary["unused_topics"]) == (
        set(RESEARCH_TOPICS) - mapped
    )

    assert set(summary["topics_without_inclusions"]) == (
        set(RESEARCH_TOPICS) - included
    )


# ============================================================
# SYNTHETIC VALIDATION TESTS
# ============================================================


VALID_RULE = (
    "topic_a",
    "include",
    1,
    "A valid synthetic scientific rationale."
)


def test_valid_synthetic_catalogue():

    groups = {
        "group": {
            "Class A": (VALID_RULE,)
        }
    }

    assert build_mapping_catalogue(
        groups,
        {"Class A"},
        {"topic_a"}
    ) == groups["group"]


@pytest.mark.parametrize(
    "invalid_rule",
    [

        None,

        (),

        ("topic_a",),

        ("unknown_topic", "include", 1, "Rationale"),

        ("topic_a", "unknown", 1, "Rationale"),

        ("topic_a", "include", 2, "Rationale"),

        ("topic_a", "include", -1, "Rationale"),

        ("topic_a", "include", True, "Rationale"),

        ("topic_a", "include", "1", "Rationale"),

        ("topic_a", "include", 1, ""),

        ("topic_a", "include", 1, "   "),

        ("topic_a", "include", 1, None),

        ("topic_a", "include", 1, " Rationale "),

    ]
)
def test_invalid_rules_rejected(invalid_rule):

    groups = {
        "group": {
            "Class A": (invalid_rule,)
        }
    }

    with pytest.raises(ResearchMappingError):

        build_mapping_catalogue(
            groups,
            {"Class A"},
            {"topic_a"}
        )


def test_duplicate_topic_mapping_rejected():

    groups = {
        "group": {
            "Class A": (
                VALID_RULE,
                (
                    "topic_a",
                    "exclude",
                    1,
                    "Contradictory duplicate rule."
                ),
            )
        }
    }

    with pytest.raises(
        ResearchMappingError,
        match="Duplicate mapping"
    ):

        build_mapping_catalogue(
            groups,
            {"Class A"},
            {"topic_a"}
        )


def test_duplicate_classification_rejected():

    groups = {

        "first": {
            "Class A": (VALID_RULE,)
        },

        "second": {
            "Class A": (VALID_RULE,)
        },

    }

    with pytest.raises(
        ResearchMappingError,
        match="Duplicate classification"
    ):

        build_mapping_catalogue(
            groups,
            {"Class A"},
            {"topic_a"}
        )


def test_unknown_classification_definition_rejected():

    groups = {
        "group": {
            "Unknown class": (VALID_RULE,)
        }
    }

    with pytest.raises(ResearchMappingError):

        build_mapping_catalogue(
            groups,
            {"Class A"},
            {"topic_a"}
        )


def test_incomplete_coverage_rejected():

    groups = {
        "group": {
            "Class A": (VALID_RULE,)
        }
    }

    with pytest.raises(
        ResearchMappingError,
        match="Unmapped classifications"
    ):

        build_mapping_catalogue(
            groups,
            {"Class A", "Class B"},
            {"topic_a"}
        )


def test_partial_coverage_explicitly_permitted():

    groups = {
        "group": {
            "Class A": (VALID_RULE,)
        }
    }

    result = build_mapping_catalogue(
        groups,
        {"Class A", "Class B"},
        {"topic_a"},
        require_complete_coverage=False
    )

    assert result == groups["group"]


@pytest.mark.parametrize(
    "groups",
    [

        None,

        {},

        {"group": {}},

        {"group": []},

        {"": {"Class A": (VALID_RULE,)}},

        {" group ": {"Class A": (VALID_RULE,)}},

        {"group": {"Class A": ()}},

        {"group": {"Class A": [VALID_RULE]}},

    ]
)
def test_invalid_groups_rejected(groups):

    with pytest.raises(ResearchMappingError):

        build_mapping_catalogue(
            groups,
            {"Class A"},
            {"topic_a"}
        )


# ============================================================
# REFINEMENT PROTECTION
# ============================================================


def test_refinement_preserves_original_groups():

    groups = {
        "group": {
            "Class A": (VALID_RULE,)
        }
    }

    new_rule = (
        "topic_b",
        "include",
        0,
        "An additional scientific research topic."
    )

    refined = apply_mapping_refinements(
        groups,
        {"Class A": (new_rule,)}
    )

    assert groups["group"]["Class A"] == (
        VALID_RULE,
    )

    assert refined["group"]["Class A"] == (
        VALID_RULE,
        new_rule,
    )


def test_duplicate_refinement_rejected():

    groups = {
        "group": {
            "Class A": (VALID_RULE,)
        }
    }

    with pytest.raises(ResearchMappingError):

        apply_mapping_refinements(
            groups,
            {"Class A": (VALID_RULE,)}
        )


def test_unknown_refinement_target_rejected():

    groups = {
        "group": {
            "Class A": (VALID_RULE,)
        }
    }

    with pytest.raises(ResearchMappingError):

        apply_mapping_refinements(
            groups,
            {"Class B": (VALID_RULE,)}
        )


def test_ambiguous_refinement_target_rejected():

    groups = {

        "first": {
            "Class A": (VALID_RULE,)
        },

        "second": {
            "Class A": (VALID_RULE,)
        },

    }

    with pytest.raises(ResearchMappingError):

        apply_mapping_refinements(
            groups,
            {"Class A": (VALID_RULE,)}
        )

