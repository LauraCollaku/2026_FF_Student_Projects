
from src.cosmic_discovery.archives.simbad import create_simbad_client


simbad = create_simbad_client()

query = """
SELECT
    basic.main_id,
    basic.otype,
    alltypes.otypes
FROM basic
JOIN alltypes
    ON basic.oid = alltypes.oidref
WHERE basic.main_id = 'M 31'
"""

results = simbad.query_tap(query)

print("\nANDROMEDA — OBJECT CLASSIFICATIONS")
print("==================================")

print(results)

print("\nCOLUMN NAMES:")
print(results.colnames)

print("\nNUMBER OF RECORDS:")
print(len(results))
