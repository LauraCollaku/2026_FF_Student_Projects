
from src.cosmic_discovery.archives.simbad import query_galaxies

# Retrieve 10 galaxies from SIMBAD
galaxies = query_galaxies(limit=10)

# Display the returned data
print("\nSIMBAD QUERY RESULTS")
print("====================")

print(galaxies)

# Display column information
print("\nCOLUMN NAMES:")
print(galaxies.colnames)

# Display the number of retrieved objects
print("\nNUMBER OF GALAXIES:")
print(len(galaxies))
