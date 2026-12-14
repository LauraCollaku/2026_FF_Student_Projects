
"""Initialize and inspect scientific relationship types."""

from src.cosmic_discovery.relationships import (
    initialize_relationship_types,
    get_all_relationship_types
)


def main():

    created = initialize_relationship_types()

    relationships = get_all_relationship_types()

    print("\nSCIENTIFIC RELATIONSHIP REGISTRY")
    print("=" * 75)

    print("New relationship types:", created)
    print("Total relationship types:", len(relationships))

    print()

    for row in relationships:

        print(
            f"{row['name']:<28}"
            f"{row['inverse_name']:<28}"
            f"Symmetric: {row['is_symmetric']}"
        )


if __name__ == "__main__":
    main()
