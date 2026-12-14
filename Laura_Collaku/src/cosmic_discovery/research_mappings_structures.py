"""Research mappings for stellar clusters and large-scale structures."""

from .research_mapping_catalogue import include


STRUCTURE_MAPPINGS = {

    "Multiple stellar system": (

        include(
            "many_body_dynamics",
            "Multiple stellar components require "
            "gravitational many-body descriptions."
        ),

        include(
            "orbital_dynamics",
            "Orbital configurations influence "
            "the stability of multiple stellar systems."
        ),

        include(
            "binary_stellar_evolution",
            "Interactions within binary subsystems "
            "may influence the evolution of multiple systems."
        ),

        include(
            "numerical_ode_methods",
            "Numerical integration can investigate "
            "complex gravitational trajectories."
        ),

    ),

    "Star cluster": (

        include(
            "many_body_dynamics",
            "Collective stellar interactions determine "
            "important aspects of cluster dynamics."
        ),

        include(
            "newtonian_gravitation",
            "Classical gravitational models provide "
            "a foundation for cluster dynamics."
        ),

        include(
            "virial_theorem",
            "Virial analysis can help assess "
            "cluster dynamical equilibrium."
        ),

        include(
            "stellar_evolution_tracks",
            "Stellar evolutionary models help "
            "constrain cluster ages and compositions."
        ),

        include(
            "hertzsprung_russell_diagram",
            "Colour-magnitude diagrams provide "
            "important evidence about stellar populations."
        ),

        include(
            "galactic_stellar_populations",
            "Population models help investigate "
            "stellar masses, ages and chemical compositions."
        ),

        include(
            "metallicity",
            "Chemical composition provides evidence "
            "about cluster formation environments."
        ),

        include(
            "astronomical_astrometry",
            "Precision positions and motions "
            "help identify cluster membership."
        ),

        include(
            "proper_motion",
            "Proper motions constrain "
            "cluster membership and internal dynamics."
        ),

        include(
            "astronomical_photometry",
            "Photometric observations constrain "
            "stellar populations and evolutionary stages."
        ),

        include(
            "astronomical_catalogue_matching",
            "Catalogue association supports "
            "stellar membership identification."
        ),

        include(
            "bayesian_inference",
            "Probabilistic methods can estimate "
            "cluster parameters and membership uncertainties."
        ),

    ),

    "Open star cluster": (

        include(
            "star_formation",
            "Open clusters generally originate "
            "in common stellar formation environments."
        ),

        include(
            "tidal_interactions",
            "Galactic tidal forces may influence "
            "open-cluster evolution and dissolution."
        ),

        include(
            "trigonometric_parallax",
            "Parallax measurements can constrain "
            "distances to nearby open clusters."
        ),

        include(
            "statistical_model_selection",
            "Alternative membership and evolutionary "
            "models require appropriate comparison."
        ),

    ),

    "Globular star cluster": (

        include(
            "many_body_dynamics",
            "Dense stellar populations undergo "
            "complex collective gravitational evolution."
        ),

        include(
            "compact_remnant_formation",
            "Evolved stellar populations may contain "
            "compact remnants."
        ),

        include(
            "binary_stellar_evolution",
            "Binary interactions can influence "
            "dense stellar-system evolution."
        ),

        include(
            "radial_velocity_measurements",
            "Stellar radial velocities constrain "
            "cluster internal dynamics."
        ),

        include(
            "stellar_mass_loss",
            "Stellar mass loss can contribute "
            "to long-term cluster evolution."
        ),

        include(
            "survey_selection_effects",
            "Crowding and detection limits affect "
            "the observed stellar population."
        ),

    ),

    "Galaxy association": (

        include(
            "many_body_dynamics",
            "Gravitational interactions organize "
            "associated galactic systems."
        ),

        include(
            "galaxy_evolution",
            "Environmental conditions influence "
            "the evolution of associated galaxies."
        ),

        include(
            "galaxy_mergers",
            "Galactic interactions and mergers "
            "may occur within galaxy associations."
        ),

        include(
            "dark_matter_halos",
            "Dark matter models help investigate "
            "the gravitational mass distribution."
        ),

        include(
            "cosmological_structure_growth",
            "Galaxy associations develop within "
            "the broader evolution of cosmic structure."
        ),

        include(
            "astronomical_catalogue_matching",
            "Catalogue association can support "
            "the identification of member galaxies."
        ),

    ),

    "Galaxy group": (

        include(
            "galaxy_group_dynamics",
            "Group dynamics constrains "
            "the evolution of associated galaxies."
        ),

        include(
            "tidal_interactions",
            "Gravitational encounters may "
            "modify member-galaxy structures."
        ),

        include(
            "virial_theorem",
            "Virial methods can estimate group masses "
            "where equilibrium assumptions are justified."
        ),

        include(
            "cosmic_distance_ladder",
            "Distance measurements help constrain "
            "the spatial distribution of member galaxies."
        ),

        include(
            "radial_velocity_measurements",
            "Radial velocities provide evidence "
            "about relative galactic motion."
        ),

    ),

    "Galaxy cluster": (

        include(
            "galaxy_cluster_physics",
            "Cluster physics connects gravitational "
            "structure with galactic and plasma evolution."
        ),

        include(
            "intracluster_medium",
            "Hot diffuse plasma is an important "
            "component of typical galaxy clusters."
        ),

        include(
            "gravitational_lensing",
            "Gravitational lensing can constrain "
            "projected cluster mass distributions."
        ),

        include(
            "hydrostatic_equilibrium",
            "Hydrostatic models can estimate cluster "
            "masses under appropriate assumptions."
        ),

        include(
            "bremsstrahlung",
            "Thermal free-free radiation contributes "
            "to emission from hot intracluster plasma."
        ),

        include(
            "thermal_conduction",
            "Thermal conduction may influence "
            "intracluster temperature distributions."
        ),

        include(
            "galaxy_quenching",
            "Cluster environments may contribute "
            "to suppressed galactic star formation."
        ),

        include(
            "magnetohydrodynamics",
            "Magnetic fields and plasma dynamics "
            "influence intracluster gas."
        ),

        include(
            "shock_wave_physics",
            "Cluster mergers may generate "
            "large-scale astrophysical shocks."
        ),

        include(
            "xray_detectors",
            "X-ray observations provide important "
            "constraints on hot intracluster plasma."
        ),

        include(
            "scientific_inverse_problems",
            "Reconstructing cluster mass distributions "
            "from observations requires physical modelling."
        ),

    ),

    "Galaxy supercluster": (

        include(
            "cosmic_web_formation",
            "Superclusters are associated with "
            "large-scale cosmic matter distributions."
        ),

        include(
            "cosmological_structure_growth",
            "Gravitational structure growth provides "
            "context for supercluster formation."
        ),

        include(
            "cosmic_expansion",
            "Cosmic expansion is relevant "
            "to the evolution of large-scale associations."
        ),

        include(
            "cosmological_redshift_distances",
            "Cosmological distance estimates help "
            "reconstruct supercluster spatial structure."
        ),

    ),

    "Cosmic web": (

        include(
            "cosmic_web_formation",
            "The cosmic web reflects "
            "the large-scale organization of matter."
        ),

        include(
            "cosmological_structure_growth",
            "Density perturbations and gravitational "
            "growth drive cosmic structure formation."
        ),

        include(
            "lambda_cdm",
            "Lambda-CDM provides a reference "
            "framework for cosmic structure modelling."
        ),

        include(
            "dark_matter_halos",
            "Dark matter distributions contribute "
            "to the standard interpretation of cosmic structure."
        ),

        include(
            "many_body_dynamics",
            "Numerical many-body models can "
            "investigate gravitational structure formation."
        ),

        include(
            "cosmic_expansion",
            "Expansion influences the evolution "
            "of large-scale matter distributions."
        ),

        include(
            "statistical_model_selection",
            "Competing structure-formation models "
            "require quantitative comparison."
        ),

        include(
            "survey_selection_effects",
            "Observational selection effects influence "
            "reconstructed cosmic matter distributions."
        ),

    ),

    "Cosmic filament": (

        include(
            "cosmic_web_formation",
            "Filaments are elongated components "
            "of the cosmic web."
        ),

        include(
            "cosmological_structure_growth",
            "Gravitational evolution contributes "
            "to filament formation."
        ),

        include(
            "fluid_dynamics_placeholder",
            "Temporary marker."
        ),

        include(
            "galaxy_evolution",
            "Filament environments may influence "
            "galactic growth and evolution."
        ),

    ),

    "Cosmic wall": (

        include(
            "cosmic_web_formation",
            "Cosmic walls represent sheet-like "
            "large-scale matter distributions."
        ),

        include(
            "cosmological_structure_growth",
            "Anisotropic gravitational collapse can "
            "contribute to sheet-like structures."
        ),

        include(
            "cosmological_redshift_distances",
            "Distance reconstruction is important "
            "for identifying large-scale geometry."
        ),

    ),

    "Cosmic void": (

        include(
            "cosmic_void_physics",
            "Void physics investigates the evolution "
            "of cosmological underdense regions."
        ),

        include(
            "cosmic_expansion",
            "Expansion and density evolution influence "
            "the development of cosmic voids."
        ),

        include(
            "dark_energy",
            "Void statistics may help constrain "
            "cosmological expansion models."
        ),

        include(
            "cosmological_structure_growth",
            "Underdense regions evolve as part "
            "of cosmic structure formation."
        ),

        include(
            "survey_selection_effects",
            "Incomplete galaxy observations may "
            "affect identification of underdense regions."
        ),

    ),

}


STRUCTURE_MAPPINGS["Cosmic filament"] = tuple(
    include(
        "fluid_conservation_equations",
        "Fluid conservation equations support "
        "models of gas motion through cosmic filaments."
    )
    if rule[0] == "fluid_dynamics_placeholder"
    else rule
    for rule in STRUCTURE_MAPPINGS["Cosmic filament"]
)

