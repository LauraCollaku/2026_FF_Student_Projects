
"""SIMBAD astronomical archive connector using Astroquery and ADQL."""

from astroquery.simbad import Simbad


DEFAULT_SIMBAD_SERVER = "simbad.harvard.edu"


def create_simbad_client(server=DEFAULT_SIMBAD_SERVER):
    """
    Create a SIMBAD client configured for the selected mirror.

    Parameters
    ----------
    server : str
        SIMBAD mirror hostname.

    Returns
    -------
    Simbad
        Configured SIMBAD client.
    """

    if not isinstance(server, str) or not server.strip():
        raise ValueError("SIMBAD server must be a non-empty string.")

    simbad = Simbad()
    simbad.server = server.strip()

    return simbad


def query_galaxies(limit=10, server=DEFAULT_SIMBAD_SERVER):
    """
    Retrieve galaxies from SIMBAD using a custom ADQL query.

    Parameters
    ----------
    limit : int
        Maximum number of galaxies to retrieve.

    server : str
        SIMBAD mirror hostname.

    Returns
    -------
    astropy.table.Table
        Retrieved astronomical records.
    """

    if (
        isinstance(limit, bool)
        or not isinstance(limit, int)
        or limit <= 0
    ):
        raise ValueError("Limit must be a positive integer.")

    simbad = create_simbad_client(server)

    query = f"""
        SELECT TOP {limit}
            main_id,
            ra,
            dec,
            otype
        FROM basic
        WHERE otype = 'G'
    """

    results = simbad.query_tap(query, maxrec=limit)

    return results


def query_object(
    identifier,
    server=DEFAULT_SIMBAD_SERVER
):
    """
    Retrieve a specific astronomical object from SIMBAD.

    Parameters
    ----------
    identifier : str
        Known astronomical name or catalogue identifier.

    server : str
        SIMBAD mirror hostname.

    Returns
    -------
    astropy.table.Table
        Scientific identity and positional information.
    """

    if (
        not isinstance(identifier, str)
        or not identifier.strip()
    ):
        raise ValueError(
            "Object identifier must be a non-empty string."
        )

    simbad = create_simbad_client(server)

    # Include the astronomical object classification
    simbad.add_votable_fields("otype")

    results = simbad.query_object(identifier.strip())

    return results

def query_classification_dictionary(
    server=DEFAULT_SIMBAD_SERVER
):
    """
    Retrieve SIMBAD's astronomical classification dictionary.

    Returns
    -------
    astropy.table.Table
        Classification codes, scientific descriptions,
        candidate flags and hierarchical paths.
    """

    simbad = create_simbad_client(server)

    query = """
    SELECT
        otype,
        label,
        description,
        comment,
        is_candidate,
        otype_shortname,
        otype_longname,
        path
    FROM otypedef
    """

    return simbad.query_tap(query)

