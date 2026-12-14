"""Unified scientific classification-to-topic mapping interface."""

from types import MappingProxyType

from .taxonomy_catalogue import CLASSIFICATION_DEFINITIONS

from .research_catalogue import RESEARCH_TOPICS

from .research_mapping_catalogue import (
    RESEARCH_MAPPING_VERSION,
    RESEARCH_MAPPING_GROUPS,
)

from .research_mappings_planetary import PLANETARY_MAPPINGS
from .research_mappings_galactic import GALACTIC_MAPPINGS
from .research_mappings_interstellar import INTERSTELLAR_MAPPINGS
from .research_mappings_structures import STRUCTURE_MAPPINGS
from .research_mappings_events import EVENT_MAPPINGS
from .research_mappings_phenomena import PHENOMENA_MAPPINGS
from .research_mappings_observational import OBSERVATIONAL_MAPPINGS


class ResearchMappingError(ValueError):
    """Invalid scientific research mapping definition."""


VALID_CLASSIFICATIONS = frozenset(
    definition["classification_name"]
    for definition in CLASSIFICATION_DEFINITIONS
)


ALL_MAPPING_GROUPS = {

    **RESEARCH_MAPPING_GROUPS,

    "planetary": PLANETARY_MAPPINGS,

    "galactic": GALACTIC_MAPPINGS,

    "interstellar": INTERSTELLAR_MAPPINGS,

    "structures": STRUCTURE_MAPPINGS,

    "events": EVENT_MAPPINGS,

    "phenomena": PHENOMENA_MAPPINGS,

    "observational": OBSERVATIONAL_MAPPINGS,

}


# ============================================================
# SCIENTIFIC MAPPING VALIDATION
# ============================================================


# ============================================================
# SCIENTIFIC COVERAGE REFINEMENTS
# ============================================================

from .research_mapping_catalogue import include


RESEARCH_MAPPING_REFINEMENTS = {

    "Star": (

        include(
            "optical_interferometry",
            "Optical interferometry can constrain "
            "stellar angular diameters and surface structures."
        ),

    ),

    "Supergiant star": (

        include(
            "stellar_neutrino_losses",
            "Neutrino energy losses may influence "
            "advanced massive-star evolutionary stages."
        ),

        include(
            "alpha_capture",
            "Alpha-capture reactions contribute "
            "to possible stellar nucleosynthesis pathways."
        ),

    ),

    "Giant star": (

        include(
            "s_process",
            "Slow neutron-capture nucleosynthesis is "
            "particularly relevant to asymptotic giant "
            "branch evolutionary stages."
        ),

    ),

    "Supernova": (

        include(
            "isotopic_abundances",
            "Isotopic abundances can constrain "
            "explosive nuclear processing."
        ),

    ),

    "X-ray source": (

        include(
            "cyclotron_radiation",
            "Cyclotron processes and resonant features "
            "may be relevant in strongly magnetized sources."
        ),

        include(
            "compton_scattering",
            "Photon-electron scattering can modify "
            "observed X-ray spectra."
        ),

    ),

    "Astrophysical jet": (

        include(
            "plasma_waves",
            "Collective plasma waves may influence "
            "energy transport and particle dynamics in jets."
        ),

    ),

    "Supernova remnant": (

        include(
            "compressible_flow",
            "Compressible fluid dynamics provides "
            "a framework for expanding shocked material."
        ),

    ),

    "Interstellar cloud": (

        include(
            "thermal_instabilities",
            "Temperature-dependent heating and cooling "
            "may influence cloud structure and evolution."
        ),

    ),

    "Molecular cloud": (

        include(
            "polycyclic_aromatic_hydrocarbons",
            "Aromatic infrared features can provide "
            "information about irradiated cloud environments."
        ),

        include(
            "astrophysical_masers",
            "Maser emission can trace suitable "
            "molecular environments and physical conditions."
        ),

    ),

    "Planet": (

        include(
            "atmospheric_chemistry",
            "Chemical reactions influence atmospheric "
            "composition where an atmosphere is present."
        ),

        include(
            "magnetosphere_interactions",
            "Magnetospheric interactions are relevant "
            "where suitable planetary magnetic environments exist."
        ),

    ),

    "Giant planet": (

        include(
            "planetary_rings",
            "Ring formation and dynamics provide context "
            "for possible circumplanetary structures."
        ),

    ),

    "Cosmic microwave background": (

        include(
            "primordial_nucleosynthesis",
            "Primordial element abundances provide "
            "complementary constraints on early-universe physics."
        ),

        include(
            "flrw_cosmology",
            "Homogeneous and isotropic spacetime models "
            "provide a baseline cosmological description."
        ),

        include(
            "friedmann_equations",
            "The expansion history influences "
            "the evolution of background radiation."
        ),

        include(
            "cosmological_principle",
            "Large-scale homogeneity and isotropy "
            "are foundational assumptions that can be "
            "investigated using cosmological observations."
        ),

    ),

    "Galaxy": (

        include(
            "cosmic_reionization",
            "Early galaxies are important possible "
            "contributors to cosmic reionization."
        ),

    ),

    "Optical source": (

        include(
            "adaptive_optics",
            "Adaptive optics can improve suitable "
            "ground-based astronomical observations."
        ),

        include(
            "astronomical_magnitudes",
            "Magnitude systems provide calibrated "
            "descriptions of astronomical brightness."
        ),

    ),

    "Emission-line source": (

        include(
            "spectral_resolving_power",
            "Spectral resolving power limits "
            "the ability to distinguish nearby emission lines."
        ),

        include(
            "stark_effect",
            "Electric-field effects can contribute "
            "to spectral shifts and broadening under "
            "appropriate physical conditions."
        ),

    ),

    "Polarized radiation source": (

        include(
            "zeeman_effect",
            "Magnetic splitting and associated polarization "
            "can provide information about magnetic fields."
        ),

    ),

}


