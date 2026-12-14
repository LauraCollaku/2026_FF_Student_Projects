"""Scientific research mappings for galaxies and active galactic nuclei."""

from .research_mapping_catalogue import include


GALACTIC_MAPPINGS = {

    "Galaxy": (

        include(
            "galaxy_formation",
            "Galaxy formation models investigate the "
            "assembly of stellar and gaseous structures."
        ),

        include(
            "galaxy_evolution",
            "Galactic properties evolve through "
            "internal and environmental processes."
        ),

        include(
            "galaxy_morphology",
            "Morphological structure provides evidence "
            "about galactic organization and evolution."
        ),

        include(
            "galactic_stellar_populations",
            "Stellar populations constrain galactic "
            "formation histories and chemical evolution."
        ),

        include(
            "galactic_stellar_halos",
            "Extended stellar populations can provide "
            "evidence of past galactic assembly."
        ),

        include(
            "dark_matter_halos",
            "Dark matter halo models help investigate "
            "galactic gravitational mass distributions."
        ),

        include(
            "galactic_star_formation",
            "Star formation histories provide insight "
            "into the evolution of galaxies."
        ),

        include(
            "chemical_enrichment",
            "Chemical enrichment records the production "
            "and redistribution of astrophysical elements."
        ),

        include(
            "galaxy_mergers",
            "Gravitational encounters and mergers "
            "are possible pathways of galactic evolution."
        ),

        include(
            "galactic_feedback",
            "Energy and momentum injection can "
            "influence galactic gas and star formation."
        ),

        include(
            "virial_theorem",
            "Virial relationships provide a framework "
            "for investigating gravitational equilibrium."
        ),

        include(
            "spectral_energy_distribution",
            "Broadband radiation provides evidence "
            "about stellar populations, gas and dust."
        ),

        include(
            "astronomical_spectroscopy",
            "Spectroscopy can constrain galactic "
            "composition, motion and physical conditions."
        ),

        include(
            "astronomical_photometry",
            "Photometric measurements constrain "
            "galactic luminosities and colour distributions."
        ),

        include(
            "metallicity",
            "Metallicity provides evidence of "
            "galactic chemical processing."
        ),

        include(
            "cosmic_distance_ladder",
            "Distance measurements are required "
            "to interpret many intrinsic galactic properties."
        ),

    ),

    "Spiral galaxy": (

        include(
            "galactic_disk_structure",
            "Galactic disks are fundamental "
            "to spiral-galaxy morphology."
        ),

        include(
            "spiral_structure",
            "Spiral patterns require investigation "
            "of possible dynamical formation mechanisms."
        ),

        include(
            "galactic_rotation_curves",
            "Rotation curves constrain the "
            "gravitational mass distribution of spiral galaxies."
        ),

        include(
            "galactic_bulges",
            "Central stellar structures may "
            "contribute to spiral-galaxy organization."
        ),

        include(
            "interstellar_dust",
            "Dust distributions influence "
            "the appearance and spectra of galactic disks."
        ),

        include(
            "fluid_turbulence",
            "Turbulent gas motion may influence "
            "the structure of the interstellar medium."
        ),

        include(
            "molecular_hydrogen_formation",
            "Molecular gas chemistry provides context "
            "for star-forming environments in galactic disks."
        ),

    ),

    "Barred spiral galaxy": (

        include(
            "galactic_bars",
            "Stellar bars influence orbital structure "
            "and may redistribute material within galaxies."
        ),

        include(
            "many_body_dynamics",
            "Collective stellar dynamics contributes "
            "to the formation and evolution of galactic bars."
        ),

    ),

    "Unbarred spiral galaxy": (

        include(
            "galactic_rotation_curves",
            "Rotation measurements constrain "
            "the dynamics of unbarred galactic disks."
        ),

    ),

    "Elliptical galaxy": (

        include(
            "galaxy_quenching",
            "Quenching mechanisms are relevant "
            "to the evolution of many elliptical galaxies."
        ),

        include(
            "many_body_dynamics",
            "Collective stellar motion determines "
            "the dynamical structure of elliptical galaxies."
        ),

        include(
            "statistical_regression",
            "Empirical scaling relations can constrain "
            "elliptical-galaxy populations."
        ),

        include(
            "black_hole_galaxy_coevolution",
            "Central black-hole scaling relations provide "
            "context for galactic evolutionary models."
        ),

    ),

    "Lenticular galaxy": (

        include(
            "galactic_disk_structure",
            "Lenticular galaxies contain "
            "a prominent disk component."
        ),

        include(
            "galactic_bulges",
            "Bulge and disk relationships help "
            "characterize lenticular galaxies."
        ),

        include(
            "galaxy_quenching",
            "Reduced star formation is relevant "
            "to proposed lenticular formation pathways."
        ),

    ),

    "Irregular galaxy": (

        include(
            "galactic_feedback",
            "Feedback can influence the distribution "
            "of gas and stars in irregular galaxies."
        ),

        include(
            "galaxy_mergers",
            "Interactions may contribute to "
            "irregular galactic morphology."
        ),

    ),

    "Dwarf galaxy": (

        include(
            "dark_matter_halos",
            "Dwarf galaxies provide important systems "
            "for investigating dark matter distributions."
        ),

        include(
            "galactic_feedback",
            "Feedback can strongly affect "
            "gas retention in shallow gravitational potentials."
        ),

        include(
            "survey_selection_effects",
            "Low luminosity and surface brightness "
            "can introduce observational selection biases."
        ),

    ),

    "Dwarf spheroidal galaxy": (

        include(
            "radial_velocity_measurements",
            "Stellar velocity measurements can constrain "
            "the gravitational mass distribution."
        ),

        include(
            "tidal_interactions",
            "Interactions with larger galaxies may "
            "influence dwarf spheroidal evolution."
        ),

        include(
            "scientific_inverse_problems",
            "Inferring mass distributions from stellar "
            "kinematics involves model-dependent ambiguities."
        ),

    ),

    "Dwarf irregular galaxy": (

        include(
            "galactic_star_formation",
            "Spatially irregular star formation "
            "is relevant to dwarf irregular evolution."
        ),

        include(
            "chemical_enrichment",
            "Chemical abundances constrain the "
            "evolutionary histories of dwarf irregular galaxies."
        ),

    ),

    "Ultra-diffuse galaxy": (

        include(
            "survey_selection_effects",
            "Exceptionally low surface brightness "
            "creates important observational selection effects."
        ),

        include(
            "dark_matter_halos",
            "Dynamical studies investigate the diversity "
            "of possible dark matter distributions."
        ),

        include(
            "observational_systematics",
            "Low surface brightness measurements "
            "require careful background and calibration treatment."
        ),

    ),

    "Starburst galaxy": (

        include(
            "galactic_star_formation",
            "Intense star formation defines "
            "the starburst population."
        ),

        include(
            "galactic_feedback",
            "Young stars and supernovae can "
            "inject substantial energy into surrounding gas."
        ),

        include(
            "interstellar_dust",
            "Dust absorption and infrared emission "
            "can constrain obscured star formation."
        ),

        include(
            "chemical_enrichment",
            "Massive stellar populations contribute "
            "to chemical enrichment."
        ),

    ),

    "Active galaxy": (

        include(
            "active_galactic_nuclei",
            "An active nucleus is fundamental "
            "to the classification of an active galaxy."
        ),

        include(
            "black_hole_galaxy_coevolution",
            "Interactions between nuclear activity "
            "and galactic evolution merit investigation."
        ),

    ),

    "Active galactic nucleus": (

        include(
            "active_galactic_nuclei",
            "Accretion-powered nuclear activity "
            "determines the principal scientific scope."
        ),

        include(
            "accretion_flow_physics",
            "Accretion provides the primary "
            "energy source of active galactic nuclei."
        ),

        include(
            "accretion_disk_structure",
            "Disk models help explain nuclear "
            "thermal radiation and mass transport."
        ),

        include(
            "accretion_corona",
            "Hot coronal plasma may contribute "
            "to high-energy nuclear radiation."
        ),

        include(
            "supermassive_black_hole_growth",
            "Accretion contributes to "
            "the growth of central massive black holes."
        ),

        include(
            "black_hole_parameter_inference",
            "Mass and spin inference can constrain "
            "models of central black holes."
        ),

        include(
            "eddington_limit",
            "The Eddington luminosity provides "
            "a reference scale for accretion-powered emission."
        ),

        include(
            "magnetohydrodynamics",
            "Magnetized fluid dynamics provides "
            "a framework for studying accretion."
        ),

        include(
            "magnetorotational_instability",
            "Magnetorotational instability is relevant "
            "to angular momentum transport in disk models."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer connects nuclear "
            "physical conditions with observed spectra."
        ),

        include(
            "dust_extinction_reddening",
            "Obscuring material may modify "
            "observed nuclear radiation."
        ),

        include(
            "spectral_energy_distribution",
            "Multiwavelength spectra constrain "
            "the physical components of active nuclei."
        ),

        include(
            "time_series_analysis",
            "Variability can constrain the "
            "spatial scales and dynamics of emitting regions."
        ),

    ),

    "Seyfert galaxy": (

        include(
            "spectral_line_formation",
            "Nuclear emission lines provide "
            "evidence about emitting gas."
        ),

        include(
            "atomic_ionization",
            "Photoionization models help "
            "interpret nuclear emission-line spectra."
        ),

        include(
            "spectral_diagnostics",
            "Emission-line ratios constrain "
            "gas conditions and excitation mechanisms."
        ),

        include(
            "radiative_transfer",
            "Radiation propagation through gas and dust "
            "influences the observed nuclear spectrum."
        ),

    ),

    "Radio galaxy": (

        include(
            "relativistic_jet_physics",
            "Relativistic outflows are important "
            "to many radio-galaxy emission structures."
        ),

        include(
            "synchrotron_radiation",
            "Synchrotron radiation contributes "
            "to radio emission from jets and lobes."
        ),

        include(
            "radio_interferometry",
            "Radio interferometry can resolve "
            "extended and compact emission structures."
        ),

        include(
            "particle_acceleration",
            "Energetic particle populations require "
            "investigation of acceleration processes."
        ),

        include(
            "faraday_rotation",
            "Polarization rotation can constrain "
            "magnetized plasma along the line of sight."
        ),

    ),

    "Quasar": (

        include(
            "cosmological_redshift_distances",
            "Cosmological distances are important "
            "for interpreting distant quasar observations."
        ),

        include(
            "spectral_line_formation",
            "Quasar emission and absorption features "
            "constrain nuclear and intervening material."
        ),

        include(
            "spectral_diagnostics",
            "Spectroscopic diagnostics help estimate "
            "physical conditions in quasar environments."
        ),

        include(
            "galactic_feedback",
            "Quasar radiation and outflows may "
            "influence their host galaxies."
        ),

    ),

    "Blazar": (

        include(
            "relativistic_jet_physics",
            "A relativistic jet oriented near the "
            "line of sight defines the blazar interpretation."
        ),

        include(
            "relativistic_doppler_effect",
            "Doppler boosting strongly influences "
            "observed radiation from relativistic jets."
        ),

        include(
            "synchrotron_radiation",
            "Synchrotron models explain important "
            "components of blazar emission."
        ),

        include(
            "inverse_compton_scattering",
            "Inverse Compton scattering is relevant "
            "to major high-energy emission models."
        ),

        include(
            "particle_acceleration",
            "Particle acceleration mechanisms "
            "are central to nonthermal jet emission."
        ),

        include(
            "optical_polarization",
            "Polarization measurements can constrain "
            "magnetic-field organization in emitting regions."
        ),

        include(
            "relativistic_mhd",
            "Relativistic plasma simulations "
            "can investigate jet dynamics."
        ),

        include(
            "multi_messenger_astronomy",
            "Multi-messenger observations can test "
            "possible high-energy particle production models."
        ),

    ),

    "BL Lacertae object": (

        include(
            "spectral_diagnostics",
            "Weak spectral lines and continuum emission "
            "are relevant to BL Lac classification."
        ),

        include(
            "time_domain_observations",
            "Variability measurements constrain "
            "relativistic emission regions."
        ),

    ),

    "Flat-spectrum radio quasar": (

        include(
            "inverse_compton_scattering",
            "External photon fields may contribute "
            "to inverse Compton emission."
        ),

        include(
            "radio_interferometry",
            "Radio observations constrain "
            "compact relativistic jet structures."
        ),

        include(
            "pair_production",
            "Photon-photon pair production may "
            "affect high-energy radiation propagation."
        ),

    ),

}

