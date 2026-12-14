"""Mathematics, statistics and computational science research topics."""


MATHEMATICS_TOPICS = {

    "differential_calculus": (
        "Differential calculus",
        "Derivatives, rates of change, gradients and "
        "local approximations of mathematical functions.",
        ("mathematics",),
        ("differential calculus", "partial derivatives",
         "Taylor expansion", "total derivative"),
    ),

    "integral_calculus": (
        "Integral calculus",
        "Integration, accumulation and continuous "
        "summation of physical quantities.",
        ("mathematics",),
        ("integral calculus", "definite integral",
         "multiple integrals", "integration techniques"),
    ),

    "vector_calculus": (
        "Vector calculus",
        "Differential and integral operations on scalar "
        "and vector fields.",
        ("mathematics", "electromagnetism",
         "fluid_dynamics"),
        ("vector calculus", "gradient divergence curl",
         "Stokes theorem", "divergence theorem"),
    ),

    "linear_algebra": (
        "Linear algebra",
        "Vector spaces, matrices, linear transformations "
        "and eigenvalue problems.",
        ("mathematics", "computational_science"),
        ("linear algebra", "eigenvalues eigenvectors",
         "matrix decomposition", "vector space"),
    ),

    "tensor_calculus": (
        "Tensor calculus",
        "Tensor transformations, covariant derivatives "
        "and mathematical descriptions of geometric quantities.",
        ("mathematics", "general_relativity"),
        ("tensor calculus", "covariant derivative",
         "Christoffel symbols", "tensor transformation"),
    ),

    "ordinary_differential_equations": (
        "Ordinary differential equations",
        "Equations governing functions of a single "
        "independent variable and their evolution.",
        ("mathematics", "computational_science"),
        ("ordinary differential equations",
         "initial value problem", "boundary value problem"),
    ),

    "partial_differential_equations": (
        "Partial differential equations",
        "Equations involving partial derivatives of "
        "functions of multiple independent variables.",
        ("mathematics", "fluid_dynamics",
         "computational_science"),
        ("partial differential equations",
         "wave equation", "diffusion equation",
         "elliptic hyperbolic parabolic equations"),
    ),

    "fourier_analysis": (
        "Fourier analysis",
        "Representation of functions and signals through "
        "frequency components and Fourier transforms.",
        ("mathematics", "optics_photonics",
         "computational_science"),
        ("Fourier transform", "Fourier series",
         "frequency domain", "discrete Fourier transform"),
    ),

    "probability_theory": (
        "Probability theory",
        "Random variables, probability distributions "
        "and mathematical descriptions of uncertainty.",
        ("mathematics", "statistics"),
        ("probability theory", "probability distribution",
         "conditional probability", "random variable"),
    ),

    "likelihood_functions": (
        "Statistical likelihood functions",
        "Evaluation of statistical models through "
        "the probability or density of observed data.",
        ("statistics", "mathematics"),
        ("likelihood function", "maximum likelihood",
         "log likelihood", "likelihood ratio"),
    ),

    "bayesian_inference": (
        "Bayesian inference",
        "Updating parameter distributions using "
        "observational evidence and prior information.",
        ("statistics", "mathematics",
         "computational_science"),
        ("Bayesian inference", "posterior distribution",
         "Bayesian evidence", "prior distribution"),
    ),

    "frequentist_inference": (
        "Frequentist statistical inference",
        "Parameter estimation and uncertainty assessment "
        "through repeated-sampling statistical principles.",
        ("statistics", "mathematics"),
        ("frequentist inference", "confidence interval",
         "sampling distribution", "statistical estimator"),
    ),

    "uncertainty_propagation": (
        "Scientific uncertainty propagation",
        "Propagation of measurement uncertainties "
        "through mathematical models and derived quantities.",
        ("statistics", "mathematics",
         "observational_astronomy"),
        ("uncertainty propagation", "error propagation",
         "measurement uncertainty", "uncertainty budget"),
    ),

    "covariance_correlation": (
        "Covariance and statistical correlation",
        "Relationships between random variables and "
        "their influence on statistical inference.",
        ("statistics", "mathematics"),
        ("covariance matrix", "correlation coefficient",
         "parameter correlation", "correlated uncertainties"),
    ),

    "statistical_regression": (
        "Statistical regression and model fitting",
        "Estimation of relationships between variables "
        "and fitting mathematical models to observations.",
        ("statistics", "mathematics",
         "computational_science"),
        ("linear regression", "nonlinear regression",
         "least squares fitting", "weighted least squares"),
    ),

    "statistical_model_selection": (
        "Statistical model selection",
        "Comparison of competing statistical models "
        "using appropriate evidence and complexity criteria.",
        ("statistics", "computational_science"),
        ("model selection", "Bayes factor",
         "Akaike information criterion",
         "Bayesian information criterion"),
    ),

    "markov_chain_monte_carlo": (
        "Markov chain Monte Carlo",
        "Sampling from probability distributions "
        "through constructed Markov chains.",
        ("statistics", "mathematics",
         "computational_science"),
        ("Markov chain Monte Carlo", "MCMC sampling",
         "Metropolis Hastings", "MCMC convergence"),
    ),

    "monte_carlo_simulation": (
        "Monte Carlo simulation",
        "Numerical investigation of mathematical "
        "and physical systems through random sampling.",
        ("computational_science", "statistics",
         "mathematics"),
        ("Monte Carlo simulation", "random sampling",
         "Monte Carlo integration", "stochastic simulation"),
    ),

    "numerical_integration": (
        "Numerical integration",
        "Approximation of integrals using "
        "discrete numerical evaluation methods.",
        ("mathematics", "computational_science"),
        ("numerical integration", "trapezoidal rule",
         "Simpson rule", "Gaussian quadrature"),
    ),

    "numerical_root_finding": (
        "Numerical root finding",
        "Computational determination of solutions "
        "to nonlinear algebraic equations.",
        ("mathematics", "computational_science"),
        ("root finding", "Newton Raphson method",
         "bisection method", "nonlinear equation solver"),
    ),

    "numerical_ode_methods": (
        "Numerical methods for ordinary differential equations",
        "Numerical integration of dynamical systems "
        "governed by ordinary differential equations.",
        ("mathematics", "computational_science"),
        ("numerical ODE solver", "Runge Kutta method",
         "adaptive time stepping", "stiff differential equations"),
    ),

    "numerical_pde_methods": (
        "Numerical methods for partial differential equations",
        "Spatial and temporal discretization of "
        "partial differential equations.",
        ("mathematics", "computational_science",
         "fluid_dynamics"),
        ("finite difference method", "finite volume method",
         "finite element method", "numerical PDE solver"),
    ),

    "numerical_optimization": (
        "Numerical optimization",
        "Computational determination of parameter values "
        "that minimize or maximize objective functions.",
        ("mathematics", "computational_science",
         "statistics"),
        ("numerical optimization", "gradient descent",
         "objective function", "constrained optimization"),
    ),

    "scientific_inverse_problems": (
        "Scientific inverse problems",
        "Inference of underlying physical parameters "
        "or structures from indirect observations.",
        ("mathematics", "statistics",
         "computational_science"),
        ("inverse problem", "inverse modelling",
         "regularization", "parameter identifiability"),
    ),

    "time_series_analysis": (
        "Scientific time-series analysis",
        "Analysis of time-dependent measurements, "
        "variability, periodicity and temporal correlations.",
        ("statistics", "mathematics",
         "observational_astronomy"),
        ("time series analysis", "periodogram",
         "Lomb Scargle periodogram", "autocorrelation"),
    ),

    "scientific_signal_processing": (
        "Scientific signal processing",
        "Extraction and analysis of meaningful information "
        "from measured signals and noisy observations.",
        ("computational_science", "mathematics",
         "instrumentation"),
        ("signal processing", "digital filtering",
         "signal to noise ratio", "noise reduction"),
    ),

    "numerical_error_convergence": (
        "Numerical error and convergence",
        "Assessment of discretization errors, "
        "round-off errors and numerical convergence.",
        ("computational_science", "mathematics"),
        ("numerical convergence", "truncation error",
         "round off error", "convergence analysis"),
    ),

    "numerical_interpolation": (
        "Numerical interpolation",
        "Estimation of function values between "
        "known data points under specified assumptions.",
        ("mathematics", "computational_science"),
        ("numerical interpolation", "spline interpolation",
         "polynomial interpolation", "interpolation error"),
    ),

    "scientific_reproducibility": (
        "Computational scientific reproducibility",
        "Reproducible computational analyses through "
        "documented methods, data and software environments.",
        ("computational_science", "statistics"),
        ("scientific reproducibility",
         "reproducible research", "scientific workflow",
         "computational reproducibility"),
    ),

    "dimensional_analysis": (
        "Physical dimensional analysis",
        "Analysis of physical dimensions, scaling relations "
        "and dimensionless quantities.",
        ("mathematics", "classical_mechanics"),
        ("dimensional analysis", "Buckingham Pi theorem",
         "dimensionless parameters", "physical scaling laws"),
    ),

    "statistical_hypothesis_testing": (
        "Statistical hypothesis testing",
        "Evaluation of statistical hypotheses using "
        "test statistics and controlled error probabilities.",
        ("statistics", "mathematics"),
        ("hypothesis testing", "p value",
         "statistical significance", "statistical power"),
    ),

    "gaussian_processes": (
        "Gaussian process modelling",
        "Probabilistic modelling of functions using "
        "Gaussian processes and covariance kernels.",
        ("statistics", "mathematics",
         "computational_science"),
        ("Gaussian process", "covariance kernel",
         "Gaussian process regression",
         "Gaussian process light curve"),
    ),

    "spherical_harmonics": (
        "Spherical harmonic analysis",
        "Representation of functions on spherical "
        "surfaces using spherical harmonic basis functions.",
        ("mathematics", "cosmology",
         "observational_astronomy"),
        ("spherical harmonics", "multipole expansion",
         "angular power spectrum",
         "spherical harmonic decomposition"),
    ),

    "complex_analysis": (
        "Complex analysis",
        "Complex-valued functions, analytic functions "
        "and integration in the complex plane.",
        ("mathematics", "quantum_mechanics",
         "optics_photonics"),
        ("complex analysis", "analytic function",
         "complex contour integration", "residue theorem"),
    ),

    "numerical_linear_algebra": (
        "Numerical linear algebra",
        "Computational solution of matrix equations, "
        "eigenvalue problems and matrix decompositions.",
        ("mathematics", "computational_science"),
        ("numerical linear algebra",
         "singular value decomposition",
         "matrix conditioning", "sparse matrix solver"),
    ),

}

