"""Scientific research mappings for interstellar structures."""

from .research_mapping_catalogue import include


INTERSTELLAR_MAPPINGS = {

    "Interstellar structure": (

        include(
            "fluid_conservation_equations",
            "Fluid conservation laws describe the "
            "dynamics of interstellar gas."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer connects physical "
            "conditions with observed radiation."
        ),

        include(
            "elemental_abundances",
            "Elemental abundances constrain the "
            "composition and history of interstellar material."
        ),

        include(
            "fluid_turbulence",
            "Turbulence can influence the spatial "
            "and dynamical structure of interstellar matter."
        ),

        include(
            "spectral_diagnostics",
            "Spectral diagnostics can constrain "
            "interstellar temperature, density and composition."
        ),

    ),

    "Interstellar cloud": (

        include(
            "interstellar_dust",
            "Dust can influence cloud chemistry, "
            "thermal balance and observable radiation."
        ),

        include(
            "thermal_equilibrium",
            "Heating and cooling processes determine "
            "the thermal state of interstellar clouds."
        ),

        include(
            "gas_phase_chemistry",
            "Gas-phase reactions influence the "
            "chemical composition of interstellar clouds."
        ),

        include(
            "dust_extinction_reddening",
            "Intervening cloud material may absorb "
            "and scatter background radiation."
        ),

        include(
            "magnetohydrodynamics",
            "Magnetic fields can influence the "
            "dynamics of partially ionized interstellar gas."
        ),

    ),

    "Molecular cloud": (

        include(
            "molecular_hydrogen_formation",
            "Molecular hydrogen formation is central "
            "to molecular-cloud chemistry."
        ),

        include(
            "carbon_monoxide_chemistry",
            "Carbon monoxide is an important "
            "tracer of molecular gas."
        ),

        include(
            "molecular_spectroscopy",
            "Molecular spectral transitions provide "
            "information about cloud properties."
        ),

        include(
            "chemical_reaction_networks",
            "Chemical networks describe the evolution "
            "of molecular abundances."
        ),

        include(
            "grain_surface_chemistry",
            "Dust grain surfaces facilitate "
            "important molecular reactions."
        ),

        include(
            "interstellar_molecules",
            "Molecular inventories constrain "
            "the chemical state of clouds."
        ),

        include(
            "cosmic_ray_chemistry",
            "Cosmic-ray ionization contributes "
            "to molecular-cloud chemical processes."
        ),

        include(
            "jeans_instability",
            "Gravitational instability can contribute "
            "to cloud fragmentation and collapse."
        ),

        include(
            "complex_organic_molecules",
            "Complex organic molecules are relevant "
            "to the chemical diversity of molecular environments."
        ),

        include(
            "interstellar_ices",
            "Molecular ices can accumulate "
            "on cold interstellar dust grains."
        ),

        include(
            "molecular_freezeout_desorption",
            "Freeze-out and desorption influence "
            "gas-phase and solid-phase molecular abundances."
        ),

        include(
            "ion_molecule_reactions",
            "Ion-neutral reactions contribute "
            "to molecular-cloud chemistry."
        ),

    ),

    "Giant molecular cloud": (

        include(
            "star_formation",
            "Giant molecular clouds can provide "
            "environments for stellar formation."
        ),

        include(
            "virial_theorem",
            "Virial analysis can help investigate "
            "cloud gravitational and kinetic energy balance."
        ),

        include(
            "many_body_dynamics",
            "Gravitational interactions among forming "
            "structures may influence cloud evolution."
        ),

        include(
            "galactic_feedback",
            "Stellar feedback can influence "
            "cloud survival and evolution."
        ),

    ),

    "Nebula": (

        include(
            "astronomical_imaging",
            "Astronomical images reveal "
            "the spatial structure of nebulae."
        ),

        include(
            "astronomical_spectroscopy",
            "Spectroscopic observations constrain "
            "nebular physical conditions."
        ),

        include(
            "opacity_optical_depth",
            "Optical depth influences the propagation "
            "of radiation through nebular material."
        ),

    ),

    "Emission nebula": (

        include(
            "atomic_transitions",
            "Atomic transitions contribute "
            "to nebular emission spectra."
        ),

        include(
            "spectral_line_formation",
            "Emission-line formation connects "
            "microscopic processes with observed spectra."
        ),

        include(
            "atomic_ionization",
            "Ionization processes can influence "
            "the emitting gas."
        ),

        include(
            "atomic_recombination",
            "Recombination can contribute "
            "to nebular emission."
        ),

        include(
            "bremsstrahlung",
            "Free-free radiation may contribute "
            "to emission from ionized gas."
        ),

    ),

    "Reflection nebula": (

        include(
            "rayleigh_scattering",
            "Rayleigh scattering provides a limiting "
            "model for sufficiently small particles."
        ),

        include(
            "mie_scattering",
            "Mie theory provides a framework "
            "for modelling scattering by spherical particles."
        ),

        include(
            "interstellar_dust",
            "Dust grain properties influence "
            "the scattering of nearby stellar radiation."
        ),

        include(
            "optical_polarization",
            "Scattered radiation may exhibit "
            "measurable polarization."
        ),

        include(
            "astronomical_polarimetry",
            "Polarimetry can constrain scattering "
            "geometry and dust properties."
        ),

    ),

    "Dark nebula": (

        include(
            "dust_extinction_reddening",
            "Extinction of background radiation "
            "is central to dark-nebula observations."
        ),

        include(
            "interstellar_dust",
            "Dust contributes to the attenuation "
            "of background starlight."
        ),

        include(
            "beer_lambert_law",
            "Exponential attenuation provides a "
            "simplified model under appropriate assumptions."
        ),

        include(
            "opacity_optical_depth",
            "Optical depth determines the extent "
            "of radiation attenuation."
        ),

    ),

    "H II region": (

        include(
            "atomic_ionization",
            "Photoionization maintains predominantly "
            "ionized hydrogen in H II regions."
        ),

        include(
            "atomic_recombination",
            "Electron-ion recombination contributes "
            "to characteristic emission spectra."
        ),

        include(
            "ionization_equilibrium",
            "Ionization balance helps constrain "
            "the structure of ionized regions."
        ),

        include(
            "hydrogen_spectrum",
            "Hydrogen spectral series provide "
            "important diagnostics of ionized gas."
        ),

        include(
            "atomic_transitions",
            "Radiative atomic transitions produce "
            "characteristic spectral features."
        ),

        include(
            "spectral_line_formation",
            "Line formation models connect "
            "atomic processes with observed nebular spectra."
        ),

        include(
            "plasma_fundamentals",
            "Ionized nebular gas exhibits "
            "fundamental plasma properties."
        ),

        include(
            "bremsstrahlung",
            "Electron-ion free-free interactions "
            "contribute to continuum radiation."
        ),

        include(
            "radiative_equilibrium",
            "Radiative heating and cooling processes "
            "influence nebular temperatures."
        ),

        include(
            "massive_star_evolution",
            "Massive stars are important possible "
            "sources of ionizing ultraviolet radiation."
        ),

        include(
            "photodissociation_regions",
            "Adjacent neutral material may form "
            "photon-dominated chemical transition regions."
        ),

        include(
            "astronomical_spectroscopy",
            "Nebular spectra constrain ionization "
            "conditions, abundances and gas motion."
        ),

    ),

    "Planetary nebula": (

        include(
            "stellar_mass_loss",
            "Stellar envelope loss contributes "
            "to planetary-nebula formation."
        ),

        include(
            "stellar_evolution_tracks",
            "Evolutionary models constrain "
            "the progenitor and central-star history."
        ),

        include(
            "white_dwarf_structure",
            "White-dwarf evolution provides context "
            "for possible central-star endpoints."
        ),

        include(
            "atomic_ionization",
            "Radiation from the hot central star "
            "can ionize surrounding ejecta."
        ),

        include(
            "atomic_recombination",
            "Recombination contributes to "
            "characteristic nebular emission."
        ),

        include(
            "stellar_winds",
            "Interactions between stellar winds "
            "can shape expanding nebular material."
        ),

        include(
            "shock_wave_physics",
            "Shocks may influence nebular "
            "structure and emission."
        ),

        include(
            "chemical_enrichment",
            "Expelled stellar material contributes "
            "to interstellar chemical enrichment."
        ),

    ),

    "Supernova remnant": (

        include(
            "supernova_explosion_mechanisms",
            "The original explosion provides context "
            "for remnant formation and energetics."
        ),

        include(
            "shock_wave_physics",
            "Shock propagation is fundamental "
            "to supernova-remnant evolution."
        ),

        include(
            "particle_acceleration",
            "Remnant shocks are important candidate "
            "sites of energetic particle acceleration."
        ),

        include(
            "cosmic_ray_physics",
            "Supernova remnants are relevant "
            "to research on Galactic cosmic-ray origins."
        ),

        include(
            "synchrotron_radiation",
            "Relativistic particles can generate "
            "nonthermal synchrotron emission."
        ),

        include(
            "bremsstrahlung",
            "Hot ionized gas may produce "
            "thermal continuum radiation."
        ),

        include(
            "explosive_nucleosynthesis",
            "Elemental distributions may preserve "
            "evidence of explosive nuclear processing."
        ),

        include(
            "fluid_instabilities",
            "Hydrodynamic instabilities can influence "
            "the distribution of shocked ejecta."
        ),

        include(
            "magnetohydrodynamics",
            "Magnetic fields can influence "
            "shocked plasma and remnant dynamics."
        ),

        include(
            "spectral_energy_distribution",
            "Multiwavelength spectra constrain "
            "thermal and nonthermal emission components."
        ),

        include(
            "chemical_enrichment",
            "Supernova ejecta redistribute "
            "elements into the interstellar medium."
        ),

    ),

    "Pulsar wind nebula": (

        include(
            "pulsar_magnetospheres",
            "Pulsar rotational energy powers "
            "relativistic particle outflows."
        ),

        include(
            "relativistic_mhd",
            "Relativistic magnetized flows describe "
            "important aspects of pulsar-wind dynamics."
        ),

        include(
            "synchrotron_radiation",
            "Synchrotron emission is important "
            "in pulsar wind nebulae."
        ),

        include(
            "inverse_compton_scattering",
            "Inverse Compton processes can contribute "
            "to high-energy nebular emission."
        ),

        include(
            "particle_acceleration",
            "Particle acceleration mechanisms "
            "help explain energetic particle populations."
        ),

        include(
            "shock_wave_physics",
            "Wind termination shocks can influence "
            "particle dynamics and nebular structure."
        ),

        include(
            "spectral_energy_distribution",
            "Broadband radiation constrains "
            "particle and magnetic-field models."
        ),

    ),

    "Star-forming region": (

        include(
            "star_formation",
            "Ongoing or recent stellar formation "
            "defines the scientific scope of these regions."
        ),

        include(
            "protostellar_accretion",
            "Accretion contributes to "
            "the growth of forming stars."
        ),

        include(
            "jeans_instability",
            "Gravitational instability provides "
            "a framework for investigating fragmentation."
        ),

        include(
            "protoplanetary_disks",
            "Young stellar environments may "
            "contain planet-forming disks."
        ),

        include(
            "stellar_winds",
            "Stellar outflows can influence "
            "the surrounding star-forming environment."
        ),

        include(
            "photodissociation_regions",
            "Ultraviolet radiation can produce "
            "chemical transition regions in surrounding gas."
        ),

        include(
            "interstellar_dust",
            "Dust properties influence both "
            "star formation and its observational signatures."
        ),

    ),

    "Bok globule": (

        include(
            "star_formation",
            "Dense isolated globules may provide "
            "environments for low-mass stellar formation."
        ),

        include(
            "jeans_instability",
            "Gravitational stability helps assess "
            "possible collapse pathways."
        ),

        include(
            "molecular_freezeout_desorption",
            "Low temperatures can promote "
            "molecular freeze-out onto dust grains."
        ),

    ),

    "Herbig-Haro object": (

        include(
            "shock_wave_physics",
            "Shocks from young stellar outflows "
            "produce characteristic emission structures."
        ),

        include(
            "protostellar_accretion",
            "Accretion and outflow processes "
            "are physically connected in young stellar systems."
        ),

        include(
            "spectral_line_formation",
            "Shock-excited emission lines constrain "
            "the physical state of the emitting material."
        ),

        include(
            "radial_velocity_measurements",
            "Spectroscopic velocities can constrain "
            "the motion of outflowing material."
        ),

        include(
            "proper_motion",
            "Proper-motion measurements can reveal "
            "the evolution of observable shock structures."
        ),

    ),

}

