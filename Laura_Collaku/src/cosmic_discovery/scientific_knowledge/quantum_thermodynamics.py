"""Quantum fields and black-hole thermodynamics."""

SCIENTIFIC_REFERENCES = {

    "wald_thermodynamics": {
        "author": "Robert M. Wald",
        "title": "The Thermodynamics of Black Holes",
        "year": 2001,
        "url": "https://doi.org/10.12942/lrr-2001-6",
        "source_type": "scientific_review",
    },

    "preskill_curved_spacetime": {
        "author": "John Preskill",
        "title": "Quantum Field Theory in Curved Spacetime",
        "year": 1990,
        "url": "https://preskill.caltech.edu/notes.html",
        "source_type": "graduate_lecture_notes",
    },

    "jacobson_hawking": {
        "author": "Ted Jacobson",
        "title": (
            "Introduction to Quantum Fields in Curved "
            "Spacetime and the Hawking Effect"
        ),
        "year": 2003,
        "url": "https://arxiv.org/abs/gr-qc/0308048",
        "source_type": "scientific_lecture_notes",
    },
}


def equation(key, name, latex, symbols):

    return {
        "equation_id": key,
        "name": name,
        "latex": latex,
        "symbols": symbols,
    }


def derivation(title, steps, limitation):

    return {
        "title": title,
        "level": "advanced",
        "steps": [
            {
                "explanation": explanation,
                "latex": latex,
            }
            for explanation, latex in steps
        ],
        "limitation": limitation,
    }


