"""Educational knowledge of general relativity."""

SCIENTIFIC_REFERENCES = {

    "carroll_gr": {
        "author": "Sean M. Carroll",
        "title": "Lecture Notes on General Relativity",
        "year": 1997,
        "section": "7. The Schwarzschild Solution and Black Holes",
        "url": "https://arxiv.org/abs/gr-qc/9712019",
        "source_type": "graduate_lecture_notes",
    },

    "tong_gr": {
        "author": "David Tong",
        "title": "General Relativity",
        "section": "6. Black Holes",
        "url": "https://www.damtp.cam.ac.uk/user/tong/gr/grhtml/S6.html",
        "source_type": "university_lecture_notes",
    },
}


SCIENTIFIC_KNOWLEDGE = {

    "schwarzschild_spacetime": {

        "title": "Schwarzschild spacetime",

        "scientific_scope": "general_theory",

        "knowledge_status": "established_theory",

        "editorial_status": "draft",

        "prerequisites": [
            "spacetime_geometry",
            "einstein_field_equations",
        ],

        "learning_objectives": [
            "Understand the geometry surrounding a spherical mass.",
            "Interpret the Schwarzschild metric.",
            "Calculate the Schwarzschild radius.",
            "Distinguish coordinate and curvature singularities.",
            "Recognize the limitations of nonrotating models.",
        ],

        "theory": {

            "beginner": [
                "General relativity describes gravity through "
                "the geometry of spacetime.",

                "The Schwarzschild solution describes the vacuum "
                "spacetime outside a spherically symmetric mass "
                "when the cosmological constant is neglected.",

                "For a Schwarzschild black hole, the event "
                "horizon occurs at a characteristic radius "
                "proportional to its mass.",
            ],

            "intermediate": [
                "The radial coordinate is an areal radius: "
                "a sphere of constant r has surface area 4*pi*r^2.",

                "The Schwarzschild metric determines proper "
                "times, spatial intervals and the trajectories "
                "of particles and light.",

                "Far from the central mass, the spacetime "
                "approaches Minkowski spacetime.",

                "The Schwarzschild coordinate system becomes "
                "singular at the horizon, but the spacetime "
                "curvature remains finite there.",
            ],

            "advanced": [
                "In vacuum with zero cosmological constant, "
                "Einstein's field equations reduce to "
                "R_mu_nu = 0.",

                "A static, spherically symmetric metric can "
                "be constructed using two radial functions.",

                "Solving the vacuum equations and imposing "
                "asymptotic flatness determines the metric "
                "functions up to a mass parameter.",

                "The Kretschmann scalar distinguishes the "
                "coordinate singularity at the horizon from "
                "the curvature divergence at r = 0.",
            ],
        },

        "mathematics": {

            "equations": [

                {
                    "equation_id": "schwarzschild_metric",

                    "name": "Schwarzschild line element",

                    "latex": (
                        r"ds^2=-f(r)c^2dt^2"
                        r"+f(r)^{-1}dr^2"
                        r"+r^2(d\theta^2"
                        r"+\sin^2\theta\,d\phi^2)"
                    ),

                    "symbols": {
                        "ds": "Spacetime interval",
                        "f(r)": "Metric function",
                        "c": "Speed of light in vacuum",
                        "t": "Schwarzschild coordinate time",
                        "r": "Areal radius",
                        "theta": "Polar angle",
                        "phi": "Azimuthal angle",
                    },
                },

                {
                    "equation_id": "schwarzschild_function",

                    "name": "Metric function",

                    "latex": r"f(r)=1-\frac{2GM}{rc^2}",

                    "symbols": {
                        "G": "Gravitational constant",
                        "M": "Central gravitational mass",
                        "r": "Areal radius",
                        "c": "Speed of light in vacuum",
                    },
                },

                {
                    "equation_id": "schwarzschild_radius",

                    "name": "Schwarzschild radius",

                    "latex": r"r_s=\frac{2GM}{c^2}",

                    "symbols": {
                        "r_s": "Schwarzschild radius in metres",
                        "G": "Gravitational constant in m^3 kg^-1 s^-2",
                        "M": "Mass in kilograms",
                        "c": "Speed of light in metres per second",
                    },
                },

                {
                    "equation_id": "kretschmann_scalar",

                    "name": "Kretschmann curvature invariant",

                    "latex": (
                        r"K=R_{\mu\nu\rho\sigma}"
                        r"R^{\mu\nu\rho\sigma}"
                        r"=\frac{48G^2M^2}{c^4r^6}"
                    ),

                    "symbols": {
                        "K": "Curvature invariant in m^-4",
                        "R": "Riemann curvature tensor",
                        "G": "Gravitational constant",
                        "M": "Mass",
                        "c": "Speed of light",
                        "r": "Areal radius",
                    },
                },
            ],

            "derivations": [

                {
                    "title": "Obtaining the Schwarzschild radius",

                    "level": "intermediate",

                    "steps": [
                        {
                            "explanation": (
                                "Begin with the metric function."
                            ),
                            "latex": (
                                r"f(r)=1-\frac{2GM}{rc^2}"
                            ),
                        },
                        {
                            "explanation": (
                                "For this black-hole solution, "
                                "the horizon is located at the "
                                "zero of the metric function."
                            ),
                            "latex": (
                                r"1-\frac{2GM}{r_sc^2}=0"
                            ),
                        },
                        {
                            "explanation": (
                                "Rearrange to isolate the radius."
                            ),
                            "latex": r"r_sc^2=2GM",
                        },
                        {
                            "explanation": (
                                "Divide by the speed of light squared."
                            ),
                            "latex": r"r_s=\frac{2GM}{c^2}",
                        },
                    ],

                    "limitation": (
                        "This derives the horizon radius from "
                        "the Schwarzschild metric, not the "
                        "metric itself from Einstein's equations."
                    ),
                },
            ],
        },

        "assumptions": [
            "Spherical symmetry",
            "Vacuum spacetime in the region described",
            "Zero angular momentum",
            "Zero electric charge",
            "Zero cosmological constant",
            "Classical general relativity",
        ],

        "limitations": [
            "Rotating black holes require a rotating "
            "spacetime model such as Kerr.",

            "Accreting matter can require more general "
            "models of the surrounding spacetime.",

            "Classical general relativity does not provide "
            "a complete quantum description of the singularity.",
        ],

        "worked_examples": [
            {
                "title": "A ten-solar-mass black hole",
                "input_mass_solar": 10,
                "result_radius_km": 29.53,
                "model": "Schwarzschild",
                "result_type": "theoretical_calculation",
                "explanation": (
                    "The Schwarzschild radius is approximately "
                    "2.953 kilometres per solar mass."
                ),
            },
        ],

        "exercises": [
            {
                "question": (
                    "Calculate the Schwarzschild radius of "
                    "a black hole with twenty solar masses."
                ),
                "solution": "Approximately 59.1 kilometres.",
            },
            {
                "question": (
                    "How does the Schwarzschild radius change "
                    "when the mass doubles?"
                ),
                "solution": (
                    "It doubles because the radius is "
                    "directly proportional to mass."
                ),
            },
        ],

        "references": ["carroll_gr", "tong_gr"],
    },


    "event_horizons": {

        "title": "Event horizons and causal structure",

        "scientific_scope": "general_theory",

        "knowledge_status": "established_theory",

        "editorial_status": "draft",

        "prerequisites": [
            "spacetime_geometry",
            "schwarzschild_spacetime",
        ],

        "learning_objectives": [
            "Understand causal boundaries.",
            "Interpret radial light propagation.",
            "Distinguish horizons from material surfaces.",
            "Understand why signals cannot escape.",
        ],

        "theory": {

            "beginner": [
                "An event horizon separates regions from "
                "which signals can escape to distant infinity "
                "from regions from which they cannot.",

                "It is not a solid surface or a physical wall.",

                "Light always travels locally at the speed "
                "of light in vacuum. Its inability to escape "
                "is a consequence of spacetime causal structure.",
            ],

            "intermediate": [
                "Light follows null trajectories for which "
                "the spacetime interval satisfies ds^2 = 0.",

                "For radial light propagation in Schwarzschild "
                "coordinates, angular changes vanish.",

                "The coordinate speed of radial light approaches "
                "zero at the Schwarzschild radius. This is a "
                "coordinate-dependent result, not a local "
                "measurement of the speed of light.",
            ],

            "advanced": [
                "For an asymptotically flat spacetime, the "
                "black-hole region is the complement of the "
                "causal past of future null infinity.",

                "The future event horizon is the boundary "
                "of that causal past.",

                "Ingoing Eddington-Finkelstein coordinates "
                "remain regular at the future Schwarzschild "
                "event horizon.",

                "Inside the Schwarzschild black-hole region, "
                "future-directed causal trajectories evolve "
                "toward smaller areal radii.",
            ],
        },

        "mathematics": {

            "equations": [
                {
                    "equation_id": "null_condition",
                    "name": "Null spacetime interval",
                    "latex": r"ds^2=0",
                    "symbols": {
                        "ds": "Spacetime interval",
                    },
                },

                {
                    "equation_id": "radial_light_coordinates",

                    "name": "Radial coordinate speed of light",

                    "latex": (
                        r"\frac{dr}{dt}"
                        r"=\pm c\left(1-\frac{r_s}{r}\right)"
                    ),

                    "symbols": {
                        "r": "Areal radius",
                        "t": "Schwarzschild coordinate time",
                        "r_s": "Schwarzschild radius",
                        "c": "Local vacuum speed of light",
                    },
                },

                {
                    "equation_id": "global_event_horizon",

                    "name": "Future event horizon",

                    "latex": (
                        r"\mathcal{H}^{+}"
                        r"=\partial J^{-}(\mathscr{I}^{+})"
                    ),

                    "symbols": {
                        "H+": "Future event horizon",
                        "J-": "Causal past",
                        "I+": "Future null infinity",
                        "partial": "Boundary operator",
                    },
                },
            ],

            "derivations": [
                {
                    "title": "Radial null trajectories",

                    "level": "intermediate",

                    "steps": [
                        {
                            "explanation": (
                                "Restrict the Schwarzschild metric "
                                "to radial motion."
                            ),
                            "latex": (
                                r"ds^2=-fc^2dt^2+f^{-1}dr^2"
                            ),
                        },
                        {
                            "explanation": (
                                "For a photon, the interval is null."
                            ),
                            "latex": (
                                r"0=-fc^2dt^2+f^{-1}dr^2"
                            ),
                        },
                        {
                            "explanation": (
                                "Rearrange outside the horizon."
                            ),
                            "latex": (
                                r"dr^2=f^2c^2dt^2"
                            ),
                        },
                        {
                            "explanation": (
                                "Take the square root and insert "
                                "the Schwarzschild metric function."
                            ),
                            "latex": (
                                r"\frac{dr}{dt}"
                                r"=\pm c\left(1-\frac{r_s}{r}\right)"
                            ),
                        },
                    ],

                    "limitation": (
                        "Schwarzschild coordinates are singular "
                        "at the horizon. This coordinate-speed "
                        "calculation alone is not a proof of "
                        "the global causal boundary."
                    ),
                },
            ],
        },

        "assumptions": [
            "Classical general relativity",
            "Schwarzschild geometry for the radial derivation",
            "Radial light propagation",
        ],

        "limitations": [
            "The global definition of an event horizon "
            "depends on the entire causal structure.",

            "Apparent horizons and event horizons need not "
            "coincide in dynamical spacetimes.",

            "Rotating black holes have more complicated "
            "causal and horizon structures.",
        ],

        "exercises": [
            {
                "question": (
                    "Does light locally stop moving at "
                    "an event horizon?"
                ),
                "solution": (
                    "No. Locally measured vacuum light speed "
                    "remains c. Schwarzschild coordinate speed "
                    "is not a local physical velocity."
                ),
            },
        ],

        "references": ["carroll_gr", "tong_gr"],
    },
}





