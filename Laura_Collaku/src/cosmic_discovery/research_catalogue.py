"""Reusable scientific research catalogue for Cosmic Discovery."""

RESEARCH_CATALOGUE_VERSION = "1.0.0"


RESEARCH_DOMAINS = {

    "classical_mechanics": (
        "Classical mechanics",
        "Motion, forces, gravitation, orbital dynamics "
        "and classical dynamical systems."
    ),

    "special_relativity": (
        "Special relativity",
        "Relativistic kinematics, energy, momentum "
        "and transformations between inertial frames."
    ),

    "general_relativity": (
        "General relativity",
        "Spacetime geometry, gravitation, relativistic "
        "compact objects and gravitational waves."
    ),

    "quantum_mechanics": (
        "Quantum mechanics",
        "Quantum states, operators, tunnelling, "
        "quantization and microscopic physical systems."
    ),

    "quantum_field_theory": (
        "Quantum field theory",
        "Quantum fields, particle creation, interactions "
        "and quantum vacuum phenomena."
    ),

    "particle_physics": (
        "Particle physics",
        "Elementary particles, fundamental interactions, "
        "particle decays and high-energy processes."
    ),

    "nuclear_physics": (
        "Nuclear physics",
        "Atomic nuclei, nuclear reactions, radioactive "
        "decay, fusion and nucleosynthesis."
    ),

    "atomic_physics": (
        "Atomic physics",
        "Atomic structure, electronic transitions, "
        "ionization and atomic spectra."
    ),

    "molecular_physics": (
        "Molecular physics",
        "Molecular structure, rotational and vibrational "
        "transitions and molecular interactions."
    ),

    "thermodynamics": (
        "Thermodynamics",
        "Temperature, entropy, energy transfer, "
        "equilibrium and equations of state."
    ),

    "statistical_mechanics": (
        "Statistical mechanics",
        "Microscopic statistical descriptions of matter, "
        "particle distributions and quantum statistics."
    ),

    "electromagnetism": (
        "Electromagnetism",
        "Electric and magnetic fields, electromagnetic "
        "forces and electromagnetic radiation."
    ),

    "fluid_dynamics": (
        "Fluid dynamics",
        "Fluid motion, conservation laws, turbulence, "
        "instabilities and shock waves."
    ),

    "plasma_physics": (
        "Plasma physics",
        "Ionized matter, collective particle behaviour, "
        "magnetohydrodynamics and plasma instabilities."
    ),

    "optics_photonics": (
        "Optics and photonics",
        "Light propagation, diffraction, interference, "
        "polarization and optical instrumentation."
    ),

    "radiation_physics": (
        "Radiation physics",
        "Emission, absorption, scattering, radiative "
        "transfer and radiation-matter interactions."
    ),

    "chemistry": (
        "Chemistry",
        "Chemical composition, reaction mechanisms, "
        "molecular formation and chemical evolution."
    ),

    "astrochemistry": (
        "Astrochemistry",
        "Chemical processes in astronomical environments, "
        "including gas, dust and interstellar molecules."
    ),

    "stellar_astrophysics": (
        "Stellar astrophysics",
        "Stellar formation, structure, energy generation, "
        "evolution and stellar remnants."
    ),

    "compact_object_astrophysics": (
        "Compact-object astrophysics",
        "White dwarfs, neutron stars, black holes "
        "and their physical environments."
    ),

    "high_energy_astrophysics": (
        "High-energy astrophysics",
        "Energetic radiation, accretion, relativistic "
        "outflows and extreme astrophysical environments."
    ),

    "planetary_science": (
        "Planetary science",
        "Planetary formation, interiors, atmospheres, "
        "surfaces and orbital evolution."
    ),

    "galactic_astrophysics": (
        "Galactic astrophysics",
        "Galaxy structure, dynamics, formation "
        "and evolution."
    ),

    "interstellar_medium": (
        "Interstellar medium",
        "Interstellar gas, dust, clouds, ionization "
        "and interactions with stellar populations."
    ),

    "cosmology": (
        "Cosmology",
        "Cosmic expansion, early-universe physics, "
        "dark matter and large-scale structure."
    ),

    "astroparticle_physics": (
        "Astroparticle physics",
        "Cosmic rays, astrophysical neutrinos "
        "and particle processes in the universe."
    ),

    "mathematics": (
        "Mathematics",
        "Calculus, differential equations, linear algebra, "
        "geometry, tensors and mathematical modelling."
    ),

    "statistics": (
        "Statistics and scientific inference",
        "Probability, uncertainty, parameter estimation, "
        "Bayesian inference and hypothesis testing."
    ),

    "computational_science": (
        "Computational science",
        "Numerical methods, scientific simulations, "
        "optimization and computational modelling."
    ),

    "observational_astronomy": (
        "Observational astronomy",
        "Astronomical observations, photometry, "
        "spectroscopy, astrometry and data interpretation."
    ),

    "instrumentation": (
        "Scientific instrumentation",
        "Telescopes, detectors, interferometers, "
        "calibration and measurement systems."
    ),

    "astrobiology": (
        "Astrobiology",
        "Habitability, prebiotic chemistry and "
        "the scientific investigation of extraterrestrial life."
    ),

}



