from astroquery.simbad import Simbad

simbad = Simbad()
simbad.server = "simbad.harvard.edu"

query = """
SELECT
    table_name,
    column_name,
    description,
    datatype
FROM TAP_SCHEMA.columns
WHERE table_name = 'ident'
"""


results = simbad.query_tap(query)

print("\nSIMBAD CAT TABLE SCHEMA")
print("=======================")
print(results)

print("\nAVAILABLE COLUMNS:")
print(results.colnames)

print("\nNUMBER OF COLUMNS:")
print(len(results))