# ============================================================
# GENERAL RELATIVITY — EXPANSION I
# ============================================================

SCIENTIFIC_REFERENCES.update({

    "carroll_geometry": {
        "author": "Sean M. Carroll",
        "title": "Lecture Notes on General Relativity",
        "year": 1997,
        "url": "https://arxiv.org/abs/gr-qc/9712019",
        "source_type": "graduate_lecture_notes",
    },

    "tong_complete_gr": {
        "author": "David Tong",
        "title": "General Relativity",
        "url": "https://www.damtp.cam.ac.uk/user/tong/gr.html",
        "source_type": "university_lecture_notes",
    },
})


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


def chapter(
    title,
    prerequisites,
    objectives,
    beginner,
    intermediate,
    advanced,
    equations,
    derivations,
    assumptions,
    limitations,
    exercises,
):

    return {
        "title": title,
        "scientific_scope": "general_theory",
        "knowledge_status": "established_theory",
        "editorial_status": "draft",
        "prerequisites": prerequisites,
        "learning_objectives": objectives,

        "theory": {
            "beginner": beginner,
            "intermediate": intermediate,
            "advanced": advanced,
        },

        "mathematics": {
            "equations": equations,
            "derivations": derivations,
        },

        "assumptions": assumptions,
        "limitations": limitations,
        "worked_examples": [],
        "exercises": exercises,

        "references": [
            "carroll_geometry",
            "tong_complete_gr",
        ],
    }