# ============================================================
# SCIENTIFIC TOPIC MODULES
# ============================================================

import re

from .research_topics_mechanics import MECHANICS_TOPICS
from .research_topics_quantum import QUANTUM_TOPICS
from .research_topics_nuclear import NUCLEAR_TOPICS
from .research_topics_thermal_plasma import THERMAL_PLASMA_TOPICS
from .research_topics_radiation_optics import RADIATION_OPTICS_TOPICS
from .research_topics_chemistry import CHEMISTRY_TOPICS
from .research_topics_stellar import STELLAR_TOPICS
from .research_topics_planetary import PLANETARY_TOPICS
from .research_topics_cosmology import COSMOLOGY_TOPICS
from .research_topics_mathematics import MATHEMATICS_TOPICS
from .research_topics_observational import OBSERVATIONAL_TOPICS


RESEARCH_TOPIC_GROUPS = {

    "mechanics": MECHANICS_TOPICS,

    "quantum": QUANTUM_TOPICS,

    "nuclear": NUCLEAR_TOPICS,

    "thermal_plasma": THERMAL_PLASMA_TOPICS,

    "radiation_optics": RADIATION_OPTICS_TOPICS,

    "chemistry": CHEMISTRY_TOPICS,

    "stellar": STELLAR_TOPICS,

    "planetary": PLANETARY_TOPICS,

    "cosmology": COSMOLOGY_TOPICS,

    "mathematics": MATHEMATICS_TOPICS,

    "observational": OBSERVATIONAL_TOPICS,

}


# ============================================================
# CATALOGUE VALIDATION
# ============================================================


class ResearchCatalogueError(ValueError):
    """Invalid scientific research catalogue definition."""


def validate_catalogue_key(key):

    if (
        not isinstance(key, str)
        or re.fullmatch(r"[a-z][a-z0-9_]*", key) is None
    ):

        raise ResearchCatalogueError(
            f"Invalid catalogue key: {key!r}"
        )


def validate_catalogue_text(value, field_name):

    if (
        not isinstance(value, str)
        or not value.strip()
        or value != value.strip()
    ):

        raise ResearchCatalogueError(
            f"Invalid {field_name}: {value!r}"
        )


def validate_catalogue_sequence(values, field_name):

    if not isinstance(values, tuple) or not values:

        raise ResearchCatalogueError(
            f"{field_name} must be a non-empty tuple."
        )

    for value in values:

        validate_catalogue_text(value, field_name)

    normalized = {
        value.casefold()
        for value in values
    }

    if len(normalized) != len(values):

        raise ResearchCatalogueError(
            f"Duplicate values in {field_name}."
        )


def validate_research_domains(domains):

    if not isinstance(domains, dict) or not domains:

        raise ResearchCatalogueError(
            "Research domains must be a non-empty dictionary."
        )

    seen_names = set()

    for key, definition in domains.items():

        validate_catalogue_key(key)

        if (
            not isinstance(definition, tuple)
            or len(definition) != 2
        ):

            raise ResearchCatalogueError(
                f"Invalid domain definition: {key}"
            )

        name, description = definition

        validate_catalogue_text(name, "domain name")

        validate_catalogue_text(
            description,
            "domain description"
        )

        normalized_name = name.casefold()

        if normalized_name in seen_names:

            raise ResearchCatalogueError(
                f"Duplicate domain name: {name}"
            )

        seen_names.add(normalized_name)


