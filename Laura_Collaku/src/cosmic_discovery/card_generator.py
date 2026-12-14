"""Scientific collectible cards for Cosmic Discovery."""

from .database import get_all_objects

from .discovery_engine import (
    DEFAULT_PROGRESS_PATH,
    get_discoveries,
)

from .scientific_context import build_scientific_context

from .rarity_engine import RARITY_COLORS


CARD_VERSION = "1.0.0"


def build_card_album(
    database_path=None,
    *,
    progress_path=DEFAULT_PROGRESS_PATH,
):
    """Build cards exclusively from recorded discoveries."""

    catalogue = {
        row["object_id"]: dict(row)
        for row in get_all_objects(
            database_path=database_path
        )
    }

    discoveries = get_discoveries(
        progress_path=progress_path
    )

    cards = []

    for discovery in discoveries:

        object_id = discovery["object_id"]

        if object_id not in catalogue:
            raise ValueError(
                f"Discovered entity {object_id} is missing."
            )

        entity = catalogue[object_id]

        rarity = discovery["rarity"]

        if rarity not in RARITY_COLORS:
            raise ValueError("Invalid saved rarity.")

        context = build_scientific_context(
            entity["canonical_name"],
            database_path=database_path,
        )

        if context["entity"]["object_id"] != object_id:
            raise ValueError("Scientific identity mismatch.")

        cards.append({
            "card_version": CARD_VERSION,
            "card_id": f"{object_id:04d}",
            "entity": entity,
            "rarity": rarity,
            "rarity_color": RARITY_COLORS[rarity],
            "rarity_version": discovery["rarity_version"],
            "discovered_at": discovery["discovered_at"],
            "scientific_profile": context,
        })

    return cards