def apply_mapping_refinements(groups, refinements):
    """Extend existing mappings without replacing any rules."""

    updated = {
        group_name: dict(group)
        for group_name, group in groups.items()
    }

    for classification, additional_rules in refinements.items():

        matching_groups = [
            group
            for group in updated.values()
            if classification in group
        ]

        if len(matching_groups) != 1:

            raise ResearchMappingError(
                f"Ambiguous refinement target: {classification}"
            )

        group = matching_groups[0]

        existing_rules = group[classification]

        existing_topics = {
            rule[0]
            for rule in existing_rules
        }

        for rule in additional_rules:

            if rule[0] in existing_topics:

                raise ResearchMappingError(
                    f"Refinement would duplicate a mapping: "
                    f"{classification} / {rule[0]}"
                )

            existing_topics.add(rule[0])

        group[classification] = (
            existing_rules + additional_rules
        )

    return updated


ALL_MAPPING_GROUPS = apply_mapping_refinements(
    ALL_MAPPING_GROUPS,
    RESEARCH_MAPPING_REFINEMENTS
)


def build_mapping_catalogue(
    groups,
    valid_classifications,
    valid_topics,
    *,
    require_complete_coverage=True
):
    """Combine and validate scientific mapping groups."""

    if not isinstance(groups, dict) or not groups:

        raise ResearchMappingError(
            "Mapping groups must be a non-empty dictionary."
        )

    valid_classifications = set(valid_classifications)

    valid_topics = set(valid_topics)

    catalogue = {}

    for group_name, group in groups.items():

        if (
            not isinstance(group_name, str)
            or not group_name.strip()
            or group_name != group_name.strip()
        ):

            raise ResearchMappingError(
                f"Invalid mapping group name: {group_name!r}"
            )

        if not isinstance(group, dict) or not group:

            raise ResearchMappingError(
                f"Invalid mapping group: {group_name}"
            )

        for classification, rules in group.items():

            if classification not in valid_classifications:

                raise ResearchMappingError(
                    f"Unknown classification: {classification}"
                )

            if classification in catalogue:

                raise ResearchMappingError(
                    f"Duplicate classification: {classification}"
                )

            if not isinstance(rules, tuple) or not rules:

                raise ResearchMappingError(
                    f"Invalid mapping rules: {classification}"
                )

            seen_topics = set()

            validated_rules = []

            for rule in rules:

                if (
                    not isinstance(rule, tuple)
                    or len(rule) != 4
                ):

                    raise ResearchMappingError(
                        f"Invalid mapping rule: {rule!r}"
                    )

                topic_key, action, inherited, rationale = rule

                if (
                    not isinstance(topic_key, str)
                    or topic_key not in valid_topics
                ):

                    raise ResearchMappingError(
                        f"Unknown research topic: {topic_key!r}"
                    )

                if topic_key in seen_topics:

                    raise ResearchMappingError(
                        f"Duplicate mapping: "
                        f"{classification} / {topic_key}"
                    )

                if action not in ("include", "exclude"):

                    raise ResearchMappingError(
                        f"Invalid mapping action: {action!r}"
                    )

                if (
                    type(inherited) is not int
                    or inherited not in (0, 1)
                ):

                    raise ResearchMappingError(
                        f"Invalid inheritance setting: "
                        f"{inherited!r}"
                    )

                if (
                    not isinstance(rationale, str)
                    or not rationale.strip()
                    or rationale != rationale.strip()
                ):

                    raise ResearchMappingError(
                        f"Invalid scientific rationale: "
                        f"{classification} / {topic_key}"
                    )

                seen_topics.add(topic_key)

                validated_rules.append(rule)

            catalogue[classification] = tuple(
                sorted(
                    validated_rules,
                    key=lambda rule: rule[0]
                )
            )

    if require_complete_coverage:

        missing = (
            valid_classifications - set(catalogue)
        )

        if missing:

            raise ResearchMappingError(
                "Unmapped classifications: "
                + ", ".join(sorted(missing))
            )

    return catalogue


