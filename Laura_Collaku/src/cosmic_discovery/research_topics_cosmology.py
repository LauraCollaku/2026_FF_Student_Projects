"""Galactic astrophysics and cosmology research topics."""


COSMOLOGY_TOPICS = {

    "galaxy_formation": (
        "Galaxy formation",
        "Formation of galaxies through gravitational "
        "structure growth, gas accretion and stellar formation.",
        ("galactic_astrophysics", "cosmology",
         "stellar_astrophysics"),
        ("galaxy formation", "galaxy formation models",
         "galactic assembly", "baryonic accretion"),
    ),

    "galaxy_evolution": (
        "Galaxy evolution",
        "Evolution of galactic structure, composition "
        "and stellar populations over cosmic time.",
        ("galactic_astrophysics", "cosmology",
         "stellar_astrophysics"),
        ("galaxy evolution", "galactic evolution",
         "galaxy assembly history", "galaxy growth"),
    ),

    "galaxy_morphology": (
        "Galactic morphology",
        "Physical structures and morphological "
        "classification of galaxies.",
        ("galactic_astrophysics", "observational_astronomy"),
        ("galaxy morphology", "Hubble sequence",
         "galactic morphology", "galaxy classification"),
    ),

    "galactic_disk_structure": (
        "Galactic disk structure",
        "Spatial organization, composition and "
        "dynamics of galactic disks.",
        ("galactic_astrophysics", "classical_mechanics"),
        ("galactic disk", "galactic disk structure",
         "disk scale height", "disk scale length"),
    ),

    "spiral_structure": (
        "Galactic spiral structure",
        "Formation and evolution of spiral patterns "
        "in galactic disks through dynamical processes.",
        ("galactic_astrophysics", "classical_mechanics",
         "fluid_dynamics"),
        ("spiral arms", "spiral density waves",
         "swing amplification", "spiral structure"),
    ),

    "galactic_bars": (
        "Galactic bar dynamics",
        "Formation, evolution and dynamical influence "
        "of elongated stellar bar structures.",
        ("galactic_astrophysics", "classical_mechanics",
         "computational_science"),
        ("galactic bar", "bar dynamics",
         "bar instability", "bar driven gas inflow"),
    ),

    "galactic_bulges": (
        "Galactic bulge formation and evolution",
        "Central stellar structures and their "
        "possible dynamical and evolutionary origins.",
        ("galactic_astrophysics", "stellar_astrophysics"),
        ("galactic bulge", "classical bulge",
         "pseudobulge", "bulge formation"),
    ),

    "galactic_stellar_halos": (
        "Galactic stellar halos",
        "Extended stellar populations surrounding "
        "galaxies and their assembly histories.",
        ("galactic_astrophysics", "stellar_astrophysics",
         "cosmology"),
        ("stellar halo", "galactic stellar halo",
         "stellar streams", "accreted stellar populations"),
    ),

    "galactic_rotation_curves": (
        "Galactic rotation curves",
        "Orbital velocity distributions and their "
        "relationship to galactic mass profiles.",
        ("galactic_astrophysics", "classical_mechanics",
         "observational_astronomy"),
        ("galaxy rotation curve", "galactic rotation",
         "circular velocity", "galactic mass distribution"),
    ),

    "dark_matter_halos": (
        "Dark matter halos",
        "Inferred extended dark matter distributions "
        "and their influence on gravitational structure.",
        ("cosmology", "galactic_astrophysics",
         "classical_mechanics"),
        ("dark matter halo", "NFW profile",
         "halo concentration", "dark matter density profile"),
    ),

    "galactic_stellar_populations": (
        "Galactic stellar populations",
        "Distributions of stellar ages, masses, "
        "chemical compositions and evolutionary stages.",
        ("galactic_astrophysics", "stellar_astrophysics",
         "observational_astronomy"),
        ("stellar populations", "stellar population synthesis",
         "initial mass function", "stellar age distribution"),
    ),

    "galactic_star_formation": (
        "Galactic star formation",
        "Star formation across galaxies and its "
        "relationship to gas properties and galactic evolution.",
        ("galactic_astrophysics", "stellar_astrophysics",
         "interstellar_medium"),
        ("galaxy star formation", "star formation rate",
         "Kennicutt Schmidt relation", "galactic star formation"),
    ),

    "galactic_feedback": (
        "Galactic astrophysical feedback",
        "Effects of energy and momentum injection "
        "on galactic gas and subsequent evolution.",
        ("galactic_astrophysics", "high_energy_astrophysics",
         "fluid_dynamics"),
        ("galactic feedback", "stellar feedback",
         "supernova feedback", "AGN feedback"),
    ),

    "galaxy_mergers": (
        "Galaxy interactions and mergers",
        "Gravitational encounters, tidal deformation "
        "and coalescence of galactic systems.",
        ("galactic_astrophysics", "classical_mechanics",
         "computational_science"),
        ("galaxy merger", "galaxy interaction",
         "tidal tails", "galaxy merger simulation"),
    ),

    "galaxy_quenching": (
        "Galactic star formation quenching",
        "Processes that reduce or suppress "
        "star formation within galaxies.",
        ("galactic_astrophysics", "interstellar_medium",
         "cosmology"),
        ("galaxy quenching", "star formation quenching",
         "ram pressure stripping", "galaxy strangulation"),
    ),

    "active_galactic_nuclei": (
        "Active galactic nucleus physics",
        "Accretion-powered galactic nuclei and "
        "their radiation, structure and evolution.",
        ("galactic_astrophysics", "high_energy_astrophysics",
         "compact_object_astrophysics"),
        ("active galactic nucleus", "AGN accretion",
         "AGN unification", "AGN emission"),
    ),

    "supermassive_black_hole_growth": (
        "Supermassive black-hole growth",
        "Formation and growth pathways of massive "
        "black holes through accretion and mergers.",
        ("compact_object_astrophysics", "galactic_astrophysics",
         "cosmology"),
        ("supermassive black hole growth", "black hole seeds",
         "black hole assembly", "black hole mass evolution"),
    ),

    "black_hole_galaxy_coevolution": (
        "Black-hole and galaxy coevolution",
        "Relationships between central black holes "
        "and the physical evolution of their host galaxies.",
        ("galactic_astrophysics", "compact_object_astrophysics",
         "statistics"),
        ("black hole galaxy coevolution", "M sigma relation",
         "black hole host galaxy", "black hole scaling relations"),
    ),

    "galaxy_group_dynamics": (
        "Galaxy group dynamics",
        "Gravitational interactions, mass distributions "
        "and evolution within galaxy groups.",
        ("galactic_astrophysics", "classical_mechanics",
         "cosmology"),
        ("galaxy group dynamics", "Local Group dynamics",
         "galaxy group mass", "group environment"),
    ),

    "galaxy_cluster_physics": (
        "Galaxy cluster physics",
        "Gravitational structure, dark matter and "
        "physical processes within galaxy clusters.",
        ("cosmology", "galactic_astrophysics",
         "classical_mechanics"),
        ("galaxy cluster", "cluster mass",
         "cluster dynamics", "cluster mass profile"),
    ),

    "intracluster_medium": (
        "Intracluster medium physics",
        "Properties and evolution of hot diffuse plasma "
        "within galaxy clusters.",
        ("plasma_physics", "galactic_astrophysics",
         "radiation_physics", "thermodynamics"),
        ("intracluster medium", "intracluster gas",
         "cluster X-ray emission", "cooling flow"),
    ),

    "cosmic_web_formation": (
        "Cosmic web formation",
        "Gravitational development of filaments, "
        "sheets, nodes and voids in the matter distribution.",
        ("cosmology", "classical_mechanics",
         "computational_science"),
        ("cosmic web", "cosmic filaments",
         "large scale structure", "cosmic web formation"),
    ),

    "cosmic_void_physics": (
        "Cosmic void physics",
        "Formation, evolution and statistical properties "
        "of cosmological underdense regions.",
        ("cosmology", "galactic_astrophysics",
         "statistics"),
        ("cosmic void", "void evolution",
         "void density profile", "void cosmology"),
    ),

    "cosmological_principle": (
        "Cosmological principle",
        "Large-scale statistical homogeneity and "
        "isotropy as assumptions in cosmological modelling.",
        ("cosmology", "general_relativity",
         "statistics"),
        ("cosmological principle", "cosmic homogeneity",
         "cosmic isotropy", "large scale homogeneity"),
    ),

    "flrw_cosmology": (
        "FLRW cosmological spacetime",
        "Homogeneous and isotropic spacetime geometry "
        "and its mathematical description.",
        ("cosmology", "general_relativity",
         "mathematics"),
        ("FLRW metric", "Friedmann Lemaitre Robertson Walker",
         "cosmological metric", "cosmic scale factor"),
    ),

    "friedmann_equations": (
        "Friedmann equations",
        "Evolution equations for the cosmic scale "
        "factor in homogeneous isotropic cosmological models.",
        ("cosmology", "general_relativity",
         "mathematics"),
        ("Friedmann equations", "cosmological expansion",
         "Friedmann cosmology", "expansion history"),
    ),

    "cosmic_expansion": (
        "Expansion of the universe",
        "Evolution of cosmological distances and "
        "the observational evidence for cosmic expansion.",
        ("cosmology", "general_relativity",
         "observational_astronomy"),
        ("expansion of the universe", "Hubble constant",
         "Hubble Lemaitre law", "cosmic expansion"),
    ),

    "cosmological_redshift_distances": (
        "Cosmological redshift and distances",
        "Redshift from cosmic expansion and definitions "
        "of distance in expanding spacetime.",
        ("cosmology", "general_relativity",
         "observational_astronomy", "mathematics"),
        ("cosmological redshift", "luminosity distance",
         "angular diameter distance", "comoving distance"),
    ),

    "dark_energy": (
        "Dark energy and accelerated expansion",
        "Observational evidence for cosmic acceleration "
        "and theoretical descriptions of its possible origin.",
        ("cosmology", "general_relativity",
         "quantum_field_theory"),
        ("dark energy", "cosmic acceleration",
         "cosmological constant", "dark energy equation of state"),
    ),

    "lambda_cdm": (
        "Lambda-CDM cosmological model",
        "The standard cosmological framework containing "
        "cold dark matter and a cosmological constant.",
        ("cosmology", "general_relativity",
         "statistics"),
        ("Lambda CDM", "standard cosmological model",
         "cold dark matter cosmology", "cosmological parameters"),
    ),

    "cosmic_inflation": (
        "Cosmic inflation",
        "Proposed early-universe accelerated expansion "
        "and possible mechanisms generating primordial perturbations.",
        ("cosmology", "general_relativity",
         "quantum_field_theory", "particle_physics"),
        ("cosmic inflation", "inflationary cosmology",
         "inflaton field", "primordial perturbations"),
    ),

    "cosmic_microwave_background": (
        "Cosmic microwave background physics",
        "Relic radiation, its thermal spectrum, anisotropies "
        "and implications for cosmological models.",
        ("cosmology", "radiation_physics",
         "observational_astronomy", "statistics"),
        ("cosmic microwave background", "CMB anisotropy",
         "CMB power spectrum", "CMB polarization"),
    ),

    "cosmological_recombination": (
        "Cosmological recombination",
        "Evolution of ionization in the early universe "
        "and the decoupling of radiation from ordinary matter.",
        ("cosmology", "atomic_physics",
         "radiation_physics"),
        ("cosmological recombination", "photon decoupling",
         "last scattering surface", "recombination history"),
    ),

    "cosmic_reionization": (
        "Cosmic reionization",
        "Transformation of intergalactic neutral gas "
        "through ionizing radiation from early cosmic sources.",
        ("cosmology", "galactic_astrophysics",
         "atomic_physics", "radiation_physics"),
        ("cosmic reionization", "epoch of reionization",
         "intergalactic ionization", "21 cm cosmology"),
    ),

    "cosmological_structure_growth": (
        "Cosmological structure growth",
        "Evolution of density perturbations through "
        "gravitational instability and nonlinear dynamics.",
        ("cosmology", "general_relativity",
         "mathematics", "computational_science"),
        ("cosmological structure formation",
         "matter power spectrum",
         "density perturbation growth",
         "cosmological N-body simulation"),
    ),

}

