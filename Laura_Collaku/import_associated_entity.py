
"""Import an associated astronomical entity by SIMBAD OID."""

from pprint import pprint

from src.cosmic_discovery.ingestion.importer import (
    import_simbad_object_by_oid
)

from src.cosmic_discovery.database import get_connection


def main():

    simbad_oid = 3754378

    result = import_simbad_object_by_oid(
        simbad_oid
    )

    if result is None:

        print("Astronomical entity not found.")
        return

    print("\nIMPORT RESULT")
    print("=" * 70)

    pprint(result)

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT *
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (result["object_id"],)
        ).fetchone()

        print("\nSTORED ASTRONOMICAL ENTITY")
        print("=" * 70)

        pprint(dict(row))

        print("\nDATABASE RECORD COUNTS")
        print("=" * 70)

        for table in (
            "astronomical_objects",
            "simbad_objects",
            "simbad_astrometry",
            "simbad_identifiers",
            "simbad_associated_classifications",
            "simbad_classification_provenance",
            "simbad_hierarchical_links"
        ):

            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count}")

        print("\nDATABASE INTEGRITY")
        print("=" * 70)

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        print("Integrity:", integrity)
        print("Foreign key violations:", len(violations))


if __name__ == "__main__":

    main()
