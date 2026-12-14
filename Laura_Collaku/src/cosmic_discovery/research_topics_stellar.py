"""Stellar and compact-object astrophysics research topics."""


STELLAR_TOPICS = {

    "star_formation": (
        "Star formation",
        "Formation of stars through gravitational collapse "
        "and fragmentation of interstellar material.",
        ("stellar_astrophysics", "interstellar_medium",
         "fluid_dynamics"),
        ("star formation", "gravitational collapse",
         "molecular cloud fragmentation", "stellar birth"),
    ),

    "protostellar_accretion": (
        "Protostellar accretion",
        "Accumulation of material onto forming stars "
        "through surrounding envelopes and disks.",
        ("stellar_astrophysics", "fluid_dynamics",
         "interstellar_medium"),
        ("protostellar accretion", "protostellar disk",
         "protostar formation", "protostellar envelope"),
    ),

    "stellar_structure": (
        "Internal stellar structure",
        "Physical organization of stellar interiors "
        "and the equations governing stellar structure.",
        ("stellar_astrophysics", "thermodynamics",
         "fluid_dynamics", "mathematics"),
        ("stellar structure", "stellar interior",
         "stellar structure equations", "stellar modelling"),
    ),

    "stellar_energy_transport": (
        "Stellar energy transport",
        "Transport of energy through stellar interiors "
        "by radiation, convection and conduction.",
        ("stellar_astrophysics", "radiation_physics",
         "thermodynamics", "fluid_dynamics"),
        ("stellar energy transport", "radiative diffusion",
         "stellar convection", "stellar temperature gradient"),
    ),

    "main_sequence_evolution": (
        "Main-sequence stellar evolution",
        "Evolution of stars during sustained "
        "core hydrogen burning.",
        ("stellar_astrophysics", "nuclear_physics"),
        ("main sequence evolution", "core hydrogen burning",
         "main sequence lifetime", "stellar luminosity evolution"),
    ),

    "stellar_evolution_tracks": (
        "Stellar evolutionary tracks",
        "Evolution of stellar physical properties "
        "as functions of time, mass and composition.",
        ("stellar_astrophysics", "computational_science",
         "nuclear_physics"),
        ("stellar evolution tracks", "stellar evolutionary models",
         "stellar isochrones", "stellar evolution simulation"),
    ),

    "hertzsprung_russell_diagram": (
        "Hertzsprung-Russell diagram",
        "Relationships between stellar luminosity, "
        "temperature and evolutionary state.",
        ("stellar_astrophysics", "observational_astronomy"),
        ("Hertzsprung Russell diagram", "HR diagram",
         "colour magnitude diagram", "stellar populations"),
    ),

    "stellar_atmospheres": (
        "Stellar atmosphere physics",
        "Physical structure, composition and radiative "
        "processes in stellar atmospheres.",
        ("stellar_astrophysics", "atomic_physics",
         "radiation_physics", "thermodynamics"),
        ("stellar atmospheres", "stellar atmosphere models",
         "photosphere", "non LTE stellar atmosphere"),
    ),

    "stellar_winds": (
        "Stellar wind physics",
        "Outflows of stellar material driven by radiation, "
        "thermal processes or magnetic mechanisms.",
        ("stellar_astrophysics", "fluid_dynamics",
         "radiation_physics", "plasma_physics"),
        ("stellar winds", "radiatively driven winds",
         "line driven wind", "stellar outflow"),
    ),

    "massive_star_evolution": (
        "Massive stellar evolution",
        "Evolution of high-mass stars through nuclear burning, "
        "mass loss and possible compact-remnant formation.",
        ("stellar_astrophysics", "nuclear_physics",
         "compact_object_astrophysics"),
        ("massive star evolution", "massive stellar models",
         "supergiant evolution", "Wolf Rayet evolution"),
    ),

    "stellar_mass_loss": (
        "Stellar mass loss",
        "Loss of stellar material through winds, "
        "eruptions and interactions with companions.",
        ("stellar_astrophysics", "fluid_dynamics"),
        ("stellar mass loss", "mass loss rate",
         "stellar mass loss history"),
    ),

    "stellar_rotation": (
        "Stellar rotation",
        "Rotation, angular momentum transport "
        "and rotational effects on stellar evolution.",
        ("stellar_astrophysics", "classical_mechanics",
         "fluid_dynamics"),
        ("stellar rotation", "rotational mixing",
         "stellar angular momentum", "differential rotation"),
    ),

    "stellar_oscillations": (
        "Stellar oscillations and asteroseismology",
        "Oscillation modes and the inference of "
        "stellar internal properties from pulsations.",
        ("stellar_astrophysics", "fluid_dynamics",
         "observational_astronomy", "mathematics"),
        ("asteroseismology", "stellar oscillations",
         "stellar pulsations", "stellar oscillation modes"),
    ),

    "binary_stellar_evolution": (
        "Binary stellar evolution",
        "Coupled evolution of stellar companions "
        "through gravitational and material interactions.",
        ("stellar_astrophysics", "classical_mechanics",
         "compact_object_astrophysics"),
        ("binary stellar evolution", "binary interaction",
         "binary population synthesis", "interacting binaries"),
    ),

    "roche_geometry": (
        "Roche geometry",
        "Effective gravitational potentials, Lagrange points "
        "and Roche lobes in rotating binary systems.",
        ("classical_mechanics", "stellar_astrophysics",
         "mathematics"),
        ("Roche lobe", "Roche potential",
         "Lagrange points", "Roche geometry"),
    ),

    "binary_mass_transfer": (
        "Mass transfer in binary systems",
        "Exchange of material between binary components "
        "through winds or Roche-lobe overflow.",
        ("stellar_astrophysics", "fluid_dynamics",
         "compact_object_astrophysics"),
        ("binary mass transfer", "Roche lobe overflow",
         "wind accretion", "mass transfer rate"),
    ),

    "common_envelope_evolution": (
        "Common-envelope evolution",
        "Evolution of binary systems during shared-envelope "
        "phases and associated orbital energy exchange.",
        ("stellar_astrophysics", "fluid_dynamics",
         "classical_mechanics"),
        ("common envelope evolution", "common envelope phase",
         "orbital inspiral", "envelope ejection"),
    ),

    "compact_remnant_formation": (
        "Compact stellar remnant formation",
        "Evolutionary pathways producing white dwarfs, "
        "neutron stars and stellar-mass black holes.",
        ("stellar_astrophysics", "compact_object_astrophysics",
         "nuclear_physics"),
        ("compact remnant formation", "stellar remnant",
         "remnant mass", "compact object progenitor"),
    ),

    "stellar_core_collapse": (
        "Stellar core collapse",
        "Gravitational collapse of stellar cores following "
        "the loss of sufficient pressure support.",
        ("stellar_astrophysics", "nuclear_physics",
         "general_relativity", "compact_object_astrophysics"),
        ("stellar core collapse", "core collapse dynamics",
         "neutrino transport", "gravitational core collapse"),
    ),

    "supernova_explosion_mechanisms": (
        "Supernova explosion mechanisms",
        "Physical processes producing stellar explosions, "
        "including collapse-driven and thermonuclear pathways.",
        ("stellar_astrophysics", "nuclear_physics",
         "fluid_dynamics", "high_energy_astrophysics"),
        ("supernova explosion mechanism", "supernova dynamics",
         "explosion energy", "supernova simulations"),
    ),

    "thermonuclear_supernova_physics": (
        "Thermonuclear supernova physics",
        "Runaway thermonuclear burning and stellar disruption "
        "in thermonuclear supernova progenitors.",
        ("stellar_astrophysics", "nuclear_physics",
         "compact_object_astrophysics"),
        ("thermonuclear supernova", "Type Ia progenitor",
         "nuclear deflagration", "nuclear detonation"),
    ),

    "white_dwarf_structure": (
        "White dwarf structure",
        "Internal structure, composition and cooling "
        "of electron-degenerate stellar remnants.",
        ("compact_object_astrophysics", "quantum_mechanics",
         "statistical_mechanics", "thermodynamics"),
        ("white dwarf structure", "white dwarf cooling",
         "white dwarf mass radius relation",
         "white dwarf crystallization"),
    ),

    "chandrasekhar_limit": (
        "Chandrasekhar mass limit",
        "Limiting mass of idealized cold electron-degenerate "
        "stellar configurations under specified assumptions.",
        ("compact_object_astrophysics", "quantum_mechanics",
         "special_relativity", "statistical_mechanics"),
        ("Chandrasekhar limit", "Chandrasekhar mass",
         "relativistic electron degeneracy"),
    ),

    "neutron_star_structure": (
        "Neutron star structure",
        "Relativistic stellar structure, dense matter "
        "and neutron star mass-radius relationships.",
        ("compact_object_astrophysics", "general_relativity",
         "nuclear_physics", "mathematics"),
        ("neutron star structure",
         "Tolman Oppenheimer Volkoff equation",
         "neutron star mass radius relation",
         "neutron star maximum mass"),
    ),

    "pulsar_magnetospheres": (
        "Pulsar magnetospheres",
        "Electromagnetic fields, plasma dynamics and "
        "radiation processes surrounding rotating neutron stars.",
        ("compact_object_astrophysics", "electromagnetism",
         "plasma_physics", "high_energy_astrophysics"),
        ("pulsar magnetosphere", "pulsar emission",
         "light cylinder", "pulsar spin down"),
    ),

    "magnetar_activity": (
        "Magnetar physics and activity",
        "Extreme magnetic fields, magnetic energy release "
        "and high-energy activity in magnetars.",
        ("compact_object_astrophysics", "electromagnetism",
         "quantum_field_theory", "high_energy_astrophysics"),
        ("magnetar magnetic field", "magnetar burst",
         "magnetar giant flare", "magnetar emission"),
    ),

    "black_hole_formation": (
        "Black-hole formation pathways",
        "Physical mechanisms proposed to produce black holes "
        "through collapse, mergers and other processes.",
        ("compact_object_astrophysics", "general_relativity",
         "stellar_astrophysics", "cosmology"),
        ("black hole formation", "direct collapse",
         "black hole progenitor", "black hole seed"),
    ),

    "accretion_flow_physics": (
        "Astrophysical accretion flow physics",
        "Gravitational accumulation of matter and "
        "associated energy and angular momentum transport.",
        ("high_energy_astrophysics", "fluid_dynamics",
         "plasma_physics"),
        ("accretion flow", "Bondi accretion",
         "Bondi Hoyle accretion", "accretion rate"),
    ),

    "accretion_disk_structure": (
        "Accretion disk structure",
        "Physical structure, temperature profiles and "
        "angular momentum transport in accretion disks.",
        ("high_energy_astrophysics", "fluid_dynamics",
         "plasma_physics", "radiation_physics"),
        ("accretion disk structure", "thin accretion disk",
         "Shakura Sunyaev disk", "advection dominated flow"),
    ),

    "accretion_state_transitions": (
        "Accretion state transitions",
        "Changes in accretion geometry and emission "
        "associated with different observed accretion states.",
        ("high_energy_astrophysics",
         "compact_object_astrophysics", "radiation_physics"),
        ("accretion state transition", "hard spectral state",
         "soft spectral state", "hardness intensity diagram"),
    ),

    "accretion_corona": (
        "Accretion corona physics",
        "Properties and radiative processes of hot plasma "
        "associated with accreting astronomical systems.",
        ("high_energy_astrophysics", "plasma_physics",
         "radiation_physics"),
        ("accretion corona", "hot corona",
         "coronal Comptonization", "X-ray corona"),
    ),

    "relativistic_jet_physics": (
        "Relativistic jet physics",
        "Launching, acceleration, collimation and radiation "
        "of relativistic astrophysical outflows.",
        ("high_energy_astrophysics", "plasma_physics",
         "general_relativity", "special_relativity"),
        ("relativistic jet", "jet launching",
         "Blandford Znajek mechanism",
         "Blandford Payne mechanism"),
    ),

    "eddington_limit": (
        "Eddington luminosity and accretion",
        "Radiative and gravitational force balance under "
        "specified opacity and geometric assumptions.",
        ("high_energy_astrophysics", "radiation_physics",
         "classical_mechanics"),
        ("Eddington luminosity", "Eddington limit",
         "Eddington ratio", "super Eddington accretion"),
    ),

    "compact_binary_mergers": (
        "Compact binary merger physics",
        "Orbital inspiral, merger dynamics and possible "
        "remnants of compact binary systems.",
        ("general_relativity", "compact_object_astrophysics",
         "nuclear_physics", "computational_science"),
        ("compact binary merger", "black hole merger",
         "neutron star merger", "compact binary inspiral"),
    ),

    "black_hole_parameter_inference": (
        "Black-hole mass and spin inference",
        "Observational and model-based methods for "
        "estimating black-hole masses and angular momenta.",
        ("compact_object_astrophysics", "general_relativity",
         "observational_astronomy", "statistics"),
        ("black hole mass measurement", "black hole spin",
         "continuum fitting", "X-ray reflection spectroscopy"),
    ),

}