NEW_GR_KNOWLEDGE = {

    # ========================================================
    # SPACETIME GEOMETRY
    # ========================================================

    "spacetime_geometry": chapter(

        title="Spacetime geometry",

        prerequisites=[],

        objectives=[
            "Understand spacetime as a differentiable manifold.",
            "Interpret the metric tensor.",
            "Distinguish connections from curvature.",
            "Understand coordinate-independent physical quantities.",
        ],

        beginner=[
            "Space and time form a unified four-dimensional "
            "geometrical structure called spacetime.",

            "Gravity is represented by spacetime curvature "
            "rather than exclusively by a Newtonian force.",

            "Free particles follow trajectories determined "
            "by the geometry of spacetime.",
        ],

        intermediate=[
            "The metric tensor defines intervals between "
            "infinitesimally separated events.",

            "The metric determines proper time, causal "
            "structure and local measurements of distance.",

            "Coordinates label events but do not by themselves "
            "represent invariant physical measurements.",

            "Christoffel symbols describe the coordinate "
            "representation of a connection.",
        ],

        advanced=[
            "A relativistic spacetime is modelled as a "
            "four-dimensional Lorentzian manifold.",

            "The Levi-Civita connection is torsion-free "
            "and compatible with the metric.",

            "The Riemann tensor measures curvature through "
            "the failure of covariant derivatives to commute.",

            "The Ricci tensor is a contraction of the "
            "Riemann curvature tensor.",
        ],

        equations=[

            equation(
                "metric_interval",
                "Metric line element",
                r"ds^2=g_{\mu\nu}dx^\mu dx^\nu",
                {
                    "g": "Metric tensor",
                    "dx": "Coordinate displacement",
                    "ds": "Spacetime interval",
                },
            ),

            equation(
                "christoffel_connection",
                "Christoffel symbols",
                r"\Gamma^\rho_{\mu\nu}"
                r"=\frac12g^{\rho\sigma}"
                r"(\partial_\mu g_{\sigma\nu}"
                r"+\partial_\nu g_{\sigma\mu}"
                r"-\partial_\sigma g_{\mu\nu})",
                {
                    "Gamma": "Connection coefficients",
                    "g": "Metric or inverse metric",
                    "partial": "Partial differentiation",
                },
            ),

            equation(
                "riemann_curvature",
                "Riemann curvature tensor",
                r"R^\rho{}_{\sigma\mu\nu}"
                r"=\partial_\mu\Gamma^\rho_{\nu\sigma}"
                r"-\partial_\nu\Gamma^\rho_{\mu\sigma}"
                r"+\Gamma^\rho_{\mu\lambda}"
                r"\Gamma^\lambda_{\nu\sigma}"
                r"-\Gamma^\rho_{\nu\lambda}"
                r"\Gamma^\lambda_{\mu\sigma}",
                {
                    "R": "Riemann curvature tensor",
                    "Gamma": "Connection coefficients",
                },
            ),

            equation(
                "ricci_contraction",
                "Ricci tensor and scalar",
                r"R_{\mu\nu}=R^\rho{}_{\mu\rho\nu},"
                r"\qquad R=g^{\mu\nu}R_{\mu\nu}",
                {
                    "R_mu_nu": "Ricci tensor",
                    "R": "Ricci scalar",
                    "g": "Inverse metric",
                },
            ),
        ],

        derivations=[

            derivation(
                "Proper time from the metric",

                [
                    (
                        "Start with the invariant interval.",
                        r"ds^2=g_{\mu\nu}dx^\mu dx^\nu",
                    ),
                    (
                        "For a timelike trajectory with signature "
                        "minus plus plus plus, define proper time.",
                        r"ds^2=-c^2d\tau^2",
                    ),
                    (
                        "Isolate the proper time interval.",
                        r"d\tau=\frac{1}{c}"
                        r"\sqrt{-g_{\mu\nu}dx^\mu dx^\nu}",
                    ),
                ],

                "This expression applies to timelike trajectories.",
            ),
        ],

        assumptions=[
            "Differentiable Lorentzian spacetime",
            "Metric signature (-,+,+,+)",
            "Levi-Civita connection",
        ],

        limitations=[
            "Classical geometry does not resolve quantum gravity.",
            "Coordinate singularities need not be physical.",
        ],

        exercises=[
            {
                "question": (
                    "Can Christoffel symbols be nonzero "
                    "in flat spacetime?"
                ),
                "solution": (
                    "Yes. Curvilinear coordinates can produce "
                    "nonzero connection coefficients even "
                    "when the Riemann tensor vanishes."
                ),
            },
        ],
    ),


    # ========================================================
    # EINSTEIN FIELD EQUATIONS
    # ========================================================

    "einstein_field_equations": chapter(

        title="Einstein field equations",

        prerequisites=["spacetime_geometry"],

        objectives=[
            "Interpret the Einstein tensor.",
            "Understand the stress-energy tensor.",
            "Derive the trace relation.",
            "Obtain the vacuum field equations.",
        ],

        beginner=[
            "Matter and energy influence spacetime geometry.",

            "Einstein's field equations describe this "
            "relationship mathematically.",

            "Black hole solutions can exist in vacuum "
            "regions where the stress-energy tensor vanishes.",
        ],

        intermediate=[
            "The stress-energy tensor represents local energy "
            "density, momentum density, pressure and stresses.",

            "Einstein's equations are coupled nonlinear "
            "partial differential equations for the metric.",

            "The cosmological constant contributes a "
            "geometrical term to the field equations.",
        ],

        advanced=[
            "The Einstein tensor combines Ricci curvature "
            "and the Ricci scalar.",

            "The contracted Bianchi identity ensures that "
            "the covariant divergence of the Einstein tensor "
            "vanishes.",

            "For a constant cosmological constant, this "
            "implies covariant conservation of stress-energy.",

            "Ricci-flat vacuum solutions can possess "
            "nonzero Riemann curvature.",
        ],

        equations=[

            equation(
                "einstein_tensor",
                "Einstein tensor",
                r"G_{\mu\nu}=R_{\mu\nu}"
                r"-\frac12Rg_{\mu\nu}",
                {
                    "G_mu_nu": "Einstein tensor",
                    "R_mu_nu": "Ricci tensor",
                    "R": "Ricci scalar",
                    "g": "Metric tensor",
                },
            ),

            equation(
                "einstein_equation",
                "Einstein field equations",
                r"G_{\mu\nu}+\Lambda g_{\mu\nu}"
                r"=\frac{8\pi G}{c^4}T_{\mu\nu}",
                {
                    "Lambda": "Cosmological constant",
                    "G": "Newtonian gravitational constant",
                    "c": "Speed of light",
                    "T": "Stress-energy tensor",
                },
            ),

            equation(
                "stress_energy_conservation",
                "Covariant stress-energy conservation",
                r"\nabla_\mu T^{\mu\nu}=0",
                {
                    "nabla": "Covariant derivative",
                    "T": "Stress-energy tensor",
                },
            ),
        ],

        derivations=[

            derivation(
                "Vacuum equations through tensor contraction",

                [
                    (
                        "Write the field equations.",
                        r"R_{\mu\nu}-\frac12Rg_{\mu\nu}"
                        r"+\Lambda g_{\mu\nu}"
                        r"=\kappa T_{\mu\nu}",
                    ),
                    (
                        "Contract with the inverse metric "
                        "in four dimensions.",
                        r"R-2R+4\Lambda=\kappa T",
                    ),
                    (
                        "Obtain the scalar trace relation.",
                        r"R=4\Lambda-\kappa T",
                    ),
                    (
                        "Substitute in the original equation.",
                        r"R_{\mu\nu}=\kappa"
                        r"(T_{\mu\nu}-\frac12Tg_{\mu\nu})"
                        r"+\Lambda g_{\mu\nu}",
                    ),
                    (
                        "For vacuum and zero cosmological constant.",
                        r"T_{\mu\nu}=0,\quad\Lambda=0"
                        r"\Longrightarrow R_{\mu\nu}=0",
                    ),
                ],

                "The trace calculation assumes four "
                "spacetime dimensions.",
            ),
        ],

        assumptions=[
            "Classical general relativity",
            "Four spacetime dimensions",
            "Constant cosmological constant",
        ],

        limitations=[
            "Vacuum does not necessarily mean flat spacetime.",
            "Quantum gravitational effects are not included.",
        ],

        exercises=[
            {
                "question": (
                    "Does a vanishing Ricci tensor imply "
                    "a vanishing Riemann tensor?"
                ),
                "solution": (
                    "No. Schwarzschild and Kerr vacuum "
                    "spacetimes can have nonzero curvature."
                ),
            },
        ],
    ),


    # ========================================================
    # KERR SPACETIME
    # ========================================================

    "kerr_spacetime": chapter(

        title="Kerr spacetime",

        prerequisites=[
            "schwarzschild_spacetime",
            "einstein_field_equations",
        ],

        objectives=[
            "Understand rotating black hole geometry.",
            "Calculate the dimensionless spin parameter.",
            "Determine Kerr horizon radii.",
            "Distinguish the ergosphere from the event horizon.",
        ],

        beginner=[
            "The Kerr solution describes an idealized "
            "rotating, electrically neutral black hole.",

            "Rotation modifies spacetime geometry and "
            "the possible motion of nearby particles.",

            "The ergosphere is a region outside the horizon "
            "where remaining stationary relative to infinity "
            "is impossible.",
        ],

        intermediate=[
            "The geometry depends on mass and angular momentum.",

            "The dimensionless spin parameter measures "
            "angular momentum relative to the gravitational "
            "scale set by the mass.",

            "Kerr spacetime is stationary and axisymmetric "
            "rather than static and spherically symmetric.",
        ],

        advanced=[
            "Boyer-Lindquist coordinates provide a standard "
            "representation of the Kerr geometry.",

            "The roots of the radial metric function Delta "
            "determine the inner and outer horizon radii.",

            "The outer stationary-limit surface generally "
            "does not coincide with the outer horizon.",

            "The idealized extremal Kerr solution has "
            "unit absolute dimensionless spin.",
        ],

        equations=[

            equation(
                "dimensionless_spin",
                "Dimensionless spin parameter",
                r"a_*=\frac{cJ}{GM^2}",
                {
                    "a_*": "Dimensionless spin",
                    "J": "Angular momentum",
                    "M": "Mass",
                    "G": "Gravitational constant",
                    "c": "Speed of light",
                },
            ),

            equation(
                "kerr_delta",
                "Kerr radial function",
                r"\Delta=r^2-2r_gr+a^2",
                {
                    "r_g": "GM/c^2",
                    "a": "J/(Mc), a length parameter",
                    "r": "Boyer-Lindquist radial coordinate",
                },
            ),

            equation(
                "kerr_horizons",
                "Inner and outer Kerr horizons",
                r"r_\pm=\frac{GM}{c^2}"
                r"\left(1\pm\sqrt{1-a_*^2}\right)",
                {
                    "r_+": "Outer horizon coordinate radius",
                    "r_-": "Inner horizon coordinate radius",
                    "a_*": "Dimensionless spin",
                },
            ),

            equation(
                "kerr_stationary_limit",
                "Outer stationary-limit surface",
                r"r_{\rm ergo}(\theta)=r_g"
                r"\left(1+\sqrt{1-a_*^2\cos^2\theta}\right)",
                {
                    "theta": "Polar angle",
                    "r_g": "Gravitational radius",
                    "a_*": "Dimensionless spin",
                },
            ),
        ],

        derivations=[

            derivation(
                "Deriving the Kerr horizon radii",

                [
                    (
                        "Set the radial horizon function to zero.",
                        r"r^2-2r_gr+a^2=0",
                    ),
                    (
                        "Complete the square.",
                        r"(r-r_g)^2=r_g^2-a^2",
                    ),
                    (
                        "Take both roots.",
                        r"r_\pm=r_g\pm\sqrt{r_g^2-a^2}",
                    ),
                    (
                        "Use a = a_* r_g.",
                        r"r_\pm=r_g"
                        r"(1\pm\sqrt{1-a_*^2})",
                    ),
                    (
                        "Check the nonrotating outer-horizon limit.",
                        r"a_*=0\Longrightarrow r_+=2r_g",
                    ),
                ],

                "The roots refer to the idealized "
                "uncharged Kerr solution.",
            ),
        ],

        assumptions=[
            "Stationary axisymmetric vacuum solution",
            "Zero electric charge",
            "Asymptotic flatness",
            "Absolute dimensionless spin no greater than one",
        ],

        limitations=[
            "Boyer-Lindquist radius is not generally "
            "an ordinary physical radial distance.",

            "Accreting matter and dynamical perturbations "
            "may require more complicated models.",

            "The idealized inner horizon is susceptible "
            "to physical instabilities.",
        ],

        exercises=[
            {
                "question": (
                    "What is the outer horizon radius "
                    "when a_* = 0.8?"
                ),
                "solution": (
                    "r_+ = r_g(1 + sqrt(1 - 0.64)) "
                    "= 1.6 r_g."
                ),
            },
        ],
    ),


    # ========================================================
    # FRAME DRAGGING
    # ========================================================

    "frame_dragging": chapter(

        title="Relativistic frame dragging",

        prerequisites=[
            "spacetime_geometry",
            "kerr_spacetime",
        ],

        objectives=[
            "Understand rotational spacetime effects.",
            "Interpret off-diagonal metric components.",
            "Calculate zero-angular-momentum angular velocity.",
        ],

        beginner=[
            "A rotating mass affects the orientation "
            "and motion of nearby inertial frames.",

            "This relativistic phenomenon is called "
            "frame dragging.",
        ],

        intermediate=[
            "Frame dragging can produce orbital and "
            "gyroscope precession.",

            "Around rotating black holes, rotation influences "
            "both particle trajectories and photon propagation.",
        ],

        advanced=[
            "A stationary axisymmetric metric may contain "
            "a mixed time-azimuth component.",

            "A zero-angular-momentum observer can have "
            "nonzero coordinate angular velocity.",

            "Frame-dragging angular velocity depends "
            "on the geometry and observer definition.",
        ],

        equations=[

            equation(
                "zamo_angular_velocity",
                "Zero-angular-momentum angular velocity",
                r"\omega=-\frac{g_{t\phi}}{g_{\phi\phi}}",
                {
                    "omega": "Coordinate angular velocity",
                    "g_t_phi": "Mixed metric component",
                    "g_phi_phi": "Azimuthal metric component",
                },
            ),
        ],

        derivations=[

            derivation(
                "Angular velocity of a zero-angular-momentum observer",

                [
                    (
                        "Write the conserved azimuthal momentum.",
                        r"p_\phi=g_{\phi t}u^t"
                        r"+g_{\phi\phi}u^\phi",
                    ),
                    (
                        "Impose zero azimuthal momentum.",
                        r"0=g_{\phi t}u^t"
                        r"+g_{\phi\phi}u^\phi",
                    ),
                    (
                        "Divide by the time component.",
                        r"\frac{u^\phi}{u^t}"
                        r"=-\frac{g_{t\phi}}{g_{\phi\phi}}",
                    ),
                    (
                        "Identify coordinate angular velocity.",
                        r"\omega=\frac{d\phi}{dt}"
                        r"=-\frac{g_{t\phi}}{g_{\phi\phi}}",
                    ),
                ],

                "The angular velocity refers to the "
                "chosen stationary axisymmetric coordinates.",
            ),
        ],

        assumptions=[
            "Stationary axisymmetric geometry",
            "Coordinates adapted to the symmetries",
        ],

        limitations=[
            "Coordinate angular velocity is not universally "
            "identical to gyroscope precession.",
        ],

        exercises=[
            {
                "question": (
                    "Can an observer with zero angular momentum "
                    "have nonzero coordinate angular velocity?"
                ),
                "solution": (
                    "Yes, in a rotating spacetime "
                    "with nonzero g_t_phi."
                ),
            },
        ],
    ),


    # ========================================================
    # RELATIVISTIC GEODESICS
    # ========================================================

    "relativistic_geodesics": chapter(

        title="Relativistic geodesics",

        prerequisites=["spacetime_geometry"],

        objectives=[
            "Understand free motion in curved spacetime.",
            "Derive the geodesic equation.",
            "Distinguish timelike and null trajectories.",
        ],

        beginner=[
            "A geodesic describes free motion through spacetime.",

            "Massive particles follow timelike geodesics "
            "when non-gravitational forces are absent.",

            "In geometrical optics, light in vacuum "
            "follows null geodesics.",
        ],

        intermediate=[
            "The four-velocity is tangent to the worldline.",

            "Along an affinely parametrized geodesic, "
            "the tangent vector is parallel transported.",

            "Spacetime symmetries can provide conserved "
            "quantities that simplify orbital calculations.",
        ],

        advanced=[
            "Geodesics can be obtained from the quadratic "
            "metric Lagrangian.",

            "The Euler-Lagrange equations yield the "
            "connection-dependent equation of motion.",

            "For null geodesics, an affine parameter "
            "replaces proper time.",
        ],

        equations=[

            equation(
                "geodesic_lagrangian",
                "Geodesic Lagrangian",
                r"\mathcal{L}=\frac12g_{\mu\nu}"
                r"\dot{x}^{\mu}\dot{x}^{\nu}",
                {
                    "L": "Geodesic Lagrangian",
                    "dot_x": "Derivative with respect "
                             "to an affine parameter",
                },
            ),

            equation(
                "geodesic_equation",
                "Relativistic geodesic equation",
                r"\frac{d^2x^\rho}{d\lambda^2}"
                r"+\Gamma^\rho_{\mu\nu}"
                r"\frac{dx^\mu}{d\lambda}"
                r"\frac{dx^\nu}{d\lambda}=0",
                {
                    "lambda": "Affine parameter",
                    "x": "Spacetime coordinates",
                    "Gamma": "Connection coefficients",
                },
            ),
        ],

        derivations=[

            derivation(
                "Geodesics from the Euler-Lagrange equations",

                [
                    (
                        "Choose the quadratic metric Lagrangian.",
                        r"\mathcal L=\frac12g_{\mu\nu}"
                        r"\dot{x}^\mu\dot{x}^\nu",
                    ),
                    (
                        "Apply the Euler-Lagrange equation.",
                        r"\frac{d}{d\lambda}"
                        r"\frac{\partial\mathcal L}"
                        r"{\partial\dot{x}^\sigma}"
                        r"-\frac{\partial\mathcal L}"
                        r"{\partial x^\sigma}=0",
                    ),
                    (
                        "Differentiate the metric terms.",
                        r"g_{\sigma\nu}\ddot{x}^\nu"
                        r"+\partial_\mu g_{\sigma\nu}"
                        r"\dot{x}^\mu\dot{x}^\nu"
                        r"-\frac12\partial_\sigma g_{\mu\nu}"
                        r"\dot{x}^\mu\dot{x}^\nu=0",
                    ),
                    (
                        "Multiply by the inverse metric and "
                        "symmetrize the velocity product.",
                        r"\ddot{x}^\rho"
                        r"+\frac12g^{\rho\sigma}"
                        r"(\partial_\mu g_{\sigma\nu}"
                        r"+\partial_\nu g_{\sigma\mu}"
                        r"-\partial_\sigma g_{\mu\nu})"
                        r"\dot{x}^\mu\dot{x}^\nu=0",
                    ),
                    (
                        "Recognize the Christoffel connection.",
                        r"\ddot{x}^\rho"
                        r"+\Gamma^\rho_{\mu\nu}"
                        r"\dot{x}^\mu\dot{x}^\nu=0",
                    ),
                ],

                "The displayed equation assumes an affine parameter.",
            ),
        ],

        assumptions=[
            "Test-particle approximation",
            "Levi-Civita connection",
            "No non-gravitational forces",
        ],

        limitations=[
            "Charged particles in electromagnetic fields "
            "need not follow geodesics.",

            "Light propagation through material media "
            "can require additional physical models.",
        ],

        exercises=[
            {
                "question": (
                    "Why is proper time unsuitable as a "
                    "parameter for photon trajectories?"
                ),
                "solution": (
                    "The proper-time interval along "
                    "a null trajectory is zero."
                ),
            },
        ],
    ),


    # ========================================================
    # RELATIVISTIC ORBITAL STABILITY
    # ========================================================

    "relativistic_stable_orbits": chapter(

        title="Relativistic orbital stability",

        prerequisites=[
            "schwarzschild_spacetime",
            "relativistic_geodesics",
        ],

        objectives=[
            "Understand relativistic effective potentials.",
            "Distinguish stable and unstable circular orbits.",
            "Derive the Schwarzschild ISCO.",
            "Understand the photon sphere.",
        ],

        beginner=[
            "Strong gravity changes the conditions "
            "under which circular orbits are possible.",

            "The innermost stable circular orbit is "
            "commonly abbreviated ISCO.",

            "The photon sphere describes unstable "
            "circular light trajectories in Schwarzschild geometry.",
        ],

        intermediate=[
            "Schwarzschild circular photon orbits occur "
            "at three gravitational radii.",

            "The marginally stable circular orbit for "
            "massive test particles occurs at six "
            "gravitational radii.",

            "The corresponding radii depend on spin "
            "for rotating black holes.",
        ],

        advanced=[
            "The radial equation can be expressed using "
            "an effective potential and conserved quantities.",

            "Circular orbits correspond to stationary "
            "points of the effective potential.",

            "A local minimum represents radial stability "
            "for fixed angular momentum.",

            "The following derivation uses geometrized "
            "units with G = c = 1.",
        ],

        equations=[

            equation(
                "schwarzschild_effective_potential",
                "Timelike effective potential",
                r"V(r)=\left(1-\frac{2M}{r}\right)"
                r"\left(1+\frac{L^2}{r^2}\right)",
                {
                    "M": "Geometrized mass",
                    "L": "Specific angular momentum",
                    "r": "Areal radius",
                },
            ),

            equation(
                "photon_sphere_radius",
                "Schwarzschild photon sphere",
                r"r_{\rm ph}=\frac{3GM}{c^2}",
                {
                    "M": "Black hole mass",
                    "G": "Gravitational constant",
                    "c": "Speed of light",
                },
            ),

            equation(
                "schwarzschild_isco",
                "Schwarzschild ISCO radius",
                r"r_{\rm ISCO}=\frac{6GM}{c^2}",
                {
                    "M": "Black hole mass",
                    "G": "Gravitational constant",
                    "c": "Speed of light",
                },
            ),
        ],

        derivations=[

            derivation(
                "Innermost stable circular orbit",

                [
                    (
                        "Use the timelike effective potential "
                        "in geometrized units.",
                        r"V=1-\frac{2M}{r}"
                        r"+\frac{L^2}{r^2}"
                        r"-\frac{2ML^2}{r^3}",
                    ),
                    (
                        "Differentiate at fixed angular momentum.",
                        r"V'=\frac{2M}{r^2}"
                        r"-\frac{2L^2}{r^3}"
                        r"+\frac{6ML^2}{r^4}",
                    ),
                    (
                        "Impose the circular-orbit condition.",
                        r"V'=0\Longrightarrow"
                        r"L^2=\frac{Mr^2}{r-3M}",
                    ),
                    (
                        "Differentiate again at fixed L.",
                        r"V''=-\frac{4M}{r^3}"
                        r"+\frac{6L^2}{r^4}"
                        r"-\frac{24ML^2}{r^5}",
                    ),
                    (
                        "Insert the circular-orbit angular momentum.",
                        r"V''=\frac{2M(r-6M)}{r^3(r-3M)}",
                    ),
                    (
                        "Marginal stability occurs when V'' = 0.",
                        r"r_{\rm ISCO}=6M",
                    ),
                    (
                        "Restore SI constants.",
                        r"r_{\rm ISCO}=\frac{6GM}{c^2}",
                    ),
                ],

                "This derivation applies to massive test particles "
                "in Schwarzschild spacetime, not Kerr geometry.",
            ),
        ],

        assumptions=[
            "Nonrotating uncharged central black hole",
            "Test-particle approximation",
            "Circular geodesic motion",
        ],

        limitations=[
            "Real accretion flows involve pressure, "
            "radiation and magnetic stresses.",

            "The ISCO is not necessarily the exact "
            "physical inner edge of every accretion flow.",
        ],

        exercises=[
            {
                "question": (
                    "Express the Schwarzschild ISCO radius "
                    "in units of the event horizon radius."
                ),
                "solution": (
                    "r_ISCO = 6GM/c^2 and r_s = 2GM/c^2, "
                    "therefore r_ISCO = 3r_s."
                ),
            },
        ],
    ),


    # ========================================================
    # GRAVITATIONAL REDSHIFT
    # ========================================================

    "gravitational_redshift": chapter(

        title="Gravitational redshift",

        prerequisites=["schwarzschild_spacetime"],

        objectives=[
            "Understand gravitational time dilation.",
            "Calculate gravitational frequency shifts.",
            "Distinguish gravitational and Doppler effects.",
        ],

        beginner=[
            "Observers at different gravitational potentials "
            "can measure different frequencies for "
            "the same propagating light signal.",

            "Light emitted deep in a static gravitational "
            "field can be redshifted for a distant observer.",
        ],

        intermediate=[
            "A static clock in Schwarzschild spacetime "
            "accumulates proper time differently from "
            "a distant static clock.",

            "The measured photon frequency depends "
            "on the motion of the observer.",

            "Spectra near black holes can include "
            "gravitational shifts, Doppler shifts "
            "and relativistic beaming.",
        ],

        advanced=[
            "Photon energy associated with a stationary "
            "Killing vector is conserved along a null geodesic.",

            "The frequency measured by a physical observer "
            "is obtained by contracting the photon "
            "four-momentum with the observer four-velocity.",

            "For static Schwarzschild observers, the "
            "frequency ratio follows from the metric "
            "time component.",
        ],

        equations=[

            equation(
                "static_proper_time",
                "Static Schwarzschild clock",
                r"d\tau=dt\sqrt{1-\frac{r_s}{r}}",
                {
                    "tau": "Proper time",
                    "t": "Schwarzschild coordinate time",
                    "r_s": "Schwarzschild radius",
                    "r": "Areal radius",
                },
            ),

            equation(
                "gravitational_frequency_ratio",
                "Gravitational frequency ratio",
                r"\frac{\nu_o}{\nu_e}"
                r"=\sqrt{\frac{1-r_s/r_e}{1-r_s/r_o}}",
                {
                    "nu_o": "Observed frequency in Hz",
                    "nu_e": "Emitted frequency in Hz",
                    "r_e": "Emitter coordinate radius",
                    "r_o": "Observer coordinate radius",
                },
            ),

            equation(
                "redshift_parameter",
                "Spectroscopic redshift",
                r"z=\frac{\lambda_o}{\lambda_e}-1"
                r"=\frac{\nu_e}{\nu_o}-1",
                {
                    "z": "Dimensionless redshift",
                    "lambda": "Wavelength",
                    "nu": "Frequency",
                },
            ),
        ],

        derivations=[

            derivation(
                "Frequency shift between static observers",

                [
                    (
                        "Define the Schwarzschild metric function.",
                        r"f(r)=1-\frac{r_s}{r}",
                    ),
                    (
                        "For a stationary observer, "
                        "the spatial coordinate increments vanish.",
                        r"ds^2=-f(r)c^2dt^2",
                    ),
                    (
                        "Obtain the proper-time interval.",
                        r"d\tau=\sqrt{f(r)}\,dt",
                    ),
                    (
                        "Frequency is the inverse local period. "
                        "Stationarity preserves the coordinate "
                        "period between successive wavefronts.",
                        r"\nu=\frac{1}{\sqrt{f(r)}\,\Delta t}",
                    ),
                    (
                        "Form the observed-to-emitted ratio.",
                        r"\frac{\nu_o}{\nu_e}"
                        r"=\sqrt{\frac{f(r_e)}{f(r_o)}}",
                    ),
                    (
                        "Take the distant-observer limit.",
                        r"r_o\to\infty"
                        r"\Longrightarrow"
                        r"\frac{\nu_o}{\nu_e}"
                        r"=\sqrt{1-\frac{r_s}{r_e}}",
                    ),
                ],

                "Both observers must be static outside the horizon. "
                "Orbital motion requires additional Doppler terms.",
            ),
        ],

        assumptions=[
            "Schwarzschild spacetime",
            "Static emitter and observer",
            "Vacuum photon propagation in geometrical optics",
        ],

        limitations=[
            "Real accretion disc spectra require moving-emitter "
            "and relativistic radiative-transfer models.",

            "A static physical observer cannot remain "
            "at the event horizon.",
        ],

        exercises=[
            {
                "question": (
                    "A static emitter is located at 2r_s. "
                    "What frequency is measured at infinity?"
                ),
                "solution": (
                    "nu_o = nu_e sqrt(1 - 1/2) "
                    "= nu_e / sqrt(2)."
                ),
            },
        ],
    ),
}


