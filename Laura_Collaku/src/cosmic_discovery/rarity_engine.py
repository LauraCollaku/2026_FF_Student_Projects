"""Astronomical gameplay rarity and weighted selection."""

import random

RARITY_VERSION = "1.0.0"

RARITY_WEIGHTS = {
    "Rare": 60,
    "Epic": 25,
    "Mythic": 12,
    "Cosmic": 3,
}

# Initial curated gameplay classifications.
OBJECT_TYPE_RARITY = {
    "Spiral galaxy": "Rare",
    "H II region": "Rare",
    "Galaxy group": "Epic",
    "Blue supergiant": "Epic",
    "High-mass X-ray binary": "Mythic",
    "Stellar-mass black hole": "Mythic",
}


def determine_rarity(entity):
    """Return the curated gameplay rarity."""

    entity = dict(entity)
    object_type = entity.get("object_type")

    if object_type not in OBJECT_TYPE_RARITY:
        raise ValueError(
            f"No rarity assigned to: {object_type}"
        )

    return OBJECT_TYPE_RARITY[object_type]


def select_weighted_entity(entities, *, rng=None):
    """Select an available rarity tier, then an entity."""

    entities = list(entities)

    if not entities:
        return None

    if rng is None:
        rng = random

    groups = {
        tier: []
        for tier in RARITY_WEIGHTS
    }

    for entity in entities:

        rarity = determine_rarity(entity)
        groups[rarity].append(entity)

    available_tiers = [
        tier
        for tier, members in groups.items()
        if members
    ]

    selected_tier = rng.choices(
        available_tiers,
        weights=[
            RARITY_WEIGHTS[tier]
            for tier in available_tiers
        ],
        k=1,
    )[0]

    entity = rng.choice(groups[selected_tier])

    return {
        "entity": entity,
        "rarity": selected_tier,
        "rarity_version": RARITY_VERSION,
    }


RARITY_COLORS = {
    "Rare": "#328BFF",
    "Epic": "#B15CFF",
    "Mythic": "#FF4141",
    "Cosmic": "#FFD700",
}