# ============================================================
# UNIFIED SCIENTIFIC MAPPING CATALOGUE
# ============================================================


CLASSIFICATION_RESEARCH_MAPPINGS = MappingProxyType(
    build_mapping_catalogue(
        ALL_MAPPING_GROUPS,
        VALID_CLASSIFICATIONS,
        RESEARCH_TOPICS
    )
)


# ============================================================
# PUBLIC MAPPING INTERFACE
# ============================================================


def get_classification_research_mappings(
    classification_name
):
    """Retrieve direct research mappings for a classification."""

    if (
        not isinstance(classification_name, str)
        or classification_name not in VALID_CLASSIFICATIONS
    ):

        raise ResearchMappingError(
            f"Unknown classification: {classification_name!r}"
        )

    rules = CLASSIFICATION_RESEARCH_MAPPINGS.get(
        classification_name,
        ()
    )

    return [

        {
            "classification_name": classification_name,

            "topic_key": topic_key,

            "topic_name": RESEARCH_TOPICS[topic_key][0],

            "mapping_action": action,

            "applies_to_descendants": bool(inherited),

            "scientific_rationale": rationale,
        }

        for topic_key, action, inherited, rationale in rules

    ]


def get_classifications_for_research_topic(
    topic_key
):
    """Retrieve classifications directly mapped to a topic."""

    if (
        not isinstance(topic_key, str)
        or topic_key not in RESEARCH_TOPICS
    ):

        raise ResearchMappingError(
            f"Unknown research topic: {topic_key!r}"
        )

    return [

        mapping

        for classification in sorted(
            CLASSIFICATION_RESEARCH_MAPPINGS
        )

        for mapping in get_classification_research_mappings(
            classification
        )

        if mapping["topic_key"] == topic_key

    ]


# ============================================================
# COVERAGE AND CATALOGUE STATISTICS
# ============================================================


def get_research_mapping_summary():
    """Summarize scientific mapping coverage."""

    all_rules = [

        rule

        for rules in
        CLASSIFICATION_RESEARCH_MAPPINGS.values()

        for rule in rules

    ]

    mapped_topics = {
        rule[0]
        for rule in all_rules
    }

    included_topics = {
        rule[0]
        for rule in all_rules
        if rule[1] == "include"
    }

    unused_topics = sorted(
        set(RESEARCH_TOPICS) - mapped_topics
    )

    topics_without_inclusions = sorted(
        set(RESEARCH_TOPICS) - included_topics
    )

    return {

        "version": RESEARCH_MAPPING_VERSION,

        "group_count": len(ALL_MAPPING_GROUPS),

        "classification_count": len(
            VALID_CLASSIFICATIONS
        ),

        "mapped_classification_count": len(
            CLASSIFICATION_RESEARCH_MAPPINGS
        ),

        "available_topic_count": len(RESEARCH_TOPICS),

        "mapped_topic_count": len(mapped_topics),

        "included_topic_count": len(included_topics),

        "mapping_count": len(all_rules),

        "inclusion_count": sum(
            rule[1] == "include"
            for rule in all_rules
        ),

        "exclusion_count": sum(
            rule[1] == "exclude"
            for rule in all_rules
        ),

        "inheritable_mapping_count": sum(
            rule[2] == 1
            for rule in all_rules
        ),

        "non_inheritable_mapping_count": sum(
            rule[2] == 0
            for rule in all_rules
        ),

        "classification_coverage_percent": (
            100 * len(CLASSIFICATION_RESEARCH_MAPPINGS)
            / len(VALID_CLASSIFICATIONS)
        ),

        "unused_topics": unused_topics,

        "topics_without_inclusions":
            topics_without_inclusions,

        "groups": {

            group_name: {

                "classifications": len(group),

                "mappings": sum(
                    len(rules)
                    for rules in group.values()
                ),

            }

            for group_name, group in ALL_MAPPING_GROUPS.items()

        },

    }

