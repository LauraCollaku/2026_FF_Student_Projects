"""Scientific classification-to-research-topic mapping catalogue."""

RESEARCH_MAPPING_VERSION = "1.0.0"


def include(topic_key, rationale, inherited=True):
    """Define an inclusive scientific research mapping."""

    return (
        topic_key,
        "include",
        int(inherited),
        rationale,
    )


def exclude(topic_key, rationale, inherited=True):
    """Define an exclusion from scientific research inheritance."""

    return (
        topic_key,
        "exclude",
        int(inherited),
        rationale,
    )


FUNDAMENTAL_MAPPINGS = {

    "Astronomical entity": (

        include(
            "uncertainty_propagation",
            "Scientific measurements require appropriate "
            "assessment and propagation of uncertainties."
        ),

        include(
            "observational_systematics",
            "Observational evidence may contain instrumental "
            "and methodological systematic effects."
        ),

        include(
            "scientific_reproducibility",
            "Scientific analyses should document their "
            "methods, data and assumptions."
        ),

        include(
            "statistical_model_selection",
            "Competing scientific interpretations may require "
            "comparison using appropriate statistical methods."
        ),

        include(
            "dimensional_analysis",
            "Physical models require dimensionally "
            "consistent quantities and equations."
        ),

    ),

    "Astronomical object": (

        include(
            "conservation_laws",
            "Conservation principles provide a foundation "
            "for describing physical astronomical objects."
        ),

    ),

    "Astronomical system": (

        include(
            "many_body_dynamics",
            "Interactions between physical components "
            "may determine the evolution of a system."
        ),

        include(
            "newtonian_gravitation",
            "Newtonian gravity provides a classical "
            "baseline for gravitational system dynamics."
        ),

    ),

    "Astronomical structure": (

        include(
            "scientific_inverse_problems",
            "Physical structures may be inferred "
            "from indirect observational measurements."
        ),

    ),

    "Astronomical event": (

        include(
            "time_series_analysis",
            "Temporal measurements can constrain "
            "the development of astronomical events."
        ),

        include(
            "time_domain_observations",
            "Astronomical events require appropriate "
            "time-dependent observational strategies."
        ),

    ),

    "Astrophysical phenomenon": (

        include(
            "conservation_laws",
            "Physical processes must be examined "
            "within applicable conservation principles."
        ),

    ),

}


