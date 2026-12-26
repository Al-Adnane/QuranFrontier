"""
Information Geometry of Evolutionary Dynamics
==============================================
Field: Fisher-Rao Riemannian geometry on the space of evolutionary models.
Core object: Statistical manifold (M, g) of probability distributions where:
  M = {p_θ(x) : θ ∈ Θ} = family of evolutionary models
  g_{ij}(θ) = I_{ij}(θ) = Fisher information matrix
            = E[-∂²/∂θᵢ∂θⱼ log p_θ(x)]  [metric tensor]

Fisher-Rao metric:
  ds² = Σᵢⱼ I_{ij}(θ) dθⁱ dθʲ   [infinitesimal distance on M]

Geodesic distance (Fisher-Rao):
  d_FR(p, q) = 2 arccos(∫ √(p(x)q(x)) dx)  [Bhattacharyya angle]
             = 2 arccos(BC(p,q))  where BC = Bhattacharyya coefficient

Evolutionary applications:
  Kimura neutral model: p_θ = Beta(4N_e μ, 4N_e ν) for allele frequencies
  Selection model: p_θ with fitness coefficient s
  Genetic drift: diffusion on [0,1] with drift N_e s x(1-x) and diffusion x(1-x)/(2N_e)

Natural gradient descent (Amari 1998):
  θ̇ = -I(θ)⁻¹ ∇L(θ)  [steepest descent in Fisher-Rao metric]

Cramér-Rao bound:
  Var(θ̂) ≥ I(θ)⁻¹  [minimum variance bound for any unbiased estimator]

Population genetics geometry:
  Wright-Fisher model: drift + selection + mutation on Λ-simplex
  Fisher metric on allele frequency simplex: I_{ij} = δᵢⱼ/(pᵢ(1-pᵢ)) × 2N_e

References:
  Amari, S. & Nagaoka, H. (2000) Methods of Information Geometry. AMS.
  Kimura, M. (1962) Genetics 47:713–719.
  Kimura, M. (1983) The Neutral Theory of Molecular Evolution. CUP.
  Ewens, W.J. (2004) Mathematical Population Genetics. Springer.
  Fisher, R.A. (1925) Proc. R. Soc. Edinb. 42:321–341.
  Rao, C.R. (1945) Bull. Calcutta Math. Soc. 37:81–91.
"""

from __future__ import annotations

import math
import warnings
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import minimize_scalar, minimize
from scipy.special import betaln, gammaln
from scipy.stats import beta as beta_dist


# ---------------------------------------------------------------------------
# Population model parameter sets
# ---------------------------------------------------------------------------
POPULATION_MODELS: Dict[str, Dict[str, float]] = {
    "neutral": {
        "Ne":  10_000.0,   # effective population size
        "mu":  1e-8,       # forward mutation rate [per site per generation]
        "nu":  1e-8,       # backward mutation rate [per site per generation]
        "s":   0.0,        # selection coefficient
        "h":   0.5,        # dominance coefficient (additive: h=0.5)
    },
    "selection": {
        "Ne":  10_000.0,
        "mu":  1e-8,
        "nu":  1e-8,
        "s":   0.01,       # s > 0 → positive selection
        "h":   0.5,
    },
    "bottleneck": {
        "Ne":  100.0,      # severe bottleneck
        "mu":  1e-8,
        "nu":  1e-8,
        "s":   0.0,
        "h":   0.5,
    },
}


# ---------------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------------
@dataclass
class WrightFisherResult:
    """Output of a Wright-Fisher simulation."""
    generations: np.ndarray    # [0, 1, ..., n_generations]
    allele_freq: np.ndarray    # allele frequency trajectory (one replicate)
    fixed: Optional[bool] = None    # True if fixed at 1, False if lost, None if polymorphic


@dataclass
class InferenceResult:
    """Results of maximum-likelihood evolutionary inference."""
    parameter: str
    estimate: float
    cramer_rao_lower: float     # CRB: Var ≥ I^{-1}
    standard_error: float       # sqrt(I^{-1}), asymptotic
    log_likelihood: float


@dataclass
class NaturalGradientStep:
    """One step of natural gradient descent."""
    theta: np.ndarray           # parameter vector
    gradient: np.ndarray        # ordinary gradient ∇L
    natural_gradient: np.ndarray  # I^{-1} ∇L
    step_size: float
    loss: float


