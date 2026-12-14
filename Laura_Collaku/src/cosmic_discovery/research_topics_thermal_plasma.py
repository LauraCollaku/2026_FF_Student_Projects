"""Thermodynamics, statistical mechanics, fluid and plasma physics."""


THERMAL_PLASMA_TOPICS = {

    "thermodynamic_laws": (
        "Laws of thermodynamics",
        "Fundamental relationships between energy, heat, "
        "work, temperature and entropy.",
        ("thermodynamics", "statistical_mechanics"),
        ("laws of thermodynamics", "thermodynamic equilibrium",
         "internal energy", "thermodynamic entropy"),
    ),

    "equations_of_state": (
        "Equations of state",
        "Relationships between pressure, density, temperature "
        "and composition under different physical conditions.",
        ("thermodynamics", "statistical_mechanics",
         "mathematics"),
        ("equation of state", "pressure density relation",
         "thermodynamic state variables"),
    ),

    "ideal_gas_physics": (
        "Ideal gas physics",
        "Thermodynamic properties of dilute gases "
        "and the ideal gas approximation.",
        ("thermodynamics", "statistical_mechanics"),
        ("ideal gas law", "ideal gas equation of state",
         "mean molecular weight"),
    ),

    "statistical_ensembles": (
        "Statistical ensembles",
        "Microcanonical, canonical and grand canonical "
        "descriptions of physical systems.",
        ("statistical_mechanics", "thermodynamics",
         "mathematics"),
        ("statistical ensemble", "partition function",
         "canonical ensemble", "grand canonical ensemble"),
    ),

    "maxwell_boltzmann_distribution": (
        "Maxwell-Boltzmann distribution",
        "Classical equilibrium distributions of particle "
        "velocities and kinetic energies.",
        ("statistical_mechanics", "thermodynamics"),
        ("Maxwell Boltzmann distribution",
         "thermal velocity distribution",
         "particle energy distribution"),
    ),

    "entropy_free_energy": (
        "Entropy and free energy",
        "Statistical and thermodynamic entropy, free energy "
        "and equilibrium conditions.",
        ("thermodynamics", "statistical_mechanics"),
        ("Boltzmann entropy", "Gibbs free energy",
         "Helmholtz free energy", "entropy production"),
    ),

    "adiabatic_processes": (
        "Adiabatic thermodynamic processes",
        "Compression and expansion in the absence "
        "of heat exchange with the surroundings.",
        ("thermodynamics", "fluid_dynamics"),
        ("adiabatic expansion", "adiabatic compression",
         "adiabatic index", "adiabatic temperature gradient"),
    ),

    "thermal_conduction": (
        "Thermal conduction",
        "Heat transport through temperature gradients "
        "and microscopic particle interactions.",
        ("thermodynamics", "statistical_mechanics",
         "plasma_physics"),
        ("thermal conduction", "thermal conductivity",
         "conductive heat transport"),
    ),

    "thermal_convection": (
        "Thermal convection",
        "Energy transport by bulk fluid motion "
        "and buoyancy-driven instabilities.",
        ("thermodynamics", "fluid_dynamics",
         "stellar_astrophysics"),
        ("thermal convection", "convective energy transport",
         "Schwarzschild criterion", "mixing length theory"),
    ),

    "hydrostatic_equilibrium": (
        "Hydrostatic equilibrium",
        "Mechanical balance between pressure gradients "
        "and gravitational forces in fluids.",
        ("classical_mechanics", "fluid_dynamics",
         "stellar_astrophysics", "planetary_science"),
        ("hydrostatic equilibrium", "hydrostatic balance",
         "pressure gradient", "stellar structure equations"),
    ),

    "thermal_equilibrium": (
        "Thermal equilibrium",
        "Conditions governing temperature equilibrium "
        "and the balance of energy exchange.",
        ("thermodynamics", "statistical_mechanics"),
        ("thermal equilibrium", "thermal balance",
         "local thermodynamic equilibrium"),
    ),

    "thermal_instabilities": (
        "Thermal instabilities",
        "Growth of thermal perturbations through "
        "temperature-dependent heating and cooling processes.",
        ("thermodynamics", "fluid_dynamics",
         "interstellar_medium"),
        ("thermal instability", "Field criterion",
         "radiative cooling instability"),
    ),

    "fluid_conservation_equations": (
        "Fluid conservation equations",
        "Continuum conservation equations governing "
        "mass, momentum and energy transport.",
        ("fluid_dynamics", "mathematics",
         "classical_mechanics"),
        ("continuity equation", "fluid momentum equation",
         "Euler fluid equations", "fluid energy equation"),
    ),

    "navier_stokes_equations": (
        "Navier-Stokes equations",
        "Governing equations for viscous fluid motion "
        "and momentum transport.",
        ("fluid_dynamics", "mathematics",
         "computational_science"),
        ("Navier Stokes equations", "viscous fluid dynamics",
         "momentum transport", "fluid viscosity"),
    ),

    "compressible_flow": (
        "Compressible fluid dynamics",
        "Fluid motion involving significant variations "
        "in density, pressure and temperature.",
        ("fluid_dynamics", "thermodynamics",
         "mathematics"),
        ("compressible flow", "compressible hydrodynamics",
         "Mach number", "supersonic flow"),
    ),

    "acoustic_waves": (
        "Acoustic waves in astrophysical fluids",
        "Propagation of pressure disturbances "
        "and sound waves through astrophysical matter.",
        ("fluid_dynamics", "thermodynamics",
         "stellar_astrophysics"),
        ("acoustic waves", "sound speed",
         "pressure waves", "acoustic oscillations"),
    ),

    "fluid_turbulence": (
        "Fluid turbulence",
        "Nonlinear fluid motion, turbulent cascades "
        "and energy dissipation across spatial scales.",
        ("fluid_dynamics", "mathematics",
         "computational_science"),
        ("fluid turbulence", "Kolmogorov turbulence",
         "turbulent cascade", "Reynolds number"),
    ),

    "shock_wave_physics": (
        "Astrophysical shock waves",
        "Rapid transitions in fluid properties "
        "and the conservation relations across shocks.",
        ("fluid_dynamics", "thermodynamics",
         "high_energy_astrophysics"),
        ("astrophysical shocks", "Rankine Hugoniot conditions",
         "shock heating", "shock propagation"),
    ),

    "fluid_instabilities": (
        "Hydrodynamic instabilities",
        "Growth of perturbations in fluids driven "
        "by shear, acceleration or density stratification.",
        ("fluid_dynamics", "mathematics"),
        ("Kelvin Helmholtz instability",
         "Rayleigh Taylor instability",
         "hydrodynamic instability"),
    ),

    "jeans_instability": (
        "Jeans gravitational instability",
        "Gravitational growth of density perturbations "
        "in matter subject to pressure support.",
        ("classical_mechanics", "fluid_dynamics",
         "interstellar_medium", "mathematics"),
        ("Jeans instability", "Jeans mass",
         "Jeans length", "gravitational fragmentation"),
    ),

    "plasma_fundamentals": (
        "Fundamental plasma physics",
        "Collective behaviour of ionized matter, "
        "quasineutrality, Debye shielding and plasma oscillations.",
        ("plasma_physics", "electromagnetism",
         "statistical_mechanics"),
        ("plasma physics", "Debye length",
         "plasma frequency", "quasineutrality"),
    ),

    "charged_particle_motion": (
        "Charged particle motion in electromagnetic fields",
        "Particle trajectories, gyration and drift "
        "in electric and magnetic fields.",
        ("plasma_physics", "electromagnetism",
         "classical_mechanics"),
        ("Lorentz force", "Larmor radius",
         "cyclotron motion", "charged particle drift"),
    ),

    "plasma_kinetic_theory": (
        "Plasma kinetic theory",
        "Distribution-function descriptions of plasma "
        "and collective particle dynamics.",
        ("plasma_physics", "statistical_mechanics",
         "mathematics"),
        ("Vlasov equation", "plasma kinetic theory",
         "particle distribution function", "Landau damping"),
    ),

    "magnetohydrodynamics": (
        "Magnetohydrodynamics",
        "Coupled dynamics of electrically conducting "
        "fluids and electromagnetic fields.",
        ("plasma_physics", "electromagnetism",
         "fluid_dynamics", "mathematics"),
        ("magnetohydrodynamics", "MHD equations",
         "magnetic induction equation", "ideal MHD"),
    ),

    "magnetic_flux_freezing": (
        "Magnetic flux freezing",
        "Transport of magnetic flux by conducting "
        "fluids in the ideal magnetohydrodynamic limit.",
        ("plasma_physics", "electromagnetism",
         "fluid_dynamics"),
        ("magnetic flux freezing", "frozen in magnetic field",
         "magnetic Reynolds number"),
    ),

    "plasma_waves": (
        "Plasma and magnetohydrodynamic waves",
        "Collective wave modes in plasmas, including "
        "Alfven and magnetosonic waves.",
        ("plasma_physics", "electromagnetism",
         "fluid_dynamics"),
        ("Alfven waves", "magnetosonic waves",
         "plasma wave dispersion", "Langmuir waves"),
    ),

    "magnetic_reconnection": (
        "Magnetic reconnection",
        "Changes in magnetic field connectivity "
        "and conversion of magnetic energy in plasmas.",
        ("plasma_physics", "electromagnetism",
         "high_energy_astrophysics"),
        ("magnetic reconnection", "reconnection rate",
         "magnetic energy release", "reconnection heating"),
    ),

    "magnetorotational_instability": (
        "Magnetorotational instability",
        "Instability in differentially rotating magnetized "
        "fluids and its role in angular momentum transport.",
        ("plasma_physics", "fluid_dynamics",
         "high_energy_astrophysics"),
        ("magnetorotational instability", "MRI turbulence",
         "accretion disk turbulence",
         "magnetic angular momentum transport"),
    ),

    "magnetic_dynamos": (
        "Astrophysical magnetic dynamos",
        "Generation and maintenance of magnetic fields "
        "through electrically conducting fluid motion.",
        ("plasma_physics", "electromagnetism",
         "fluid_dynamics"),
        ("astrophysical dynamo", "magnetic dynamo",
         "mean field dynamo", "magnetic field amplification"),
    ),

    "relativistic_mhd": (
        "Relativistic magnetohydrodynamics",
        "Magnetized fluid dynamics incorporating "
        "special or general relativistic effects.",
        ("plasma_physics", "special_relativity",
         "general_relativity", "computational_science"),
        ("relativistic magnetohydrodynamics",
         "general relativistic MHD", "GRMHD",
         "relativistic plasma simulation"),
    ),

}