def build_research_catalogue(
    groups,
    domains,
    *,
    require_all_domains=True
):
    """Combine and validate scientific research topic groups."""

    validate_research_domains(domains)

    if not isinstance(groups, dict) or not groups:

        raise ResearchCatalogueError(
            "Research topic groups must be a non-empty dictionary."
        )

    topics = {}

    seen_names = set()

    used_domains = set()

    for group_key, group in groups.items():

        validate_catalogue_key(group_key)

        if not isinstance(group, dict) or not group:

            raise ResearchCatalogueError(
                f"Invalid topic group: {group_key}"
            )

        for topic_key, definition in group.items():

            validate_catalogue_key(topic_key)

            if topic_key in topics:

                raise ResearchCatalogueError(
                    f"Duplicate topic key: {topic_key}"
                )

            if (
                not isinstance(definition, tuple)
                or len(definition) != 4
            ):

                raise ResearchCatalogueError(
                    f"Invalid topic definition: {topic_key}"
                )

            name, description, topic_domains, keywords = (
                definition
            )

            validate_catalogue_text(
                name,
                "topic name"
            )

            validate_catalogue_text(
                description,
                "topic description"
            )

            normalized_name = name.casefold()

            if normalized_name in seen_names:

                raise ResearchCatalogueError(
                    f"Duplicate topic name: {name}"
                )

            validate_catalogue_sequence(
                topic_domains,
                f"{topic_key} domains"
            )

            validate_catalogue_sequence(
                keywords,
                f"{topic_key} keywords"
            )

            for domain_key in topic_domains:

                if domain_key not in domains:

                    raise ResearchCatalogueError(
                        f"Unknown research domain: {domain_key}"
                    )

                used_domains.add(domain_key)

            topics[topic_key] = definition

            seen_names.add(normalized_name)

    if require_all_domains:

        missing_domains = set(domains) - used_domains

        if missing_domains:

            raise ResearchCatalogueError(
                "Unrepresented scientific domains: "
                + ", ".join(sorted(missing_domains))
            )

    return topics


# ============================================================
# UNIFIED SCIENTIFIC RESEARCH CATALOGUE
# ============================================================


RESEARCH_TOPICS = build_research_catalogue(
    RESEARCH_TOPIC_GROUPS,
    RESEARCH_DOMAINS
)


# ============================================================
# CATALOGUE ACCESS
# ============================================================


def get_research_catalogue_summary():
    """Return descriptive statistics for the scientific catalogue."""

    return {

        "version": RESEARCH_CATALOGUE_VERSION,

        "domain_count": len(RESEARCH_DOMAINS),

        "topic_count": len(RESEARCH_TOPICS),

        "group_count": len(RESEARCH_TOPIC_GROUPS),

        "domain_connection_count": sum(
            len(definition[2])
            for definition in RESEARCH_TOPICS.values()
        ),

        "keyword_count": sum(
            len(definition[3])
            for definition in RESEARCH_TOPICS.values()
        ),

        "groups": {
            group_key: len(group)
            for group_key, group
            in RESEARCH_TOPIC_GROUPS.items()
        },

    }


def get_research_topic_definition(topic_key):
    """Retrieve a structured scientific research topic."""

    validate_catalogue_key(topic_key)

    if topic_key not in RESEARCH_TOPICS:

        raise ResearchCatalogueError(
            f"Unknown research topic: {topic_key}"
        )

    name, description, domains, keywords = (
        RESEARCH_TOPICS[topic_key]
    )

    return {

        "topic_key": topic_key,

        "topic_name": name,

        "description": description,

        "domains": list(domains),

        "keywords": list(keywords),

    }


def get_research_topics_by_domain(domain_key):
    """Retrieve research topics associated with a discipline."""

    validate_catalogue_key(domain_key)

    if domain_key not in RESEARCH_DOMAINS:

        raise ResearchCatalogueError(
            f"Unknown research domain: {domain_key}"
        )

    return [

        get_research_topic_definition(topic_key)

        for topic_key, definition in sorted(
            RESEARCH_TOPICS.items()
        )

        if domain_key in definition[2]

    ]