if set(NEW_GR_KNOWLEDGE).intersection(SCIENTIFIC_KNOWLEDGE):
    raise ValueError("Duplicate scientific knowledge topics.")

SCIENTIFIC_KNOWLEDGE.update(NEW_GR_KNOWLEDGE)



# ============================================================
# GENERAL RELATIVITY — EXPANSION II
# Schwarzschild vacuum solution
# ============================================================

schwarzschild = SCIENTIFIC_KNOWLEDGE["schwarzschild_spacetime"]

schwarzschild["theory"]["advanced"].extend([

    "Choose coordinates adapted to static spherical symmetry, "
    "with areal radius r and time coordinate x0 = ct.",

    "The metric initially contains two unknown radial functions, "
    "alpha(r) and beta(r). These functions determine the temporal "
    "and radial components of spacetime geometry.",

    "The vacuum Einstein equations constrain these functions "
    "through the components of the Ricci curvature tensor.",

    "The temporal and radial equations imply that the sum "
    "of alpha and beta is constant. Asymptotic flatness and "
    "normalization of time allow this constant to be set to zero.",

    "The angular vacuum equation then becomes a first-order "
    "ordinary differential equation for the remaining metric "
    "function.",

    "The integration constant is identified through agreement "
    "with Newtonian gravity in the weak-field limit.",

    "The resulting solution describes the static vacuum exterior "
    "of a spherical body and the exterior region of an ideal "
    "Schwarzschild black hole.",
])


