"""Database schema migration management."""

import sqlite3
from pathlib import Path

from src.cosmic_discovery.database import (
    DATABASE_PATH,
    get_connection,
)


MIGRATIONS_DIR = Path(__file__).parent / "migrations"


TABLE_RECONSTRUCTION_MIGRATIONS = frozenset({
    "017",
    "018"
})


def get_applied_migrations(database_path=None):
    """Return migration versions already applied."""

    with get_connection(database_path) as connection:

        table = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'schema_migrations'
            """
        ).fetchone()

        if table is None:
            return set()

        rows = connection.execute(
            "SELECT version FROM schema_migrations"
        ).fetchall()

        return {
            row["version"]
            for row in rows
        }


def execute_reconstruction_migration(connection, sql):
    """Execute and validate a table reconstruction atomically."""

    if connection.in_transaction:

        raise RuntimeError(
            "Table reconstruction requires an inactive transaction."
        )

    original_foreign_keys = connection.execute(
        "PRAGMA foreign_keys"
    ).fetchone()[0]

    try:

        connection.execute(
            "PRAGMA foreign_keys = OFF"
        )

        if connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0] != 0:

            raise RuntimeError(
                "Could not disable foreign-key enforcement."
            )

        connection.executescript(
            "BEGIN IMMEDIATE;\n" + sql
        )

        if not connection.in_transaction:

            raise RuntimeError(
                "Reconstruction migration ended its transaction."
            )

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:

            raise sqlite3.IntegrityError(
                "Migration produced foreign-key violations: "
                f"{[tuple(row) for row in violations]}"
            )

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchall()

        integrity_results = [
            row[0] for row in integrity
        ]

        if integrity_results != ["ok"]:

            raise sqlite3.IntegrityError(
                "Migration failed database integrity validation: "
                f"{integrity_results}"
            )

        connection.commit()

    except BaseException:

        if connection.in_transaction:

            connection.rollback()

        raise

    finally:

        connection.execute(
            f"PRAGMA foreign_keys = {original_foreign_keys}"
        )

        restored_foreign_keys = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]

        if restored_foreign_keys != original_foreign_keys:

            raise RuntimeError(
                "Could not restore foreign-key enforcement."
            )


def apply_migrations(database_path=None, *, target_version=None):
    """Apply pending migrations up to an optional target version."""

    if database_path is None:
        database_path = DATABASE_PATH

    migration_files = sorted(
        MIGRATIONS_DIR.glob("*.sql")
    )

    available_versions = {
        migration_file.name.split("_")[0]
        for migration_file in migration_files
    }

    if target_version is not None:

        if (
            not isinstance(target_version, str)
            or target_version not in available_versions
        ):

            raise ValueError(
                "Invalid target migration version."
            )

    applied = get_applied_migrations(database_path)

    if target_version is not None:

        if any(
            version > target_version
            for version in applied
        ):

            raise ValueError(
                "Cannot migrate backwards to an earlier version."
            )

    for migration_file in migration_files:

        version = migration_file.name.split("_")[0]

        if version in applied:
            continue

        if (
            target_version is not None
            and version > target_version
        ):
            break

        sql = migration_file.read_text(
            encoding="utf-8"
        )

        with get_connection(database_path) as connection:

            if version in TABLE_RECONSTRUCTION_MIGRATIONS:

                execute_reconstruction_migration(
                    connection,
                    sql
                )

            else:

                try:

                    connection.executescript(
                        "BEGIN IMMEDIATE;\n"
                        + sql
                        + "\nCOMMIT;"
                    )

                except sqlite3.Error:

                    if connection.in_transaction:
                        connection.rollback()

                    raise

        print(
            f"Applied migration {version}: "
            f"{migration_file.name}"
        )


if __name__ == "__main__":

    apply_migrations()

    print("Database migrations completed.")
