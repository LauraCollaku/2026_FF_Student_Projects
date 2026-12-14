"""Observational astronomy and scientific instrumentation topics."""


OBSERVATIONAL_TOPICS = {

    "astronomical_photometry": (
        "Astronomical photometry",
        "Measurement and interpretation of astronomical "
        "brightness through calibrated photometric systems.",
        ("observational_astronomy", "optics_photonics",
         "instrumentation"),
        ("astronomical photometry", "aperture photometry",
         "differential photometry", "photometric measurements"),
    ),

    "astronomical_magnitudes": (
        "Astronomical magnitude systems",
        "Logarithmic astronomical brightness scales, "
        "absolute magnitudes and photometric colour indices.",
        ("observational_astronomy", "mathematics"),
        ("apparent magnitude", "absolute magnitude",
         "AB magnitude", "distance modulus"),
    ),

    "flux_calibration": (
        "Astronomical flux calibration",
        "Conversion of instrumental measurements into "
        "calibrated physical radiative flux quantities.",
        ("observational_astronomy", "instrumentation",
         "radiation_physics"),
        ("flux calibration", "spectrophotometric calibration",
         "standard star calibration", "absolute flux"),
    ),

    "atmospheric_extinction_correction": (
        "Atmospheric extinction correction",
        "Correction of astronomical measurements for "
        "wavelength-dependent atmospheric attenuation.",
        ("observational_astronomy", "optics_photonics",
         "radiation_physics"),
        ("atmospheric extinction", "airmass correction",
         "extinction coefficient", "telluric correction"),
    ),

    "astronomical_spectroscopy": (
        "Astronomical spectroscopy",
        "Measurement and interpretation of wavelength-dependent "
        "astronomical radiation using spectroscopic instruments.",
        ("observational_astronomy", "optics_photonics",
         "instrumentation"),
        ("astronomical spectroscopy", "stellar spectroscopy",
         "astronomical spectrograph", "spectral extraction"),
    ),

    "spectral_resolving_power": (
        "Spectral resolving power",
        "Ability of spectroscopic instruments to distinguish "
        "closely separated spectral features.",
        ("optics_photonics", "instrumentation",
         "observational_astronomy"),
        ("spectral resolving power", "spectral resolution",
         "instrumental line profile", "spectrograph resolution"),
    ),

    "wavelength_calibration": (
        "Spectroscopic wavelength calibration",
        "Determination of wavelength scales from "
        "reference spectral features and calibration sources.",
        ("instrumentation", "optics_photonics",
         "observational_astronomy"),
        ("wavelength calibration", "calibration lamp",
         "frequency comb calibration", "spectral calibration"),
    ),

    "radial_velocity_measurements": (
        "Astronomical radial velocity measurements",
        "Inference of line-of-sight motion from "
        "spectroscopic frequency and wavelength shifts.",
        ("observational_astronomy", "optics_photonics",
         "classical_mechanics"),
        ("radial velocity measurement", "Doppler spectroscopy",
         "spectral cross correlation", "radial velocity precision"),
    ),

    "astronomical_astrometry": (
        "Astronomical astrometry",
        "Precision measurement of astronomical positions "
        "and their changes over time.",
        ("observational_astronomy", "instrumentation",
         "statistics"),
        ("astrometry", "astrometric precision",
         "astrometric solution", "Gaia astrometry"),
    ),

    "trigonometric_parallax": (
        "Trigonometric parallax",
        "Geometric distance determination using apparent "
        "angular displacement from different observing positions.",
        ("observational_astronomy", "mathematics",
         "instrumentation"),
        ("trigonometric parallax", "annual parallax",
         "parallax distance", "parallax uncertainty"),
    ),

    "proper_motion": (
        "Astronomical proper motion",
        "Angular motion of astronomical sources across "
        "the celestial sphere and its physical interpretation.",
        ("observational_astronomy", "classical_mechanics"),
        ("proper motion", "transverse velocity",
         "stellar kinematics", "astrometric motion"),
    ),

    "celestial_coordinate_systems": (
        "Celestial coordinate systems",
        "Astronomical reference frames, coordinate "
        "transformations and positional conventions.",
        ("observational_astronomy", "mathematics"),
        ("celestial coordinates", "equatorial coordinates",
         "galactic coordinates", "astronomical reference frame"),
    ),

    "cosmic_distance_ladder": (
        "Cosmic distance ladder",
        "Interconnected astronomical distance measurement "
        "methods and their calibration dependencies.",
        ("observational_astronomy", "cosmology",
         "statistics"),
        ("cosmic distance ladder", "distance indicators",
         "astronomical distance calibration", "distance scale"),
    ),

    "standard_candles": (
        "Astronomical standard candles",
        "Distance estimation using sources with calibrated "
        "intrinsic luminosities or luminosity relationships.",
        ("observational_astronomy", "stellar_astrophysics",
         "cosmology"),
        ("standard candle", "Cepheid distance",
         "Type Ia supernova distance", "period luminosity relation"),
    ),

    "astronomical_imaging": (
        "Astronomical imaging",
        "Acquisition and processing of spatially resolved "
        "astronomical radiation measurements.",
        ("observational_astronomy", "optics_photonics",
         "instrumentation", "computational_science"),
        ("astronomical imaging", "astronomical image processing",
         "image acquisition", "astronomical image calibration"),
    ),

    "detector_physics": (
        "Astronomical detector physics",
        "Physical mechanisms governing detector response, "
        "sensitivity, efficiency and measurement noise.",
        ("instrumentation", "quantum_mechanics",
         "optics_photonics", "statistics"),
        ("astronomical detector", "detector sensitivity",
         "detector response", "readout noise"),
    ),

    "ccd_cmos_calibration": (
        "CCD and CMOS detector calibration",
        "Calibration of semiconductor imaging detectors "
        "for accurate astronomical measurements.",
        ("instrumentation", "optics_photonics",
         "computational_science"),
        ("CCD calibration", "CMOS detector",
         "dark frame", "flat field calibration", "bias correction"),
    ),

    "infrared_detectors": (
        "Infrared astronomical detectors",
        "Detection of infrared radiation and the physical "
        "operation of infrared astronomical instruments.",
        ("instrumentation", "optics_photonics",
         "quantum_mechanics"),
        ("infrared detector", "infrared detector array",
         "cryogenic detector", "infrared sensitivity"),
    ),

    "radio_receivers": (
        "Radio astronomical receivers",
        "Reception, amplification and processing of "
        "weak astronomical radio-frequency signals.",
        ("instrumentation", "electromagnetism",
         "observational_astronomy"),
        ("radio astronomy receiver", "receiver noise temperature",
         "radio frequency amplifier", "heterodyne receiver"),
    ),

    "xray_detectors": (
        "X-ray astronomical detectors",
        "Detection and energy measurement of astronomical "
        "X-ray photons using specialized instrumentation.",
        ("instrumentation", "high_energy_astrophysics",
         "radiation_physics"),
        ("X-ray detector", "X-ray calorimeter",
         "X-ray CCD", "X-ray detector response"),
    ),

    "gamma_ray_detectors": (
        "Gamma-ray astronomical detectors",
        "Direct and indirect detection of high-energy "
        "gamma rays and reconstruction of their properties.",
        ("instrumentation", "particle_physics",
         "high_energy_astrophysics"),
        ("gamma ray detector", "Cherenkov telescope",
         "gamma ray pair conversion", "gamma ray spectroscopy"),
    ),

    "telescope_optics": (
        "Astronomical telescope optics",
        "Optical design, image formation and performance "
        "of astronomical telescope systems.",
        ("optics_photonics", "instrumentation",
         "observational_astronomy"),
        ("telescope optical design", "reflecting telescope",
         "optical aberration", "telescope focal ratio"),
    ),

    "adaptive_optics": (
        "Astronomical adaptive optics",
        "Correction of time-dependent optical wavefront "
        "distortions using measurement and active control.",
        ("optics_photonics", "instrumentation",
         "computational_science"),
        ("adaptive optics", "deformable mirror",
         "wavefront sensor", "adaptive optics correction"),
    ),

    "atmospheric_seeing": (
        "Astronomical atmospheric seeing",
        "Image degradation caused by atmospheric "
        "refractive-index fluctuations and turbulence.",
        ("optics_photonics", "fluid_dynamics",
         "observational_astronomy"),
        ("astronomical seeing", "atmospheric turbulence",
         "Fried parameter", "wavefront distortion"),
    ),

    "point_spread_function": (
        "Astronomical point spread functions",
        "Instrumental and atmospheric responses to point "
        "sources and their influence on astronomical imaging.",
        ("optics_photonics", "instrumentation",
         "mathematics"),
        ("point spread function", "PSF modelling",
         "instrumental response", "image convolution"),
    ),

    "astronomical_image_reconstruction": (
        "Astronomical image reconstruction",
        "Computational recovery of astronomical source "
        "structure from incomplete or degraded measurements.",
        ("computational_science", "optics_photonics",
         "mathematics", "statistics"),
        ("image reconstruction", "astronomical deconvolution",
         "image restoration", "interferometric imaging"),
    ),

    "astronomical_polarimetry": (
        "Astronomical polarimetry",
        "Measurement and interpretation of astronomical "
        "radiation polarization and its physical origins.",
        ("optics_photonics", "observational_astronomy",
         "instrumentation"),
        ("astronomical polarimetry", "spectropolarimetry",
         "polarimetric calibration", "polarization measurement"),
    ),

    "survey_selection_effects": (
        "Astronomical survey selection effects",
        "Detection biases, completeness and observational "
        "selection functions in astronomical populations.",
        ("observational_astronomy", "statistics",
         "computational_science"),
        ("selection function", "survey completeness",
         "observational selection bias", "Malmquist bias"),
    ),

    "astronomical_catalogue_matching": (
        "Astronomical catalogue cross-matching",
        "Association of astronomical records using "
        "positions, uncertainties and identity evidence.",
        ("observational_astronomy", "statistics",
         "computational_science"),
        ("catalogue cross matching", "astronomical crossmatch",
         "probabilistic cross identification", "source association"),
    ),

    "time_domain_observations": (
        "Time-domain astronomical observations",
        "Observational strategies for detecting and "
        "characterizing temporally variable astronomical sources.",
        ("observational_astronomy", "statistics",
         "instrumentation"),
        ("time domain astronomy", "observational cadence",
         "transient survey", "time resolved observations"),
    ),

    "pulsar_timing": (
        "Pulsar timing measurements",
        "Precision measurements of pulsar arrival times "
        "and inference of rotational and orbital properties.",
        ("observational_astronomy", "general_relativity",
         "statistics", "compact_object_astrophysics"),
        ("pulsar timing", "pulse arrival time",
         "timing residuals", "pulsar timing array"),
    ),

    "gravitational_wave_detection": (
        "Gravitational-wave detection",
        "Measurement of gravitational-wave signals using "
        "precision instruments and statistical signal analysis.",
        ("general_relativity", "instrumentation",
         "optics_photonics", "statistics"),
        ("gravitational wave detection", "laser interferometer",
         "gravitational wave strain", "matched filtering"),
    ),

    "neutrino_detection": (
        "Astrophysical neutrino detection",
        "Detection of astrophysical neutrinos through "
        "their interactions with detector materials.",
        ("particle_physics", "astroparticle_physics",
         "instrumentation"),
        ("neutrino detection", "neutrino telescope",
         "neutrino observatory", "Cherenkov neutrino detection"),
    ),

    "observational_systematics": (
        "Astronomical observational systematic effects",
        "Instrumental, environmental and methodological "
        "effects that can systematically bias scientific results.",
        ("observational_astronomy", "statistics",
         "instrumentation"),
        ("observational systematics", "systematic uncertainty",
         "instrumental bias", "calibration uncertainty"),
    ),

    "multi_messenger_astronomy": (
        "Multi-messenger astronomy",
        "Combined investigation of astronomical sources "
        "using electromagnetic radiation, gravitational waves, "
        "neutrinos and other cosmic messengers.",
        ("observational_astronomy", "astroparticle_physics",
         "general_relativity", "high_energy_astrophysics"),
        ("multi messenger astronomy", "multimessenger observations",
         "joint astrophysical inference", "counterpart identification"),
    ),

}

