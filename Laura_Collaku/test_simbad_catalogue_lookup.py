
from astroquery.simbad import Simbad

simbad = Simbad()
simbad.server = "simbad.harvard.edu"
simbad.ROW_LIMIT = 5

# Retrieve the specific NGC catalogue entry
results = simbad.query_catalog(
    "NGC",
    criteria="id = 'NGC 224'"
)

print("\nSPECIFIC NGC CATALOGUE ENTRY")
print("============================")

if results is None or len(results) == 0:
    print("No matching record found.")
else:
    print(results)

    print("\nMAIN IDENTIFIER:")
    print(results["main_id"])

    print("\nCATALOGUE IDENTIFIER:")
    print(results["catalog_id"])

    print("\nAVAILABLE COLUMNS:")
    print(results.colnames)

