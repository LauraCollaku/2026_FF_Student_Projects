"""Hierarchical scientific research topic resolution."""

from collections import defaultdict
from collections.abc import Mapping
from graphlib import TopologicalSorter, CycleError

from .taxonomy_catalogue import (
    CLASSIFICATION_HIERARCHY,
)

from .research_mappings import (
    CLASSIFICATION_RESEARCH_MAPPINGS,
)

from .research_catalogue import RESEARCH_TOPICS

from .research_mapping_catalogue import (
    RESEARCH_MAPPING_VERSION,
)


RESEARCH_RESOLUTION_VERSION = "1.0.0"


class ResearchInheritanceError(ValueError):
    """Invalid scientific research inheritance operation."""


# ============================================================
# CLASSIFICATION GRAPH
# ============================================================


def build_ancestor_index(classifications, hierarchy):
    """Build the complete transitive ancestry of a taxonomy."""

    known = set(classifications)

    parents = {
        classification: set()
        for classification in known
    }

    seen_edges = set()

    for edge in hierarchy:

        child = edge["child"]
        parent = edge["parent"]

        if child not in known or parent not in known:

            raise ResearchInheritanceError(
                f"Unknown hierarchy reference: "
                f"{child} -> {parent}"
            )

        if child == parent:

            raise ResearchInheritanceError(
                f"Self-referencing classification: {child}"
            )

        identity = (child, parent)

        if identity in seen_edges:

            raise ResearchInheritanceError(
                f"Duplicate hierarchy edge: {identity}"
            )

        seen_edges.add(identity)

        parents[child].add(parent)

    # Topological ordering guarantees that parents
    # are processed before their descendants.

    try:

        ordered = tuple(
            TopologicalSorter(parents).static_order()
        )

    except CycleError as error:

        raise ResearchInheritanceError(
            "Circular scientific classification hierarchy."
        ) from error

    ancestors = {}

    for classification in ordered:

        inherited = set()

        for parent in parents[classification]:

            inherited.add(parent)

            inherited.update(
                ancestors[parent]
            )

        ancestors[classification] = frozenset(
            inherited
        )

    return ancestors


# ============================================================
# SELECTED CLASSIFICATIONS
# ============================================================


def normalize_selected_classifications(
    classifications,
    known
):
    """Validate and normalize explicitly selected classes."""

    if isinstance(classifications, str):

        classifications = [classifications]

    if not isinstance(
        classifications,
        (list, tuple, set, frozenset)
    ):

        raise ResearchInheritanceError(
            "Classifications must be a name or collection "
            "of classification names."
        )

    if not classifications:

        raise ResearchInheritanceError(
            "At least one classification is required."
        )

    selected = set()

    for classification in classifications:

        if (
            not isinstance(classification, str)
            or classification not in known
        ):

            raise ResearchInheritanceError(
                f"Unknown classification: "
                f"{classification!r}"
            )

        selected.add(classification)

    return sorted(selected)


# ============================================================
# SCIENTIFIC MAPPING VALIDATION
# ============================================================


def validate_resolution_mappings(mappings):
    """Validate the mapping structure used by the resolver."""

    if not isinstance(mappings, Mapping) or not mappings:

        raise ResearchInheritanceError(
            "Research mappings must be a non-empty mapping."
        )

    for classification, rules in mappings.items():

        if (
            not isinstance(classification, str)
            or not classification.strip()
        ):

            raise ResearchInheritanceError(
                "Invalid classification name."
            )

        if not isinstance(rules, tuple):

            raise ResearchInheritanceError(
                f"Invalid rules for {classification}"
            )

        seen = set()

        for rule in rules:

            if (
                not isinstance(rule, tuple)
                or len(rule) != 4
            ):

                raise ResearchInheritanceError(
                    f"Malformed mapping: {rule!r}"
                )

            topic, action, inherited, rationale = rule

            if (
                not isinstance(topic, str)
                or not topic.strip()
            ):

                raise ResearchInheritanceError(
                    f"Invalid research topic: {topic!r}"
                )

            if topic in seen:

                raise ResearchInheritanceError(
                    f"Duplicate mapping: "
                    f"{classification} / {topic}"
                )

            if action not in ("include", "exclude"):

                raise ResearchInheritanceError(
                    f"Invalid mapping action: {action!r}"
                )

            if (
                type(inherited) is not int
                or inherited not in (0, 1)
            ):

                raise ResearchInheritanceError(
                    "Invalid inheritance setting."
                )

            if (
                not isinstance(rationale, str)
                or not rationale.strip()
            ):

                raise ResearchInheritanceError(
                    "Missing scientific rationale."
                )

            seen.add(topic)


# ============================================================
# APPLICABLE SCIENTIFIC RULES
# ============================================================


