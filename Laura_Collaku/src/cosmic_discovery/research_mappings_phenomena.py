"""Scientific research mappings for astrophysical phenomena."""

from .research_mapping_catalogue import include


PHENOMENA_MAPPINGS = {

    "Gravitational lensing": (

        include(
            "gravitational_lensing",
            "Gravitational lensing describes the influence "
            "of gravitation on light propagation."
        ),

        include(
            "spacetime_geometry",
            "Spacetime curvature provides the "
            "relativistic foundation of gravitational lensing."
        ),

        include(
            "relativistic_geodesics",
            "Null geodesics describe light trajectories "
            "in curved spacetime."
        ),

        include(
            "scientific_inverse_problems",
            "Lensing observations can constrain "
            "otherwise inaccessible mass distributions."
        ),

        include(
            "dark_matter_halos",
            "Lensing provides a method for investigating "
            "gravitational mass distributions, including dark matter."
        ),

        include(
            "bayesian_inference",
            "Probabilistic methods can constrain "
            "lensing model parameters and uncertainties."
        ),

    ),

    "Strong gravitational lensing": (

        include(
            "astronomical_imaging",
            "Resolved images reveal arcs, rings "
            "and multiple images of background sources."
        ),

        include(
            "cosmological_redshift_distances",
            "Distance relationships influence "
            "gravitational lensing geometry."
        ),

        include(
            "numerical_optimization",
            "Numerical optimization supports "
            "the reconstruction of gravitational lens models."
        ),

        include(
            "astronomical_image_reconstruction",
            "Image reconstruction can recover "
            "information about gravitationally lensed sources."
        ),

        include(
            "statistical_model_selection",
            "Alternative lens mass models "
            "require quantitative comparison."
        ),

    ),

    "Weak gravitational lensing": (

        include(
            "statistics_placeholder",
            "Temporary marker."
        ),

        include(
            "cosmological_structure_growth",
            "Weak lensing statistics constrain "
            "the growth and distribution of cosmic structure."
        ),

        include(
            "point_spread_function",
            "Instrumental image distortions must be "
            "distinguished from weak gravitational shear."
        ),

        include(
            "survey_selection_effects",
            "Survey selection and measurement biases "
            "influence weak-lensing inference."
        ),

        include(
            "covariance_correlation",
            "Correlated measurements are important "
            "in statistical weak-lensing analyses."
        ),

    ),

    "Gravitational microlensing": (

        include(
            "astronomical_photometry",
            "Microlensing is commonly detected through "
            "time-dependent photometric magnification."
        ),

        include(
            "time_series_analysis",
            "Light-curve evolution constrains "
            "microlensing event parameters."
        ),

        include(
            "orbital_dynamics",
            "Relative source and lens motion "
            "influences microlensing observations."
        ),

        include(
            "statistical_regression",
            "Light-curve fitting supports "
            "the estimation of microlensing parameters."
        ),

    ),

    "Einstein ring": (

        include(
            "gravitational_lensing",
            "Einstein rings arise from suitable "
            "gravitational lensing configurations."
        ),

        include(
            "relativistic_geodesics",
            "Light propagation through curved "
            "spacetime determines ring geometry."
        ),

        include(
            "angular_resolution",
            "Angular resolution determines "
            "the ability to resolve ring structure."
        ),

        include(
            "astronomical_image_reconstruction",
            "Image reconstruction can constrain "
            "the lens and background source structures."
        ),

        include(
            "cosmological_redshift_distances",
            "Source and lens distances influence "
            "the characteristic Einstein-ring scale."
        ),

    ),

    "Accretion": (

        include(
            "accretion_flow_physics",
            "Accretion physics describes gravitational "
            "mass accumulation and associated energy release."
        ),

        include(
            "conservation_laws",
            "Mass, energy and angular momentum "
            "conservation constrain accretion flows."
        ),

        include(
            "fluid_conservation_equations",
            "Continuum fluid equations provide "
            "models of accreting material."
        ),

        include(
            "newtonian_gravitation",
            "Newtonian gravity provides a baseline "
            "for accretion in appropriate weak-field regimes."
        ),

        include(
            "shock_wave_physics",
            "Shocks may occur during "
            "the evolution of accreting material."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer can connect "
            "accretion conditions with observable emission."
        ),

    ),

    "Accretion disk": (

        include(
            "accretion_disk_structure",
            "Disk structure determines the "
            "distribution and transport of accreting material."
        ),

        include(
            "accretion_flow_physics",
            "Accretion-flow models investigate "
            "mass accumulation and energy release."
        ),

        include(
            "orbital_dynamics",
            "Orbital motion provides the "
            "dynamical foundation of rotating disks."
        ),

        include(
            "navier_stokes_equations",
            "Viscous fluid equations provide "
            "a framework for modelling momentum transport."
        ),

        include(
            "fluid_turbulence",
            "Turbulence may contribute "
            "to angular momentum redistribution."
        ),

        include(
            "magnetohydrodynamics",
            "Magnetized fluid dynamics can describe "
            "sufficiently conducting accretion disks."
        ),

        include(
            "magnetorotational_instability",
            "Magnetorotational instability is relevant "
            "to angular momentum transport in suitable disks."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer connects disk "
            "temperature and opacity with observed spectra."
        ),

        include(
            "thermal_radiation_laws",
            "Thermal emission provides "
            "constraints on disk temperature distributions."
        ),

        include(
            "spectral_energy_distribution",
            "Broadband radiation can constrain "
            "accretion disk structure and emission mechanisms."
        ),

    ),

    "Astrophysical jet": (

        include(
            "fluid_conservation_equations",
            "Fluid conservation equations constrain "
            "the evolution of collimated outflows."
        ),

        include(
            "magnetohydrodynamics",
            "Magnetic fields can influence "
            "jet launching and collimation."
        ),

        include(
            "shock_wave_physics",
            "Internal and external shocks may "
            "influence jet structure and emission."
        ),

        include(
            "fluid_instabilities",
            "Hydrodynamic instabilities can affect "
            "jet stability and interaction with surrounding matter."
        ),

        include(
            "particle_acceleration",
            "Particle acceleration may occur "
            "within energetic astrophysical outflows."
        ),

        include(
            "astronomical_imaging",
            "Spatially resolved observations "
            "can constrain jet morphology."
        ),

    ),

    "Relativistic jet": (

        include(
            "relativistic_jet_physics",
            "Relativistic jet models investigate "
            "energetic outflow launching and evolution."
        ),

        include(
            "special_relativistic_kinematics",
            "Relativistic motion requires "
            "appropriate spacetime transformations."
        ),

        include(
            "relativistic_energy_momentum",
            "Relativistic energy and momentum "
            "relationships constrain jet energetics."
        ),

        include(
            "relativistic_doppler_effect",
            "Relativistic beaming influences "
            "observed jet brightness and spectra."
        ),

        include(
            "relativistic_mhd",
            "Relativistic magnetized fluid models "
            "can investigate jet dynamics."
        ),

        include(
            "synchrotron_radiation",
            "Relativistic charged particles may "
            "produce observable synchrotron emission."
        ),

        include(
            "inverse_compton_scattering",
            "Energetic particles can transfer "
            "energy to photons through scattering."
        ),

        include(
            "optical_polarization",
            "Polarization can constrain "
            "magnetic-field organization in emission regions."
        ),

        include(
            "radio_interferometry",
            "Interferometric observations can resolve "
            "compact relativistic jet structures."
        ),

    ),

    "Gravitational wave": (

        include(
            "gravitational_waves",
            "Gravitational-wave physics describes "
            "propagating perturbations of spacetime."
        ),

        include(
            "einstein_field_equations",
            "Einstein's field equations provide "
            "the classical theoretical foundation."
        ),

        include(
            "tensor_calculus",
            "Tensor mathematics is essential "
            "to relativistic gravitational-wave descriptions."
        ),

        include(
            "partial_differential_equations",
            "Differential equations govern "
            "gravitational perturbations and propagation."
        ),

        include(
            "gravitational_wave_detection",
            "Precision instruments can measure "
            "the physical effects of gravitational waves."
        ),

        include(
            "fourier_analysis",
            "Frequency-domain methods support "
            "gravitational-wave signal analysis."
        ),

        include(
            "scientific_signal_processing",
            "Signal processing helps distinguish "
            "gravitational-wave signals from measurement noise."
        ),

        include(
            "bayesian_inference",
            "Probabilistic inference can constrain "
            "parameters of gravitational-wave sources."
        ),

    ),

    "Cosmic microwave background": (

        include(
            "cosmic_microwave_background",
            "Relic radiation provides evidence "
            "about the early universe."
        ),

        include(
            "blackbody_radiation",
            "The microwave background has "
            "an approximately thermal blackbody spectrum."
        ),

        include(
            "cosmological_recombination",
            "Recombination and photon decoupling "
            "provide its principal physical context."
        ),

        include(
            "cosmic_expansion",
            "Cosmic expansion influences "
            "the evolution of background radiation."
        ),

        include(
            "cosmic_inflation",
            "Inflationary models provide possible "
            "explanations for primordial perturbations."
        ),

        include(
            "cosmological_structure_growth",
            "Primordial density perturbations connect "
            "background anisotropies with later structure."
        ),

        include(
            "lambda_cdm",
            "Lambda-CDM provides a reference "
            "framework for interpreting background measurements."
        ),

        include(
            "spherical_harmonics",
            "Spherical harmonic decomposition "
            "supports angular anisotropy analysis."
        ),

        include(
            "optical_polarization",
            "Polarization measurements provide "
            "additional cosmological information."
        ),

        include(
            "thomson_scattering",
            "Photon-electron scattering is fundamental "
            "to background polarization and decoupling physics."
        ),

        include(
            "radio_receivers",
            "Microwave detector and receiver technology "
            "supports sensitive background measurements."
        ),

        include(
            "bayesian_inference",
            "Statistical inference constrains "
            "cosmological parameters using background observations."
        ),

    ),

    "Cosmic ray": (

        include(
            "cosmic_ray_physics",
            "Cosmic-ray physics investigates "
            "energetic extraterrestrial particles."
        ),

        include(
            "particle_acceleration",
            "Acceleration mechanisms help explain "
            "observed energetic particle populations."
        ),

        include(
            "charged_particle_motion",
            "Electromagnetic fields influence "
            "charged cosmic-ray trajectories."
        ),

        include(
            "relativistic_energy_momentum",
            "Relativistic mechanics describes "
            "high-energy particle kinematics."
        ),

        include(
            "standard_model",
            "Particle physics provides a foundation "
            "for interpreting cosmic-ray interactions."
        ),

        include(
            "quantum_chromodynamics",
            "Strong interactions are relevant "
            "to high-energy hadronic collisions."
        ),

        include(
            "particle_annihilation",
            "Antiparticle populations and annihilation "
            "processes may contribute to relevant secondary signals."
        ),

        include(
            "cosmic_ray_chemistry",
            "Cosmic-ray ionization can influence "
            "the chemistry of astronomical environments."
        ),

        include(
            "multi_messenger_astronomy",
            "Complementary messengers may help "
            "identify energetic particle sources."
        ),

    ),

    "Astrophysical neutrino": (

        include(
            "neutrino_physics",
            "Neutrino properties and production "
            "define the principal scientific scope."
        ),

        include(
            "neutrino_oscillations",
            "Flavour oscillations influence "
            "observed astrophysical neutrino populations."
        ),

        include(
            "weak_interactions",
            "Weak interactions govern "
            "neutrino production and detection processes."
        ),

        include(
            "standard_model",
            "The Standard Model provides a baseline "
            "for understanding neutrino interactions."
        ),

        include(
            "relativistic_energy_momentum",
            "Relativistic kinematics describes "
            "high-energy neutrino propagation."
        ),

        include(
            "neutrino_detection",
            "Specialized detectors observe "
            "products of rare neutrino interactions."
        ),

        include(
            "statistical_hypothesis_testing",
            "Statistical significance is essential "
            "to distinguishing astrophysical neutrino signals."
        ),

        include(
            "multi_messenger_astronomy",
            "Combined observations can help "
            "constrain possible neutrino source environments."
        ),

    ),

}


# Replace the conceptual marker with the statistical
# topic used for weak-lensing measurements.

PHENOMENA_MAPPINGS["Weak gravitational lensing"] = tuple(
    include(
        "statistical_regression",
        "Statistical estimation supports inference "
        "from noisy gravitational shear measurements."
    )
    if rule[0] == "statistics_placeholder"
    else rule
    for rule in PHENOMENA_MAPPINGS[
        "Weak gravitational lensing"
    ]
)

