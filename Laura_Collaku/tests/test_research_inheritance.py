"""Scientific research inheritance and conflict-resolution tests."""

import pytest

from src.cosmic_discovery.research_mappings import (
    VALID_CLASSIFICATIONS,
)

from src.cosmic_discovery.research_inheritance import (
    ResearchInheritanceError,
    build_ancestor_index,
    resolve_topic_rules,
    resolve_classification_research_topics,
)


# ============================================================
# SYNTHETIC SCIENTIFIC TAXONOMY
# ============================================================


def include(topic, inherited=1):

    return (
        topic,
        "include",
        inherited,
        f"Scientific inclusion of {topic}."
    )


def exclude(topic, inherited=1):

    return (
        topic,
        "exclude",
        inherited,
        f"Scientific exclusion of {topic}."
    )


def edge(child, parent):

    return {
        "child": child,
        "parent": parent,
    }


def topic_keys(result, bucket="included_topics"):

    return {

        topic["topic_key"]

        for topic in result[bucket]

    }


def get_topic(result, key, bucket="included_topics"):

    return next(

        topic

        for topic in result[bucket]

        if topic["topic_key"] == key

    )


# ============================================================
# DIRECT AND INHERITED RULES
# ============================================================


def test_direct_mapping():

    result = resolve_topic_rules(

        "A",

        {"A": (include("physics"),)},

        []

    )

    assert topic_keys(result) == {"physics"}

    source = get_topic(
        result,
        "physics"
    )["sources"][0]

    assert source["direct_for"] == ["A"]
    assert source["inherited_for"] == []
    assert source["effective"] is True


def test_transitive_inheritance():

    mappings = {

        "A": (include("physics"),),

        "B": (include("chemistry"),),

        "C": (include("mathematics"),),

    }

    result = resolve_topic_rules(

        "C",

        mappings,

        [
            edge("B", "A"),
            edge("C", "B"),
        ]

    )

    assert topic_keys(result) == {
        "physics",
        "chemistry",
        "mathematics",
    }

    assert result["relevant_classifications"] == [
        "A", "B", "C"
    ]


def test_non_inheritable_rule():

    mappings = {

        "A": (include("physics", inherited=0),),

        "B": (),

    }

    hierarchy = [edge("B", "A")]

    descendant = resolve_topic_rules(
        "B", mappings, hierarchy
    )

    direct = resolve_topic_rules(
        "A", mappings, hierarchy
    )

    assert not topic_keys(descendant)
    assert topic_keys(direct) == {"physics"}


def test_explicit_parent_non_inheritable_rule():

    result = resolve_topic_rules(

        ["A", "B"],

        {
            "A": (include("physics", inherited=0),),
            "B": (),
        },

        [edge("B", "A")]

    )

    source = get_topic(
        result,
        "physics"
    )["sources"][0]

    assert source["direct_for"] == ["A"]
    assert source["inherited_for"] == []


# ============================================================
# MULTIPLE INHERITANCE
# ============================================================


def test_diamond_inheritance():

    mappings = {

        "Root": (include("physics"),),

        "Left": (include("chemistry"),),

        "Right": (include("mathematics"),),

        "Child": (include("astronomy"),),

    }

    result = resolve_topic_rules(

        "Child",

        mappings,

        [
            edge("Left", "Root"),
            edge("Right", "Root"),
            edge("Child", "Left"),
            edge("Child", "Right"),
        ]

    )

    assert topic_keys(result) == {
        "physics",
        "chemistry",
        "mathematics",
        "astronomy",
    }

    assert len(
        get_topic(result, "physics")["sources"]
    ) == 1


def test_independent_inclusions_merge():

    result = resolve_topic_rules(

        ["A", "B"],

        {
            "A": (include("physics"),),
            "B": (include("physics"),),
        },

        []

    )

    assert topic_keys(result) == {"physics"}

    topic = get_topic(result, "physics")

    assert len(topic["sources"]) == 2

    assert topic["effective_classifications"] == [
        "A", "B"
    ]


def test_shared_ancestor_provenance():

    result = resolve_topic_rules(

        ["B", "C"],

        {
            "A": (include("physics"),),
            "B": (),
            "C": (),
        },

        [
            edge("B", "A"),
            edge("C", "A"),
        ]

    )

    source = get_topic(
        result,
        "physics"
    )["sources"][0]

    assert source["inherited_for"] == ["B", "C"]


# ============================================================
# SPECIFICITY
# ============================================================


def test_specific_exclusion_overrides_inclusion():

    result = resolve_topic_rules(

        "B",

        {
            "A": (include("physics"),),
            "B": (exclude("physics"),),
        },

        [edge("B", "A")]

    )

    assert not topic_keys(result)

    assert topic_keys(
        result,
        "excluded_topics"
    ) == {"physics"}

    topic = get_topic(
        result,
        "physics",
        "excluded_topics"
    )

    assert topic["effective_classifications"] == ["B"]

    sources = {
        source["source_classification"]: source
        for source in topic["sources"]
    }

    assert sources["A"]["effective"] is False

    assert sources["A"]["overridden_by"] == ["B"]

    assert sources["B"]["effective"] is True


def test_specific_inclusion_overrides_exclusion():

    result = resolve_topic_rules(

        "C",

        {
            "A": (include("physics"),),
            "B": (exclude("physics"),),
            "C": (include("physics"),),
        },

        [
            edge("B", "A"),
            edge("C", "B"),
        ]

    )

    assert topic_keys(result) == {"physics"}

    assert not result["excluded_topics"]

    assert get_topic(
        result,
        "physics"
    )["effective_classifications"] == ["C"]


def test_specificity_is_not_graph_distance():

    # A and B are comparable even though
    # both are immediate parents of C.

    result = resolve_topic_rules(

        "C",

        {
            "A": (include("physics"),),
            "B": (exclude("physics"),),
            "C": (),
        },

        [
            edge("B", "A"),
            edge("C", "A"),
            edge("C", "B"),
        ]

    )

    assert topic_keys(
        result,
        "excluded_topics"
    ) == {"physics"}

    assert not result["conflicting_topics"]


def test_non_inheritable_exclusion_not_propagated():

    result = resolve_topic_rules(

        "C",

        {
            "A": (include("physics"),),
            "B": (exclude("physics", inherited=0),),
            "C": (),
        },

        [
            edge("B", "A"),
            edge("C", "B"),
        ]

    )

    assert topic_keys(result) == {"physics"}


# ============================================================
# SCIENTIFIC CONFLICTS
# ============================================================


def test_independent_conflicting_rules():

    result = resolve_topic_rules(

        "Child",

        {
            "Left": (include("physics"),),
            "Right": (exclude("physics"),),
            "Child": (),
        },

        [
            edge("Child", "Left"),
            edge("Child", "Right"),
        ]

    )

    assert not result["included_topics"]

    assert not result["excluded_topics"]

    assert topic_keys(
        result,
        "conflicting_topics"
    ) == {"physics"}

    assert result["summary"]["review_required"]

    conflict = get_topic(
        result,
        "physics",
        "conflicting_topics"
    )

    assert conflict["review_required"]

    assert conflict["effective_classifications"] == [
        "Left", "Right"
    ]


def test_child_resolves_independent_conflict():

    result = resolve_topic_rules(

        "Child",

        {
            "Left": (include("physics"),),
            "Right": (exclude("physics"),),
            "Child": (include("physics"),),
        },

        [
            edge("Child", "Left"),
            edge("Child", "Right"),
        ]

    )

    assert topic_keys(result) == {"physics"}

    assert not result["conflicting_topics"]

    assert not result["summary"]["review_required"]


def test_independent_explicit_classification_conflict():

    result = resolve_topic_rules(

        ["A", "B"],

        {
            "A": (include("physics"),),
            "B": (exclude("physics"),),
        },

        []

    )

    assert topic_keys(
        result,
        "conflicting_topics"
    ) == {"physics"}


# ============================================================
# GRAPH INTEGRITY
# ============================================================


def test_circular_hierarchy_rejected():

    with pytest.raises(
        ResearchInheritanceError,
        match="Circular"
    ):

        build_ancestor_index(

            {"A", "B", "C"},

            [
                edge("A", "B"),
                edge("B", "C"),
                edge("C", "A"),
            ]

        )


def test_self_reference_rejected():

    with pytest.raises(ResearchInheritanceError):

        build_ancestor_index(
            {"A"},
            [edge("A", "A")]
        )


def test_unknown_hierarchy_reference():

    with pytest.raises(ResearchInheritanceError):

        build_ancestor_index(
            {"A"},
            [edge("A", "Unknown")]
        )


def test_duplicate_hierarchy_edge():

    with pytest.raises(ResearchInheritanceError):

        build_ancestor_index(

            {"A", "B"},

            [
                edge("B", "A"),
                edge("B", "A"),
            ]

        )


