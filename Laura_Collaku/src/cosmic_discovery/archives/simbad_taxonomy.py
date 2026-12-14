
"""Hierarchical processing of SIMBAD astronomical classifications."""

from .simbad_storage import (
    get_simbad_object_type,
    get_all_simbad_object_types
)


def parse_classification_path(path):
    """Convert a SIMBAD hierarchy into an ordered list of codes."""

    if path is None:
        return []

    if not isinstance(path, str):
        raise ValueError(
            "Classification path must be a string or None."
        )

    if not path.strip():
        return []

    codes = [
        code.strip()
        for code in path.split(">")
    ]

    if any(not code for code in codes):
        raise ValueError(
            "Classification path contains an empty code."
        )

    if len(codes) != len(set(codes)):
        raise ValueError(
            "Classification path contains repeated codes."
        )

    return codes


def get_classification_hierarchy(
    otype,
    database_path=None
):
    """Retrieve the hierarchical path of a SIMBAD classification."""

    record = get_simbad_object_type(
        otype, database_path
    )

    if record is None:
        raise ValueError(
            f"Unknown SIMBAD classification: {otype}"
        )

    return parse_classification_path(record["path"])


def get_classification_descendants(
    otype,
    include_candidates=False,
    database_path=None
):
    """Retrieve classifications below a code in SIMBAD's taxonomy."""

    if not isinstance(include_candidates, bool):
        raise ValueError(
            "include_candidates must be a boolean."
        )

    record = get_simbad_object_type(
        otype, database_path
    )

    if record is None:
        raise ValueError(
            f"Unknown SIMBAD classification: {otype}"
        )

    target_code = record["otype"]

    if record["is_candidate"]:
        raise ValueError(
            "Descendant searches require a non-candidate code."
        )

    descendants = []

    for classification in get_all_simbad_object_types(
        database_path
    ):

        if classification["otype"] == target_code:
            continue

        if (
            classification["is_candidate"]
            and not include_candidates
        ):
            continue

        hierarchy = parse_classification_path(
            classification["path"]
        )

        if target_code in hierarchy[:-1]:
            descendants.append(classification)

    return descendants
