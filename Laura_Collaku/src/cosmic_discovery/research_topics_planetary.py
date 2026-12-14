"""Planetary science, exoplanets and astrobiology research topics."""


PLANETARY_TOPICS = {

    "protoplanetary_disks": (
        "Protoplanetary disk physics",
        "Structure, composition and evolution of gas "
        "and dust disks surrounding young stars.",
        ("planetary_science", "stellar_astrophysics",
         "fluid_dynamics", "astrochemistry"),
        ("protoplanetary disk", "circumstellar disk",
         "disk evolution", "planet forming disk"),
    ),

    "planetesimal_formation": (
        "Planetesimal formation",
        "Growth and concentration of solid material "
        "into gravitationally bound planetary building blocks.",
        ("planetary_science", "fluid_dynamics",
         "classical_mechanics"),
        ("planetesimal formation", "streaming instability",
         "dust coagulation", "pebble concentration"),
    ),

    "planetary_accretion": (
        "Planetary formation and accretion",
        "Growth of planetary bodies through solid "
        "and gaseous material accumulation.",
        ("planetary_science", "classical_mechanics",
         "fluid_dynamics"),
        ("planet formation", "core accretion",
         "pebble accretion", "disk gravitational instability"),
    ),

    "planetary_migration": (
        "Planetary orbital migration",
        "Evolution of planetary orbits through gravitational "
        "interactions with disks and other bodies.",
        ("planetary_science", "classical_mechanics",
         "fluid_dynamics"),
        ("planetary migration", "Type I migration",
         "Type II migration", "disk planet interaction"),
    ),

    "planetary_differentiation": (
        "Planetary differentiation",
        "Separation of planetary materials into "
        "compositionally distinct internal layers.",
        ("planetary_science", "chemistry",
         "thermodynamics"),
        ("planetary differentiation", "core formation",
         "mantle differentiation", "planetary composition"),
    ),

    "planetary_interiors": (
        "Planetary internal structure",
        "Internal composition, pressure, density "
        "and temperature distributions of planetary bodies.",
        ("planetary_science", "thermodynamics",
         "fluid_dynamics", "mathematics"),
        ("planetary interior", "planetary structure",
         "planetary equation of state", "mass radius relation"),
    ),

    "planetary_thermal_evolution": (
        "Planetary thermal evolution",
        "Evolution of internal planetary temperatures "
        "through cooling, heating and energy transport.",
        ("planetary_science", "thermodynamics",
         "nuclear_physics"),
        ("planetary thermal evolution", "internal heat",
         "radiogenic heating", "planetary cooling"),
    ),

    "planetary_atmospheric_structure": (
        "Planetary atmospheric structure",
        "Vertical pressure, temperature and composition "
        "profiles of planetary atmospheres.",
        ("planetary_science", "thermodynamics",
         "fluid_dynamics", "chemistry"),
        ("planetary atmosphere", "atmospheric scale height",
         "temperature pressure profile", "atmospheric structure"),
    ),

    "atmospheric_circulation": (
        "Planetary atmospheric circulation",
        "Large-scale atmospheric motion influenced by "
        "rotation, heating and pressure gradients.",
        ("planetary_science", "fluid_dynamics",
         "thermodynamics", "computational_science"),
        ("atmospheric circulation", "general circulation model",
         "planetary winds", "atmospheric dynamics"),
    ),

    "atmospheric_escape": (
        "Planetary atmospheric escape",
        "Thermal and nonthermal mechanisms through "
        "which atmospheric particles escape into space.",
        ("planetary_science", "plasma_physics",
         "thermodynamics"),
        ("atmospheric escape", "Jeans escape",
         "hydrodynamic escape", "photoevaporation"),
    ),

    "atmospheric_chemistry": (
        "Planetary atmospheric chemistry",
        "Chemical reactions, photochemistry and "
        "molecular abundance evolution in atmospheres.",
        ("planetary_science", "chemistry",
         "astrochemistry"),
        ("atmospheric chemistry", "exoplanet chemistry",
         "photochemical model", "atmospheric composition"),
    ),

    "planetary_climate": (
        "Planetary climate physics",
        "Long-term atmospheric and surface conditions "
        "governed by planetary energy balance and feedback.",
        ("planetary_science", "thermodynamics",
         "radiation_physics", "computational_science"),
        ("planetary climate", "climate model",
         "radiative convective equilibrium",
         "planetary energy balance"),
    ),

    "greenhouse_effect": (
        "Planetary greenhouse effect",
        "Influence of atmospheric radiative absorption "
        "and emission on planetary temperatures.",
        ("planetary_science", "radiation_physics",
         "thermodynamics", "molecular_physics"),
        ("greenhouse effect", "infrared absorption",
         "runaway greenhouse", "greenhouse warming"),
    ),

    "planetary_magnetic_fields": (
        "Planetary magnetic fields",
        "Generation and evolution of planetary magnetic "
        "fields, including internal dynamo processes.",
        ("planetary_science", "electromagnetism",
         "fluid_dynamics", "plasma_physics"),
        ("planetary magnetic field", "planetary dynamo",
         "magnetic dipole", "core dynamo"),
    ),

    "magnetosphere_interactions": (
        "Planetary magnetosphere interactions",
        "Interactions between planetary magnetic "
        "environments, stellar winds and plasma.",
        ("planetary_science", "plasma_physics",
         "electromagnetism"),
        ("planetary magnetosphere", "stellar wind interaction",
         "magnetopause", "planetary aurora"),
    ),

    "planetary_surface_geology": (
        "Planetary surface geology",
        "Surface evolution through geological processes, "
        "volcanism, impacts and material redistribution.",
        ("planetary_science", "chemistry",
         "thermodynamics"),
        ("planetary geology", "planetary volcanism",
         "impact cratering", "planetary tectonics"),
    ),

    "planetary_tidal_heating": (
        "Planetary tidal heating",
        "Conversion of orbital and rotational mechanical "
        "energy into internal heat through tidal dissipation.",
        ("planetary_science", "classical_mechanics",
         "thermodynamics"),
        ("tidal heating", "tidal dissipation",
         "tidal deformation", "satellite tidal heating"),
    ),

    "satellite_formation": (
        "Natural satellite formation",
        "Formation and evolution of natural satellites "
        "through accretion, impacts and capture.",
        ("planetary_science", "classical_mechanics",
         "computational_science"),
        ("moon formation", "satellite formation",
         "giant impact hypothesis", "satellite capture"),
    ),

    "small_body_evolution": (
        "Small planetary body evolution",
        "Physical and orbital evolution of minor bodies "
        "through collisions, heating and gravitational interactions.",
        ("planetary_science", "classical_mechanics",
         "thermodynamics"),
        ("small body evolution", "minor planet evolution",
         "collisional evolution", "small body dynamics"),
    ),

    "exoplanet_transits": (
        "Exoplanet transit photometry",
        "Detection and characterization of exoplanets "
        "through changes in observed stellar brightness.",
        ("planetary_science", "observational_astronomy",
         "optics_photonics", "statistics"),
        ("exoplanet transit", "transit photometry",
         "transit light curve", "limb darkening"),
    ),

    "exoplanet_radial_velocity": (
        "Exoplanet radial velocity measurements",
        "Detection and mass inference of planets through "
        "spectroscopic measurements of host-star motion.",
        ("planetary_science", "observational_astronomy",
         "classical_mechanics", "optics_photonics"),
        ("radial velocity exoplanet", "Doppler spectroscopy",
         "radial velocity curve", "planet mass inference"),
    ),

    "exoplanet_direct_imaging": (
        "Direct imaging of exoplanets",
        "Spatially resolved detection of exoplanets "
        "using high-contrast astronomical imaging.",
        ("planetary_science", "optics_photonics",
         "instrumentation", "observational_astronomy"),
        ("exoplanet direct imaging", "coronagraphy",
         "high contrast imaging", "planet star contrast"),
    ),

    "exoplanet_atmospheric_retrieval": (
        "Exoplanet atmospheric retrieval",
        "Inference of atmospheric properties from "
        "spectroscopic observations and physical models.",
        ("planetary_science", "radiation_physics",
         "statistics", "computational_science"),
        ("atmospheric retrieval", "transmission spectroscopy",
         "exoplanet emission spectrum",
         "Bayesian atmospheric retrieval"),
    ),

    "planetary_habitability": (
        "Planetary habitability",
        "Investigation of environmental conditions "
        "potentially compatible with the development or persistence of life.",
        ("astrobiology", "planetary_science",
         "chemistry", "thermodynamics"),
        ("planetary habitability", "habitable zone",
         "surface liquid water", "planetary habitability models"),
    ),

    "biosignatures": (
        "Astrobiological biosignatures",
        "Potential observable indicators of biological "
        "activity and their possible abiotic explanations.",
        ("astrobiology", "chemistry",
         "planetary_science", "observational_astronomy"),
        ("biosignatures", "atmospheric biosignature",
         "abiotic false positive", "chemical disequilibrium"),
    ),

    "technosignatures": (
        "Astronomical technosignatures",
        "Scientific investigation of potential observable "
        "indicators of extraterrestrial technological activity.",
        ("astrobiology", "observational_astronomy",
         "instrumentation", "statistics"),
        ("technosignatures", "SETI",
         "extraterrestrial technology", "radio technosignature"),
    ),

    "planetary_rings": (
        "Planetary ring systems",
        "Structure, dynamics and evolution of particulate "
        "ring systems surrounding planetary bodies.",
        ("planetary_science", "classical_mechanics",
         "fluid_dynamics"),
        ("planetary rings", "ring dynamics",
         "ring particle interactions", "Roche limit"),
    ),

    "comet_activity": (
        "Cometary activity and evolution",
        "Sublimation, outgassing, dust release and "
        "formation of cometary comae and tails.",
        ("planetary_science", "astrochemistry",
         "thermodynamics", "radiation_physics"),
        ("cometary activity", "comet outgassing",
         "cometary sublimation", "comet dust tail"),
    ),

    "asteroid_composition": (
        "Asteroid composition and mineralogy",
        "Chemical and mineralogical properties of "
        "asteroids and their observational determination.",
        ("planetary_science", "chemistry",
         "optics_photonics", "observational_astronomy"),
        ("asteroid mineralogy", "asteroid composition",
         "asteroid reflectance spectrum", "asteroid taxonomy"),
    ),

    "planetary_system_stability": (
        "Planetary system dynamical stability",
        "Long-term orbital stability, resonances and "
        "gravitational interactions within planetary systems.",
        ("planetary_science", "classical_mechanics",
         "mathematics", "computational_science"),
        ("planetary system stability", "orbital resonance",
         "Hill stability", "planetary scattering"),
    ),

}