@pytest.mark.parametrize(
    "selection",
    [
        None,
        "",
        [],
        (),
        42,
        ["Unknown"],
        ["A", None],
    ]
)
def test_invalid_classification_selection(selection):

    with pytest.raises(ResearchInheritanceError):

        resolve_topic_rules(
            selection,
            {"A": ()},
            []
        )


def test_duplicate_selection_normalized():

    result = resolve_topic_rules(

        ["A", "A"],

        {"A": (include("physics"),)},

        []

    )

    assert result["selected_classifications"] == ["A"]

    assert topic_keys(result) == {"physics"}


def test_duplicate_mapping_rejected():

    with pytest.raises(ResearchInheritanceError):

        resolve_topic_rules(

            "A",

            {
                "A": (
                    include("physics"),
                    exclude("physics"),
                )
            },

            []

        )


def test_result_is_deterministic():

    mappings = {

        "A": (include("physics"),),

        "B": (include("physics"),),

        "C": (include("astronomy"),),

    }

    hierarchy = [

        edge("C", "A"),

        edge("C", "B"),

    ]

    first = resolve_topic_rules(

        ["B", "C"],

        mappings,

        hierarchy

    )

    second = resolve_topic_rules(

        ["C", "B"],

        dict(reversed(list(mappings.items()))),

        list(reversed(hierarchy))

    )

    assert first == second


# ============================================================
# ACTUAL ASTRONOMICAL CATALOGUE
# ============================================================


def test_stellar_mass_black_hole():

    result = resolve_classification_research_topics(
        "Stellar-mass black hole"
    )

    assert {
        "event_horizons",
        "kerr_spacetime",
        "spacetime_geometry",
        "stellar_core_collapse",
        "compact_remnant_formation",
    }.issubset(topic_keys(result))

    assert "equations_of_state" in topic_keys(
        result,
        "excluded_topics"
    )


def test_neutron_star():

    result = resolve_classification_research_topics(
        "Neutron star"
    )

    assert {
        "dense_nuclear_matter",
        "neutron_star_structure",
        "equations_of_state",
    }.issubset(topic_keys(result))


def test_hot_jupiter_multiple_inheritance():

    result = resolve_classification_research_topics(
        "Hot Jupiter"
    )

    assert {
        "exoplanet_transits",
        "planetary_interiors",
        "atmospheric_escape",
        "planetary_accretion",
        "hydrostatic_equilibrium",
    }.issubset(topic_keys(result))

    assert "Exoplanet" in (
        result["relevant_classifications"]
    )

    assert "Gas giant" in (
        result["relevant_classifications"]
    )


def test_bok_globule_multiple_inheritance():

    result = resolve_classification_research_topics(
        "Bok globule"
    )

    assert {
        "molecular_spectroscopy",
        "dust_extinction_reddening",
        "jeans_instability",
    }.issubset(topic_keys(result))


def test_multiple_observational_classifications():

    result = resolve_classification_research_topics(
        ["Neutron star", "X-ray source"]
    )

    assert {
        "neutron_star_structure",
        "xray_detectors",
        "spectral_diagnostics",
    }.issubset(topic_keys(result))


def test_primordial_black_hole_direct_rule():

    result = resolve_classification_research_topics(
        "Primordial black hole"
    )

    assert "dark_matter_candidates" in (
        topic_keys(result)
    )


def test_results_are_independent():

    first = resolve_classification_research_topics(
        "Black hole"
    )

    original = resolve_classification_research_topics(
        "Black hole"
    )

    first["included_topics"][0]["sources"].clear()

    assert resolve_classification_research_topics(
        "Black hole"
    ) == original


@pytest.mark.parametrize(
    "classification",
    sorted(VALID_CLASSIFICATIONS)
)
def test_every_classification_resolves(classification):

    result = resolve_classification_research_topics(
        classification
    )

    included = topic_keys(result)

    excluded = topic_keys(
        result,
        "excluded_topics"
    )

    conflicting = topic_keys(
        result,
        "conflicting_topics"
    )

    assert included

    assert not included & excluded

    assert not included & conflicting

    assert not excluded & conflicting

    assert result["summary"]["total_topic_count"] == (
        len(included)
        + len(excluded)
        + len(conflicting)
    )

    for bucket in (
        "included_topics",
        "excluded_topics",
        "conflicting_topics",
    ):

        for topic in result[bucket]:

            assert topic["sources"]

            assert topic["effective_classifications"]

            assert any(
                source["effective"]
                for source in topic["sources"]
            )