# ---------------------------------------------------------------------------
# Fisher-Rao Manifold
# ---------------------------------------------------------------------------
class FisherRaoManifold:
    """
    Operations on the Fisher-Rao statistical manifold.

    The manifold M = {p_θ} is equipped with the Riemannian metric
    g_{ij}(θ) = I_{ij}(θ) = E_p[-∂²log p / ∂θᵢ∂θⱼ].

    Supported models
    ----------------
    'bernoulli':
        p_θ(x) = θˣ (1-θ)^{1-x},  x ∈ {0,1},  θ ∈ (0,1)
        I(θ)   = 1 / [θ(1-θ)]

    'beta':
        p_{α,β}(x) = x^{α-1}(1-x)^{β-1} / B(α,β),  x ∈ (0,1)
        I_{αα} = ψ₁(α) - ψ₁(α+β)
        I_{ββ} = ψ₁(β) - ψ₁(α+β)
        I_{αβ} = -ψ₁(α+β)
        where ψ₁ = trigamma function

    'normal':
        p_{μ,σ²}(x) = N(μ, σ²)
        I = diag(1/σ², 2/σ⁴)   (diagonal in (μ, σ²) parameterisation)

    'kimura':
        Stationary Beta(4Nₑμ, 4Nₑν) from Kimura's diffusion model.
        Parameterised by θ = (Nₑ, μ).
    """

    # ------------------------------------------------------------------
    def fisher_information_matrix(
        self,
        theta: Union[float, np.ndarray],
        model: str = "bernoulli",
    ) -> np.ndarray:
        """
        Compute the Fisher information matrix I(θ) for the given model.

        Parameters
        ----------
        theta : float or 1-D array
            Model parameters (meaning depends on model).
        model : str
            'bernoulli', 'beta', 'normal', 'kimura'

        Returns
        -------
        I : (d, d) positive-definite Fisher information matrix.
        """
        if model == "bernoulli":
            p = float(np.atleast_1d(theta)[0])
            p = np.clip(p, 1e-12, 1.0 - 1e-12)
            return np.array([[1.0 / (p * (1.0 - p))]])

        elif model == "beta":
            theta = np.asarray(theta, dtype=np.float64).ravel()
            a, b  = float(theta[0]), float(theta[1])
            a = max(a, 1e-9)
            b = max(b, 1e-9)
            # Trigamma function via polygamma
            from scipy.special import polygamma
            psi1_a   = polygamma(1, a)
            psi1_b   = polygamma(1, b)
            psi1_ab  = polygamma(1, a + b)
            I = np.array([
                [psi1_a - psi1_ab, -psi1_ab],
                [-psi1_ab,          psi1_b - psi1_ab],
            ])
            return I

        elif model == "normal":
            theta = np.asarray(theta, dtype=np.float64).ravel()
            _, sigma2 = float(theta[0]), float(theta[1])
            sigma2 = max(sigma2, 1e-12)
            I = np.diag([1.0 / sigma2, 2.0 / sigma2**2])
            return I

        elif model == "kimura":
            # Kimura stationary distribution = Beta(4Nₑμ, 4Nₑν)
            # Parameterise by θ = (Nₑ, μ), with ν = μ (symmetric)
            theta = np.asarray(theta, dtype=np.float64).ravel()
            Ne, mu = float(theta[0]), float(theta[1])
            Ne = max(Ne, 1.0)
            mu = max(mu, 1e-15)
            nu  = mu   # symmetric mutation assumed
            a   = 4.0 * Ne * mu
            b   = 4.0 * Ne * nu

            # I in (a, b) parameterisation (Beta FIM)
            from scipy.special import polygamma
            psi1_a  = polygamma(1, a)
            psi1_b  = polygamma(1, b)
            psi1_ab = polygamma(1, a + b)
            I_ab = np.array([
                [psi1_a - psi1_ab, -psi1_ab],
                [-psi1_ab,          psi1_b - psi1_ab],
            ])

            # Jacobian ∂(a,b)/∂(Ne,μ): a=4Nₑμ, b=4Nₑν=4Nₑμ
            J = np.array([
                [4.0 * mu,  4.0 * Ne],   # da/dNe, da/dμ
                [4.0 * nu,  4.0 * Ne],   # db/dNe, db/dν → db/dμ (ν=μ)
            ])
            # I in (Ne, mu) parameterisation via change of variables
            I_Nemu = J.T @ I_ab @ J
            return I_Nemu

        else:
            raise ValueError(f"Unknown model: '{model}'. "
                             f"Choose from 'bernoulli', 'beta', 'normal', 'kimura'.")

    # ------------------------------------------------------------------
    def geodesic_distance(self, p: np.ndarray, q: np.ndarray) -> float:
        """
        Compute the Fisher-Rao geodesic distance between two discrete
        probability vectors via the Bhattacharyya angle.

        d_FR(p, q) = 2 arccos(BC(p, q))
        BC(p, q)   = Σ_x √(p(x) q(x))   [Bhattacharyya coefficient]

        For continuous distributions this generalises to:
        d_FR(p, q) = 2 arccos(∫ √(p(x)q(x)) dx)

        Parameters
        ----------
        p, q : 1-D arrays representing probability mass/density vectors.
               Must be non-negative; will be normalised internally.

        Returns
        -------
        float — Fisher-Rao distance in [0, π].
        """
        p = np.asarray(p, dtype=np.float64).ravel()
        q = np.asarray(q, dtype=np.float64).ravel()
        assert len(p) == len(q), "p and q must have the same length."

        # Normalise
        p = p / (p.sum() + 1e-300)
        q = q / (q.sum() + 1e-300)

        bc = float(np.sum(np.sqrt(p * q)))
        bc = np.clip(bc, -1.0, 1.0)
        return 2.0 * math.acos(bc)

    # ------------------------------------------------------------------
    def geodesic_distance_beta(
        self,
        theta_p: np.ndarray,
        theta_q: np.ndarray,
        n_quad: int = 1000,
    ) -> float:
        """
        Compute Fisher-Rao distance between two Beta distributions via
        numerical Bhattacharyya coefficient:

        BC(Beta(a,b), Beta(c,d)) = ∫₀¹ √(p(x;a,b) q(x;c,d)) dx

        Uses Gauss-Legendre quadrature on (0, 1).

        Parameters
        ----------
        theta_p : (a, b) — parameters of first Beta
        theta_q : (c, d) — parameters of second Beta

        Returns
        -------
        float — Fisher-Rao distance.
        """
        a, b = float(theta_p[0]), float(theta_p[1])
        c, d = float(theta_q[0]), float(theta_q[1])

        # Bhattacharyya coefficient via Gauss quadrature
        x_nodes, w = np.polynomial.legendre.leggauss(n_quad)
        # Map from [-1, 1] to (ε, 1-ε)
        eps = 1e-8
        x = 0.5 * (x_nodes + 1.0) * (1.0 - 2 * eps) + eps
        dx = 0.5 * (1.0 - 2 * eps)

        log_p = (a - 1.0) * np.log(x) + (b - 1.0) * np.log(1.0 - x) - betaln(a, b)
        log_q = (c - 1.0) * np.log(x) + (d - 1.0) * np.log(1.0 - x) - betaln(c, d)

        integrand = np.exp(0.5 * (log_p + log_q))  # √(p * q)
        bc = float(np.dot(w, integrand) * dx)
        bc = np.clip(bc, 1e-15, 1.0 - 1e-15)
        return 2.0 * math.acos(bc)

    # ------------------------------------------------------------------
    def natural_gradient(
        self,
        theta: np.ndarray,
        grad_L: np.ndarray,
        model: str = "bernoulli",
        ridge: float = 1e-8,
    ) -> np.ndarray:
        """
        Compute the natural gradient: ñ∇L = I(θ)⁻¹ ∇L(θ).

        In the Fisher-Rao metric, steepest descent is:
          θ_{t+1} = θ_t - η I(θ)⁻¹ ∇L(θ)

        which adapts the step size to the local curvature of the
        statistical manifold, ensuring parameter-reparametrisation invariance.

        Parameters
        ----------
        theta  : current parameter vector
        grad_L : ordinary gradient ∇_θ L  (same shape as theta)
        model  : model string (same as fisher_information_matrix)
        ridge  : Tikhonov regularisation for numerical stability

        Returns
        -------
        natural_grad : I(θ)⁻¹ ∇L — same shape as theta
        """
        theta = np.asarray(theta, dtype=np.float64).ravel()
        grad_L = np.asarray(grad_L, dtype=np.float64).ravel()

        I  = self.fisher_information_matrix(theta, model=model)
        d  = I.shape[0]
        I_reg = I + ridge * np.eye(d)

        try:
            nat_grad = np.linalg.solve(I_reg, grad_L)
        except np.linalg.LinAlgError:
            nat_grad = np.linalg.lstsq(I_reg, grad_L, rcond=None)[0]

        return nat_grad

    # ------------------------------------------------------------------
    def parallel_transport(
        self,
        v: np.ndarray,
        gamma: np.ndarray,
        model: str = "bernoulli",
    ) -> np.ndarray:
        """
        Approximate parallel transport of tangent vector v along a
        discrete path gamma on the statistical manifold.

        Uses the Schild's ladder (first-order) approximation:
          v_{t+1} ≈ v_t + Γ^k_{ij} v^i dγ^j / dt × dt

        where Γ are Christoffel symbols of the Fisher-Rao metric.
        For the Bernoulli manifold (1-D), this reduces to:
          Γ = -(1 - 2θ) / (2 θ(1-θ))

        Parameters
        ----------
        v     : tangent vector at gamma[0]
        gamma : (n_steps, d) path on the manifold
        model : model (only 'bernoulli' has analytic Christoffel symbols)

        Returns
        -------
        v_transported : tangent vector at gamma[-1]
        """
        gamma = np.asarray(gamma, dtype=np.float64)
        v     = np.asarray(v, dtype=np.float64).copy()

        if model == "bernoulli":
            for i in range(len(gamma) - 1):
                theta = float(gamma[i])
                theta = np.clip(theta, 1e-9, 1.0 - 1e-9)
                dtheta = float(gamma[i + 1] - gamma[i])
                # Christoffel symbol for Bernoulli in θ parameterisation
                Gamma = -(1.0 - 2.0 * theta) / (2.0 * theta * (1.0 - theta))
                v = v + Gamma * v * dtheta
        else:
            # Generic: use finite-difference of I^{1/2} (first-order approx)
            warnings.warn(
                f"Parallel transport for model='{model}' uses first-order "
                f"finite-difference of metric; may be inaccurate.",
                UserWarning,
            )
            for i in range(len(gamma) - 1):
                I_curr = self.fisher_information_matrix(gamma[i], model=model)
                I_next = self.fisher_information_matrix(gamma[i + 1], model=model)
                # Scale v to preserve its length under the changing metric
                len_curr = float(np.sqrt(v @ I_curr @ v))
                len_next_proxy = float(np.sqrt(v @ I_next @ v))
                if len_next_proxy > 1e-15 and len_curr > 1e-15:
                    v *= len_curr / len_next_proxy

        return v