def collect_applicable_rules(
    selected,
    mappings,
    ancestors
):
    """Collect direct and inherited mappings with provenance."""

    sources = defaultdict(list)

    for classification in sorted(mappings):

        direct_for = [

            item

            for item in selected

            if item == classification

        ]

        descendant_for = [

            item

            for item in selected

            if classification in ancestors[item]

        ]

        if not direct_for and not descendant_for:

            continue

        for (
            topic_key,
            action,
            inherited,
            rationale
        ) in mappings[classification]:

            inherited_for = (
                descendant_for if inherited else []
            )

            if not direct_for and not inherited_for:

                continue

            sources[topic_key].append({

                "source_classification": classification,

                "mapping_action": action,

                "applies_to_descendants": bool(inherited),

                "scientific_rationale": rationale,

                "direct_for": list(direct_for),

                "inherited_for": list(inherited_for),

            })

    return dict(sources)


# ============================================================
# SPECIFICITY AND CONFLICT RESOLUTION
# ============================================================


def resolve_single_topic(
    topic_key,
    sources,
    ancestors
):
    """Resolve competing rules using taxonomic specificity."""

    effective = []

    for source in sources:

        classification = source[
            "source_classification"
        ]

        # A rule is overridden when another applicable
        # rule comes from a strictly more specific class.

        dominated = any(

            classification in ancestors[
                other["source_classification"]
            ]

            for other in sources

        )

        if not dominated:

            effective.append(source)

    actions = {

        source["mapping_action"]

        for source in effective

    }

    if actions == {"include"}:

        status = "included"

    elif actions == {"exclude"}:

        status = "excluded"

    elif actions == {"include", "exclude"}:

        status = "conflict"

    else:

        raise ResearchInheritanceError(
            f"No effective rule for {topic_key}"
        )

    resolved_sources = []

    for source in sources:

        classification = source[
            "source_classification"
        ]

        overridden_by = sorted(

            other["source_classification"]

            for other in effective

            if classification in ancestors[
                other["source_classification"]
            ]

        )

        resolved_sources.append({

            **source,

            "effective": not bool(overridden_by),

            "overridden_by": overridden_by,

        })

    return {

        "topic_key": topic_key,

        "resolution_status": status,

        "review_required": status == "conflict",

        "effective_classifications": sorted(

            source["source_classification"]

            for source in effective

        ),

        "sources": resolved_sources,

    }


# ============================================================
# GENERIC SCIENTIFIC RESOLUTION ENGINE
# ============================================================


def resolve_topic_rules(
    classifications,
    mappings,
    hierarchy
):
    """Resolve scientific mappings over a classification DAG.

    Mapping specificity is evaluated globally across
    applicable sources for the selected classifications.

    Incomparable effective rules with opposite actions
    produce an explicit conflict.

    This function does not assert entity-specific facts.
    """

    validate_resolution_mappings(mappings)

    selected = normalize_selected_classifications(
        classifications,
        mappings
    )

    ancestors = build_ancestor_index(
        mappings,
        hierarchy
    )

    relevant_classifications = set(selected)

    for classification in selected:

        relevant_classifications.update(
            ancestors[classification]
        )

    applicable = collect_applicable_rules(
        selected,
        mappings,
        ancestors
    )

    result = {

        "resolution_version":
            RESEARCH_RESOLUTION_VERSION,

        "selected_classifications": selected,

        "relevant_classifications": sorted(
            relevant_classifications
        ),

        "included_topics": [],

        "excluded_topics": [],

        "conflicting_topics": [],

    }

    buckets = {

        "included": result["included_topics"],

        "excluded": result["excluded_topics"],

        "conflict": result["conflicting_topics"],

    }

    for topic_key in sorted(applicable):

        topic = resolve_single_topic(
            topic_key,
            applicable[topic_key],
            ancestors
        )

        buckets[
            topic["resolution_status"]
        ].append(topic)

    result["summary"] = {

        "selected_classification_count":
            len(selected),

        "relevant_classification_count":
            len(relevant_classifications),

        "included_topic_count":
            len(result["included_topics"]),

        "excluded_topic_count":
            len(result["excluded_topics"]),

        "conflicting_topic_count":
            len(result["conflicting_topics"]),

        "total_topic_count":
            len(applicable),

        "review_required":
            bool(result["conflicting_topics"]),

    }

    return result


# ============================================================
# COSMIC DISCOVERY SCIENTIFIC INTERFACE
# ============================================================


def resolve_classification_research_topics(
    classifications
):
    """Resolve research topics using the official catalogue."""

    result = resolve_topic_rules(
        classifications,
        CLASSIFICATION_RESEARCH_MAPPINGS,
        CLASSIFICATION_HIERARCHY
    )

    result["catalogue_version"] = (
        RESEARCH_MAPPING_VERSION
    )

    for bucket in (
        "included_topics",
        "excluded_topics",
        "conflicting_topics",
    ):

        for topic in result[bucket]:

            key = topic["topic_key"]

            topic["topic_name"] = (
                RESEARCH_TOPICS[key][0]
            )

    return result