STELLAR_MAPPINGS = {

    "Stellar object": (

        include(
            "stellar_evolution_tracks",
            "Evolutionary models provide context for "
            "stellar formation, evolution and remnants."
        ),

        include(
            "hertzsprung_russell_diagram",
            "Stellar evolutionary populations can be "
            "interpreted using luminosity and temperature."
        ),

    ),

    "Star": (

        include(
            "stellar_structure",
            "Internal stellar structure determines "
            "many observable stellar properties."
        ),

        include(
            "hydrostatic_equilibrium",
            "Hydrostatic equilibrium provides a baseline "
            "model for quasi-static stellar interiors."
        ),

        include(
            "equations_of_state",
            "Stellar material requires appropriate "
            "relationships between thermodynamic quantities."
        ),

        include(
            "stellar_energy_transport",
            "Internal energy transport influences "
            "stellar structure and evolution."
        ),

        include(
            "nuclear_fusion",
            "Nuclear fusion is fundamental to "
            "the evolutionary history of ordinary stars."
        ),

        include(
            "stellar_atmospheres",
            "Stellar spectra and observable radiation "
            "depend on atmospheric physical conditions."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer connects stellar "
            "physical conditions with observed radiation."
        ),

        include(
            "blackbody_radiation",
            "Blackbody radiation provides a reference "
            "model for stellar thermal emission."
        ),

        include(
            "thermal_radiation_laws",
            "Thermal radiation relationships connect "
            "stellar temperature and radiative output."
        ),

        include(
            "spectral_line_formation",
            "Stellar spectra contain information "
            "about atmospheric material."
        ),

        include(
            "spectral_diagnostics",
            "Spectral measurements can constrain stellar "
            "temperatures, densities and compositions."
        ),

        include(
            "stellar_rotation",
            "Rotation can influence stellar structure "
            "and evolutionary processes."
        ),

        include(
            "elemental_abundances",
            "Elemental compositions constrain "
            "stellar properties and evolutionary history."
        ),

        include(
            "metallicity",
            "Chemical composition influences "
            "stellar structure and evolution."
        ),

        include(
            "star_formation",
            "Stellar formation provides physical "
            "context for the origin of stars."
        ),

    ),

    "Protostar": (

        include(
            "star_formation",
            "Protostars represent an early "
            "stage of stellar formation."
        ),

        include(
            "protostellar_accretion",
            "Accretion is a central process "
            "in protostellar mass growth."
        ),

        include(
            "jeans_instability",
            "Gravitational instability provides a "
            "foundation for studying cloud collapse."
        ),

        include(
            "protoplanetary_disks",
            "Circumstellar disks are relevant "
            "possible environments of forming stars."
        ),

    ),

    "Main-sequence star": (

        include(
            "main_sequence_evolution",
            "Main-sequence evolution is characterized "
            "by sustained core hydrogen burning."
        ),

        include(
            "proton_proton_chain",
            "The proton-proton chain is an important "
            "hydrogen-burning mechanism."
        ),

        include(
            "cno_cycle",
            "The CNO cycle provides an alternative "
            "hydrogen-burning pathway whose importance "
            "depends on stellar conditions."
        ),

        include(
            "quantum_tunnelling",
            "Quantum tunnelling enables nuclear "
            "reactions at stellar interior temperatures."
        ),

        include(
            "nuclear_reaction_kinetics",
            "Nuclear reaction rates govern "
            "stellar energy generation."
        ),

    ),

    "Red dwarf": (

        include(
            "thermal_convection",
            "Convection is important in the internal "
            "energy transport of low-mass stars."
        ),

        include(
            "magnetic_dynamos",
            "Magnetic dynamos provide a framework "
            "for investigating stellar magnetic activity."
        ),

    ),

    "Giant star": (

        include(
            "stellar_mass_loss",
            "Mass loss can influence the "
            "evolution of giant stars."
        ),

        include(
            "triple_alpha_process",
            "Helium burning is relevant to possible "
            "evolutionary stages of giant stars."
        ),

    ),

    "Red giant": (

        include(
            "stellar_oscillations",
            "Asteroseismology can constrain the "
            "internal structure of red giants."
        ),

        include(
            "thermal_convection",
            "Extended convective envelopes are "
            "important in red-giant physics."
        ),

    ),

    "Supergiant star": (

        include(
            "massive_star_evolution",
            "Massive-star evolutionary models provide "
            "important context for supergiant populations."
        ),

        include(
            "stellar_winds",
            "Stellar winds can substantially influence "
            "supergiant mass loss and evolution."
        ),

        include(
            "stellar_mass_loss",
            "Mass loss affects the future "
            "evolution of supergiant stars."
        ),

        include(
            "advanced_stellar_burning",
            "Advanced burning stages are relevant "
            "to possible massive-star evolutionary pathways."
        ),

        include(
            "compact_remnant_formation",
            "Compact-remnant formation is relevant "
            "to possible endpoints of massive-star evolution."
        ),

    ),

    "Blue supergiant": (

        include(
            "stellar_winds",
            "Radiatively driven winds are relevant "
            "to the study of hot luminous stars."
        ),

        include(
            "atomic_ionization",
            "Ionization processes influence "
            "hot stellar atmospheres and spectra."
        ),

        include(
            "cno_cycle",
            "The CNO cycle provides important context "
            "for hydrogen burning in massive-star evolution."
        ),

    ),

    "Red supergiant": (

        include(
            "dust_grain_formation",
            "Cool circumstellar outflows may provide "
            "conditions suitable for dust formation."
        ),

        include(
            "thermal_convection",
            "Convection influences extended "
            "stellar envelopes."
        ),

    ),

    "Wolf-Rayet star": (

        include(
            "stellar_winds",
            "Strong stellar winds are fundamental "
            "to Wolf-Rayet spectral properties."
        ),

        include(
            "massive_star_evolution",
            "Wolf-Rayet populations provide evidence "
            "about evolved massive-star pathways."
        ),

        include(
            "spectral_line_broadening",
            "Broad spectral features constrain "
            "Wolf-Rayet wind properties."
        ),

    ),

    "Stellar remnant": (

        include(
            "compact_remnant_formation",
            "Stellar remnants require investigation "
            "of their evolutionary origins."
        ),

    ),

}


