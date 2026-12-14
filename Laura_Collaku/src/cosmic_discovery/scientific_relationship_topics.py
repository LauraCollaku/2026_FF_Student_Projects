"""Relationship-based educational research topics."""

from .research_catalogue import (
    get_research_topic_definition,
)

RELATIONSHIP_TOPIC_VERSION = "1.0.0"


RELATIONSHIP_TOPIC_RULES = {

    "accretes_from": {

        "environmental": (
            "accretion_flow_physics",
            "accretion_disk_structure",
            "accretion_corona",
            "accretion_state_transitions",
            "fluid_conservation_equations",
            "fluid_turbulence",
            "plasma_fundamentals",
            "plasma_kinetic_theory",
            "plasma_waves",
            "magnetohydrodynamics",
            "magnetorotational_instability",
            "magnetic_reconnection",
            "magnetic_flux_freezing",
            "atomic_ionization",
            "ionization_equilibrium",
            "elemental_abundances",
            "radiative_transfer",
            "radiative_equilibrium",
            "thermal_radiation_laws",
            "relativistic_jet_physics",
            "eddington_limit",
        ),

        "observational": (
            "astronomical_spectroscopy",
            "optical_polarization",
            "spectral_energy_distribution",
        ),
    },

    "gravitationally_bound_to": {

        "relational": (
            "orbital_dynamics",
            "newtonian_gravitation",
            "tidal_interactions",
        ),
    },
}


def build_relationship_topic_index(book):
    """Resolve educational topics from supported relationships."""

    object_id = book["entity"]["object_id"]

    blocked = {
        record["topic_key"]
        for bucket in ("excluded_topics", "conflicting_topics")
        for record in book[bucket]
    }

    topics = {}

    for relationship in book["scientific_context"]["relationships"]:

        if relationship["object_id"] != object_id:
            continue

        if relationship["scientific_status"] != "supported":
            continue

        evidence = [
            record
            for record in relationship["evidence"]
            if record["evidence_role"] == "supporting"
        ]

        if not evidence:
            continue

        relationship_name = relationship["relationship_name"]

        rules = RELATIONSHIP_TOPIC_RULES.get(
            relationship_name, {}
        )

        for scope, topic_keys in rules.items():

            for topic_key in topic_keys:

                if topic_key in blocked:
                    continue

                definition = get_research_topic_definition(
                    topic_key
                )

                if topic_key not in topics:

                    topics[topic_key] = {
                        **definition,

                        "already_included":
                            topic_key in book["topics"],

                        "scientific_scope": [],

                        "relationship_sources": [],

                        "relevance_status":
                            "educational_context",

                        "entity_properties_verified": False,

                        "content_status": "pending",
                    }

                topic = topics[topic_key]

                if scope not in topic["scientific_scope"]:
                    topic["scientific_scope"].append(scope)

                topic["relationship_sources"].append({
                    "relationship_id":
                        relationship["relationship_id"],

                    "relationship_name":
                        relationship_name,

                    "connected_object_id":
                        relationship["connected_object_id"],

                    "connected_object_name":
                        relationship["connected_object_name"],

                    "evidence": evidence,
                })

    return dict(sorted(topics.items()))
