"""Compound mathematical script structure recognition."""

from collections import Counter, defaultdict
from copy import deepcopy
from statistics import median


STRUCTURE_VERSION = "1.0.0"


# ============================================================
# GLYPH GEOMETRY
# ============================================================


def source_glyph(interpretation):

    return interpretation["source_glyph"]


def glyph_index(interpretation):

    return source_glyph(
        interpretation
    )["source_character_index"]


def vertical_center(glyph):

    bbox = source_glyph(glyph)["bbox"]

    return (bbox[1] + bbox[3]) / 2


def union_bounding_boxes(boxes):

    return [

        min(box[0] for box in boxes),

        min(box[1] for box in boxes),

        max(box[2] for box in boxes),

        max(box[3] for box in boxes),

    ]


# ============================================================
# COMPOUND SCRIPT GROUPING
# ============================================================


def scripts_are_adjacent(previous, current):

    first = source_glyph(
        previous["script_glyph"]
    )

    second = source_glyph(
        current["script_glyph"]
    )

    scale = median([
        first["font_size"],
        second["font_size"],
    ])

    if scale <= 0:

        return False

    horizontal_gap = (

        second["bbox"][0]
        - first["bbox"][2]

    )

    vertical_difference = abs(

        vertical_center(previous["script_glyph"])

        - vertical_center(current["script_glyph"])

    )

    return (

        -0.30 * scale
        <= horizontal_gap
        <= 0.60 * scale

        and vertical_difference <= 0.25 * scale

    )


def build_script_group(relationships):

    glyphs = [

        item["script_glyph"]

        for item in relationships

    ]

    return {

        "script_role":
            relationships[0]["relationship_type"],

        "interpreted_text": "".join(

            glyph["interpreted_text"]

            for glyph in glyphs

        ),

        "source_glyphs": deepcopy(glyphs),

        "source_relationship_ids": [

            item["relationship_id"]

            for item in relationships

        ],

        "bbox": union_bounding_boxes([

            source_glyph(glyph)["bbox"]

            for glyph in glyphs

        ]),

        "glyph_count": len(glyphs),

        "ambiguous_attachment_present": any(

            item["attachment_status"]
            == "ambiguous_attachment"

            for item in relationships

        ),

        "review_required": True,

        "mathematical_structure_verified": False,

    }


def group_script_characters(relationships):

    ordered = sorted(

        relationships,

        key=lambda item: (

            source_glyph(
                item["script_glyph"]
            )["bbox"][0],

            glyph_index(item["script_glyph"]),

        ),

    )

    groups = []

    pending = []

    for relationship in ordered:

        if pending and not scripts_are_adjacent(

            pending[-1],

            relationship,

        ):

            groups.append(
                build_script_group(pending)
            )

            pending = []

        pending.append(relationship)

    if pending:

        groups.append(
            build_script_group(pending)
        )

    return groups


# ============================================================
# STRUCTURED MATHEMATICAL BASE
# ============================================================


def build_scripted_structure(
    page_number,
    base,
    relationships
):

    upper = group_script_characters([

        item

        for item in relationships

        if item["relationship_type"] == "superscript"

    ])

    lower = group_script_characters([

        item

        for item in relationships

        if item["relationship_type"] == "subscript"

    ])

    all_groups = upper + lower

    if upper and lower:

        structure_type = "stacked_script_candidate"

    elif any(
        group["glyph_count"] > 1
        for group in all_groups
    ):

        structure_type = "compound_script_candidate"

    else:

        structure_type = "single_script_candidate"

    # A numerical glyph with both upper and lower scripts
    # may represent asymmetric uncertainties. It can also
    # have other mathematical meanings.

    uncertainty_candidate = bool(

        len(upper) == 1

        and len(lower) == 1

        and base["interpreted_text"].isdigit()

        and upper[0]["interpreted_text"].startswith("+")

        and lower[0]["interpreted_text"].startswith(
            ("-", "−")
        )

    )

    # Only provide a notation preview when each script
    # role has at most one coherent group.

    preview = None

    if len(upper) <= 1 and len(lower) <= 1:

        preview = base["interpreted_text"]

        if upper:

            preview += (
                "^{" + upper[0]["interpreted_text"] + "}"
            )

        if lower:

            preview += (
                "_{" + lower[0]["interpreted_text"] + "}"
            )

    return {

        "page_number": page_number,

        "structure_type": structure_type,

        "base_glyph": deepcopy(base),

        "superscript_groups": upper,

        "subscript_groups": lower,

        "notation_preview": preview,

        "possible_asymmetric_uncertainty":
            uncertainty_candidate,

        "source_relationship_ids": sorted(

            item["relationship_id"]

            for item in relationships

        ),

        "bbox": union_bounding_boxes([

            source_glyph(base)["bbox"],

            *[group["bbox"] for group in all_groups],

        ]),

        "ambiguous_attachment_present": any(

            group["ambiguous_attachment_present"]

            for group in all_groups

        ),

        "review_required": True,

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }


# ============================================================
# DOCUMENT-LEVEL STRUCTURE RECOGNITION
# ============================================================


def recognize_compound_structures(script_report):

    grouped = defaultdict(list)

    seen_relationships = set()

    seen_scripts = set()

    bases = {}

    for relationship in script_report["relationships"]:

        relationship_id = relationship["relationship_id"]

        if relationship_id in seen_relationships:

            raise ValueError(
                "Duplicate source relationship."
            )

        seen_relationships.add(relationship_id)

        page_number = relationship["page_number"]

        base = relationship["base_glyph"]

        script = relationship["script_glyph"]

        if relationship["relationship_type"] not in (

            "superscript",

            "subscript",

        ):

            raise ValueError(
                "Unknown mathematical script role."
            )

        script_identity = (

            page_number,

            glyph_index(script),

        )

        if script_identity in seen_scripts:

            raise ValueError(
                "Duplicate script glyph attachment."
            )

        seen_scripts.add(script_identity)

        identity = (

            page_number,

            glyph_index(base),

        )

        if identity in bases and bases[identity] != base:

            raise ValueError(
                "Inconsistent base glyph identity."
            )

        bases[identity] = base

        grouped[identity].append(relationship)

    structures = []

    for identity, relationships in sorted(

        grouped.items()

    ):

        structure = build_scripted_structure(

            identity[0],

            bases[identity],

            relationships,

        )

        structure["structure_id"] = len(structures) + 1

        structures.append(structure)

    preserved = [

        relationship_id

        for structure in structures

        for relationship_id in structure[
            "source_relationship_ids"
        ]

    ]

    if sorted(preserved) != sorted(seen_relationships):

        raise ValueError(
            "Mathematical structure recognition "
            "lost or duplicated source relationships."
        )

    distribution = Counter(

        item["structure_type"]

        for item in structures

    )

    return {

        "structure_version": STRUCTURE_VERSION,

        "source": deepcopy(script_report["source"]),

        "source_script_recognition_version":

            script_report["script_recognition_version"],

        "summary": {

            "structure_count": len(structures),

            "preserved_relationship_count":
                len(preserved),

            "structure_type_distribution":
                dict(distribution),

            "compound_script_group_count": sum(

                group["glyph_count"] > 1

                for structure in structures

                for group in (

                    structure["superscript_groups"]

                    + structure["subscript_groups"]

                )

            ),

            "possible_asymmetric_uncertainty_count": sum(

                item["possible_asymmetric_uncertainty"]

                for item in structures

            ),

            "structures_with_ambiguous_attachments": sum(

                item["ambiguous_attachment_present"]

                for item in structures

            ),

        },

        "structures": structures,

        "equations_reconstructed": False,

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }

