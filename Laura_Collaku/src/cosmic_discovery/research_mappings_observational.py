"""Scientific research mappings for observational classifications."""

from .research_mapping_catalogue import include


OBSERVATIONAL_MAPPINGS = {

    "Electromagnetic source": (

        include(
            "electromagnetic_wave_propagation",
            "Electromagnetic wave physics provides a "
            "foundation for interpreting observed radiation."
        ),

        include(
            "photon_physics",
            "Photon energy and momentum connect radiation "
            "measurements with microscopic physical processes."
        ),

        include(
            "spectral_energy_distribution",
            "Spectral distributions help characterize "
            "astronomical radiation sources."
        ),

        include(
            "photon_detection",
            "Photon detection determines important "
            "instrumental measurement limitations."
        ),

        include(
            "flux_calibration",
            "Calibrated radiation measurements support "
            "quantitative scientific interpretation."
        ),

        include(
            "observational_systematics",
            "Instrumental and methodological effects "
            "may influence observed radiation properties."
        ),

        include(
            "uncertainty_propagation",
            "Measurement uncertainties must be propagated "
            "into inferred physical quantities."
        ),

    ),

    "Radio source": (

        include(
            "radio_receivers",
            "Radio receiver technology determines "
            "important observational capabilities."
        ),

        include(
            "radio_interferometry",
            "Interferometry can constrain the spatial "
            "structure of radio-emitting sources."
        ),

        include(
            "synchrotron_radiation",
            "Synchrotron radiation is one possible "
            "mechanism producing astronomical radio emission."
        ),

        include(
            "bremsstrahlung",
            "Thermal free-free radiation can contribute "
            "to astronomical radio emission."
        ),

        include(
            "scientific_signal_processing",
            "Signal processing supports recovery "
            "of weak astronomical radio signals."
        ),

    ),

    "Microwave source": (

        include(
            "radio_receivers",
            "Sensitive microwave receivers enable "
            "measurements of astronomical radiation."
        ),

        include(
            "blackbody_radiation",
            "Thermal radiation models provide a "
            "reference for interpreting microwave spectra."
        ),

        include(
            "molecular_spectroscopy",
            "Molecular rotational transitions may "
            "contribute to astronomical microwave spectra."
        ),

        include(
            "flux_calibration",
            "Calibration is essential to quantitative "
            "microwave radiation measurements."
        ),

    ),

    "Infrared source": (

        include(
            "infrared_detectors",
            "Infrared detector physics determines "
            "instrument sensitivity and measurement noise."
        ),

        include(
            "blackbody_radiation",
            "Thermal emission provides one framework "
            "for interpreting infrared radiation."
        ),

        include(
            "interstellar_dust",
            "Dust absorption and thermal emission "
            "may influence infrared observations."
        ),

        include(
            "molecular_spectroscopy",
            "Molecular vibrational and rotational "
            "transitions can produce infrared features."
        ),

        include(
            "radiative_transfer",
            "Radiative transfer models help interpret "
            "infrared emission and absorption."
        ),

    ),

    "Optical source": (

        include(
            "astronomical_photometry",
            "Optical photometry measures "
            "astronomical brightness and colour."
        ),

        include(
            "astronomical_spectroscopy",
            "Optical spectra constrain "
            "possible physical emission mechanisms."
        ),

        include(
            "telescope_optics",
            "Telescope optics influences "
            "the quality of astronomical measurements."
        ),

        include(
            "atmospheric_seeing",
            "Atmospheric turbulence may degrade "
            "ground-based optical observations."
        ),

        include(
            "dust_extinction_reddening",
            "Intervening dust can modify "
            "observed optical brightness and colour."
        ),

    ),

    "Ultraviolet source": (

        include(
            "atomic_transitions",
            "Atomic transitions may produce "
            "ultraviolet spectral features."
        ),

        include(
            "atomic_ionization",
            "Sufficiently energetic ultraviolet photons "
            "can ionize susceptible atoms."
        ),

        include(
            "radiative_transfer",
            "Radiation propagation influences "
            "observed ultraviolet spectra."
        ),

        include(
            "dust_extinction_reddening",
            "Intervening dust may substantially "
            "modify ultraviolet radiation."
        ),

        include(
            "detector_physics",
            "Detector response constrains the "
            "interpretation of ultraviolet observations."
        ),

    ),

    "X-ray source": (

        include(
            "xray_detectors",
            "X-ray detector response determines "
            "important observational constraints."
        ),

        include(
            "bremsstrahlung",
            "Hot ionized matter may produce "
            "thermal X-ray continuum emission."
        ),

        include(
            "inverse_compton_scattering",
            "Compton upscattering is a possible "
            "mechanism producing X-ray radiation."
        ),

        include(
            "spectral_line_formation",
            "X-ray spectral features can constrain "
            "physical conditions in emitting material."
        ),

        include(
            "spectral_diagnostics",
            "X-ray spectral diagnostics can help "
            "distinguish competing physical models."
        ),

        include(
            "opacity_optical_depth",
            "Absorbing material can modify "
            "the observed X-ray spectrum."
        ),

    ),

    "Gamma-ray source": (

        include(
            "gamma_ray_detectors",
            "Specialized detectors enable "
            "high-energy photon measurements."
        ),

        include(
            "particle_acceleration",
            "Energetic particle populations may "
            "contribute to gamma-ray production."
        ),

        include(
            "inverse_compton_scattering",
            "Inverse Compton scattering is a possible "
            "high-energy emission mechanism."
        ),

        include(
            "pair_production",
            "Pair-production interactions can "
            "influence gamma-ray propagation."
        ),

        include(
            "relativistic_energy_momentum",
            "Relativistic energy and momentum relations "
            "describe high-energy particle interactions."
        ),

        include(
            "statistical_model_selection",
            "Competing gamma-ray emission mechanisms "
            "require quantitative scientific comparison."
        ),

        include(
            "multi_messenger_astronomy",
            "Complementary observations may constrain "
            "high-energy particle production models."
        ),

    ),

    "Variable source": (

        include(
            "time_series_analysis",
            "Time-series analysis characterizes "
            "temporal changes in observed emission."
        ),

        include(
            "time_domain_observations",
            "Observational cadence influences "
            "the measurement of source variability."
        ),

        include(
            "fourier_analysis",
            "Frequency-domain methods can identify "
            "periodic and quasiperiodic behaviour."
        ),

        include(
            "gaussian_processes",
            "Gaussian process models can represent "
            "correlated astronomical variability."
        ),

        include(
            "statistical_hypothesis_testing",
            "Statistical testing helps distinguish "
            "physical variability from measurement noise."
        ),

    ),

    "Variable star": (

        include(
            "astronomical_photometry",
            "Photometric measurements characterize "
            "stellar brightness variations."
        ),

        include(
            "stellar_evolution_tracks",
            "Evolutionary models provide context "
            "for possible causes of stellar variability."
        ),

        include(
            "statistical_regression",
            "Model fitting can constrain "
            "stellar variability parameters."
        ),

    ),

    "Pulsating variable star": (

        include(
            "stellar_oscillations",
            "Stellar oscillation modes are central "
            "to pulsating-variable-star physics."
        ),

        include(
            "acoustic_waves",
            "Pressure waves provide a framework "
            "for investigating acoustic pulsation modes."
        ),

        include(
            "stellar_structure",
            "Internal stellar structure influences "
            "characteristic oscillation frequencies."
        ),

        include(
            "thermal_convection",
            "Convection may influence "
            "stellar pulsation and energy transport."
        ),

        include(
            "opacity_optical_depth",
            "Opacity variations can contribute "
            "to the driving of some stellar pulsations."
        ),

    ),

    "Cepheid variable": (

        include(
            "standard_candles",
            "Calibrated period-luminosity relations "
            "support Cepheid distance measurements."
        ),

        include(
            "cosmic_distance_ladder",
            "Cepheid variables contribute to "
            "astronomical distance calibration."
        ),

        include(
            "metallicity",
            "Chemical composition can influence "
            "Cepheid properties and distance calibration."
        ),

        include(
            "stellar_oscillations",
            "Radial pulsation is fundamental "
            "to Cepheid variability."
        ),

    ),

    "RR Lyrae variable": (

        include(
            "standard_candles",
            "Calibrated RR Lyrae luminosity relations "
            "support astronomical distance measurements."
        ),

        include(
            "metallicity",
            "Chemical composition influences "
            "RR Lyrae luminosity calibrations."
        ),

        include(
            "hertzsprung_russell_diagram",
            "Horizontal-branch evolutionary context "
            "helps explain RR Lyrae stellar populations."
        ),

        include(
            "galactic_stellar_populations",
            "RR Lyrae variables provide tracers "
            "of old stellar populations."
        ),

    ),

    "Mira variable": (

        include(
            "stellar_mass_loss",
            "Mass loss is important "
            "in the evolution of Mira variables."
        ),

        include(
            "dust_grain_formation",
            "Cool circumstellar material may "
            "provide conditions for dust formation."
        ),

        include(
            "molecular_spectroscopy",
            "Molecular spectral features constrain "
            "cool stellar atmospheric properties."
        ),

        include(
            "stellar_oscillations",
            "Large-amplitude pulsations determine "
            "important aspects of Mira variability."
        ),

        include(
            "standard_candles",
            "Calibrated Mira period-luminosity relations "
            "can support distance estimation."
        ),

    ),

    "Emission-line source": (

        include(
            "atomic_transitions",
            "Atomic radiative transitions can "
            "produce characteristic emission lines."
        ),

        include(
            "spectral_line_formation",
            "Line formation models investigate "
            "the origins of emission features."
        ),

        include(
            "spectral_line_broadening",
            "Line profiles constrain possible "
            "thermal, dynamical and collisional effects."
        ),

        include(
            "spectral_diagnostics",
            "Emission-line ratios can constrain "
            "physical conditions in emitting material."
        ),

        include(
            "astronomical_spectroscopy",
            "Spectroscopic observations measure "
            "emission-line wavelengths and intensities."
        ),

        include(
            "wavelength_calibration",
            "Accurate wavelength calibration supports "
            "spectral identification and velocity inference."
        ),

    ),

    "Polarized radiation source": (

        include(
            "optical_polarization",
            "Polarization physics provides a "
            "foundation for interpreting polarized radiation."
        ),

        include(
            "astronomical_polarimetry",
            "Polarimetric measurements constrain "
            "the properties of polarized emission."
        ),

        include(
            "faraday_rotation",
            "Faraday rotation may modify polarization "
            "during propagation through magnetized plasma."
        ),

        include(
            "synchrotron_radiation",
            "Synchrotron emission is one possible "
            "origin of polarized astronomical radiation."
        ),

        include(
            "mie_scattering",
            "Scattering by particles may produce "
            "or modify observed polarization."
        ),

    ),

}

