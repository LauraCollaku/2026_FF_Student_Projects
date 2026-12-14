"""Quantum, atomic, molecular and particle physics research topics."""


QUANTUM_TOPICS = {

    "quantum_states": (
        "Quantum states and wavefunctions",
        "Quantum states, probability amplitudes, "
        "observables and measurement.",
        ("quantum_mechanics", "mathematics"),
        ("quantum states", "wavefunction",
         "quantum observables", "Born rule"),
    ),

    "schrodinger_equation": (
        "Schrodinger equation",
        "Time-dependent and stationary quantum "
        "dynamics and Hamiltonian operators.",
        ("quantum_mechanics", "mathematics"),
        ("Schrodinger equation", "quantum Hamiltonian",
         "quantum eigenstates"),
    ),

    "quantum_tunnelling": (
        "Quantum tunnelling",
        "Quantum transmission through classically "
        "forbidden potential barriers.",
        ("quantum_mechanics", "nuclear_physics"),
        ("quantum tunneling", "barrier penetration",
         "Gamow factor", "tunneling probability"),
    ),

    "angular_momentum_spin": (
        "Quantum angular momentum and spin",
        "Orbital angular momentum, intrinsic spin "
        "and angular momentum coupling.",
        ("quantum_mechanics", "atomic_physics",
         "particle_physics"),
        ("quantum angular momentum", "spin coupling",
         "spin orbit interaction"),
    ),

    "quantum_statistics": (
        "Quantum statistics",
        "Statistical distributions of indistinguishable "
        "fermions and bosons.",
        ("quantum_mechanics", "statistical_mechanics"),
        ("Fermi Dirac statistics", "Bose Einstein statistics",
         "quantum distribution", "Fermi energy"),
    ),

    "pauli_exclusion": (
        "Pauli exclusion principle",
        "Antisymmetry of identical fermion states "
        "and its physical consequences.",
        ("quantum_mechanics", "statistical_mechanics"),
        ("Pauli exclusion principle", "fermion antisymmetry",
         "fermionic states"),
    ),

    "electron_degeneracy": (
        "Electron degeneracy pressure",
        "Pressure arising from the quantum statistics "
        "of dense electron matter.",
        ("quantum_mechanics", "statistical_mechanics",
         "compact_object_astrophysics"),
        ("electron degeneracy pressure",
         "degenerate electron gas", "white dwarf equation of state"),
    ),

    "neutron_degeneracy": (
        "Neutron degeneracy and dense matter",
        "Quantum statistical effects in dense neutron-rich "
        "matter, including the importance of nuclear interactions.",
        ("quantum_mechanics", "nuclear_physics",
         "compact_object_astrophysics"),
        ("neutron degeneracy", "dense nuclear matter",
         "neutron star equation of state"),
    ),

    "atomic_structure": (
        "Atomic structure and energy levels",
        "Electronic configurations, atomic orbitals "
        "and quantized atomic energy levels.",
        ("atomic_physics", "quantum_mechanics"),
        ("atomic energy levels", "electronic configuration",
         "atomic structure"),
    ),

    "atomic_transitions": (
        "Atomic radiative transitions",
        "Transitions between atomic states through "
        "photon emission and absorption.",
        ("atomic_physics", "quantum_mechanics",
         "radiation_physics", "optics_photonics"),
        ("atomic transitions", "Einstein coefficients",
         "selection rules", "oscillator strength"),
    ),

    "hydrogen_spectrum": (
        "Hydrogen atomic spectrum",
        "Hydrogen energy levels and spectral series, "
        "including Lyman, Balmer and Paschen transitions.",
        ("atomic_physics", "quantum_mechanics",
         "optics_photonics"),
        ("hydrogen spectrum", "Balmer series",
         "Lyman series", "Paschen series"),
    ),

    "atomic_ionization": (
        "Atomic ionization",
        "Removal of bound electrons through radiative "
        "and collisional processes.",
        ("atomic_physics", "plasma_physics",
         "radiation_physics"),
        ("photoionization", "collisional ionization",
         "ionization potential"),
    ),

    "atomic_recombination": (
        "Atomic recombination",
        "Electron capture by ions and the resulting "
        "atomic and radiative processes.",
        ("atomic_physics", "plasma_physics",
         "radiation_physics"),
        ("radiative recombination",
         "dielectronic recombination", "recombination lines"),
    ),

    "ionization_equilibrium": (
        "Ionization equilibrium",
        "Ionization populations determined by thermal, "
        "radiative and collisional processes.",
        ("atomic_physics", "thermodynamics",
         "plasma_physics"),
        ("Saha equation", "ionization equilibrium",
         "photoionization equilibrium"),
    ),

    "zeeman_effect": (
        "Zeeman effect",
        "Magnetic-field-induced changes and splitting "
        "of atomic energy levels and spectral lines.",
        ("atomic_physics", "electromagnetism",
         "optics_photonics"),
        ("Zeeman splitting", "Zeeman effect",
         "spectropolarimetry"),
    ),

    "stark_effect": (
        "Stark effect",
        "Electric-field-induced shifts and splitting "
        "of atomic and molecular energy levels.",
        ("atomic_physics", "electromagnetism",
         "optics_photonics"),
        ("Stark effect", "Stark broadening",
         "electric field splitting"),
    ),

    "molecular_energy_levels": (
        "Molecular energy levels",
        "Electronic, vibrational and rotational "
        "quantum states of molecules.",
        ("molecular_physics", "quantum_mechanics",
         "chemistry"),
        ("molecular energy levels", "rotational transitions",
         "vibrational transitions"),
    ),

    "molecular_spectroscopy": (
        "Molecular spectroscopy",
        "Spectroscopic investigation of molecular "
        "structure, transitions and populations.",
        ("molecular_physics", "optics_photonics",
         "astrochemistry"),
        ("molecular spectroscopy", "rovibrational spectrum",
         "molecular emission lines"),
    ),

    "standard_model": (
        "Standard Model of particle physics",
        "Elementary fermions, gauge bosons, the Higgs "
        "field and electromagnetic, weak and strong interactions.",
        ("particle_physics", "quantum_field_theory"),
        ("Standard Model", "elementary particles",
         "gauge interactions", "Higgs field"),
    ),

    "quantum_electrodynamics": (
        "Quantum electrodynamics",
        "Quantum field description of electromagnetic "
        "interactions between charged particles and photons.",
        ("quantum_field_theory", "particle_physics",
         "electromagnetism"),
        ("quantum electrodynamics", "QED",
         "photon electron interaction"),
    ),

    "quantum_chromodynamics": (
        "Quantum chromodynamics",
        "Strong interactions, quarks, gluons, "
        "colour charge and confinement.",
        ("quantum_field_theory", "particle_physics",
         "nuclear_physics"),
        ("quantum chromodynamics", "QCD",
         "quark confinement", "gluon interactions"),
    ),

    "weak_interactions": (
        "Weak nuclear interactions",
        "Weak interactions, flavour-changing processes "
        "and their role in particle and nuclear reactions.",
        ("particle_physics", "nuclear_physics",
         "quantum_field_theory"),
        ("weak interaction", "weak decay",
         "charged current", "neutral current"),
    ),

    "pair_production": (
        "Particle-antiparticle pair production",
        "Creation of particle-antiparticle pairs "
        "through energetically allowed interactions.",
        ("particle_physics", "quantum_field_theory",
         "high_energy_astrophysics"),
        ("pair production", "electron positron pairs",
         "photon photon pair production"),
    ),

    "particle_annihilation": (
        "Particle-antiparticle annihilation",
        "Annihilation processes and the resulting "
        "particle and radiation products.",
        ("particle_physics", "quantum_field_theory",
         "high_energy_astrophysics"),
        ("particle annihilation", "positron annihilation",
         "511 keV emission"),
    ),

    "neutrino_physics": (
        "Neutrino physics",
        "Neutrino properties, interactions, masses "
        "and astrophysical production mechanisms.",
        ("particle_physics", "astroparticle_physics"),
        ("neutrino physics", "astrophysical neutrinos",
         "neutrino production", "neutrino interactions"),
    ),

    "neutrino_oscillations": (
        "Neutrino oscillations",
        "Quantum flavour evolution and mixing "
        "of neutrino mass eigenstates.",
        ("particle_physics", "quantum_mechanics",
         "astroparticle_physics"),
        ("neutrino oscillations", "neutrino mixing",
         "PMNS matrix", "MSW effect"),
    ),

    "cosmic_ray_physics": (
        "Cosmic-ray physics",
        "Origin, acceleration, propagation and "
        "interactions of energetic cosmic particles.",
        ("astroparticle_physics", "particle_physics",
         "high_energy_astrophysics"),
        ("cosmic rays", "cosmic ray acceleration",
         "cosmic ray propagation"),
    ),

    "particle_acceleration": (
        "Astrophysical particle acceleration",
        "Acceleration of charged particles through "
        "shocks, electromagnetic fields and plasma processes.",
        ("plasma_physics", "astroparticle_physics",
         "electromagnetism"),
        ("particle acceleration", "Fermi acceleration",
         "diffusive shock acceleration",
         "magnetic reconnection acceleration"),
    ),

    "dark_matter_candidates": (
        "Particle dark matter candidates",
        "Hypothetical particle explanations for dark matter, "
        "their theoretical properties and observational constraints.",
        ("particle_physics", "cosmology",
         "astroparticle_physics"),
        ("dark matter candidates", "WIMP dark matter",
         "axion dark matter", "sterile neutrino dark matter"),
    ),

    "quantum_fields_curved_spacetime": (
        "Quantum fields in curved spacetime",
        "Quantum field theory on classical curved "
        "spacetime backgrounds and semiclassical effects.",
        ("quantum_field_theory", "general_relativity",
         "mathematics"),
        ("quantum fields in curved spacetime",
         "semiclassical gravity", "Hawking radiation",
         "Unruh effect"),
    ),

}

