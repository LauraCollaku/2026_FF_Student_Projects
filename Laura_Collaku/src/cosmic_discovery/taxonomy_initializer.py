"""Atomic installation of the scientific taxonomy catalogue."""

from .database import get_connection

from .taxonomy_catalogue import (
    TAXONOMY_VERSION,
    CLASSIFICATION_DEFINITIONS,
    CLASSIFICATION_HIERARCHY
)

from .taxonomy_validator import (
    validate_taxonomy_catalogue
)


def initialize_scientific_taxonomy(database_path=None):
    """Install the scientific catalogue atomically."""

    validation = validate_taxonomy_catalogue()

    inserted_classifications = 0
    existing_classifications = 0

    inserted_links = 0
    existing_links = 0

    classification_ids = {}

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        # Index existing classifications.

        existing_rows = connection.execute(
            "SELECT * FROM classifications"
        ).fetchall()

        existing_by_name = {}

        for row in existing_rows:

            normalized_name = row[
                "classification_name"
            ].strip().casefold()

            existing_by_name.setdefault(
                normalized_name,
                []
            ).append(row)

        # Install scientific definitions.

        for definition in CLASSIFICATION_DEFINITIONS:

            name = definition["classification_name"]

            group = definition["classification_group"]

            dimension = definition[
                "classification_dimension"
            ]

            description = definition["description"]

            normalized_name = name.casefold()

            matches = existing_by_name.get(
                normalized_name,
                []
            )

            if len(matches) > 1:
                raise ValueError(
                    f"Ambiguous existing classification: "
                    f"{name}"
                )

            if matches:

                existing = matches[0]

                if (
                    existing["classification_name"] != name
                    or existing["classification_group"] != group
                    or existing["classification_dimension"]
                    != dimension
                    or existing["description"] != description
                ):
                    raise ValueError(
                        f"Conflicting existing classification: "
                        f"{name}"
                    )

                classification_ids[name] = existing[
                    "classification_id"
                ]

                existing_classifications += 1

                continue

            cursor = connection.execute(
                """
                INSERT INTO classifications (
                    classification_name,
                    classification_group,
                    classification_dimension,
                    description
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    group,
                    dimension,
                    description
                )
            )

            classification_ids[name] = cursor.lastrowid

            inserted_classifications += 1

        # Install hierarchical relationships.

        for relationship in CLASSIFICATION_HIERARCHY:

            parent_id = classification_ids[
                relationship["parent"]
            ]

            child_id = classification_ids[
                relationship["child"]
            ]

            cursor = connection.execute(
                """
                INSERT INTO classification_hierarchy (
                    parent_classification_id,
                    child_classification_id
                )
                VALUES (?, ?)

                ON CONFLICT (
                    parent_classification_id,
                    child_classification_id
                )
                DO NOTHING
                """,
                (parent_id, child_id)
            )

            if cursor.rowcount == 1:
                inserted_links += 1

            else:
                existing_links += 1

    return {
        "taxonomy_version": TAXONOMY_VERSION,
        "classification_count": validation[
            "classification_count"
        ],
        "hierarchy_count": validation[
            "hierarchy_count"
        ],
        "inserted_classifications": inserted_classifications,
        "existing_classifications": existing_classifications,
        "inserted_links": inserted_links,
        "existing_links": existing_links
    }