# ---------------------------------------------------------------------------
# Wright-Fisher Model
# ---------------------------------------------------------------------------
class WrightFisherModel:
    """
    Wright-Fisher diffusion model for allele frequency dynamics.

    Discrete Wright-Fisher process (d = 2 alleles, A and a):
      X_{t+1} | X_t = k/N  ~  Binomial(2N_e, p̃_k)

    where the effective frequency p̃_k includes selection and mutation:
      p̃ = p(1 + s h + s(1-2h)p) / w̄  +  μ(1-p) - ν p
      w̄ = 1 + 2shp + s(1-2h)p²

    For additive selection (h=0.5):
      p̃ ≈ p(1 + sp/2) / (1 + sp) + μ(1-p) - νp

    Diffusion limit (Kimura 1964; Ewens 2004):
      dp = [a(p) dt + √(b(p)) dW]
      a(p) = Nₑ s p(1-p) h  +  μ(1-p) - νp   [drift]
      b(p) = p(1-p) / (2Nₑ)                   [diffusion]

    Stationary distribution (neutral, μ = ν):
      π(p) ∝ p^{4Nₑμ - 1} (1-p)^{4Nₑν - 1}  [Beta distribution]

    Kimura fixation probability (with selection):
      u(p₀) = [1 - exp(-2 Nₑ s p₀ h₂)] / [1 - exp(-2 Nₑ s h₂)]
      h₂ = h + (1-2h)p₀  (dominance at p₀)
    """

    def __init__(self, model_name: str = "neutral") -> None:
        params = POPULATION_MODELS.get(model_name)
        if params is None:
            raise ValueError(f"Unknown model '{model_name}'. "
                             f"Available: {list(POPULATION_MODELS.keys())}")
        self.Ne   = params["Ne"]
        self.mu   = params["mu"]
        self.nu   = params["nu"]
        self.s    = params["s"]
        self.h    = params["h"]
        self.model_name = model_name

    # ------------------------------------------------------------------
    def _effective_frequency(self, p: float) -> float:
        """Compute the effective frequency p̃ after selection + mutation."""
        # Selection (additive)
        w_bar = 1.0 + self.s * (2.0 * self.h * p + (1.0 - 2.0 * self.h) * p**2)
        w_bar = max(w_bar, 1e-12)
        p_sel = p * (1.0 + self.s * (self.h + (1.0 - 2.0 * self.h) * p)) / w_bar
        # Mutation
        p_mut = p_sel * (1.0 - self.mu) + (1.0 - p_sel) * self.nu
        return float(np.clip(p_mut, 0.0, 1.0))

    # ------------------------------------------------------------------
    def simulate(
        self,
        n_generations: int = 1000,
        Ne: Optional[float] = None,
        s: Optional[float] = None,
        mu: Optional[float] = None,
        p0: float = 0.5,
        seed: int = 0,
    ) -> WrightFisherResult:
        """
        Simulate one replicate of the Wright-Fisher process.

        Parameters
        ----------
        n_generations : int
        Ne, s, mu : override model parameters if given
        p0  : initial allele frequency
        seed : RNG seed

        Returns
        -------
        WrightFisherResult
        """
        rng = np.random.default_rng(seed)
        Ne_  = float(Ne  if Ne  is not None else self.Ne)
        s_   = float(s   if s   is not None else self.s)
        mu_  = float(mu  if mu  is not None else self.mu)

        # Store original params, temporarily override
        Ne_orig, s_orig, mu_orig = self.Ne, self.s, self.mu
        self.Ne, self.s, self.mu = Ne_, s_, mu_

        N2 = int(round(2.0 * Ne_))   # diploid population: 2N gene copies
        N2 = max(N2, 2)

        freqs = np.empty(n_generations + 1, dtype=np.float64)
        freqs[0] = p0
        p = p0

        for gen in range(n_generations):
            p_tilde = self._effective_frequency(p)
            k = rng.binomial(N2, p_tilde)
            p = k / N2
            freqs[gen + 1] = p

        # Restore
        self.Ne, self.s, self.mu = Ne_orig, s_orig, mu_orig

        fixed: Optional[bool] = None
        if freqs[-1] >= 1.0 - 1.0 / N2:
            fixed = True
        elif freqs[-1] <= 1.0 / N2:
            fixed = False

        return WrightFisherResult(
            generations = np.arange(n_generations + 1),
            allele_freq = freqs,
            fixed       = fixed,
        )

    # ------------------------------------------------------------------
    def fixation_probability(
        self,
        p0: float,
        s: Optional[float] = None,
        Ne: Optional[float] = None,
    ) -> float:
        """
        Kimura's fixation probability formula (Kimura 1962).

        For additive selection (h = 0.5):
          u(p₀) = [1 - exp(-4 Nₑ s p₀)] / [1 - exp(-4 Nₑ s)]

        For neutral evolution (s = 0):
          u(p₀) = p₀   (follows from the formula by L'Hôpital)

        Parameters
        ----------
        p0 : initial allele frequency
        s  : selection coefficient (overrides model value if given)
        Ne : effective population size (overrides if given)

        Returns
        -------
        float — fixation probability
        """
        s_  = float(s  if s  is not None else self.s)
        Ne_ = float(Ne if Ne is not None else self.Ne)

        if abs(s_) < 1e-10:
            return float(p0)  # neutral: u = p₀

        gamma = 4.0 * Ne_ * s_
        p0    = float(np.clip(p0, 1e-12, 1.0 - 1e-12))

        try:
            numerator   = 1.0 - math.exp(-gamma * p0)
            denominator = 1.0 - math.exp(-gamma)
            if abs(denominator) < 1e-15:
                return float(p0)
            return float(np.clip(numerator / denominator, 0.0, 1.0))
        except OverflowError:
            # |γ| >> 1: asymptotic result
            if gamma > 0:
                return float(np.clip(1.0 - math.exp(-gamma * p0), 0.0, 1.0))
            else:
                return 0.0

    # ------------------------------------------------------------------
    def stationary_distribution(self, n_bins: int = 200) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute the stationary distribution π(p) of the Wright-Fisher
        diffusion (Kimura 1955; Ewens 2004):

          π(p) ∝ p^{4Nₑμ - 1} (1-p)^{4Nₑν - 1}  [Beta distribution]

        with additional selection component for s ≠ 0.

        For selection (additive h=0.5):
          π(p) ∝ exp(4Nₑsp) · p^{4Nₑμ - 1} (1-p)^{4Nₑν - 1}

        Parameters
        ----------
        n_bins : number of frequency grid points

        Returns
        -------
        (p_grid, density) — allele frequency grid and unnormalised density
        """
        p_grid = np.linspace(1e-6, 1.0 - 1e-6, n_bins)
        a      = 4.0 * self.Ne * self.mu
        b      = 4.0 * self.Ne * self.nu

        log_pi = (
            (a - 1.0) * np.log(p_grid)
            + (b - 1.0) * np.log(1.0 - p_grid)
        )

        if abs(self.s) > 1e-10:
            # Selection correction (Ewens 2004, eq. 5.13)
            log_pi += 4.0 * self.Ne * self.s * p_grid

        # Normalise
        pi   = np.exp(log_pi - log_pi.max())
        dp   = p_grid[1] - p_grid[0]
        pi  /= (pi.sum() * dp)

        return p_grid, pi


# ---------------------------------------------------------------------------
# Evolutionary Inference
# ---------------------------------------------------------------------------
class EvolutionaryInference:
    """
    Maximum-likelihood estimation of evolutionary parameters from allele
    frequency trajectories, with Cramér-Rao lower bounds on estimator
    variance.

    Methods use the likelihood of the Wright-Fisher diffusion under the
    Gaussian transition density approximation (normal approximation to
    Binomial for large N).
    """

    def __init__(self, model: WrightFisherModel) -> None:
        self.wf      = model
        self.manifold = FisherRaoManifold()

    # ------------------------------------------------------------------
    def _log_likelihood_Ne(self, Ne_val: float, allele_freqs: np.ndarray) -> float:
        """
        Log-likelihood of allele frequency trajectory under neutral
        Wright-Fisher diffusion, as a function of effective population size.

        Gaussian transition approximation:
          p_{t+1} | p_t ~ N(p_t, p_t(1-p_t) / (2Nₑ))
        """
        Ne_val = max(Ne_val, 2.0)
        log_L  = 0.0

        for i in range(len(allele_freqs) - 1):
            p_t = float(allele_freqs[i])
            p_t1 = float(allele_freqs[i + 1])
            var  = p_t * (1.0 - p_t) / (2.0 * Ne_val)
            if var < 1e-15:
                continue
            log_L += -0.5 * math.log(2.0 * math.pi * var) \
                     - 0.5 * (p_t1 - p_t)**2 / var

        return log_L

    # ------------------------------------------------------------------
    def _log_likelihood_s(self, s_val: float, allele_freqs: np.ndarray) -> float:
        """
        Log-likelihood of trajectory under additive selection (h=0.5).
        Drift term: a(p) = s p(1-p) / 2
        Diffusion:  b(p) = p(1-p) / (2Nₑ)
        """
        Ne   = self.wf.Ne
        h    = 0.5

        log_L = 0.0
        for i in range(len(allele_freqs) - 1):
            p = float(allele_freqs[i])
            p_next = float(allele_freqs[i + 1])
            # Mean under additive selection (Euler-Maruyama step, dt=1 gen)
            drift  = s_val * p * (1.0 - p) * h  # additive: h effective
            mu_pred = p + drift
            var     = p * (1.0 - p) / (2.0 * Ne)
            if var < 1e-15:
                continue
            log_L += -0.5 * math.log(2.0 * math.pi * var) \
                     - 0.5 * (p_next - mu_pred)**2 / var

        return log_L

    # ------------------------------------------------------------------
    def estimate_Ne(self, allele_freqs: np.ndarray) -> InferenceResult:
        """
        Maximum-likelihood estimate of effective population size Nₑ
        from a single allele frequency trajectory (neutral model).

        Uses the moment estimator as a closed-form starting point:
          N̂ₑ = p̄(1-p̄) / (2 Var[Δp])

        Then refines via numerical MLE.

        Parameters
        ----------
        allele_freqs : 1-D array of allele frequencies over time

        Returns
        -------
        InferenceResult
        """
        allele_freqs = np.asarray(allele_freqs, dtype=np.float64)
        delta_p = np.diff(allele_freqs)
        p_bar   = allele_freqs[:-1].mean()
        var_dp  = delta_p.var()

        # Moment estimator
        Ne_mom = max(p_bar * (1.0 - p_bar) / (2.0 * max(var_dp, 1e-15)), 2.0)

        # MLE via scalar optimisation
        result = minimize_scalar(
            lambda Ne_: -self._log_likelihood_Ne(Ne_, allele_freqs),
            bounds=(2.0, 1e7),
            method="bounded",
            options={"xatol": 1.0},
        )
        Ne_mle = float(result.x)
        ll_mle = -float(result.fun)

        # Cramér-Rao bound: I(Nₑ) = n / (2 Nₑ²) for normal approximation
        # (each pair (p_t, p_{t+1}) contributes ∂²/∂Nₑ² ln p)
        n_pairs = len(allele_freqs) - 1
        I_Ne    = n_pairs / (2.0 * Ne_mle**2)
        I_Ne    = max(I_Ne, 1e-15)
        se      = 1.0 / math.sqrt(I_Ne)

        return InferenceResult(
            parameter       = "Ne",
            estimate        = Ne_mle,
            cramer_rao_lower = 1.0 / I_Ne,
            standard_error  = se,
            log_likelihood  = ll_mle,
        )

    # ------------------------------------------------------------------
    def estimate_s(self, allele_freqs: np.ndarray) -> InferenceResult:
        """
        Maximum-likelihood estimate of selection coefficient s.

        Parameters
        ----------
        allele_freqs : 1-D array of allele frequencies (one replicate)

        Returns
        -------
        InferenceResult
        """
        allele_freqs = np.asarray(allele_freqs, dtype=np.float64)

        result = minimize_scalar(
            lambda s_: -self._log_likelihood_s(s_, allele_freqs),
            bounds=(-1.0, 1.0),
            method="bounded",
            options={"xatol": 1e-5},
        )
        s_mle = float(result.x)
        ll_mle = -float(result.fun)

        # Observed Fisher information (numerical Hessian)
        h_step = 1e-4
        ll_p  = -self._log_likelihood_s(s_mle + h_step, allele_freqs)
        ll_m  = -self._log_likelihood_s(s_mle - h_step, allele_freqs)
        ll_0  = -self._log_likelihood_s(s_mle, allele_freqs)
        I_s   = (ll_p - 2.0 * ll_0 + ll_m) / h_step**2
        I_s   = max(I_s, 1e-15)
        se    = 1.0 / math.sqrt(I_s)

        return InferenceResult(
            parameter        = "s",
            estimate         = s_mle,
            cramer_rao_lower = 1.0 / I_s,
            standard_error   = se,
            log_likelihood   = ll_mle,
        )

    # ------------------------------------------------------------------
    def cramer_rao_bound(
        self,
        theta: Union[float, np.ndarray],
        model: str = "bernoulli",
    ) -> np.ndarray:
        """
        Compute the Cramér-Rao lower bound on estimator variance.

        CRB = I(θ)⁻¹  [for any unbiased estimator θ̂ of θ]

        Parameters
        ----------
        theta : parameter value at which to evaluate the bound
        model : model string (same as FisherRaoManifold)

        Returns
        -------
        crb : (d, d) positive-semidefinite Cramér-Rao lower bound matrix
        """
        I   = self.manifold.fisher_information_matrix(theta, model=model)
        d   = I.shape[0]
        I_reg = I + 1e-12 * np.eye(d)
        try:
            crb = np.linalg.inv(I_reg)
        except np.linalg.LinAlgError:
            crb = np.linalg.pinv(I_reg)
        return crb

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
def _demo_neutral_vs_selection() -> None:
    print("=" * 66)
    print("DEMO 1: Neutral vs Selected Allele Frequency Trajectories")
    print("=" * 66)

    models = {
        "Neutral   (Ne=10000, s=0)":    WrightFisherModel("neutral"),
        "Selection (Ne=10000, s=0.01)": WrightFisherModel("selection"),
        "Bottleneck (Ne=100,  s=0)":    WrightFisherModel("bottleneck"),
    }

    for label, wf in models.items():
        res = wf.simulate(n_generations=500, p0=0.05, seed=7)
        u   = wf.fixation_probability(p0=0.05)
        p_grid, pi = wf.stationary_distribution(n_bins=100)
        mean_pi = float(np.dot(pi, p_grid) * (p_grid[1] - p_grid[0]))

        print(f"\n  {label}")
        print(f"    Final freq:     {res.allele_freq[-1]:.5f}  (fixed={res.fixed})")
        print(f"    Fix. prob u(0.05): {u:.6f}")
        print(f"    Stationary mean ⟨p⟩: {mean_pi:.5f}")


def _demo_fisher_rao_geometry() -> None:
    print("\n" + "=" * 66)
    print("DEMO 2: Fisher-Rao Distance Between Evolutionary Models")
    print("=" * 66)

    manifold = FisherRaoManifold()

    # Bernoulli model: allele frequency as Bernoulli parameter
    # Neutral model: p* = μ/(μ+ν) = 0.5 (symmetric)
    # Selection model: p* shifted by selection
    p_neutral   = 0.5
    p_selected  = 0.6   # allele shifted to higher frequency by selection

    I_n = manifold.fisher_information_matrix(p_neutral,  model="bernoulli")
    I_s = manifold.fisher_information_matrix(p_selected, model="bernoulli")
    print(f"\n  Bernoulli Fisher information:")
    print(f"    I(p=0.5)  = {I_n[0,0]:.4f}")
    print(f"    I(p=0.6)  = {I_s[0,0]:.4f}")

    # Fisher-Rao distance via discrete approximation (PMF on 1000 allele frequency bins)
    p_bins = np.linspace(1e-4, 1.0 - 1e-4, 1000)
    pmf_neutral  = np.exp(beta_dist.logpdf(p_bins, 0.4, 0.4))  # diffuse neutral
    pmf_selected = np.exp(beta_dist.logpdf(p_bins, 2.5, 1.5))  # shifted by selection
    pmf_neutral  = np.abs(pmf_neutral)  / (np.abs(pmf_neutral).sum() + 1e-300)
    pmf_selected = np.abs(pmf_selected) / (np.abs(pmf_selected).sum() + 1e-300)

    d_fr = manifold.geodesic_distance(pmf_neutral, pmf_selected)
    print(f"\n  Fisher-Rao distance (neutral Beta(0.4,0.4) ↔ selected Beta(2.5,1.5)):")
    print(f"    d_FR = {d_fr:.4f} rad  (= {math.degrees(d_fr):.2f}°)")

    # Beta distribution: Kimura neutral vs selection
    theta_neut = np.array([0.4, 0.4])
    theta_sel  = np.array([2.5, 1.5])
    d_beta = manifold.geodesic_distance_beta(theta_neut, theta_sel)
    print(f"\n  Fisher-Rao distance (continuous Beta geodesic):")
    print(f"    d_FR = {d_beta:.4f} rad  (= {math.degrees(d_beta):.2f}°)")

    # Fisher information for Kimura parameterisation
    theta_kimura = np.array([10_000.0, 1e-8])
    I_kimura = manifold.fisher_information_matrix(theta_kimura, model="kimura")
    print(f"\n  Fisher information (Kimura model, Ne=10000, μ=1e-8):")
    print(f"    I_NₑNₑ = {I_kimura[0,0]:.3e}")
    print(f"    I_μμ   = {I_kimura[1,1]:.3e}")


def _demo_natural_gradient() -> None:
    print("\n" + "=" * 66)
    print("DEMO 3: Natural Gradient vs Ordinary Gradient Descent")
    print("=" * 66)

    manifold = FisherRaoManifold()
    rng = np.random.default_rng(42)

    # Task: estimate allele frequency p from n=100 observations
    # L(p) = -log-likelihood = -k log p - (n-k) log(1-p)
    n_obs = 100
    p_true = 0.3
    k = int(round(p_true * n_obs))   # 30 successes

    def loss(p_val: float) -> float:
        p_val = np.clip(p_val, 1e-9, 1.0 - 1e-9)
        return -k * math.log(p_val) - (n_obs - k) * math.log(1.0 - p_val)

    def grad(p_val: float) -> np.ndarray:
        p_val = np.clip(p_val, 1e-9, 1.0 - 1e-9)
        return np.array([-k / p_val + (n_obs - k) / (1.0 - p_val)])

    p_init = 0.5
    eta_ord = 2e-4     # learning rate for ordinary gradient
    eta_nat = 2e-4     # same learning rate for natural gradient

    n_steps = 50
    hist_ord = [p_init]
    hist_nat = [p_init]
    p_ord = p_init
    p_nat = p_init

    for step in range(n_steps):
        g_ord  = grad(p_ord)
        p_ord  = float(np.clip(p_ord - eta_ord * g_ord[0], 1e-6, 1.0 - 1e-6))
        hist_ord.append(p_ord)

        g_nat  = grad(p_nat)
        ng_nat = manifold.natural_gradient(np.array([p_nat]), g_nat, model="bernoulli")
        p_nat  = float(np.clip(p_nat - eta_nat * ng_nat[0], 1e-6, 1.0 - 1e-6))
        hist_nat.append(p_nat)

    mle_exact = k / n_obs
    print(f"\n  True p = {p_true:.2f},  MLE (exact) = {mle_exact:.2f}")
    print(f"  Initial p₀ = {p_init:.2f}")
    print(f"\n  After {n_steps} gradient steps (η={eta_ord}):")
    print(f"    Ordinary gradient:  p = {hist_ord[-1]:.5f}  (|error|={abs(hist_ord[-1]-mle_exact):.5f})")
    print(f"    Natural gradient:   p = {hist_nat[-1]:.5f}  (|error|={abs(hist_nat[-1]-mle_exact):.5f})")
    print(f"\n  Convergence at step 10, 25, 50:")
    for step_idx in [9, 24, 49]:
        print(f"    step {step_idx+1:2d}:  ord={hist_ord[step_idx]:.5f}  nat={hist_nat[step_idx]:.5f}")


def _demo_inference() -> None:
    print("\n" + "=" * 66)
    print("DEMO 4: Evolutionary Inference + Cramér-Rao Bounds")
    print("=" * 66)

    # Neutral model: estimate Ne
    wf_neutral = WrightFisherModel("neutral")
    res_neutral = wf_neutral.simulate(n_generations=500, p0=0.3, seed=13)

    inf = EvolutionaryInference(wf_neutral)
    result_Ne = inf.estimate_Ne(res_neutral.allele_freq)
    print(f"\n  Neutral model: true Ne = {wf_neutral.Ne:.0f}")
    print(f"    MLE N̂ₑ = {result_Ne.estimate:.1f}")
    print(f"    SE       = {result_Ne.standard_error:.1f}")
    print(f"    CRB      = {result_Ne.cramer_rao_lower:.1f}  (Var ≥ CRB)")
    print(f"    log-L    = {result_Ne.log_likelihood:.2f}")

    # Selection model: estimate s
    wf_sel = WrightFisherModel("selection")
    res_sel = wf_sel.simulate(n_generations=500, p0=0.1, seed=77)

    inf_sel = EvolutionaryInference(wf_sel)
    result_s = inf_sel.estimate_s(res_sel.allele_freq)
    print(f"\n  Selection model: true s = {wf_sel.s:.4f}")
    print(f"    MLE ŝ = {result_s.estimate:.5f}")
    print(f"    SE    = {result_s.standard_error:.5f}")
    print(f"    CRB   = {result_s.cramer_rao_lower:.5f}  (Var ≥ CRB)")
    print(f"    log-L = {result_s.log_likelihood:.2f}")

    # Cramér-Rao bounds for Bernoulli model at different allele frequencies
    manifold = FisherRaoManifold()
    print(f"\n  Cramér-Rao bounds (Bernoulli, n=100 observations):")
    print(f"  {'p':>6}  {'I(p)':>10}  {'CRB':>10}  {'SE_asympt':>10}")
    for p_val in [0.05, 0.1, 0.3, 0.5, 0.7, 0.9]:
        crb_single = inf.cramer_rao_bound(p_val, model="bernoulli")
        I_single   = manifold.fisher_information_matrix(p_val, model="bernoulli")
        crb_n      = float(crb_single[0, 0]) / 100.0    # n=100 observations
        se_n       = math.sqrt(crb_n)
        print(f"  {p_val:>6.2f}  {float(I_single[0,0]):>10.4f}  "
              f"{crb_n:>10.6f}  {se_n:>10.6f}")


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    _demo_neutral_vs_selection()
    _demo_fisher_rao_geometry()
    _demo_natural_gradient()
    _demo_inference()
    print("\nDone.")

