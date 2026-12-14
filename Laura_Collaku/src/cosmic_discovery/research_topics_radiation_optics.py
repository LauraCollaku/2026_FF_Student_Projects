"""Radiation physics, optics and photonics research topics."""


RADIATION_OPTICS_TOPICS = {

    "maxwell_equations": (
        "Maxwell equations",
        "Fundamental equations governing electric and "
        "magnetic fields and their interactions with matter.",
        ("electromagnetism", "mathematics"),
        ("Maxwell equations", "electromagnetic field equations",
         "electromagnetic wave equation"),
    ),

    "electromagnetic_wave_propagation": (
        "Electromagnetic wave propagation",
        "Propagation of electromagnetic waves through "
        "vacuum and material media.",
        ("electromagnetism", "optics_photonics",
         "radiation_physics"),
        ("electromagnetic wave propagation",
         "electromagnetic dispersion", "wave propagation"),
    ),

    "photon_physics": (
        "Photon physics",
        "Quantum properties of electromagnetic radiation, "
        "including photon energy and momentum.",
        ("quantum_mechanics", "optics_photonics",
         "radiation_physics"),
        ("photon energy", "photon momentum",
         "quantization of radiation"),
    ),

    "blackbody_radiation": (
        "Blackbody radiation",
        "Thermal equilibrium radiation and the spectral "
        "distribution of an ideal blackbody.",
        ("radiation_physics", "thermodynamics",
         "statistical_mechanics", "quantum_mechanics"),
        ("blackbody radiation", "Planck spectrum",
         "Planck radiation law", "thermal spectrum"),
    ),

    "thermal_radiation_laws": (
        "Thermal radiation laws",
        "Relationships between temperature, integrated "
        "radiative flux and characteristic spectral wavelengths.",
        ("radiation_physics", "thermodynamics",
         "stellar_astrophysics"),
        ("Stefan Boltzmann law", "Wien displacement law",
         "effective temperature", "thermal radiation"),
    ),

    "radiative_transfer": (
        "Radiative transfer",
        "Transport of radiation through emitting, "
        "absorbing and scattering media.",
        ("radiation_physics", "optics_photonics",
         "mathematics"),
        ("radiative transfer equation", "source function",
         "radiative transfer modelling", "specific intensity"),
    ),

    "radiative_equilibrium": (
        "Radiative equilibrium",
        "Energy balance between radiative absorption "
        "and emission in astrophysical environments.",
        ("radiation_physics", "thermodynamics",
         "stellar_astrophysics"),
        ("radiative equilibrium", "radiative energy balance",
         "radiative heating", "radiative cooling"),
    ),

    "opacity_optical_depth": (
        "Opacity and optical depth",
        "Attenuation of radiation and the distinction "
        "between optically thin and optically thick media.",
        ("radiation_physics", "optics_photonics",
         "atomic_physics"),
        ("optical depth", "radiative opacity",
         "absorption coefficient", "optically thick"),
    ),

    "beer_lambert_law": (
        "Beer-Lambert attenuation law",
        "Exponential attenuation of a radiation beam "
        "under appropriate absorption conditions.",
        ("optics_photonics", "radiation_physics",
         "chemistry"),
        ("Beer Lambert law", "absorbance",
         "exponential attenuation"),
    ),

    "spectral_line_formation": (
        "Spectral line formation",
        "Formation of emission and absorption features "
        "through microscopic radiation-matter interactions.",
        ("atomic_physics", "radiation_physics",
         "observational_astronomy"),
        ("spectral line formation", "absorption lines",
         "emission lines", "line source function"),
    ),

    "spectral_line_broadening": (
        "Spectral line broadening",
        "Natural, thermal, collisional and other "
        "mechanisms influencing spectral line profiles.",
        ("atomic_physics", "optics_photonics",
         "radiation_physics"),
        ("spectral line broadening", "Doppler broadening",
         "pressure broadening", "Voigt profile"),
    ),

    "spectral_diagnostics": (
        "Astrophysical spectral diagnostics",
        "Inference of physical conditions and compositions "
        "from observed spectral features.",
        ("observational_astronomy", "atomic_physics",
         "optics_photonics", "statistics"),
        ("spectral diagnostics", "spectral line ratios",
         "spectroscopic temperature", "density diagnostics"),
    ),

    "rayleigh_scattering": (
        "Rayleigh scattering",
        "Scattering of electromagnetic radiation by "
        "particles much smaller than the incident wavelength.",
        ("optics_photonics", "electromagnetism",
         "radiation_physics"),
        ("Rayleigh scattering", "wavelength dependent scattering",
         "Rayleigh scattering cross section"),
    ),

    "mie_scattering": (
        "Mie scattering",
        "Electromagnetic scattering by spherical particles "
        "across different particle-to-wavelength size ratios.",
        ("optics_photonics", "radiation_physics",
         "mathematics"),
        ("Mie scattering", "Mie theory",
         "dust scattering", "scattering efficiency"),
    ),

    "thomson_scattering": (
        "Thomson scattering",
        "Low-energy scattering of electromagnetic radiation "
        "by free charged particles in the classical limit.",
        ("electromagnetism", "radiation_physics",
         "particle_physics"),
        ("Thomson scattering", "Thomson cross section",
         "electron scattering"),
    ),

    "compton_scattering": (
        "Compton scattering",
        "Photon scattering involving energy and momentum "
        "exchange with electrons or other charged particles.",
        ("radiation_physics", "quantum_mechanics",
         "particle_physics"),
        ("Compton scattering", "Compton wavelength shift",
         "Klein Nishina cross section"),
    ),

    "inverse_compton_scattering": (
        "Inverse Compton scattering",
        "Energy transfer from energetic electrons "
        "to lower-energy photons through scattering.",
        ("high_energy_astrophysics", "radiation_physics",
         "particle_physics"),
        ("inverse Compton scattering", "Compton upscattering",
         "Comptonization", "Compton y parameter"),
    ),

    "synchrotron_radiation": (
        "Synchrotron radiation",
        "Radiation emitted by relativistic charged particles "
        "accelerated by magnetic fields.",
        ("electromagnetism", "radiation_physics",
         "special_relativity", "high_energy_astrophysics"),
        ("synchrotron radiation", "synchrotron spectrum",
         "synchrotron emission", "synchrotron self absorption"),
    ),

    "cyclotron_radiation": (
        "Cyclotron radiation",
        "Radiation associated with the gyration of "
        "nonrelativistic charged particles in magnetic fields.",
        ("electromagnetism", "plasma_physics",
         "radiation_physics"),
        ("cyclotron radiation", "cyclotron emission",
         "cyclotron resonance"),
    ),

    "bremsstrahlung": (
        "Bremsstrahlung radiation",
        "Radiation produced through acceleration of charged "
        "particles during electromagnetic interactions.",
        ("radiation_physics", "plasma_physics",
         "electromagnetism"),
        ("bremsstrahlung", "free free emission",
         "thermal bremsstrahlung", "Gaunt factor"),
    ),

    "curvature_radiation": (
        "Curvature radiation",
        "Radiation emitted by relativistic charged particles "
        "following curved trajectories.",
        ("radiation_physics", "electromagnetism",
         "high_energy_astrophysics"),
        ("curvature radiation", "pulsar curvature emission",
         "relativistic particle radiation"),
    ),

    "astrophysical_masers": (
        "Astrophysical masers",
        "Amplification of microwave radiation through "
        "stimulated emission and population inversion.",
        ("quantum_mechanics", "molecular_physics",
         "radiation_physics", "optics_photonics"),
        ("astrophysical maser", "population inversion",
         "stimulated emission", "maser amplification"),
    ),

    "optical_polarization": (
        "Polarization of electromagnetic radiation",
        "Polarization states and their representation "
        "through electric-field and intensity descriptions.",
        ("optics_photonics", "electromagnetism",
         "mathematics"),
        ("light polarization", "Stokes parameters",
         "Jones calculus", "Mueller matrix"),
    ),

    "faraday_rotation": (
        "Faraday rotation",
        "Rotation of linear polarization during propagation "
        "through magnetized media.",
        ("optics_photonics", "plasma_physics",
         "electromagnetism"),
        ("Faraday rotation", "rotation measure",
         "magnetized plasma polarization"),
    ),

    "coherence": (
        "Optical coherence",
        "Temporal and spatial correlations of electromagnetic "
        "fields and their influence on interference.",
        ("optics_photonics", "electromagnetism",
         "statistical_mechanics"),
        ("optical coherence", "coherence length",
         "coherence time", "mutual coherence"),
    ),

    "optical_interference": (
        "Optical interference",
        "Superposition of electromagnetic waves "
        "and the formation of interference patterns.",
        ("optics_photonics", "electromagnetism",
         "mathematics"),
        ("optical interference", "interference fringes",
         "optical path difference"),
    ),

    "optical_interferometry": (
        "Optical astronomical interferometry",
        "Combination of optical or infrared signals "
        "to recover information about astronomical sources.",
        ("optics_photonics", "observational_astronomy",
         "instrumentation", "mathematics"),
        ("optical interferometry", "stellar interferometry",
         "interferometric visibility", "closure phase"),
    ),

    "radio_interferometry": (
        "Radio astronomical interferometry",
        "Correlation of radio signals from multiple antennas "
        "to infer astronomical source structure.",
        ("observational_astronomy", "electromagnetism",
         "instrumentation", "computational_science"),
        ("radio interferometry", "VLBI",
         "aperture synthesis", "radio visibility"),
    ),

    "diffraction": (
        "Optical diffraction",
        "Wave propagation and diffraction associated "
        "with apertures, obstacles and optical structures.",
        ("optics_photonics", "electromagnetism",
         "mathematics"),
        ("Fraunhofer diffraction", "Fresnel diffraction",
         "diffraction pattern", "Airy pattern"),
    ),

    "angular_resolution": (
        "Astronomical angular resolution",
        "Physical and instrumental limits on the ability "
        "to distinguish astronomical spatial structures.",
        ("optics_photonics", "instrumentation",
         "observational_astronomy"),
        ("angular resolution", "Rayleigh criterion",
         "diffraction limit", "point spread function"),
    ),

    "fourier_optics": (
        "Fourier optics",
        "Fourier descriptions of optical propagation, "
        "imaging and spatial frequency information.",
        ("optics_photonics", "mathematics",
         "computational_science"),
        ("Fourier optics", "optical transfer function",
         "spatial frequency", "Fourier imaging"),
    ),

    "geometrical_optics": (
        "Geometrical optics",
        "Ray-based descriptions of reflection, refraction "
        "and optical image formation.",
        ("optics_photonics", "instrumentation",
         "mathematics"),
        ("geometrical optics", "ray tracing",
         "Snell law", "optical imaging"),
    ),

    "spectral_energy_distribution": (
        "Spectral energy distributions",
        "Distribution of radiative output across frequency "
        "or wavelength and its physical interpretation.",
        ("radiation_physics", "observational_astronomy",
         "high_energy_astrophysics"),
        ("spectral energy distribution", "broadband spectrum",
         "multiwavelength emission", "SED modelling"),
    ),

    "dust_extinction_reddening": (
        "Astronomical extinction and reddening",
        "Modification of astronomical radiation through "
        "absorption and scattering by intervening material.",
        ("interstellar_medium", "radiation_physics",
         "optics_photonics"),
        ("interstellar extinction", "dust reddening",
         "extinction curve", "colour excess"),
    ),

    "photon_detection": (
        "Photon detection and measurement",
        "Conversion of incident radiation into measurable "
        "signals and the statistical limits of detection.",
        ("optics_photonics", "instrumentation",
         "statistics", "quantum_mechanics"),
        ("photon detection", "quantum efficiency",
         "photon counting", "photon shot noise"),
    ),

}

