"""Validation of the internal scientific taxonomy catalogue."""

from collections import deque

from .taxonomy import CLASSIFICATION_DIMENSIONS

from .taxonomy_catalogue import (
    CLASSIFICATION_DEFINITIONS,
    CLASSIFICATION_HIERARCHY
)


def validate_taxonomy_catalogue(
    definitions=None,
    hierarchy=None
):
    """Validate scientific definitions and hierarchy structure."""

    if definitions is None:
        definitions = CLASSIFICATION_DEFINITIONS

    if hierarchy is None:
        hierarchy = CLASSIFICATION_HIERARCHY

    if not isinstance(definitions, (list, tuple)):
        raise ValueError("Definitions must be a list or tuple.")

    if not isinstance(hierarchy, (list, tuple)):
        raise ValueError("Hierarchy must be a list or tuple.")

    if not definitions:
        raise ValueError("The scientific catalogue is empty.")

    required_fields = (
        "classification_name",
        "classification_group",
        "classification_dimension",
        "description"
    )

    names = set()
    normalized_names = set()

    # Validate scientific definitions.

    for definition in definitions:

        if not isinstance(definition, dict):
            raise ValueError(
                "Each classification must be a dictionary."
            )

        for field in required_fields:

            value = definition.get(field)

            if (
                not isinstance(value, str)
                or not value.strip()
            ):
                raise ValueError(
                    f"Invalid classification field: {field}"
                )

            if value != value.strip():
                raise ValueError(
                    f"Unexpected whitespace in {field}."
                )

        name = definition["classification_name"]

        dimension = definition[
            "classification_dimension"
        ]

        if dimension not in CLASSIFICATION_DIMENSIONS:
            raise ValueError(
                f"Invalid dimension for '{name}': "
                f"{dimension}"
            )

        normalized_name = name.casefold()

        if normalized_name in normalized_names:
            raise ValueError(
                f"Duplicate classification: {name}"
            )

        names.add(name)
        normalized_names.add(normalized_name)

    # Prepare the directed classification graph.

    children = {
        name: [] for name in names
    }

    indegree = {
        name: 0 for name in names
    }

    edges = set()

    # Validate hierarchy links.

    for relationship in hierarchy:

        if not isinstance(relationship, dict):
            raise ValueError(
                "Each hierarchy link must be a dictionary."
            )

        child = relationship.get("child")
        parent = relationship.get("parent")

        if not isinstance(child, str):
            raise ValueError("Invalid child classification.")

        if not isinstance(parent, str):
            raise ValueError("Invalid parent classification.")

        if child not in names:
            raise ValueError(
                f"Unknown child classification: {child}"
            )

        if parent not in names:
            raise ValueError(
                f"Unknown parent classification: {parent}"
            )

        if child == parent:
            raise ValueError(
                f"Self-referencing classification: {child}"
            )

        edge = (parent, child)

        if edge in edges:
            raise ValueError(
                f"Duplicate hierarchy link: "
                f"{parent} -> {child}"
            )

        edges.add(edge)

        children[parent].append(child)

        indegree[child] += 1

    # Detect cycles using Kahn's algorithm.

    roots = sorted(
        name
        for name, degree in indegree.items()
        if degree == 0
    )

    queue = deque(roots)

    processed_count = 0

    while queue:

        current = queue.popleft()

        processed_count += 1

        for child in children[current]:

            indegree[child] -= 1

            if indegree[child] == 0:
                queue.append(child)

    if processed_count != len(names):
        raise ValueError(
            "Circular scientific classification "
            "hierarchy detected."
        )

    return {
        "valid": True,
        "classification_count": len(names),
        "hierarchy_count": len(edges),
        "root_count": len(roots),
        "roots": roots
    }