COMPACT_OBJECT_MAPPINGS = {

    "Compact object": (

        include(
            "equations_of_state",
            "Equations of state are relevant when comparing "
            "material compact objects and their physical "
            "environments."
        ),

        include(
            "spacetime_geometry",
            "Relativistic spacetime geometry provides "
            "a framework for studying compact objects."
        ),

        include(
            "gravitational_redshift",
            "Gravitational frequency shifts are relevant "
            "to radiation propagating through gravitational fields."
        ),

    ),

    "White dwarf": (

        include(
            "electron_degeneracy",
            "Electron degeneracy pressure provides "
            "the principal support of ordinary white dwarfs."
        ),

        include(
            "quantum_statistics",
            "Quantum statistics governs the behaviour "
            "of degenerate electrons."
        ),

        include(
            "pauli_exclusion",
            "The exclusion principle underlies "
            "electron degeneracy."
        ),

        include(
            "white_dwarf_structure",
            "White-dwarf structure and cooling "
            "determine remnant evolution."
        ),

        include(
            "chandrasekhar_limit",
            "The Chandrasekhar limit constrains "
            "idealized electron-degenerate configurations."
        ),

        include(
            "thermal_conduction",
            "Thermal conduction contributes "
            "to white-dwarf energy transport."
        ),

        include(
            "compact_remnant_formation",
            "White dwarfs originate through "
            "stellar evolutionary pathways."
        ),

    ),

    "Neutron star": (

        include(
            "neutron_degeneracy",
            "Quantum degeneracy contributes "
            "to dense neutron-rich matter physics."
        ),

        include(
            "dense_nuclear_matter",
            "Strong interactions and dense matter properties "
            "are essential to neutron-star structure."
        ),

        include(
            "neutron_star_structure",
            "Relativistic structure equations constrain "
            "neutron-star masses and radii."
        ),

        include(
            "general_relativity_placeholder",
            "Temporary marker replaced below."
        ),

        include(
            "stellar_core_collapse",
            "Core collapse is an important "
            "neutron-star formation pathway."
        ),

        include(
            "neutrino_physics",
            "Neutrino processes influence compact-remnant "
            "formation and thermal evolution."
        ),

    ),

    "Pulsar": (

        include(
            "pulsar_magnetospheres",
            "Rotating magnetospheres are central "
            "to pulsar emission."
        ),

        include(
            "pulsar_timing",
            "Pulse arrival times constrain "
            "rotational and orbital properties."
        ),

        include(
            "curvature_radiation",
            "Curvature radiation is relevant to "
            "models of pulsar emission."
        ),

        include(
            "charged_particle_motion",
            "Charged particles interact with "
            "pulsar electromagnetic fields."
        ),

    ),

    "Magnetar": (

        include(
            "magnetar_activity",
            "Extreme magnetic fields influence "
            "magnetar radiation and activity."
        ),

        include(
            "magnetic_reconnection",
            "Magnetic energy release is relevant "
            "to models of magnetar activity."
        ),

        include(
            "quantum_electrodynamics",
            "Strong-field quantum electrodynamics is "
            "relevant to extreme magnetic environments."
        ),

    ),

    "Black hole": (

        exclude(
            "equations_of_state",
            "Material equations of state must not be "
            "inherited as descriptions of black-hole "
            "interior matter or pressure support."
        ),

        include(
            "einstein_field_equations",
            "General relativity provides the classical "
            "foundation for black-hole spacetime."
        ),

        include(
            "event_horizons",
            "Event horizons are fundamental "
            "to black-hole causal structure."
        ),

        include(
            "schwarzschild_spacetime",
            "The Schwarzschild solution provides "
            "the idealized nonrotating black-hole model."
        ),

        include(
            "kerr_spacetime",
            "The Kerr solution describes idealized "
            "rotating black holes."
        ),

        include(
            "relativistic_geodesics",
            "Particle and photon trajectories probe "
            "curved black-hole spacetime."
        ),

        include(
            "relativistic_stable_orbits",
            "Orbital stability is important "
            "near black holes."
        ),

        include(
            "frame_dragging",
            "Rotating black-hole models exhibit "
            "relativistic frame-dragging effects."
        ),

        include(
            "black_hole_formation",
            "Black-hole formation requires investigation "
            "of possible evolutionary pathways."
        ),

        include(
            "black_hole_parameter_inference",
            "Mass and spin are central parameters "
            "in astrophysical black-hole modelling."
        ),

        include(
            "black_hole_thermodynamics",
            "Black-hole thermodynamics connects "
            "gravitation with statistical and quantum theory."
        ),

        include(
            "quantum_fields_curved_spacetime",
            "Semiclassical quantum theory provides "
            "a framework for studying horizon-related effects."
        ),

    ),

    "Stellar-mass black hole": (

        include(
            "stellar_core_collapse",
            "Stellar collapse is an important "
            "possible formation pathway."
        ),

        include(
            "compact_remnant_formation",
            "Stellar evolutionary models provide "
            "context for compact-remnant origins."
        ),

        include(
            "massive_star_evolution",
            "Massive-star evolution is relevant "
            "to possible stellar-mass black-hole progenitors."
        ),

    ),

    "Intermediate-mass black hole": (

        include(
            "compact_binary_mergers",
            "Hierarchical mergers are among proposed "
            "intermediate-mass black-hole growth pathways."
        ),

    ),

    "Supermassive black hole": (

        include(
            "supermassive_black_hole_growth",
            "Growth mechanisms are central to explaining "
            "supermassive black-hole populations."
        ),

        include(
            "black_hole_galaxy_coevolution",
            "Central black holes may be physically "
            "connected to host-galaxy evolution."
        ),

    ),

    "Primordial black hole": (

        include(
            "cosmological_structure_growth",
            "Early-universe density perturbations "
            "are relevant to hypothetical formation models."
        ),

        include(
            "dark_matter_candidates",
            "Particle dark matter provides a comparative "
            "context for primordial black-hole hypotheses.",
            inherited=False
        ),

    ),

}


