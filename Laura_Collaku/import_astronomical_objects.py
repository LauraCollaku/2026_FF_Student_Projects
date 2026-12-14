
"""Import real astronomical entities into Cosmic Discovery."""

import json

from src.cosmic_discovery.ingestion.importer import (
    import_simbad_object
)


def main():

    identifiers = (
        "M 31",
        "NGC 224",
        "M 42",
        "Cygnus X-1",
        "INVALID_OBJECT_123456789"
    )

    for identifier in identifiers:

        print("\n" + "=" * 60)
        print("REQUESTED OBJECT:", identifier)
        print("=" * 60)

        result = import_simbad_object(identifier)

        if result is None:
            print("Object not found.")
            continue

        print(json.dumps(result, indent=4))

        if result["created"]:
            print("NEW ASTRONOMICAL ENTITY IMPORTED.")
        else:
            print("EXISTING ASTRONOMICAL ENTITY UPDATED.")


if __name__ == "__main__":
    main()