def query_classification_provenance(
    identifier,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve classification origins for a SIMBAD object."""

    if not isinstance(identifier, str) or not identifier.strip():
        raise ValueError(
            "Object identifier must be a non-empty string."
        )

    simbad = create_simbad_client(server)

    identifier = identifier.strip().replace("'", "''")

    query = f"""
    SELECT DISTINCT
        basic.oid,
        basic.main_id,
        basic.otype AS primary_type,
        mesOtype.otype AS reported_type,
        mesOtype.bibcode,
        mesOtype.comments
    FROM basic
    JOIN ident
        ON basic.oid = ident.oidref
    JOIN mesOtype
        ON basic.oid = mesOtype.oidref
    WHERE ident.id = '{identifier}'
    """

    return simbad.query_tap(query)

def query_object_identity(
    identifier,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve an object's identity and astrometric information."""

    if not isinstance(identifier, str) or not identifier.strip():
        raise ValueError(
            "Object identifier must be a non-empty string."
        )

    simbad = create_simbad_client(server)

    identifier = identifier.strip().replace("'", "''")

    query = f"""
    SELECT DISTINCT
        basic.oid,
        basic.main_id,
        basic.otype,
        basic.ra,
        basic.dec,
        basic.coo_err_maj,
        basic.coo_err_min,
        basic.coo_err_angle,
        basic.coo_wavelength,
        basic.coo_bibcode
    FROM basic
    JOIN ident
        ON basic.oid = ident.oidref
    WHERE ident.id = '{identifier}'
    """

    return simbad.query_tap(query)

def query_object_identifiers(
    simbad_oid,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve alternative identifiers for a SIMBAD object."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD object ID must be a positive integer."
        )

    simbad = create_simbad_client(server)

    query = f"""
    SELECT DISTINCT
        ident.id AS identifier
    FROM ident
    WHERE ident.oidref = {simbad_oid}
    """

    return simbad.query_tap(query)

def query_associated_classifications(
    simbad_oid,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve SIMBAD's associated classification codes."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD object ID must be a positive integer."
        )

    simbad = create_simbad_client(server)

    query = f"""
    SELECT
        alltypes.otypes
    FROM alltypes
    WHERE alltypes.oidref = {simbad_oid}
    """

    return simbad.query_tap(query)

def query_provenance_by_oid(
    simbad_oid,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve classification provenance using a SIMBAD object ID."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD object ID must be a positive integer."
        )

    simbad = create_simbad_client(server)

    query = f"""
    SELECT DISTINCT
        mesOtype.oidref AS oid,
        mesOtype.otype AS reported_type,
        mesOtype.bibcode,
        mesOtype.comments
    FROM mesOtype
    WHERE mesOtype.oidref = {simbad_oid}
    """

    return simbad.query_tap(query)

def retrieve_astronomical_record(
    identifier,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve a unified astronomical record from SIMBAD."""

    identity = query_object_identity(
        identifier, server
    )

    if len(identity) == 0:
        return None

    if len(identity) != 1:
        raise ValueError(
            f"Ambiguous astronomical identifier: {identifier}"
        )

    simbad_oid = int(identity[0]["oid"])

    identifiers = query_object_identifiers(
        simbad_oid, server
    )

    classifications = query_associated_classifications(
        simbad_oid, server
    )

    provenance = query_provenance_by_oid(
        simbad_oid, server
    )

    return {
        "requested_identifier": identifier.strip(),
        "source_server": server,
        "simbad_oid": simbad_oid,
        "identity": identity,
        "identifiers": identifiers,
        "classifications": classifications,
        "provenance": provenance
    }

def query_hierarchical_relationships(
    simbad_oid,
    direction="both",
    limit=100,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve archive-reported hierarchical associations."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD OID must be a positive integer."
        )

    if direction not in ("parent", "child", "both"):
        raise ValueError(
            "Direction must be parent, child or both."
        )

    if (
        isinstance(limit, bool)
        or not isinstance(limit, int)
        or limit <= 0
    ):
        raise ValueError(
            "Limit must be a positive integer."
        )

    if direction == "parent":

        condition = f"h.parent = {simbad_oid}"

    elif direction == "child":

        condition = f"h.child = {simbad_oid}"

    else:

        condition = (
            f"(h.parent = {simbad_oid} "
            f"OR h.child = {simbad_oid})"
        )

    simbad = create_simbad_client(server)

    query = f"""
        SELECT TOP {limit}
            h.child AS child_oid,
            c.main_id AS child_name,
            c.otype AS child_type,
            h.parent AS parent_oid,
            p.main_id AS parent_name,
            p.otype AS parent_type,
            h.membership,
            h.link_bibcode

        FROM h_link AS h

        JOIN basic AS c
            ON h.child = c.oid

        JOIN basic AS p
            ON h.parent = p.oid

        WHERE {condition}
    """

    return simbad.query_tap(
        query,
        maxrec=limit
    )

def query_object_identity_by_oid(
    simbad_oid,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve astronomical identity using a SIMBAD OID."""

    if (
        isinstance(simbad_oid, bool)
        or not isinstance(simbad_oid, int)
        or simbad_oid <= 0
    ):
        raise ValueError(
            "SIMBAD OID must be a positive integer."
        )

    simbad = create_simbad_client(server)

    query = f"""
        SELECT
            basic.oid,
            basic.main_id,
            basic.otype,
            basic.ra,
            basic.dec,
            basic.coo_err_maj,
            basic.coo_err_min,
            basic.coo_err_angle,
            basic.coo_wavelength,
            basic.coo_bibcode

        FROM basic

        WHERE basic.oid = {simbad_oid}
    """

    return simbad.query_tap(query)


def retrieve_astronomical_record_by_oid(
    simbad_oid,
    server=DEFAULT_SIMBAD_SERVER
):
    """Retrieve a complete SIMBAD record by archive identity."""

    identity = query_object_identity_by_oid(
        simbad_oid,
        server=server
    )

    if len(identity) == 0:
        return None

    if len(identity) != 1:
        raise ValueError(
            "SIMBAD OID returned multiple identities."
        )

    returned_oid = int(identity[0]["oid"])

    if returned_oid != simbad_oid:
        raise ValueError(
            "Returned SIMBAD identity does not match requested OID."
        )

    identifiers = query_object_identifiers(
        simbad_oid,
        server=server
    )

    classifications = query_associated_classifications(
        simbad_oid,
        server=server
    )

    provenance = query_provenance_by_oid(
        simbad_oid,
        server=server
    )

    return {
        "requested_identifier": str(simbad_oid),
        "source_server": server,
        "simbad_oid": simbad_oid,
        "identity": identity,
        "identifiers": identifiers,
        "classifications": classifications,
        "provenance": provenance
    }