schwarzschild["mathematics"]["equations"].extend([

    equation(
        "static_spherical_metric",
        "Static spherically symmetric metric",
        r"ds^2=-e^{2\alpha(r)}(dx^0)^2"
        r"+e^{2\beta(r)}dr^2+r^2d\Omega^2",
        {
            "alpha": "Dimensionless temporal metric function",
            "beta": "Dimensionless radial metric function",
            "x0": "Time coordinate ct in metres",
            "r": "Areal radius in metres",
            "dOmega": "Angular displacement on the unit sphere",
        },
    ),

    equation(
        "spherical_metric_inverse",
        "Inverse metric components",
        r"g^{\mu\nu}=\mathrm{diag}"
        r"\left(-e^{-2\alpha},e^{-2\beta},"
        r"\frac{1}{r^2},"
        r"\frac{1}{r^2\sin^2\theta}\right)",
        {
            "g": "Inverse metric tensor",
            "alpha": "Temporal metric function",
            "beta": "Radial metric function",
            "theta": "Polar angle",
        },
    ),

    equation(
        "spherical_christoffel_temporal",
        "Temporal connection coefficients",
        r"\Gamma^0_{0r}=\alpha',"
        r"\qquad"
        r"\Gamma^r_{00}=e^{2(\alpha-\beta)}\alpha'",
        {
            "Gamma": "Christoffel connection coefficients",
            "alpha": "Temporal metric function",
            "beta": "Radial metric function",
            "prime": "Differentiation with respect to r",
        },
    ),

    equation(
        "spherical_christoffel_radial",
        "Radial connection coefficients",
        r"\Gamma^r_{rr}=\beta',"
        r"\qquad"
        r"\Gamma^r_{\theta\theta}=-re^{-2\beta},"
        r"\qquad"
        r"\Gamma^r_{\phi\phi}=-re^{-2\beta}\sin^2\theta",
        {
            "Gamma": "Christoffel connection coefficients",
            "beta": "Radial metric function",
            "r": "Areal radius",
            "theta": "Polar angle",
        },
    ),

    equation(
        "spherical_christoffel_angular",
        "Angular connection coefficients",
        r"\Gamma^\theta_{r\theta}"
        r"=\Gamma^\phi_{r\phi}=\frac1r,"
        r"\quad"
        r"\Gamma^\theta_{\phi\phi}"
        r"=-\sin\theta\cos\theta,"
        r"\quad"
        r"\Gamma^\phi_{\theta\phi}=\cot\theta",
        {
            "Gamma": "Christoffel connection coefficients",
            "r": "Areal radius",
            "theta": "Polar angle",
            "phi": "Azimuthal angle",
        },
    ),

    equation(
        "ricci_temporal_component",
        "Temporal Ricci tensor component",
        r"R_{00}=e^{2(\alpha-\beta)}"
        r"\left(\alpha''+\alpha'^2"
        r"-\alpha'\beta'+\frac{2\alpha'}r\right)",
        {
            "R00": "Temporal Ricci component",
            "alpha": "Temporal metric function",
            "beta": "Radial metric function",
            "prime": "Radial differentiation",
        },
    ),

    equation(
        "ricci_radial_component",
        "Radial Ricci tensor component",
        r"R_{rr}=-\alpha''-\alpha'^2"
        r"+\alpha'\beta'+\frac{2\beta'}r",
        {
            "Rrr": "Radial Ricci component",
            "alpha": "Temporal metric function",
            "beta": "Radial metric function",
        },
    ),

    equation(
        "ricci_angular_component",
        "Angular Ricci tensor component",
        r"R_{\theta\theta}=1-e^{-2\beta}"
        r"\left[1+r(\alpha'-\beta')\right]",
        {
            "R_theta_theta": "Angular Ricci component",
            "alpha": "Temporal metric function",
            "beta": "Radial metric function",
            "r": "Areal radius",
        },
    ),

    equation(
        "schwarzschild_vacuum_ode",
        "Reduced vacuum differential equation",
        r"rf'(r)+f(r)=1",
        {
            "f": "Remaining metric function",
            "r": "Areal radius",
        },
    ),

    equation(
        "newtonian_metric_limit",
        "Newtonian weak-field limit",
        r"g_{00}\simeq-\left(1+\frac{2\Phi}{c^2}\right),"
        r"\qquad\Phi=-\frac{GM}{r}",
        {
            "g00": "Temporal metric component",
            "Phi": "Newtonian gravitational potential in J/kg",
            "G": "Gravitational constant",
            "M": "Gravitational mass",
            "c": "Speed of light",
        },
    ),
])


