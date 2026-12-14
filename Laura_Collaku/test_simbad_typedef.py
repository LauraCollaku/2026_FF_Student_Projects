
from src.cosmic_discovery.archives.simbad import (
    query_classification_dictionary
)


results = query_classification_dictionary()

print("\nSIMBAD CLASSIFICATION SUMMARY")
print("==============================")

print("Total classifications:", len(results))

candidates = results[
    results["is_candidate"] == 1
]

non_candidates = results[
    results["is_candidate"] == 0
]

print("Candidate classifications:", len(candidates))
print("Non-candidate classifications:", len(non_candidates))

print("\nBLACK HOLE CLASSIFICATIONS:")

for row in results:
    if row["otype"] in ("BH", "BH?"):
        print("Code:", row["otype"])
        print("Description:", row["description"])
        print("Candidate:", row["is_candidate"])
        print("Hierarchy:", row["path"])
        print()

