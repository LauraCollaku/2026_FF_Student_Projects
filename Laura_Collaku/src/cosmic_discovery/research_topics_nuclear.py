"""Nuclear physics and astrophysical nucleosynthesis research topics."""


NUCLEAR_TOPICS = {

    "nuclear_structure": (
        "Atomic nuclear structure",
        "Nuclear composition, nuclear forces, shell structure "
        "and nuclear stability.",
        ("nuclear_physics", "quantum_mechanics"),
        ("nuclear structure", "nuclear shell model",
         "nuclear stability", "nuclear forces"),
    ),

    "nuclear_binding_energy": (
        "Nuclear binding energy",
        "Nuclear mass defects, binding energies and "
        "the energetics of nuclear transformations.",
        ("nuclear_physics", "special_relativity"),
        ("nuclear binding energy", "mass defect",
         "binding energy per nucleon", "nuclear masses"),
    ),

    "nuclear_reaction_kinetics": (
        "Nuclear reaction kinetics",
        "Nuclear reaction rates, cross sections and "
        "their dependence on physical conditions.",
        ("nuclear_physics", "statistical_mechanics",
         "mathematics"),
        ("nuclear reaction rates", "reaction cross section",
         "thermonuclear reaction rates"),
    ),

    "coulomb_barrier": (
        "Coulomb barrier and nuclear penetration",
        "Electrostatic repulsion between nuclei and "
        "quantum penetration of nuclear reaction barriers.",
        ("nuclear_physics", "quantum_mechanics",
         "electromagnetism"),
        ("Coulomb barrier", "Gamow factor",
         "Gamow peak", "nuclear tunneling"),
    ),

    "nuclear_fusion": (
        "Nuclear fusion",
        "Fusion reactions between atomic nuclei "
        "and their energy production.",
        ("nuclear_physics", "stellar_astrophysics",
         "plasma_physics"),
        ("nuclear fusion", "thermonuclear fusion",
         "fusion reactions", "fusion energy"),
    ),

    "proton_proton_chain": (
        "Proton-proton chain",
        "Hydrogen-burning reaction networks converting "
        "hydrogen into helium through proton-proton reactions.",
        ("nuclear_physics", "stellar_astrophysics",
         "particle_physics"),
        ("proton proton chain", "pp chain",
         "solar hydrogen burning", "pp neutrinos"),
    ),

    "cno_cycle": (
        "Carbon-nitrogen-oxygen cycle",
        "Catalytic hydrogen-burning reactions involving "
        "carbon, nitrogen and oxygen nuclei.",
        ("nuclear_physics", "stellar_astrophysics"),
        ("CNO cycle", "CNO burning",
         "catalytic hydrogen burning", "CNO neutrinos"),
    ),

    "triple_alpha_process": (
        "Triple-alpha process",
        "Helium-burning reactions producing carbon "
        "through intermediate nuclear states.",
        ("nuclear_physics", "stellar_astrophysics"),
        ("triple alpha process", "helium burning",
         "Hoyle state", "carbon nucleosynthesis"),
    ),

    "advanced_stellar_burning": (
        "Advanced stellar nuclear burning",
        "Advanced burning stages in massive stars, "
        "including carbon, neon, oxygen and silicon burning.",
        ("nuclear_physics", "stellar_astrophysics"),
        ("carbon burning", "neon burning",
         "oxygen burning", "silicon burning"),
    ),

    "alpha_capture": (
        "Alpha-capture reactions",
        "Nuclear reactions involving helium nuclei "
        "and their role in element synthesis.",
        ("nuclear_physics", "stellar_astrophysics"),
        ("alpha capture", "alpha process",
         "alpha chain", "alpha element nucleosynthesis"),
    ),

    "neutron_capture": (
        "Neutron-capture reactions",
        "Neutron absorption by nuclei and the formation "
        "of heavier isotopes.",
        ("nuclear_physics", "stellar_astrophysics"),
        ("neutron capture", "neutron capture cross section",
         "neutron induced reactions"),
    ),

    "s_process": (
        "Slow neutron-capture nucleosynthesis",
        "Heavy-element production through neutron capture "
        "on timescales generally longer than competing "
        "beta-decay timescales.",
        ("nuclear_physics", "stellar_astrophysics"),
        ("s-process", "slow neutron capture",
         "AGB nucleosynthesis", "s-process abundances"),
    ),

    "r_process": (
        "Rapid neutron-capture nucleosynthesis",
        "Heavy-element production through rapid neutron "
        "capture in neutron-rich astrophysical environments.",
        ("nuclear_physics", "compact_object_astrophysics",
         "high_energy_astrophysics"),
        ("r-process", "rapid neutron capture",
         "neutron rich ejecta", "r-process abundances"),
    ),

    "proton_rich_nucleosynthesis": (
        "Proton-rich nucleosynthesis",
        "Astrophysical production mechanisms for "
        "proton-rich isotopes, including photodisintegration "
        "and proton-capture reaction pathways.",
        ("nuclear_physics", "stellar_astrophysics",
         "high_energy_astrophysics"),
        ("p-process", "gamma process",
         "rp-process", "proton rich nuclei"),
    ),

    "primordial_nucleosynthesis": (
        "Big Bang nucleosynthesis",
        "Formation of light nuclei in the early universe "
        "and its cosmological implications.",
        ("nuclear_physics", "cosmology",
         "particle_physics"),
        ("Big Bang nucleosynthesis",
         "primordial abundances", "primordial helium",
         "cosmological lithium problem"),
    ),

    "explosive_nucleosynthesis": (
        "Explosive nucleosynthesis",
        "Nuclear transformations in rapidly evolving "
        "high-temperature astrophysical environments.",
        ("nuclear_physics", "stellar_astrophysics",
         "high_energy_astrophysics"),
        ("explosive nucleosynthesis",
         "supernova nucleosynthesis",
         "explosive nuclear burning"),
    ),

    "radioactive_decay": (
        "Radioactive nuclear decay",
        "Unstable nuclear transformations, decay rates, "
        "half-lives and decay energy release.",
        ("nuclear_physics", "particle_physics"),
        ("radioactive decay", "nuclear half life",
         "alpha decay", "beta decay", "gamma decay"),
    ),

    "radioactive_heating": (
        "Astrophysical radioactive heating",
        "Energy deposition from radioactive isotopes "
        "and its contribution to astrophysical emission.",
        ("nuclear_physics", "radiation_physics",
         "high_energy_astrophysics"),
        ("radioactive heating", "radioactive energy deposition",
         "nickel 56 decay", "kilonova heating"),
    ),

    "electron_capture": (
        "Electron capture in nuclear matter",
        "Weak-interaction processes converting protons "
        "within nuclei or dense matter into neutrons.",
        ("nuclear_physics", "particle_physics",
         "compact_object_astrophysics"),
        ("electron capture", "stellar core deleptonization",
         "electron capture rates"),
    ),

    "nuclear_statistical_equilibrium": (
        "Nuclear statistical equilibrium",
        "Equilibrium nuclear abundances under conditions "
        "where strong and electromagnetic nuclear reactions "
        "establish detailed balance.",
        ("nuclear_physics", "statistical_mechanics",
         "thermodynamics"),
        ("nuclear statistical equilibrium",
         "NSE abundances", "nuclear equilibrium composition"),
    ),

    "dense_nuclear_matter": (
        "Dense nuclear matter",
        "Properties, interactions and possible phases "
        "of matter at extreme nuclear densities.",
        ("nuclear_physics", "particle_physics",
         "compact_object_astrophysics"),
        ("dense nuclear matter", "nuclear equation of state",
         "supranuclear density", "nuclear symmetry energy"),
    ),

    "nuclear_photodisintegration": (
        "Nuclear photodisintegration",
        "Photon-induced nuclear breakup and its "
        "role in energetic astrophysical environments.",
        ("nuclear_physics", "radiation_physics",
         "stellar_astrophysics"),
        ("photodisintegration", "nuclear photodisintegration",
         "photodisintegration of iron"),
    ),

    "nuclear_reaction_networks": (
        "Nuclear reaction networks",
        "Coupled abundance evolution equations "
        "and computational nuclear reaction modelling.",
        ("nuclear_physics", "mathematics",
         "computational_science"),
        ("nuclear reaction network", "abundance evolution",
         "nucleosynthesis simulation", "reaction network solver"),
    ),

    "stellar_neutrino_losses": (
        "Stellar neutrino energy losses",
        "Neutrino emission processes that transport "
        "energy away from stellar interiors.",
        ("nuclear_physics", "particle_physics",
         "stellar_astrophysics"),
        ("neutrino cooling", "stellar neutrino losses",
         "thermal neutrino emission", "plasma neutrinos"),
    ),

    "isotopic_abundances": (
        "Astrophysical isotopic abundances",
        "Isotopic compositions as evidence of "
        "nuclear processing and astrophysical evolution.",
        ("nuclear_physics", "chemistry",
         "observational_astronomy"),
        ("isotopic abundances", "isotope ratios",
         "nucleosynthetic signatures", "isotopic composition"),
    ),

}