schwarzschild["mathematics"]["derivations"].append(

    derivation(
        "Derivation of the Schwarzschild vacuum metric",

        [
            (
                "Begin with Einstein's field equations "
                "in vacuum and set the cosmological constant to zero.",
                r"R_{\mu\nu}-\frac12Rg_{\mu\nu}=0",
            ),

            (
                "Contract the equation with the inverse metric "
                "in four spacetime dimensions.",
                r"R-2R=0\Longrightarrow R=0",
            ),

            (
                "Substitute the vanishing Ricci scalar "
                "into the field equations.",
                r"R_{\mu\nu}=0",
            ),

            (
                "Impose static spherical symmetry "
                "and choose x0 = ct.",
                r"ds^2=-e^{2\alpha}(dx^0)^2"
                r"+e^{2\beta}dr^2+r^2d\Omega^2",
            ),

            (
                "Evaluate the Levi-Civita connection "
                "from the metric.",
                r"\Gamma^\rho_{\mu\nu}"
                r"=\frac12g^{\rho\sigma}"
                r"(\partial_\mu g_{\sigma\nu}"
                r"+\partial_\nu g_{\sigma\mu}"
                r"-\partial_\sigma g_{\mu\nu})",
            ),

            (
                "For example, the only nonzero contribution "
                "to this temporal connection coefficient comes "
                "from the radial derivative of g00.",
                r"\Gamma^0_{0r}"
                r"=\frac12(-e^{-2\alpha})"
                r"(-2\alpha'e^{2\alpha})=\alpha'",
            ),

            (
                "Contract the Riemann tensor to obtain "
                "the Ricci tensor.",
                r"R_{\mu\nu}="
                r"\partial_\rho\Gamma^\rho_{\mu\nu}"
                r"-\partial_\nu\Gamma^\rho_{\mu\rho}"
                r"+\Gamma^\rho_{\rho\lambda}"
                r"\Gamma^\lambda_{\mu\nu}"
                r"-\Gamma^\rho_{\nu\lambda}"
                r"\Gamma^\lambda_{\mu\rho}",
            ),

            (
                "Combine the temporal and radial Ricci components. "
                "The second derivatives and quadratic terms cancel.",
                r"e^{2(\beta-\alpha)}R_{00}+R_{rr}"
                r"=\frac2r(\alpha'+\beta')=0",
            ),

            (
                "Integrate the resulting differential equation.",
                r"\alpha'+\beta'=0"
                r"\Longrightarrow\alpha+\beta=C",
            ),

            (
                "Normalize the time coordinate at infinity.",
                r"\alpha+\beta=0",
            ),

            (
                "Introduce a single metric function.",
                r"f(r)=e^{2\alpha}=e^{-2\beta}",
            ),

            (
                "Differentiate the exponential function.",
                r"f'=2\alpha'f",
            ),

            (
                "Use the angular vacuum equation.",
                r"R_{\theta\theta}"
                r"=1-f(1+2r\alpha')=0",
            ),

            (
                "Insert the expression for f prime.",
                r"1-f-rf'=0",
            ),

            (
                "Recognize the derivative of a product.",
                r"\frac{d}{dr}(rf)=1",
            ),

            (
                "Integrate with respect to radius.",
                r"rf=r+C_1",
            ),

            (
                "Divide by r.",
                r"f(r)=1+\frac{C_1}{r}",
            ),

            (
                "Match the temporal metric component to "
                "the Newtonian weak-field approximation.",
                r"1+\frac{C_1}{r}"
                r"=1-\frac{2GM}{rc^2}",
            ),

            (
                "Identify the integration constant.",
                r"C_1=-\frac{2GM}{c^2}",
            ),

            (
                "Obtain the Schwarzschild metric function.",
                r"f(r)=1-\frac{2GM}{rc^2}",
            ),

            (
                "Check the remaining temporal and radial equations. "
                "For this function, the required derivative "
                "combination vanishes.",
                r"\frac12 f''+\frac{f'}r=0",
            ),

            (
                "Restore the ordinary time coordinate t "
                "and insert the metric function.",
                r"ds^2=-\left(1-\frac{2GM}{rc^2}\right)c^2dt^2"
                r"+\left(1-\frac{2GM}{rc^2}\right)^{-1}dr^2"
                r"+r^2d\Omega^2",
            ),
        ],

        "The derivation assumes a static spherical vacuum region, "
        "zero cosmological constant and asymptotic flatness. "
        "It constructs the Schwarzschild exterior solution; "
        "it does not independently prove Birkhoff's theorem "
        "or establish the global event horizon.",
    ),
)


schwarzschild["exercises"].extend([

    {
        "question": (
            "Why does R_mu_nu = 0 not imply that spacetime is flat?"
        ),
        "solution": (
            "The Ricci tensor is a contraction of the Riemann "
            "tensor. The full curvature tensor can remain "
            "nonzero even when the Ricci tensor vanishes."
        ),
    },

    {
        "question": (
            "Solve the differential equation rf' + f = 1."
        ),
        "solution": (
            "Recognize the left-hand side as d(rf)/dr. "
            "Integrating gives rf = r + C. Dividing by r "
            "gives f = 1 + C/r."
        ),
    },

    {
        "question": (
            "What geometry is recovered when M approaches zero?"
        ),
        "solution": (
            "The metric function approaches one, giving "
            "Minkowski spacetime in spherical spatial coordinates."
        ),
    },
])
