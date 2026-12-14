"""Scientific research mappings for planetary and substellar entities."""

from .research_mapping_catalogue import include


PLANETARY_MAPPINGS = {

    "Substellar object": (

        include(
            "equations_of_state",
            "Substellar interiors require physical "
            "models of matter under different conditions."
        ),

        include(
            "thermal_equilibrium",
            "Thermal conditions influence substellar "
            "structure and observable properties."
        ),

        include(
            "hydrostatic_equilibrium",
            "Hydrostatic equilibrium provides a baseline "
            "for modelling quasi-static substellar bodies."
        ),

    ),

    "Brown dwarf": (

        include(
            "electron_degeneracy",
            "Partial electron degeneracy can influence "
            "brown-dwarf internal structure."
        ),

        include(
            "stellar_atmospheres",
            "Atmosphere models help interpret "
            "brown-dwarf emission spectra."
        ),

        include(
            "molecular_spectroscopy",
            "Molecular absorption features constrain "
            "brown-dwarf atmospheric properties."
        ),

        include(
            "nuclear_fusion",
            "Limited deuterium burning and the absence "
            "of sustained ordinary hydrogen burning "
            "are relevant to brown-dwarf physics."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer connects atmospheric "
            "conditions with observed spectra."
        ),

        include(
            "thermal_radiation_laws",
            "Thermal radiation provides information "
            "about brown-dwarf effective temperatures."
        ),

    ),

    "Planetary body": (

        include(
            "planetary_accretion",
            "Accretion models provide context "
            "for planetary-body formation."
        ),

        include(
            "planetary_interiors",
            "Internal composition and structure "
            "determine planetary physical properties."
        ),

        include(
            "planetary_thermal_evolution",
            "Heating and cooling processes influence "
            "the long-term evolution of planetary bodies."
        ),

        include(
            "elemental_abundances",
            "Chemical composition constrains "
            "planetary origins and evolution."
        ),

    ),

    "Planet": (

        include(
            "orbital_dynamics",
            "Orbital dynamics describes the motion "
            "of gravitationally bound planets."
        ),

        include(
            "planetary_differentiation",
            "Differentiation provides a framework "
            "for investigating internal planetary layers."
        ),

        include(
            "planetary_atmospheric_structure",
            "Atmospheric models are relevant "
            "where a planet retains an atmosphere."
        ),

        include(
            "planetary_magnetic_fields",
            "Magnetic-field generation is a possible "
            "consequence of planetary interior dynamics."
        ),

        include(
            "planetary_migration",
            "Orbital migration may influence "
            "planetary formation and evolution."
        ),

        include(
            "planetary_climate",
            "Climate models help investigate planets "
            "with suitable atmospheric conditions."
        ),

    ),

    "Terrestrial planet": (

        include(
            "planetary_surface_geology",
            "Geological processes determine "
            "rocky planetary surface evolution."
        ),

        include(
            "planetary_differentiation",
            "Rocky planets may develop metallic cores "
            "and compositionally distinct mantles."
        ),

        include(
            "planetary_habitability",
            "Habitability models investigate "
            "potentially suitable environmental conditions."
        ),

        include(
            "greenhouse_effect",
            "Atmospheric greenhouse processes may "
            "influence rocky planetary temperatures."
        ),

    ),

    "Giant planet": (

        include(
            "equations_of_state",
            "High-pressure equations of state "
            "are essential to giant-planet interior models."
        ),

        include(
            "hydrostatic_equilibrium",
            "Hydrostatic models constrain "
            "giant-planet internal pressure distributions."
        ),

        include(
            "atmospheric_circulation",
            "Atmospheric dynamics influences "
            "giant-planet weather and thermal structure."
        ),

        include(
            "thermal_convection",
            "Convection can transport energy "
            "within giant planetary interiors."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer is required to "
            "interpret giant-planet atmospheric spectra."
        ),

    ),

    "Gas giant": (

        include(
            "ideal_gas_physics",
            "Ideal-gas models provide a baseline for "
            "appropriate low-density atmospheric regions."
        ),

        include(
            "planetary_accretion",
            "Gas accretion is central to "
            "major giant-planet formation models."
        ),

        include(
            "molecular_hydrogen_formation",
            "Molecular hydrogen chemistry provides "
            "context for hydrogen-rich environments."
        ),

    ),

    "Ice giant": (

        include(
            "chemical_equilibrium",
            "Chemical equilibrium models can constrain "
            "composition under planetary interior conditions."
        ),

        include(
            "planetary_interiors",
            "Ice-giant interior models investigate "
            "volatile-rich material under extreme pressure."
        ),

    ),

    "Exoplanet": (

        include(
            "exoplanet_transits",
            "Transit photometry is a major possible "
            "method of exoplanet detection and characterization."
        ),

        include(
            "exoplanet_radial_velocity",
            "Radial velocity measurements can constrain "
            "planetary orbital parameters and masses."
        ),

        include(
            "exoplanet_direct_imaging",
            "Direct imaging is relevant to suitable "
            "planetary systems and observing conditions."
        ),

        include(
            "exoplanet_atmospheric_retrieval",
            "Spectroscopic retrieval methods can constrain "
            "exoplanet atmospheric properties where data exist."
        ),

        include(
            "survey_selection_effects",
            "Detection biases affect the observed "
            "exoplanet population."
        ),

        include(
            "bayesian_inference",
            "Statistical inference can constrain "
            "exoplanet properties and associated uncertainties."
        ),

    ),

    "Hot Jupiter": (

        include(
            "atmospheric_escape",
            "Strong stellar irradiation may "
            "drive atmospheric mass loss."
        ),

        include(
            "atmospheric_circulation",
            "Large irradiation contrasts influence "
            "atmospheric energy transport."
        ),

        include(
            "tidal_interactions",
            "Close stellar orbits can produce "
            "significant tidal interactions."
        ),

        include(
            "photochemistry",
            "Stellar radiation can influence "
            "atmospheric chemical reactions."
        ),

        include(
            "planetary_migration",
            "Migration is relevant to proposed "
            "formation pathways for close-orbiting giants."
        ),

    ),

    "Super-Earth": (

        include(
            "planetary_interiors",
            "Interior models investigate possible "
            "rocky, volatile-rich or mixed compositions."
        ),

        include(
            "scientific_inverse_problems",
            "Mass and radius measurements may not "
            "uniquely determine planetary composition."
        ),

    ),

    "Mini-Neptune": (

        include(
            "atmospheric_escape",
            "Atmospheric mass loss may influence "
            "the evolution of volatile-rich envelopes."
        ),

        include(
            "planetary_interiors",
            "Interior and envelope models constrain "
            "possible mini-Neptune compositions."
        ),

        include(
            "exoplanet_atmospheric_retrieval",
            "Atmospheric spectra may help distinguish "
            "alternative planetary compositions."
        ),

    ),

    "Circumbinary planet": (

        include(
            "many_body_dynamics",
            "Circumbinary orbits involve gravitational "
            "interactions with multiple stellar components."
        ),

        include(
            "planetary_system_stability",
            "Dynamical stability constrains "
            "possible circumbinary planetary orbits."
        ),

    ),

    "Rogue planet": (

        include(
            "many_body_dynamics",
            "Dynamical interactions are relevant "
            "to possible planetary ejection mechanisms."
        ),

        include(
            "planetary_thermal_evolution",
            "Internal heat can be important for "
            "isolated planetary thermal evolution."
        ),

        include(
            "gravitational_lensing",
            "Microlensing provides a possible method "
            "for detecting isolated planetary-mass objects."
        ),

    ),

    "Dwarf planet": (

        include(
            "hydrostatic_equilibrium",
            "Approximate hydrostatic equilibrium is "
            "relevant to dwarf-planet classification."
        ),

        include(
            "orbital_dynamics",
            "Orbital properties help characterize "
            "dwarf planets within the Solar System."
        ),

        include(
            "planetary_surface_geology",
            "Surface composition and geological processes "
            "constrain dwarf-planet evolution."
        ),

    ),

    "Natural satellite": (

        include(
            "satellite_formation",
            "Accretion, impacts and capture are "
            "possible satellite formation pathways."
        ),

        include(
            "orbital_dynamics",
            "Orbital dynamics describes "
            "satellite motion around a host body."
        ),

        include(
            "tidal_interactions",
            "Tidal forces influence "
            "satellite rotation and orbital evolution."
        ),

        include(
            "planetary_tidal_heating",
            "Tidal dissipation can contribute "
            "to satellite internal heating."
        ),

    ),

    "Moon": (

        include(
            "planetary_surface_geology",
            "Surface geology is relevant "
            "to the evolution of solid moons."
        ),

        include(
            "planetary_interiors",
            "Internal structure models can investigate "
            "possible differentiated layers and oceans."
        ),

    ),

    "Exomoon": (

        include(
            "planetary_system_stability",
            "Dynamical stability constrains "
            "extrasolar satellite configurations."
        ),

        include(
            "astronomical_photometry",
            "Precision photometry may reveal "
            "potential satellite transit signatures."
        ),

        include(
            "statistical_model_selection",
            "Competing explanations of possible "
            "exomoon signals require careful comparison."
        ),

    ),

    "Small Solar System body": (

        include(
            "small_body_evolution",
            "Collisions, heating and gravitational "
            "interactions influence small-body evolution."
        ),

        include(
            "orbital_dynamics",
            "Orbital elements characterize "
            "small-body trajectories."
        ),

    ),

    "Asteroid": (

        include(
            "asteroid_composition",
            "Mineralogical composition constrains "
            "asteroid formation and physical history."
        ),

        include(
            "astronomical_spectroscopy",
            "Reflectance spectroscopy can constrain "
            "asteroid surface composition."
        ),

    ),

    "Comet": (

        include(
            "comet_activity",
            "Sublimation and outgassing drive "
            "many observable cometary phenomena."
        ),

        include(
            "interstellar_ices",
            "Molecular ice physics provides context "
            "for investigating cometary volatile materials."
        ),

        include(
            "photodissociation",
            "Solar radiation can dissociate "
            "molecules released into cometary comae."
        ),

        include(
            "radiation_physics_placeholder",
            "Temporary marker."
        ),

    ),

    "Meteoroid": (

        include(
            "small_body_evolution",
            "Fragmentation and collisions contribute "
            "to meteoroid formation and evolution."
        ),

        include(
            "orbital_dynamics",
            "Orbital motion provides context "
            "for meteoroid trajectories."
        ),

    ),

    "Trans-Neptunian object": (

        include(
            "orbital_dynamics",
            "Orbital properties define "
            "trans-Neptunian populations."
        ),

        include(
            "planetary_system_stability",
            "Long-term dynamics constrains "
            "the evolution of distant Solar System bodies."
        ),

    ),

    "Near-Earth asteroid": (

        include(
            "many_body_dynamics",
            "Planetary gravitational perturbations "
            "can influence near-Earth asteroid trajectories."
        ),

        include(
            "uncertainty_propagation",
            "Orbital uncertainty must be accounted for "
            "when predicting future trajectories."
        ),

    ),

    "Interstellar object": (

        include(
            "orbital_dynamics",
            "Trajectory analysis helps investigate "
            "whether an object is gravitationally unbound."
        ),

        include(
            "statistical_model_selection",
            "Alternative explanations of observed "
            "interstellar-object properties require evaluation."
        ),

        include(
            "astronomical_spectroscopy",
            "Spectroscopy can constrain "
            "interstellar-object material composition."
        ),

    ),

    "Planetary system": (

        include(
            "protoplanetary_disks",
            "Protoplanetary disks provide "
            "a major context for planetary-system formation."
        ),

        include(
            "planetesimal_formation",
            "Planetesimals contribute to "
            "planetary building-block formation."
        ),

        include(
            "planetary_accretion",
            "Accretion models explain possible "
            "planetary growth pathways."
        ),

        include(
            "planetary_system_stability",
            "Long-term orbital stability is fundamental "
            "to planetary-system evolution."
        ),

        include(
            "planetary_migration",
            "Migration can reshape "
            "planetary-system architectures."
        ),

    ),

}


# Replace the conceptual marker with an existing topic.

PLANETARY_MAPPINGS["Comet"] = tuple(
    include(
        "dust_extinction_reddening",
        "Dust optical properties contribute to "
        "the interpretation of cometary observations."
    )
    if rule[0] == "radiation_physics_placeholder"
    else rule
    for rule in PLANETARY_MAPPINGS["Comet"]
)