BINARY_SYSTEM_MAPPINGS = {

    "Stellar system": (

        include(
            "newtonian_gravitation",
            "Gravitational interactions organize "
            "stellar systems."
        ),

        include(
            "stellar_evolution_tracks",
            "Component evolution contributes "
            "to the development of stellar systems."
        ),

    ),

    "Binary stellar system": (

        include(
            "orbital_dynamics",
            "Orbital dynamics describes "
            "gravitationally interacting components."
        ),

        include(
            "two_body_problem",
            "The two-body problem provides "
            "a baseline model of binary motion."
        ),

        include(
            "binary_stellar_evolution",
            "Binary components can influence "
            "one another's evolutionary histories."
        ),

        include(
            "tidal_interactions",
            "Tidal forces can influence "
            "binary rotation and orbital evolution."
        ),

        include(
            "roche_geometry",
            "Roche geometry constrains possible "
            "material interactions between components."
        ),

        include(
            "radial_velocity_measurements",
            "Radial velocities can constrain "
            "binary orbital parameters."
        ),

    ),

    "X-ray binary": (

        include(
            "binary_mass_transfer",
            "Mass transfer supplies material "
            "to the compact accretor."
        ),

        include(
            "accretion_flow_physics",
            "Accretion processes power "
            "the emission of X-ray binaries."
        ),

        include(
            "accretion_disk_structure",
            "Disk models provide a framework "
            "for investigating possible accretion geometries."
        ),

        include(
            "accretion_state_transitions",
            "Spectral-state models help investigate "
            "variability in accreting binary populations."
        ),

        include(
            "accretion_corona",
            "Hot plasma corona models can explain "
            "important aspects of accretion-powered spectra."
        ),

        include(
            "magnetohydrodynamics",
            "Conducting fluid dynamics provides "
            "a framework for magnetized accretion flows."
        ),

        include(
            "magnetorotational_instability",
            "Magnetorotational instability is a major "
            "mechanism investigated in disk transport."
        ),

        include(
            "inverse_compton_scattering",
            "Compton upscattering is relevant "
            "to high-energy accretion emission models."
        ),

        include(
            "eddington_limit",
            "The Eddington luminosity provides "
            "a reference scale for accretion luminosity."
        ),

        include(
            "spectral_energy_distribution",
            "Broadband spectra constrain "
            "accretion and emission models."
        ),

        include(
            "relativistic_jet_physics",
            "Jet models are relevant to possible "
            "outflows from accreting compact objects."
        ),

        include(
            "time_series_analysis",
            "Temporal variability constrains "
            "accretion processes."
        ),

        include(
            "xray_detectors",
            "X-ray detector response affects "
            "the interpretation of observed spectra."
        ),

        include(
            "bayesian_inference",
            "Probabilistic inference can constrain "
            "accretion and binary model parameters."
        ),

    ),

    "High-mass X-ray binary": (

        include(
            "massive_star_evolution",
            "The high-mass donor requires investigation "
            "of massive stellar evolutionary pathways."
        ),

        include(
            "stellar_winds",
            "Stellar winds may contribute "
            "to mass transfer in these systems."
        ),

        include(
            "stellar_mass_loss",
            "Donor mass loss can influence "
            "accretion and binary evolution."
        ),

        include(
            "common_envelope_evolution",
            "Common-envelope models provide context "
            "for possible binary evolutionary pathways."
        ),

        include(
            "compact_remnant_formation",
            "Remnant formation is relevant "
            "to the system's evolutionary history."
        ),

    ),

    "Low-mass X-ray binary": (

        include(
            "common_envelope_evolution",
            "Common-envelope evolution is relevant "
            "to possible formation pathways."
        ),

    ),

    "Cataclysmic variable system": (

        include(
            "binary_mass_transfer",
            "Material is transferred "
            "toward a white-dwarf accretor."
        ),

        include(
            "accretion_flow_physics",
            "Accretion powers important "
            "observable properties of these systems."
        ),

        include(
            "accretion_disk_structure",
            "Accretion disks are relevant "
            "where the magnetic configuration permits them."
        ),

        include(
            "white_dwarf_structure",
            "White-dwarf properties influence "
            "the accreting system."
        ),

    ),

    "Eclipsing binary": (

        include(
            "astronomical_photometry",
            "Photometric eclipse measurements "
            "constrain binary geometry."
        ),

        include(
            "time_series_analysis",
            "Periodic eclipses can constrain "
            "binary orbital periods."
        ),

    ),

    "Spectroscopic binary": (

        include(
            "astronomical_spectroscopy",
            "Spectroscopic measurements reveal "
            "orbital signatures of binary components."
        ),

    ),

    "Contact binary": (

        include(
            "binary_mass_transfer",
            "Material interactions are relevant "
            "to contact-binary evolution."
        ),

        include(
            "fluid_conservation_equations",
            "Fluid dynamics describes possible "
            "material circulation and interactions."
        ),

    ),

}


# Replace the temporary conceptual marker with the
# corresponding existing catalogue topic.

COMPACT_OBJECT_MAPPINGS["Neutron star"] = tuple(
    include(
        "einstein_field_equations",
        "General relativity provides the framework "
        "for relativistic neutron-star structure."
    )
    if rule[0] == "general_relativity_placeholder"
    else rule
    for rule in COMPACT_OBJECT_MAPPINGS["Neutron star"]
)


RESEARCH_MAPPING_GROUPS = {

    "fundamental": FUNDAMENTAL_MAPPINGS,

    "stellar": STELLAR_MAPPINGS,

    "compact_objects": COMPACT_OBJECT_MAPPINGS,

    "binary_systems": BINARY_SYSTEM_MAPPINGS,

}

