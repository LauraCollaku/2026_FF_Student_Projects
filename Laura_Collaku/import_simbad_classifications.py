
"""Import the SIMBAD classification dictionary."""

from src.cosmic_discovery.archives.simbad import (
    query_classification_dictionary
)

from src.cosmic_discovery.archives.simbad_storage import (
    store_classification_dictionary
)

from src.cosmic_discovery.database import get_connection


def main():

    print("Retrieving SIMBAD classification dictionary...")

    records = query_classification_dictionary()

    print(f"Retrieved {len(records)} classification records.")

    print("\nStoring classifications in SQLite...")

    imported_count = store_classification_dictionary(records)

    print(f"Successfully processed {imported_count} records.")

    with get_connection() as connection:

        summary = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(is_candidate) AS candidates,
                SUM(
                    CASE WHEN is_candidate = 0
                    THEN 1 ELSE 0 END
                ) AS non_candidates
            FROM simbad_object_types
            """
        ).fetchone()

        print("\nLOCAL DATABASE SUMMARY")
        print("======================")
        print("Total classifications:", summary["total"])
        print("Candidate types:", summary["candidates"])
        print("Non-candidate types:", summary["non_candidates"])

        black_holes = connection.execute(
            """
            SELECT otype, description, is_candidate, path
            FROM simbad_object_types
            WHERE otype IN ('BH', 'BH?')
            ORDER BY otype
            """
        ).fetchall()

        print("\nSTORED BLACK HOLE CLASSIFICATIONS")
        print("=================================")

        for row in black_holes:
            print(dict(row))


if __name__ == "__main__":
    main()
