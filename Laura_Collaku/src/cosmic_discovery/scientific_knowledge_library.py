"""Reusable educational scientific knowledge."""

from copy import deepcopy

from .research_catalogue import RESEARCH_TOPICS


KNOWLEDGE_LIBRARY_VERSION = "1.2.0"


from .scientific_knowledge.general_relativity import (
    SCIENTIFIC_REFERENCES,
    SCIENTIFIC_KNOWLEDGE,
)



from .scientific_knowledge.quantum_thermodynamics import (
    SCIENTIFIC_REFERENCES as QUANTUM_REFERENCES,
    SCIENTIFIC_KNOWLEDGE as QUANTUM_KNOWLEDGE,
)

if set(SCIENTIFIC_KNOWLEDGE) & set(QUANTUM_KNOWLEDGE):
    raise ValueError("Duplicate scientific knowledge topics.")

if set(SCIENTIFIC_REFERENCES) & set(QUANTUM_REFERENCES):
    raise ValueError("Duplicate scientific references.")

SCIENTIFIC_KNOWLEDGE = {
    **SCIENTIFIC_KNOWLEDGE,
    **QUANTUM_KNOWLEDGE,
}

SCIENTIFIC_REFERENCES = {
    **SCIENTIFIC_REFERENCES,
    **QUANTUM_REFERENCES,
}


def get_scientific_knowledge(topic_key):
    """Retrieve independent educational content."""

    if topic_key not in RESEARCH_TOPICS:
        raise ValueError(f"Unknown research topic: {topic_key}")

    if topic_key not in SCIENTIFIC_KNOWLEDGE:
        return None

    knowledge = deepcopy(SCIENTIFIC_KNOWLEDGE[topic_key])

    knowledge["topic_key"] = topic_key

    knowledge["knowledge_library_version"] = (
        KNOWLEDGE_LIBRARY_VERSION
    )

    knowledge["reference_details"] = [
        deepcopy(SCIENTIFIC_REFERENCES[key])
        for key in knowledge["references"]
    ]

    return knowledge


def get_knowledge_library_summary():
    """Report available educational content."""

    return {
        "version": KNOWLEDGE_LIBRARY_VERSION,
        "available_topics": len(SCIENTIFIC_KNOWLEDGE),
        "catalogue_topics": len(RESEARCH_TOPICS),
        "remaining_topics": len(
            set(RESEARCH_TOPICS) - set(SCIENTIFIC_KNOWLEDGE)
        ),
        "reference_count": len(SCIENTIFIC_REFERENCES),
        "available_topic_keys": sorted(SCIENTIFIC_KNOWLEDGE),
    }
