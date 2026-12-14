"""Chemistry and astrochemistry research topics."""


CHEMISTRY_TOPICS = {

    "chemical_bonding": (
        "Chemical bonding",
        "Electronic interactions responsible for molecular "
        "formation, chemical bonds and molecular stability.",
        ("chemistry", "quantum_mechanics",
         "molecular_physics"),
        ("chemical bonding", "molecular orbitals",
         "bond dissociation energy", "covalent bonding"),
    ),

    "chemical_thermodynamics": (
        "Chemical thermodynamics",
        "Energetic and thermodynamic conditions governing "
        "chemical transformations and equilibrium.",
        ("chemistry", "thermodynamics"),
        ("chemical thermodynamics", "chemical potential",
         "reaction enthalpy", "chemical free energy"),
    ),

    "chemical_equilibrium": (
        "Chemical equilibrium",
        "Equilibrium chemical compositions and their "
        "dependence on physical environmental conditions.",
        ("chemistry", "thermodynamics",
         "statistical_mechanics"),
        ("chemical equilibrium", "equilibrium constant",
         "equilibrium chemistry", "chemical composition"),
    ),

    "chemical_kinetics": (
        "Chemical reaction kinetics",
        "Reaction rates, activation energies and "
        "time-dependent chemical transformations.",
        ("chemistry", "mathematics",
         "statistical_mechanics"),
        ("chemical kinetics", "reaction rate coefficient",
         "activation energy", "Arrhenius equation"),
    ),

    "chemical_reaction_networks": (
        "Astrochemical reaction networks",
        "Coupled chemical reactions governing molecular "
        "abundances in astronomical environments.",
        ("astrochemistry", "chemistry",
         "computational_science", "mathematics"),
        ("astrochemical reaction network",
         "chemical abundance evolution",
         "astrochemical modelling", "chemical rate equations"),
    ),

    "gas_phase_chemistry": (
        "Gas-phase astrochemistry",
        "Chemical reactions between atoms, ions and "
        "molecules in astronomical gases.",
        ("astrochemistry", "chemistry",
         "interstellar_medium"),
        ("gas phase chemistry", "interstellar gas chemistry",
         "gas phase reactions"),
    ),

    "ion_molecule_reactions": (
        "Ion-molecule reactions",
        "Chemical reactions involving ions and neutral "
        "molecules in astrophysical environments.",
        ("astrochemistry", "chemistry",
         "molecular_physics"),
        ("ion molecule reactions", "ion neutral chemistry",
         "interstellar ion chemistry"),
    ),

    "photochemistry": (
        "Astrophysical photochemistry",
        "Chemical transformations initiated or influenced "
        "by the absorption of electromagnetic radiation.",
        ("chemistry", "astrochemistry",
         "radiation_physics"),
        ("photochemistry", "photoinduced reactions",
         "ultraviolet chemistry", "photochemical reactions"),
    ),

    "photodissociation": (
        "Molecular photodissociation",
        "Breakup of molecules following photon absorption "
        "and its influence on chemical abundances.",
        ("astrochemistry", "molecular_physics",
         "radiation_physics"),
        ("photodissociation", "molecular dissociation",
         "photodissociation rate", "UV molecular destruction"),
    ),

    "photodissociation_regions": (
        "Photodissociation regions",
        "Regions where far-ultraviolet radiation strongly "
        "influences the thermal and chemical state of gas.",
        ("astrochemistry", "interstellar_medium",
         "radiation_physics"),
        ("photodissociation region", "PDR chemistry",
         "photon dominated region", "ultraviolet irradiation"),
    ),

    "cosmic_ray_chemistry": (
        "Cosmic-ray-driven chemistry",
        "Chemical and ionization processes initiated "
        "by energetic cosmic particles.",
        ("astrochemistry", "astroparticle_physics",
         "interstellar_medium"),
        ("cosmic ray ionization", "cosmic ray chemistry",
         "cosmic ray ionization rate"),
    ),

    "molecular_hydrogen_formation": (
        "Molecular hydrogen formation",
        "Formation and destruction of molecular hydrogen, "
        "including reactions on interstellar dust surfaces.",
        ("astrochemistry", "molecular_physics",
         "interstellar_medium"),
        ("molecular hydrogen formation", "H2 formation",
         "hydrogen grain surface reactions"),
    ),

    "carbon_monoxide_chemistry": (
        "Carbon monoxide astrochemistry",
        "Formation, destruction and abundance of carbon "
        "monoxide and its use as a molecular gas tracer.",
        ("astrochemistry", "interstellar_medium",
         "molecular_physics"),
        ("carbon monoxide chemistry", "CO abundance",
         "CO photodissociation", "molecular gas tracer"),
    ),

    "interstellar_molecules": (
        "Interstellar molecular species",
        "Molecular species detected in astronomical "
        "environments and their chemical significance.",
        ("astrochemistry", "molecular_physics",
         "observational_astronomy"),
        ("interstellar molecules", "molecular inventory",
         "astronomical molecular detection"),
    ),

    "complex_organic_molecules": (
        "Complex organic molecules in space",
        "Formation, destruction and detection of complex "
        "carbon-bearing molecules in astronomical environments.",
        ("astrochemistry", "chemistry",
         "molecular_physics"),
        ("complex organic molecules", "interstellar organics",
         "organic astrochemistry", "molecular complexity"),
    ),

    "polycyclic_aromatic_hydrocarbons": (
        "Polycyclic aromatic hydrocarbons",
        "Properties and astronomical infrared signatures "
        "associated with aromatic carbonaceous molecules.",
        ("astrochemistry", "molecular_physics",
         "radiation_physics"),
        ("polycyclic aromatic hydrocarbons",
         "PAH emission", "aromatic infrared bands"),
    ),

    "interstellar_dust": (
        "Interstellar dust composition",
        "Composition, structure and physical properties "
        "of solid particles in the interstellar medium.",
        ("astrochemistry", "interstellar_medium",
         "chemistry", "optics_photonics"),
        ("interstellar dust", "silicate dust",
         "carbonaceous dust", "dust grain composition"),
    ),

    "dust_grain_formation": (
        "Astrophysical dust grain formation",
        "Nucleation, condensation and growth of solid "
        "particles in astronomical environments.",
        ("astrochemistry", "chemistry",
         "thermodynamics", "stellar_astrophysics"),
        ("dust formation", "grain growth",
         "dust nucleation", "dust condensation"),
    ),

    "grain_surface_chemistry": (
        "Dust grain surface chemistry",
        "Chemical reactions involving species adsorbed "
        "onto astronomical dust grain surfaces.",
        ("astrochemistry", "chemistry",
         "interstellar_medium"),
        ("grain surface chemistry", "surface reactions",
         "dust grain adsorption", "surface diffusion"),
    ),

    "interstellar_ices": (
        "Interstellar molecular ices",
        "Formation, composition and processing of "
        "molecular ice mantles on astronomical dust grains.",
        ("astrochemistry", "molecular_physics",
         "interstellar_medium"),
        ("interstellar ice", "ice mantle chemistry",
         "water ice", "ice absorption bands"),
    ),

    "molecular_freezeout_desorption": (
        "Molecular freeze-out and desorption",
        "Transfer of chemical species between gas and "
        "solid phases through adsorption and desorption.",
        ("astrochemistry", "chemistry",
         "thermodynamics"),
        ("molecular freeze out", "thermal desorption",
         "photodesorption", "molecular adsorption"),
    ),

    "elemental_abundances": (
        "Astrophysical elemental abundances",
        "Relative elemental compositions and their "
        "interpretation in astronomical environments.",
        ("chemistry", "stellar_astrophysics",
         "observational_astronomy"),
        ("elemental abundances", "chemical abundances",
         "abundance ratios", "abundance determination"),
    ),

    "metallicity": (
        "Astrophysical metallicity",
        "Abundance of elements heavier than helium "
        "and its influence on astrophysical properties.",
        ("stellar_astrophysics", "galactic_astrophysics",
         "chemistry"),
        ("stellar metallicity", "metal abundance",
         "metallicity distribution", "metallicity evolution"),
    ),

    "chemical_enrichment": (
        "Cosmic chemical enrichment",
        "Redistribution and accumulation of elements "
        "produced by stellar and other nuclear processes.",
        ("galactic_astrophysics", "stellar_astrophysics",
         "chemistry", "nuclear_physics"),
        ("chemical enrichment", "galactic chemical evolution",
         "metal enrichment", "chemical evolution models"),
    ),

    "prebiotic_chemistry": (
        "Astrophysical prebiotic chemistry",
        "Investigation of chemical processes and molecular "
        "precursors potentially relevant to the origin of life.",
        ("astrobiology", "astrochemistry",
         "chemistry", "planetary_science"),
        ("prebiotic chemistry", "prebiotic molecules",
         "astrobiological chemistry", "amino acid precursors"),
    ),

}

