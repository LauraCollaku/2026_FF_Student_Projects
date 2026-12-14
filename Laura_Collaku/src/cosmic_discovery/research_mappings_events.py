"""Scientific research mappings for astronomical events and transients."""

from .research_mapping_catalogue import include


EVENT_MAPPINGS = {

    "Astronomical transient": (

        include(
            "time_domain_observations",
            "Transient events require time-dependent "
            "observational strategies."
        ),

        include(
            "time_series_analysis",
            "Temporal measurements constrain "
            "transient evolution and characteristic timescales."
        ),

        include(
            "spectral_energy_distribution",
            "Spectral evolution helps distinguish "
            "possible transient emission mechanisms."
        ),

        include(
            "astronomical_photometry",
            "Photometric observations can constrain "
            "transient brightness evolution."
        ),

        include(
            "survey_selection_effects",
            "Detection thresholds and observing cadence "
            "influence observed transient populations."
        ),

    ),

    "Supernova": (

        include(
            "supernova_explosion_mechanisms",
            "Explosion mechanisms determine the "
            "physical origin of supernova events."
        ),

        include(
            "explosive_nucleosynthesis",
            "Explosive nuclear reactions can produce "
            "new elemental and isotopic abundances."
        ),

        include(
            "shock_wave_physics",
            "Shock propagation influences "
            "ejecta dynamics and observable emission."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer connects evolving "
            "ejecta properties with observed spectra."
        ),

        include(
            "radioactive_heating",
            "Radioactive energy deposition can "
            "contribute to supernova luminosity."
        ),

        include(
            "spectral_line_formation",
            "Spectral features constrain "
            "ejecta composition and physical conditions."
        ),

        include(
            "fluid_instabilities",
            "Hydrodynamic instabilities can influence "
            "mixing and ejecta structure."
        ),

        include(
            "chemical_enrichment",
            "Expelled material contributes "
            "to cosmic chemical evolution."
        ),

    ),

    "Core-collapse supernova": (

        include(
            "stellar_core_collapse",
            "Gravitational core collapse defines "
            "the physical origin of these explosions."
        ),

        include(
            "massive_star_evolution",
            "Massive-star evolution determines "
            "the conditions preceding core collapse."
        ),

        include(
            "advanced_stellar_burning",
            "Advanced nuclear burning contributes "
            "to the formation of evolved stellar cores."
        ),

        include(
            "electron_capture",
            "Electron capture influences "
            "the composition and pressure of collapsing matter."
        ),

        include(
            "nuclear_photodisintegration",
            "Nuclear photodisintegration can absorb "
            "energy during core-collapse evolution."
        ),

        include(
            "neutrino_physics",
            "Neutrino emission and transport are "
            "central to core-collapse physics."
        ),

        include(
            "dense_nuclear_matter",
            "Dense matter properties influence "
            "core collapse and compact-remnant formation."
        ),

        include(
            "compact_remnant_formation",
            "Compact remnants are possible "
            "outcomes of core collapse."
        ),

        include(
            "multi_messenger_astronomy",
            "Electromagnetic, neutrino and gravitational-wave "
            "observations can provide complementary evidence."
        ),

    ),

    "Thermonuclear supernova": (

        include(
            "thermonuclear_supernova_physics",
            "Runaway nuclear burning defines "
            "thermonuclear explosion mechanisms."
        ),

        include(
            "nuclear_reaction_kinetics",
            "Nuclear reaction rates influence "
            "explosion energetics and composition."
        ),

        include(
            "nuclear_reaction_networks",
            "Reaction networks model "
            "time-dependent nuclear abundance evolution."
        ),

        include(
            "nuclear_statistical_equilibrium",
            "Nuclear statistical equilibrium can "
            "describe sufficiently hot burning material."
        ),

        include(
            "radioactive_decay",
            "Radioactive nuclei can influence "
            "the evolution of observable emission."
        ),

    ),

    "Type Ia supernova": (

        include(
            "thermonuclear_supernova_physics",
            "Thermonuclear white-dwarf explosion models "
            "provide the established interpretive framework."
        ),

        include(
            "white_dwarf_structure",
            "White-dwarf properties constrain "
            "possible progenitor configurations."
        ),

        include(
            "chandrasekhar_limit",
            "The Chandrasekhar limit provides context "
            "for some, but not all, progenitor models."
        ),

        include(
            "binary_stellar_evolution",
            "Binary evolution is relevant "
            "to proposed Type Ia progenitor pathways."
        ),

        include(
            "standard_candles",
            "Standardized Type Ia luminosities "
            "support cosmological distance estimation."
        ),

        include(
            "cosmic_distance_ladder",
            "Type Ia supernova measurements contribute "
            "to calibrated astronomical distance scales."
        ),

    ),

    "Type II supernova": (

        include(
            "stellar_core_collapse",
            "Core collapse provides the principal "
            "physical context for Type II supernovae."
        ),

        include(
            "hydrogen_spectrum",
            "Hydrogen spectral features are "
            "fundamental to Type II classification."
        ),

        include(
            "stellar_mass_loss",
            "Progenitor mass loss may influence "
            "circumstellar interactions and emission."
        ),

    ),

    "Type Ib supernova": (

        include(
            "stellar_core_collapse",
            "Core-collapse models provide context "
            "for stripped-envelope explosions."
        ),

        include(
            "binary_mass_transfer",
            "Binary interactions are a possible "
            "mechanism for progenitor envelope stripping."
        ),

        include(
            "stellar_winds",
            "Stellar winds provide another possible "
            "pathway for removing progenitor envelopes."
        ),

        include(
            "spectral_diagnostics",
            "Helium spectral signatures help "
            "characterize Type Ib explosions."
        ),

    ),

    "Type Ic supernova": (

        include(
            "stellar_core_collapse",
            "Core collapse provides the main "
            "physical framework for Type Ic explosions."
        ),

        include(
            "stellar_mass_loss",
            "Progenitor envelope loss is relevant "
            "to interpreting Type Ic spectra."
        ),

        include(
            "binary_stellar_evolution",
            "Binary evolution may contribute "
            "to strongly stripped progenitor configurations."
        ),

        include(
            "spectral_diagnostics",
            "Spectroscopy constrains hydrogen and helium "
            "features and their physical interpretation."
        ),

    ),

    "Superluminous supernova": (

        include(
            "magnetar_activity",
            "Magnetar energy injection is among "
            "the proposed luminosity mechanisms."
        ),

        include(
            "shock_wave_physics",
            "Interaction between ejecta and surrounding "
            "material may produce substantial radiation."
        ),

        include(
            "statistical_model_selection",
            "Competing superluminous-supernova "
            "energy-source models require comparison."
        ),

    ),

    "Pair-instability supernova": (

        include(
            "pair_production",
            "Electron-positron pair production can "
            "reduce radiation-pressure support."
        ),

        include(
            "equations_of_state",
            "Thermodynamic changes determine "
            "the stability of the stellar interior."
        ),

        include(
            "advanced_stellar_burning",
            "Rapid nuclear burning can drive "
            "pair-instability stellar disruption."
        ),

        include(
            "massive_star_evolution",
            "Massive-star models constrain "
            "possible pair-instability progenitors."
        ),

    ),

    "Nova": (

        include(
            "white_dwarf_structure",
            "White-dwarf properties influence "
            "surface thermonuclear ignition."
        ),

        include(
            "binary_mass_transfer",
            "Material transfer supplies "
            "the accreted nuclear fuel."
        ),

        include(
            "accretion_flow_physics",
            "Accretion determines the accumulation "
            "of material before ignition."
        ),

        include(
            "nuclear_fusion",
            "Runaway nuclear burning produces "
            "the characteristic nova brightening."
        ),

        include(
            "nuclear_reaction_networks",
            "Reaction networks can model "
            "nuclear transformations in nova envelopes."
        ),

    ),

    "Kilonova": (

        include(
            "r_process",
            "Rapid neutron capture is central "
            "to neutron-rich ejecta nucleosynthesis."
        ),

        include(
            "radioactive_heating",
            "Radioactive energy deposition powers "
            "important components of kilonova emission."
        ),

        include(
            "radioactive_decay",
            "Nuclear decay rates influence "
            "the temporal evolution of radioactive heating."
        ),

        include(
            "opacity_optical_depth",
            "Ejecta opacity affects kilonova "
            "spectra and characteristic timescales."
        ),

        include(
            "radiative_transfer",
            "Radiative models connect ejecta composition "
            "with observable kilonova radiation."
        ),

        include(
            "compact_binary_mergers",
            "Compact-object mergers provide "
            "the principal kilonova formation context."
        ),

        include(
            "multi_messenger_astronomy",
            "Combined observations can constrain "
            "merger and ejecta properties."
        ),

    ),

    "Tidal disruption event": (

        include(
            "tidal_interactions",
            "Differential gravitational forces "
            "can disrupt a passing star."
        ),

        include(
            "relativistic_geodesics",
            "Relativistic trajectories may influence "
            "stellar encounters and debris evolution."
        ),

        include(
            "accretion_flow_physics",
            "Returning stellar debris can "
            "supply material to the black hole."
        ),

        include(
            "accretion_disk_structure",
            "Disk formation models investigate "
            "the evolution of disrupted material."
        ),

        include(
            "radiative_transfer",
            "Radiation propagation influences "
            "the interpretation of observed emission."
        ),

        include(
            "relativistic_jet_physics",
            "Relativistic jets are relevant "
            "to some tidal disruption events."
        ),

    ),

    "Compact-object merger": (

        include(
            "compact_binary_mergers",
            "Compact binary dynamics defines "
            "the principal merger investigation."
        ),

        include(
            "gravitational_waves",
            "Accelerated compact binaries generate "
            "gravitational radiation."
        ),

        include(
            "post_newtonian_dynamics",
            "Post-Newtonian methods describe "
            "appropriate inspiral regimes."
        ),

        include(
            "numerical_relativity",
            "Strong-field merger dynamics can require "
            "numerical solutions of Einstein's equations."
        ),

        include(
            "orbital_dynamics",
            "Orbital evolution provides "
            "context for the merger history."
        ),

        include(
            "gravitational_wave_detection",
            "Gravitational-wave measurements can "
            "constrain compact binary properties."
        ),

        include(
            "bayesian_inference",
            "Bayesian parameter estimation can "
            "quantify uncertainties in inferred merger properties."
        ),

        include(
            "multi_messenger_astronomy",
            "Possible counterpart signals can "
            "provide complementary physical constraints."
        ),

    ),

    "Binary black hole merger": (

        include(
            "kerr_spacetime",
            "Kerr geometry provides a framework "
            "for modelling rotating black holes."
        ),

        include(
            "event_horizons",
            "Horizon geometry is fundamental "
            "to black-hole coalescence."
        ),

        include(
            "black_hole_parameter_inference",
            "Gravitational-wave measurements can "
            "constrain black-hole masses and spins."
        ),

        include(
            "general_relativity_placeholder",
            "Temporary marker."
        ),

    ),

    "Binary neutron star merger": (

        include(
            "dense_nuclear_matter",
            "Dense matter properties influence "
            "neutron-star merger dynamics."
        ),

        include(
            "neutron_star_structure",
            "Neutron-star structure affects "
            "tidal interactions and merger signals."
        ),

        include(
            "equations_of_state",
            "Dense matter equations of state "
            "influence possible merger outcomes."
        ),

        include(
            "r_process",
            "Neutron-rich ejecta can support "
            "rapid neutron-capture nucleosynthesis."
        ),

        include(
            "neutrino_physics",
            "Neutrino interactions can influence "
            "ejecta composition and remnant evolution."
        ),

        include(
            "radioactive_heating",
            "Radioactive ejecta may power "
            "an associated kilonova."
        ),

        include(
            "relativistic_jet_physics",
            "Relativistic outflows are possible "
            "outcomes of some neutron-star mergers."
        ),

    ),

    "Neutron star-black hole merger": (

        include(
            "tidal_interactions",
            "Tidal forces can disrupt neutron-star "
            "matter under suitable merger conditions."
        ),

        include(
            "neutron_star_structure",
            "Neutron-star structure influences "
            "the susceptibility to tidal disruption."
        ),

        include(
            "kerr_spacetime",
            "Black-hole spin and geometry "
            "influence merger dynamics."
        ),

        include(
            "r_process",
            "Neutron-rich ejecta may contribute "
            "to nucleosynthesis if matter is expelled."
        ),

        include(
            "accretion_disk_structure",
            "Disrupted material may form "
            "a remnant accretion disk."
        ),

    ),

    "Gamma-ray burst": (

        include(
            "relativistic_jet_physics",
            "Relativistic outflows provide the main "
            "framework for gamma-ray burst emission."
        ),

        include(
            "relativistic_doppler_effect",
            "Relativistic beaming influences "
            "observed burst spectra and intensities."
        ),

        include(
            "synchrotron_radiation",
            "Synchrotron radiation is relevant "
            "to major burst and afterglow models."
        ),

        include(
            "inverse_compton_scattering",
            "Inverse Compton processes may "
            "contribute to high-energy emission."
        ),

        include(
            "shock_wave_physics",
            "Shocks provide important "
            "models of afterglow evolution."
        ),

        include(
            "pair_production",
            "Pair-production opacity constrains "
            "some high-energy emission models."
        ),

        include(
            "gamma_ray_detectors",
            "Instrument response affects "
            "the interpretation of gamma-ray measurements."
        ),

        include(
            "multi_messenger_astronomy",
            "Counterpart observations may help "
            "identify burst progenitors."
        ),

    ),

    "Short gamma-ray burst": (

        include(
            "compact_binary_mergers",
            "Compact-object mergers are important "
            "progenitor pathways for short bursts."
        ),

        include(
            "gravitational_wave_detection",
            "Gravitational-wave observations can "
            "test merger-associated burst interpretations."
        ),

        include(
            "radioactive_heating",
            "Associated neutron-rich ejecta may "
            "produce kilonova emission."
        ),

    ),

    "Long gamma-ray burst": (

        include(
            "massive_star_evolution",
            "Massive-star collapse is an important "
            "progenitor pathway for long bursts."
        ),

        include(
            "stellar_core_collapse",
            "Core collapse can produce "
            "compact central engines and energetic outflows."
        ),

        include(
            "accretion_flow_physics",
            "Accretion is relevant to proposed "
            "central-engine models."
        ),

    ),

    "Fast radio burst": (

        include(
            "plasma_fundamentals",
            "Plasma properties influence "
            "radio-wave generation and propagation."
        ),

        include(
            "magnetar_activity",
            "Magnetars are established sources "
            "of some fast radio bursts."
        ),

        include(
            "electromagnetic_wave_propagation",
            "Propagation through plasma influences "
            "observed burst arrival times and spectra."
        ),

        include(
            "faraday_rotation",
            "Polarization rotation can constrain "
            "magnetized plasma along the line of sight."
        ),

        include(
            "radio_receivers",
            "Radio instrumentation determines "
            "important detection and measurement limits."
        ),

        include(
            "radio_interferometry",
            "Interferometric localization can "
            "help identify burst environments."
        ),

        include(
            "statistical_model_selection",
            "Alternative burst emission mechanisms "
            "require observational and statistical comparison."
        ),

    ),

    "Gravitational-wave event": (

        include(
            "gravitational_waves",
            "Gravitational-wave theory describes "
            "the detected spacetime perturbations."
        ),

        include(
            "gravitational_wave_detection",
            "Detector physics and calibration "
            "are essential to signal interpretation."
        ),

        include(
            "scientific_signal_processing",
            "Signal processing supports "
            "recovery of weak signals from noisy measurements."
        ),

        include(
            "bayesian_inference",
            "Probabilistic methods constrain "
            "source parameters and uncertainties."
        ),

        include(
            "statistical_hypothesis_testing",
            "Detection significance requires "
            "appropriate statistical assessment."
        ),

    ),

    "Stellar flare": (

        include(
            "magnetic_reconnection",
            "Magnetic reconnection provides "
            "a major framework for flare energy release."
        ),

        include(
            "magnetohydrodynamics",
            "Magnetized plasma dynamics "
            "helps describe stellar flare environments."
        ),

        include(
            "particle_acceleration",
            "Magnetic energy release can "
            "accelerate charged particles."
        ),

        include(
            "thermal_conduction",
            "Heat conduction influences "
            "the redistribution of flare energy."
        ),

    ),

    "Solar flare": (

        include(
            "stellar_atmospheres",
            "Solar atmospheric structure provides "
            "the physical context for flare development."
        ),

        include(
            "bremsstrahlung",
            "Energetic electrons can generate "
            "observable X-ray bremsstrahlung."
        ),

        include(
            "astronomical_spectroscopy",
            "Solar spectra can constrain "
            "flare temperatures, densities and plasma motion."
        ),

    ),

    "Coronal mass ejection": (

        include(
            "magnetohydrodynamics",
            "Magnetized plasma dynamics describes "
            "important aspects of coronal ejection evolution."
        ),

        include(
            "magnetic_reconnection",
            "Changes in magnetic connectivity "
            "may contribute to eruptive processes."
        ),

        include(
            "shock_wave_physics",
            "Fast ejecta may drive shocks "
            "through surrounding plasma."
        ),

        include(
            "particle_acceleration",
            "Ejection-associated shocks can "
            "accelerate energetic particles."
        ),

        include(
            "magnetic_flux_freezing",
            "Ideal MHD provides a baseline "
            "for investigating transported magnetic structures."
        ),

    ),

}


EVENT_MAPPINGS["Binary black hole merger"] = tuple(
    include(
        "einstein_field_equations",
        "Einstein's field equations govern classical "
        "strong-field gravitational dynamics."
    )
    if rule[0] == "general_relativity_placeholder"
    else rule
    for rule in EVENT_MAPPINGS["Binary black hole merger"]
)

