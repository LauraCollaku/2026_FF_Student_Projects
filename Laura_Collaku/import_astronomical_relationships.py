
"""Import real SIMBAD hierarchical relationships."""

from pprint import pprint

from src.cosmic_discovery.ingestion.relationship_importer import (
    import_simbad_relationships
)


OBJECTS = {
    "Andromeda Galaxy": 1575544,
    "Orion Nebula": 810146,
    "Cygnus X-1": 2905066
}

LIMIT = 100


def main():

    totals = {
        "retrieved_count": 0,
        "normalized_count": 0,
        "inserted_count": 0,
        "existing_count": 0
    }

    for name, oid in OBJECTS.items():

        print("\n" + "=" * 70)
        print("ASTRONOMICAL ENTITY:", name)
        print("SIMBAD OID:", oid)
        print("=" * 70)

        for direction in ("parent", "child"):

            print("\nDIRECTION:", direction)

            result = import_simbad_relationships(
                simbad_oid=oid,
                direction=direction,
                limit=LIMIT
            )

            pprint(result)

            for key in totals:

                totals[key] += result[key]

            if result["retrieved_count"] == LIMIT:

                print(
                    "Query limit reached. "
                    "Additional archive records may exist."
                )

    print("\n" + "=" * 70)
    print("TOTAL RELATIONSHIP IMPORT STATISTICS")
    print("=" * 70)

    pprint(totals)


if __name__ == "__main__":

    main()
