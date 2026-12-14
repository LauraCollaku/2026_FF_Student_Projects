
from src.cosmic_discovery.archives.simbad import query_object


identifier = "NGC 224"

results = query_object(identifier)

print("\nSIMBAD OBJECT RETRIEVAL")
print("=======================")

if results is None or len(results) == 0:
    print("No matching astronomical object found.")

else:
    for row in results:
        for column in results.colnames:
            print(f"{column}: {row[column]}")

    print("\nNUMBER OF RECORDS:")
    print(len(results))
