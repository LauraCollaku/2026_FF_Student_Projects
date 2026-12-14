
"""Establish the first evidence-backed astronomical relationship."""

from pprint import pprint

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.relationships import (
    add_object_relationship,
    add_relationship_evidence,
    assess_relationship,
    get_object_relationships,
    get_relationship_evidence,
    get_relationship_assessment_history
)


def main():

    with get_connection() as connection:

        andromeda = connection.execute(
            """
            SELECT object_id
            FROM simbad_objects
            WHERE simbad_oid = ?
            """,
            (1575544,)
        ).fetchone()

        local_group = connection.execute(
            """
            SELECT object_id
            FROM simbad_objects
            WHERE simbad_oid = ?
            """,
            (3754378,)
        ).fetchone()

        archive_link = connection.execute(
            """
            SELECT *
            FROM simbad_hierarchical_links

            WHERE child_oid = ?
                AND parent_oid = ?
                AND membership_probability = 100
                AND link_bibcode = ?
            """,
            (
                1575544,
                3754378,
                "2012AJ....144....4M"
            )
        ).fetchone()

    if andromeda is None or local_group is None:

        raise ValueError(
            "Required astronomical identities are missing."
        )

    if archive_link is None:

        raise ValueError(
            "Required archive association is missing."
        )

    andromeda_id = andromeda["object_id"]
    local_group_id = local_group["object_id"]

    relationship_id = add_object_relationship(
        andromeda_id,
        "member_of",
        local_group_id,
        notes=(
            "Andromeda Galaxy is a major member "
            "of the Local Group of galaxies."
        )
    )

    archive_evidence_id = add_relationship_evidence(
        relationship_id=relationship_id,
        source_name="SIMBAD",
        evidence_description=(
            "SIMBAD h_link reports Andromeda "
            "(OID 1575544) as a member of the "
            "Local Group (OID 3754378), with a "
            "reported membership probability of 100%."
        ),
        evidence_role="supporting",
        source_url="https://simbad.cds.unistra.fr/simbad/",
        bibcode="2012AJ....144....4M"
    )

    publication_evidence_id = add_relationship_evidence(
        relationship_id=relationship_id,
        source_name="McConnachie (2012)",
        evidence_description=(
            "The publication organizes nearby galaxies "
            "into the Andromeda subgroup, Milky Way "
            "subgroup and remaining Local Group galaxies "
            "and their neighbours, supporting the "
            "interpretation of M31 as a Local Group member."
        ),
        evidence_role="supporting",
        source_url=(
            "https://doi.org/10.1088/0004-6256/144/1/4"
        ),
        bibcode="2012AJ....144....4M"
    )

    relationships = get_object_relationships(
        andromeda_id
    )

    relationship = next(
        row for row in relationships
        if row["relationship_id"] == relationship_id
    )

    current_status = relationship["scientific_status"]

    if current_status == "unverified":

        assessment_id = assess_relationship(
            relationship_id=relationship_id,
            new_status="supported",
            assessment_reason=(
                "The archive-reported membership is "
                "consistent with the referenced scientific "
                "publication. The archive report and paper "
                "are linked evidence, not independent studies."
            ),
            assessed_by="Cosmic Discovery AI-assisted curation",
            evidence_ids=[
                archive_evidence_id,
                publication_evidence_id
            ]
        )

        print("Assessment created:", assessment_id)

    else:

        print(
            "Existing assessment preserved:",
            current_status
        )

    print("\nSCIENTIFIC RELATIONSHIPS")
    print("=" * 70)

    pprint(
        get_object_relationships(andromeda_id)
    )

    print("\nSCIENTIFIC EVIDENCE")
    print("=" * 70)

    pprint(
        get_relationship_evidence(relationship_id)
    )

    print("\nASSESSMENT HISTORY")
    print("=" * 70)

    pprint(
        get_relationship_assessment_history(
            relationship_id
        )
    )


if __name__ == "__main__":

    main()