SCIENTIFIC_KNOWLEDGE = {

    # ========================================================
    # BLACK HOLE THERMODYNAMICS
    # ========================================================

    "black_hole_thermodynamics": {

        "title": "Black-hole thermodynamics",

        "scientific_scope": "general_theory",

        "knowledge_status": "semiclassical_theory",

        "editorial_status": "draft",

        "prerequisites": [
            "schwarzschild_spacetime",
            "event_horizons",
            "quantum_fields_curved_spacetime",
        ],

        "learning_objectives": [
            "Understand black hole entropy.",
            "Calculate Hawking temperature.",
            "Explain negative heat capacity.",
            "Understand black hole thermodynamic laws.",
            "Derive an approximate evaporation timescale.",
        ],

        "theory": {

            "beginner": [

                "Classically, a black hole prevents signals "
                "inside its event horizon from escaping.",

                "Quantum field theory predicts that black "
                "holes nevertheless produce radiation.",

                "Black holes possess a theoretical "
                "temperature and entropy.",

                "More massive Schwarzschild black holes "
                "have lower Hawking temperatures.",
            ],

            "intermediate": [

                "Black hole entropy is proportional to "
                "horizon area rather than interior volume.",

                "Hawking temperature depends on the "
                "surface gravity of the horizon.",

                "An isolated Schwarzschild black hole "
                "becomes hotter as it loses mass.",

                "This behavior corresponds to negative "
                "heat capacity.",

                "The generalized second law combines "
                "black hole entropy with the entropy of "
                "matter and radiation outside the horizon.",
            ],

            "advanced": [

                "The zeroth law of black hole mechanics "
                "establishes constant surface gravity "
                "on a stationary equilibrium horizon "
                "under appropriate assumptions.",

                "The first law relates changes in mass, "
                "horizon area, angular momentum and charge.",

                "The classical second law constrains horizon "
                "area under suitable energy and causal "
                "conditions.",

                "The thermodynamic third law has several "
                "formulations. The unattainability formulation "
                "concerns reaching extremality through "
                "appropriate finite physical processes.",

                "The generalized entropy includes both "
                "the horizon contribution and the entropy "
                "of exterior quantum fields.",

                "Hawking emission is a semiclassical "
                "prediction and does not by itself provide "
                "a complete quantum theory of gravity.",

                "Direct Hawking radiation from astrophysical "
                "black holes has not been established "
                "observationally.",
            ],
        },

        "mathematics": {

            "equations": [

                equation(
                    "horizon_area",
                    "Schwarzschild horizon area",
                    r"A=4\pi r_s^2"
                    r"=\frac{16\pi G^2M^2}{c^4}",
                    {
                        "A": "Horizon area in m^2",
                        "r_s": "Schwarzschild radius in m",
                        "G": "Gravitational constant",
                        "M": "Mass in kg",
                        "c": "Speed of light",
                    },
                ),

                equation(
                    "planck_length",
                    "Planck length",
                    r"\ell_P=\sqrt{\frac{\hbar G}{c^3}}",
                    {
                        "ell_P": "Planck length in m",
                        "hbar": "Reduced Planck constant",
                        "G": "Gravitational constant",
                        "c": "Speed of light",
                    },
                ),

                equation(
                    "bekenstein_hawking_entropy",
                    "Bekenstein-Hawking entropy",
                    r"S_{\rm BH}=\frac{k_BA}{4\ell_P^2}"
                    r"=\frac{k_Bc^3A}{4G\hbar}",
                    {
                        "S_BH": "Entropy in J/K",
                        "k_B": "Boltzmann constant",
                        "A": "Horizon area",
                        "ell_P": "Planck length",
                    },
                ),

                equation(
                    "schwarzschild_surface_gravity",
                    "Schwarzschild surface gravity",
                    r"\kappa=\frac{c^4}{4GM}",
                    {
                        "kappa": "Surface gravity in m/s^2",
                        "M": "Black hole mass",
                        "G": "Gravitational constant",
                        "c": "Speed of light",
                    },
                ),

                equation(
                    "hawking_temperature",
                    "Hawking temperature",
                    r"T_H=\frac{\hbar\kappa}{2\pi ck_B}"
                    r"=\frac{\hbar c^3}{8\pi GMk_B}",
                    {
                        "T_H": "Temperature in K",
                        "hbar": "Reduced Planck constant",
                        "kappa": "Surface gravity",
                        "k_B": "Boltzmann constant",
                        "M": "Black hole mass",
                    },
                ),

                equation(
                    "schwarzschild_first_law",
                    "First law for Schwarzschild black holes",
                    r"d(Mc^2)=T_H\,dS_{\rm BH}",
                    {
                        "M": "Black hole mass",
                        "c": "Speed of light",
                        "T_H": "Hawking temperature",
                        "S_BH": "Black hole entropy",
                    },
                ),

                equation(
                    "black_hole_heat_capacity",
                    "Schwarzschild heat capacity",
                    r"C=\frac{d(Mc^2)}{dT_H}"
                    r"=-\frac{8\pi Gk_BM^2}{\hbar c}",
                    {
                        "C": "Heat capacity in J/K",
                        "M": "Black hole mass",
                        "G": "Gravitational constant",
                        "k_B": "Boltzmann constant",
                        "hbar": "Reduced Planck constant",
                        "c": "Speed of light",
                    },
                ),

                equation(
                    "generalized_entropy",
                    "Generalized entropy",
                    r"S_{\rm gen}=S_{\rm BH}+S_{\rm outside}",
                    {
                        "S_gen": "Generalized entropy",
                        "S_BH": "Black hole entropy",
                        "S_outside": "Exterior entropy",
                    },
                ),

                equation(
                    "idealized_hawking_power",
                    "Approximate blackbody emission power",
                    r"P_{\rm approx}="
                    r"\frac{\hbar c^6}{15360\pi G^2M^2}",
                    {
                        "P": "Radiated power in W",
                        "M": "Black hole mass",
                        "hbar": "Reduced Planck constant",
                        "G": "Gravitational constant",
                        "c": "Speed of light",
                    },
                ),

                equation(
                    "idealized_evaporation_time",
                    "Approximate evaporation timescale",
                    r"t_{\rm evap}\approx"
                    r"\frac{5120\pi G^2M_0^3}{\hbar c^4}",
                    {
                        "t_evap": "Evaporation timescale in s",
                        "M_0": "Initial black hole mass in kg",
                        "G": "Gravitational constant",
                        "hbar": "Reduced Planck constant",
                        "c": "Speed of light",
                    },
                ),
            ],

            "derivations": [

                derivation(
                    "Entropy from horizon area",

                    [
                        (
                            "Begin with the Schwarzschild radius.",
                            r"r_s=\frac{2GM}{c^2}",
                        ),
                        (
                            "Calculate the horizon area.",
                            r"A=4\pi r_s^2"
                            r"=\frac{16\pi G^2M^2}{c^4}",
                        ),
                        (
                            "Apply the Bekenstein-Hawking formula.",
                            r"S_{\rm BH}=\frac{k_Bc^3A}{4G\hbar}",
                        ),
                        (
                            "Substitute the area.",
                            r"S_{\rm BH}="
                            r"\frac{4\pi k_BGM^2}{\hbar c}",
                        ),
                        (
                            "Differentiate with respect to mass.",
                            r"\frac{dS_{\rm BH}}{dM}"
                            r"=\frac{8\pi k_BGM}{\hbar c}",
                        ),
                    ],

                    "This uses the semiclassical area law; "
                    "it does not derive entropy microscopically.",
                ),

                derivation(
                    "Recovering Hawking temperature from the first law",

                    [
                        (
                            "Write the black hole energy.",
                            r"E=Mc^2",
                        ),
                        (
                            "Apply the first law.",
                            r"dE=T_HdS_{\rm BH}",
                        ),
                        (
                            "Use the mass derivative of entropy.",
                            r"c^2=T_H"
                            r"\frac{8\pi k_BGM}{\hbar c}",
                        ),
                        (
                            "Solve for temperature.",
                            r"T_H=\frac{\hbar c^3}{8\pi Gk_BM}",
                        ),
                    ],

                    "This recovers the temperature from the "
                    "accepted entropy law and first law. "
                    "It is not an independent quantum derivation.",
                ),

                derivation(
                    "Negative heat capacity",

                    [
                        (
                            "Write temperature as a function of mass.",
                            r"T_H=\frac{K}{M}",
                        ),
                        (
                            "Define the constant K.",
                            r"K=\frac{\hbar c^3}{8\pi Gk_B}",
                        ),
                        (
                            "Differentiate with respect to mass.",
                            r"\frac{dT_H}{dM}=-\frac{K}{M^2}",
                        ),
                        (
                            "Use the definition of heat capacity.",
                            r"C=\frac{dE}{dT_H}"
                            r"=\frac{c^2}{dT_H/dM}",
                        ),
                        (
                            "Insert the temperature derivative.",
                            r"C=-\frac{c^2M^2}{K}",
                        ),
                        (
                            "Restore the physical constants.",
                            r"C=-\frac{8\pi Gk_BM^2}{\hbar c}",
                        ),
                    ],

                    "Applies to the Schwarzschild family "
                    "of equilibrium solutions.",
                ),

                derivation(
                    "Approximate evaporation timescale",

                    [
                        (
                            "Use the idealized blackbody power model.",
                            r"P=\frac{\hbar c^6}"
                            r"{15360\pi G^2M^2}",
                        ),
                        (
                            "Apply mass-energy conservation.",
                            r"c^2\frac{dM}{dt}=-P",
                        ),
                        (
                            "Define the positive constant K.",
                            r"K=\frac{\hbar c^4}{15360\pi G^2}",
                        ),
                        (
                            "Obtain the mass-loss equation.",
                            r"\frac{dM}{dt}=-\frac{K}{M^2}",
                        ),
                        (
                            "Separate the variables.",
                            r"M^2dM=-Kdt",
                        ),
                        (
                            "Integrate formally from initial "
                            "mass M0 to zero.",
                            r"\frac{M_0^3}{3}=Kt_{\rm evap}",
                        ),
                        (
                            "Substitute the constant.",
                            r"t_{\rm evap}\approx"
                            r"\frac{5120\pi G^2M_0^3}{\hbar c^4}",
                        ),
                    ],

                    "An approximate blackbody model neglecting "
                    "accretion, rotation, greybody factors, "
                    "additional particle species and the "
                    "unknown final quantum-gravity phase.",
                ),
            ],
        },

        "assumptions": [
            "Semiclassical gravity",
            "Four-dimensional Einstein gravity",
            "Uncharged nonrotating black hole for the formulas",
            "Blackbody approximation for the evaporation estimate",
        ],

        "limitations": [
            "Astrophysical Hawking radiation is not directly confirmed.",
            "Real emission spectra include greybody factors.",
            "Environmental absorption can exceed Hawking emission.",
            "The final evaporation stage is not reliably described.",
        ],

        "worked_examples": [
            {
                "title": "A one-solar-mass Schwarzschild black hole",
                "input_mass_solar": 1,
                "hawking_temperature_K": 6.17e-8,
                "result_type": "theoretical_calculation",
                "explanation": (
                    "The temperature is far below the "
                    "cosmic microwave background temperature."
                ),
            },
        ],

        "exercises": [
            {
                "question": "What happens to entropy if mass doubles?",
                "solution": "Entropy increases by a factor of four.",
            },
            {
                "question": "What happens to temperature if mass doubles?",
                "solution": "Hawking temperature decreases by half.",
            },
            {
                "question": (
                    "How does the idealized evaporation "
                    "timescale change if initial mass doubles?"
                ),
                "solution": "It increases by a factor of eight.",
            },
        ],

        "references": [
            "wald_thermodynamics",
            "preskill_curved_spacetime",
        ],
    },


    # ========================================================
    # QUANTUM FIELDS IN CURVED SPACETIME
    # ========================================================

    "quantum_fields_curved_spacetime": {

        "title": "Quantum fields in curved spacetime",

        "scientific_scope": "general_theory",

        "knowledge_status": "semiclassical_theory",

        "editorial_status": "draft",

        "prerequisites": [
            "spacetime_geometry",
            "event_horizons",
        ],

        "learning_objectives": [
            "Understand quantum fields on classical geometry.",
            "Interpret observer-dependent particle descriptions.",
            "Understand Bogoliubov transformations.",
            "Explain the theoretical origin of Hawking radiation.",
            "Understand the black hole information paradox.",
        ],

        "theory": {

            "beginner": [

                "Quantum field theory describes particles "
                "as excitations of quantum fields.",

                "Curved spacetime changes how quantum "
                "field modes propagate.",

                "Different physically appropriate choices "
                "of particle modes need not agree on "
                "what constitutes a vacuum.",
            ],

            "intermediate": [

                "A scalar field on curved spacetime "
                "obeys a covariant Klein-Gordon equation.",

                "Quantum fields can be expanded using "
                "mode functions and creation and "
                "annihilation operators.",

                "Bogoliubov transformations connect "
                "different choices of field modes.",

                "Mixing of positive and negative "
                "frequency modes can lead to "
                "nonzero particle occupation numbers.",
            ],

            "advanced": [

                "A general curved spacetime need not "
                "possess a unique preferred global vacuum.",

                "The Boulware, Unruh and Hartle-Hawking "
                "states describe different physical "
                "conditions in black hole geometries.",

                "The Unruh state is associated with "
                "outgoing Hawking flux and is appropriate "
                "for modelling late-time collapse scenarios.",

                "For a Schwarzschild black hole, the "
                "outgoing bosonic occupation spectrum "
                "contains a thermal factor determined "
                "by the Hawking temperature.",

                "Scattering outside the horizon modifies "
                "the radiation reaching infinity through "
                "frequency-dependent greybody factors.",

                "The information paradox concerns the "
                "apparent conflict between unitary quantum "
                "evolution and information loss suggested "
                "by semiclassical evaporation.",

                "The endpoint of evaporation and the "
                "complete quantum description of black "
                "hole information remain research questions.",
            ],
        },

        "mathematics": {

            "equations": [

                equation(
                    "curved_klein_gordon",
                    "Covariant Klein-Gordon equation",
                    r"\left(\Box-\frac{m^2c^2}{\hbar^2}"
                    r"-\xi R\right)\phi=0",
                    {
                        "Box": "Covariant wave operator",
                        "m": "Scalar field particle mass",
                        "xi": "Curvature coupling constant",
                        "R": "Ricci scalar",
                        "phi": "Scalar field",
                    },
                ),

                equation(
                    "covariant_wave_operator",
                    "Covariant scalar wave operator",
                    r"\Box\phi=\frac{1}{\sqrt{|g|}}"
                    r"\partial_\mu"
                    r"(\sqrt{|g|}g^{\mu\nu}\partial_\nu\phi)",
                    {
                        "g": "Metric determinant",
                        "g_mu_nu": "Inverse metric components",
                        "phi": "Scalar field",
                    },
                ),

                equation(
                    "quantum_field_expansion",
                    "Real scalar quantum field expansion",
                    r"\hat{\phi}=\sum_i"
                    r"(a_i u_i+a_i^\dagger u_i^*)",
                    {
                        "a_i": "Annihilation operator",
                        "a_i_dagger": "Creation operator",
                        "u_i": "Field mode function",
                    },
                ),

                equation(
                    "bogoliubov_transformation",
                    "Bogoliubov operator transformation",
                    r"b_i=\sum_j"
                    r"(\alpha_{ij}a_j+\beta_{ij}a_j^\dagger)",
                    {
                        "a": "Original mode operators",
                        "b": "Transformed mode operators",
                        "alpha": "Positive-frequency mixing",
                        "beta": "Negative-frequency mixing",
                    },
                ),

                equation(
                    "particle_occupation",
                    "Particle occupation number",
                    r"\langle0_a|b_i^\dagger b_i|0_a\rangle"
                    r"=\sum_j|\beta_{ij}|^2",
                    {
                        "0_a": "Vacuum of original mode operators",
                        "b_i": "Transformed annihilation operator",
                        "beta": "Bogoliubov coefficients",
                    },
                ),

                equation(
                    "hawking_bosonic_distribution",
                    "Thermal bosonic occupation factor",
                    r"n_\omega=\frac{1}"
                    r"{\exp(\hbar\omega/k_BT_H)-1}",
                    {
                        "n_omega": "Thermal occupation factor",
                        "omega": "Angular frequency in rad/s",
                        "T_H": "Hawking temperature",
                        "hbar": "Reduced Planck constant",
                        "k_B": "Boltzmann constant",
                    },
                ),

                equation(
                    "semiclassical_einstein_equation",
                    "Semiclassical Einstein equation",
                    r"G_{\mu\nu}+\Lambda g_{\mu\nu}"
                    r"=\frac{8\pi G}{c^4}"
                    r"\langle\hat T_{\mu\nu}\rangle_{\rm ren}",
                    {
                        "G_mu_nu": "Einstein tensor",
                        "Lambda": "Cosmological constant",
                        "T": "Quantum stress-energy operator",
                        "ren": "Renormalized expectation value",
                    },
                ),
            ],

            "derivations": [

                derivation(
                    "Particle creation through mode mixing",

                    [
                        (
                            "Define the original vacuum.",
                            r"a_j|0_a\rangle=0",
                        ),
                        (
                            "Introduce the transformed operator.",
                            r"b_i=\sum_j"
                            r"(\alpha_{ij}a_j+\beta_{ij}a_j^\dagger)",
                        ),
                        (
                            "Apply it to the original vacuum.",
                            r"b_i|0_a\rangle="
                            r"\sum_j\beta_{ij}a_j^\dagger|0_a\rangle",
                        ),
                        (
                            "Use orthonormal one-particle states.",
                            r"\langle0_a|a_j a_k^\dagger|0_a\rangle"
                            r"=\delta_{jk}",
                        ),
                        (
                            "Calculate the expected occupation number.",
                            r"\langle0_a|b_i^\dagger b_i|0_a\rangle"
                            r"=\sum_j|\beta_{ij}|^2",
                        ),
                    ],

                    "This demonstrates particle occupation "
                    "from mode mixing. A complete Hawking "
                    "derivation requires calculating the "
                    "coefficients for the black hole geometry.",
                ),
            ],
        },

        "assumptions": [
            "Quantum fields on a classical spacetime",
            "Canonical bosonic quantization",
            "Appropriate normalized mode functions",
            "Free real scalar field for the displayed expansion",
        ],

        "limitations": [
            "Particle definitions can depend on mode choices.",
            "A fixed background neglects gravitational backreaction.",
            "The thermal factor alone omits greybody corrections.",
            "The displayed semiclassical field equation omits "
            "possible higher-curvature renormalization terms.",
            "Quantum gravity is required in regimes where "
            "semiclassical approximations fail.",
        ],

        "worked_examples": [],

        "exercises": [
            {
                "question": (
                    "What is the transformed occupation number "
                    "if every beta coefficient vanishes?"
                ),
                "solution": "Zero in the original vacuum.",
            },
            {
                "question": (
                    "Does Hawking radiation mean classical "
                    "particles escape from inside the horizon?"
                ),
                "solution": (
                    "No. Hawking radiation arises from "
                    "quantum field behavior in the "
                    "black hole spacetime."
                ),
            },
        ],

        "references": [
            "preskill_curved_spacetime",
            "jacobson_hawking",
            "wald_thermodynamics",
        ],
    },
}
