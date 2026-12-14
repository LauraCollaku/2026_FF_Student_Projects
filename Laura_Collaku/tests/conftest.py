"""Shared reproducible fixtures for Cosmic Discovery."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection,
)

from src.cosmic_discovery.schema import (
    apply_migrations,
)

from src.cosmic_discovery.measurement_registry import (
    initialize_measurement_registry,
)


@pytest.fixture
def scientific_database(tmp_path):
    """Create an independent scientific measurement database."""

    database_path = tmp_path / "scientific_test.db"

    initialize_database(
        database_path=database_path
    )

    apply_migrations(
        database_path,
        target_version="028"
    )

    with get_connection(database_path) as connection:

        entities = [

            (1, "Synthetic Galaxy", "Galaxy"),

            (2, "Synthetic Nebula", "Nebula"),

            (3, "Synthetic Binary", "Binary system"),

            (4, "Synthetic Galaxy Group", "Galaxy group"),

            (5, "Synthetic Star", "Star"),

            (6, "Synthetic Black Hole", "Black hole"),
        ]

        connection.executemany(
            """
            INSERT INTO astronomical_objects (
                object_id,
                canonical_name,
                object_type
            )
            VALUES (?, ?, ?)
            """,
            entities
        )

    initialize_measurement_registry(
        database_path
    )

    return database_path
