
"""Persistent astronomical discovery and rarity mechanics."""

import sqlite3

from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .database import get_all_objects

from .rarity_engine import (
    RARITY_VERSION,
    RARITY_COLORS,
    determine_rarity,
    select_weighted_entity,
)


DISCOVERY_VERSION = "1.1.0"

DEFAULT_PROGRESS_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "discovery_progress.sqlite3"
)


@contextmanager
def progress_connection(progress_path):

    path = Path(progress_path).resolve()

    path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(path, timeout=30)) as conn:

        conn.row_factory = sqlite3.Row

        with conn:

            conn.execute("BEGIN IMMEDIATE")

            scientific_table = conn.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                AND name = 'astronomical_objects'
            """).fetchone()

            if scientific_table is not None:
                raise ValueError(
                    "Scientific database cannot be used "
                    "as discovery storage."
                )

            conn.execute("""
                CREATE TABLE IF NOT EXISTS discoveries (
                    object_id INTEGER PRIMARY KEY,
                    discovered_at TEXT NOT NULL,
                    rarity TEXT CHECK(
                        rarity IN (
                            'Rare', 'Epic', 'Mythic', 'Cosmic'
                        )
                    ),
                    rarity_version TEXT
                )
            """)

            columns = {
                row["name"]
                for row in conn.execute(
                    "PRAGMA table_info(discoveries)"
                )
            }

            # Upgrade older discovery databases safely.

            if "rarity" not in columns:

                conn.execute("""
                    ALTER TABLE discoveries
                    ADD COLUMN rarity TEXT CHECK(
                        rarity IN (
                            'Rare', 'Epic', 'Mythic', 'Cosmic'
                        )
                    )
                """)

            if "rarity_version" not in columns:

                conn.execute("""
                    ALTER TABLE discoveries
                    ADD COLUMN rarity_version TEXT
                """)

            yield conn


def initialize_discovery_database(
    progress_path=DEFAULT_PROGRESS_PATH,
):

    with progress_connection(progress_path):
        pass

    return Path(progress_path).resolve()


def load_catalogue(database_path, progress_path):

    catalogue_path = (
        Path(database_path)
        if database_path is not None
        else DEFAULT_PROGRESS_PATH.with_name(
            "cosmic_discovery.db"
        )
    )

    if Path(progress_path).resolve() == catalogue_path.resolve():

        raise ValueError(
            "Discovery storage must be separate "
            "from the scientific database."
        )

    return {
        entity["object_id"]: dict(entity)
        for entity in get_all_objects(
            database_path=database_path
        )
    }


def backfill_rarities(conn, catalogue):

    rows = conn.execute("""
        SELECT object_id, rarity, rarity_version
        FROM discoveries
        WHERE rarity IS NULL
        OR rarity_version IS NULL
    """).fetchall()

    for row in rows:

        if row["rarity"] is not None or (
            row["rarity_version"] is not None
        ):
            raise RuntimeError(
                "Incomplete saved rarity metadata."
            )

        object_id = row["object_id"]

        if object_id not in catalogue:
            raise ValueError(
                f"Discovered object {object_id} "
                "is missing from the catalogue."
            )

        rarity = determine_rarity(catalogue[object_id])

        conn.execute("""
            UPDATE discoveries
            SET rarity = ?, rarity_version = ?
            WHERE object_id = ?
        """, (
            rarity,
            RARITY_VERSION,
            object_id,
        ))

    return len(rows)


def upgrade_discovery_progress(
    database_path=None,
    *,
    progress_path=DEFAULT_PROGRESS_PATH,
):
    """Assign rarities to discoveries saved before version 1.1."""

    catalogue = load_catalogue(
        database_path,
        progress_path,
    )

    with progress_connection(progress_path) as conn:

        return backfill_rarities(conn, catalogue)


def get_discoveries(
    progress_path=DEFAULT_PROGRESS_PATH,
):

    with progress_connection(progress_path) as conn:

        rows = conn.execute("""
            SELECT object_id, discovered_at,
                   rarity, rarity_version
            FROM discoveries
            ORDER BY discovered_at, object_id
        """).fetchall()

        return [
            {
                **dict(row),
                "rarity_color": RARITY_COLORS.get(
                    row["rarity"]
                ),
            }
            for row in rows
        ]


def discover_next(
    database_path=None,
    *,
    progress_path=DEFAULT_PROGRESS_PATH,
    rng=None,
):

    catalogue = load_catalogue(
        database_path,
        progress_path,
    )

    with progress_connection(progress_path) as conn:

        backfill_rarities(conn, catalogue)

        discovered_ids = {
            row[0]
            for row in conn.execute(
                "SELECT object_id FROM discoveries"
            )
        }

        available = [
            entity
            for object_id, entity in catalogue.items()
            if object_id not in discovered_ids
        ]

        if not available:
            return None

        selection = select_weighted_entity(
            available,
            rng=rng,
        )

        entity = selection["entity"]
        rarity = selection["rarity"]

        discovered_at = datetime.now(
            timezone.utc
        ).isoformat()

        conn.execute("""
            INSERT INTO discoveries (
                object_id,
                discovered_at,
                rarity,
                rarity_version
            )
            VALUES (?, ?, ?, ?)
        """, (
            entity["object_id"],
            discovered_at,
            rarity,
            RARITY_VERSION,
        ))

        return {
            "discovery_version": DISCOVERY_VERSION,
            "entity": entity,
            "discovered_at": discovered_at,
            "rarity": rarity,
            "rarity_version": RARITY_VERSION,
            "rarity_color": RARITY_COLORS[rarity],
        }
