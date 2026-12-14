
from astroquery.simbad import Simbad


# Connect to the working SIMBAD mirror
simbad = Simbad()
simbad.server = "simbad.harvard.edu"


# ADQL query for Andromeda's alternative identifiers
query = """
SELECT TOP 30
    basic.main_id,
    ident.id
FROM basic
JOIN ident
    ON basic.oid = ident.oidref
WHERE basic.main_id = 'M 31'
"""

# Execute the query
identifiers = simbad.query_tap(query, maxrec=30)


# Display results
print("\nANDROMEDA GALAXY — CROSS-IDENTIFICATIONS")
print("=========================================")

print(identifiers)

print("\nCOLUMN NAMES:")
print(identifiers.colnames)

print("\nNUMBER OF IDENTIFIERS:")
print(len(identifiers))
