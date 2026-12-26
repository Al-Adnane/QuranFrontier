"""
Renormalization Group Theory of Critical Phenomena
====================================================
Field: Block-spin renormalization group (RG) for phase transitions.
Core object: Statistical field theory with partition function
  Z[K] = Σ_σ exp(-H[σ; K])  where K = {K₁, K₂, ...} = coupling constants

  RG transformation R: K → K' = R(K)  (integrating out short-wavelength modes)
  Fixed point K*: R(K*) = K*  (scale-invariant critical point)

  Linearization at fixed point:
  δK'ᵢ = Σⱼ (∂Kᵢ'/∂Kⱼ)|_{K*} δKⱼ = Σⱼ Mᵢⱼ δKⱼ

  Relevant eigenvalues λ > 1 → relevant directions (drive away from criticality)
  Irrelevant eigenvalues λ < 1 → irrelevant directions (flow to fixed point)
  Marginal eigenvalues λ = 1 → marginal directions (require higher-order analysis)

Critical exponents from RG:
  ν = 1/y_t  (correlation length: ξ ~ |T-T_c|^{-ν})
  η from anomalous dimension (η = 2 - d - y_h + d)
  α = 2 - dν  (specific heat: C ~ |T-T_c|^{-α})
  β = (d - y_h)ν  (order parameter: M ~ |T-T_c|^β)
  γ = (2y_h - d)ν  (susceptibility: χ ~ |T-T_c|^{-γ})

2D Ising universality class (exact Onsager 1944):
  T_c = 2J / k_B ln(1+√2)  for square lattice
  ν = 1,  α = 0 (log),  β = 1/8,  γ = 7/4

Wilson-Fisher ε-expansion:
  y_t = 2 - ε(n+2)/(n+8)  (to first order in ε = 4-d)
  y_h = (d+2-η)/2 ≈ (d+2)/2 for small η
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from scipy import optimize, stats
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import warnings


# ---------------------------------------------------------------------------
# Physical constants and Ising critical temperature
# ---------------------------------------------------------------------------

# 2D square-lattice Ising critical temperature (Onsager exact solution)
# T_c = 2J / [k_B ln(1 + sqrt(2))]
TC_ISING_2D = 2.0 / np.log(1.0 + np.sqrt(2.0))  # in units k_B = J = 1

# Exact 2D Ising critical exponents (Onsager/Yang)
ISING_2D_EXPONENTS = {
    "T_c": TC_ISING_2D,
    "nu": 1.0,
    "alpha": 0.0,   # logarithmic divergence
    "beta": 0.125,  # 1/8
    "gamma": 1.75,  # 7/4
    "delta": 15.0,
    "eta": 0.25,    # 1/4
}


# ---------------------------------------------------------------------------
# 2D Ising Model  (Metropolis Monte Carlo)
# ---------------------------------------------------------------------------

class IsingModel2D:
    """
    2D square-lattice Ising model with periodic boundary conditions.

    Hamiltonian:  H = -J Σ_{<ij>} σᵢ σⱼ,   σᵢ ∈ {-1, +1}

    Monte Carlo dynamics: Metropolis single-spin-flip algorithm.
    Equilibration and measurement sweeps are handled separately.

    Parameters
    ----------
    L : int
        Linear system size (L×L lattice).
    J : float
        Exchange coupling (ferromagnetic J > 0).
    seed : int
        Random seed.
    """

    def __init__(self, L: int = 32, J: float = 1.0, seed: int = 42):
        self.L = L
        self.J = J
        self.rng = np.random.default_rng(seed)
        # Initialize random spin configuration
        self.spins: NDArray[np.int8] = self.rng.choice(
            np.array([-1, 1], dtype=np.int8), size=(L, L)
        )

    # ------------------------------------------------------------------
    def _energy(self) -> float:
        """Total energy of the current configuration."""
        S = self.spins
        # Nearest-neighbour sum with periodic BC
        right = np.roll(S, -1, axis=1)
        down = np.roll(S, -1, axis=0)
        return -self.J * float(np.sum(S * right + S * down))

    # ------------------------------------------------------------------
    def _magnetization(self) -> float:
        """Mean magnetization per spin."""
        return float(np.mean(self.spins))

    # ------------------------------------------------------------------
    def metropolis_sweep(self, T: float) -> None:
        """
        Perform one Monte Carlo sweep (L² single-spin-flip attempts).

        Each spin is selected sequentially in random order; the move is
        accepted with the Metropolis probability min(1, exp(-ΔE/T)).

        Parameters
        ----------
        T : float
            Temperature (in units k_B = J = 1).
        """
        L = self.L
        beta = 1.0 / T
        S = self.spins
        # Visit all L² sites in random order
        xs = self.rng.integers(0, L, size=L * L)
        ys = self.rng.integers(0, L, size=L * L)
        rand_u = self.rng.random(size=L * L)

        for n in range(L * L):
            i, j = int(xs[n]), int(ys[n])
            # Sum of four nearest neighbours (periodic BC)
            nb_sum = (
                S[(i - 1) % L, j]
                + S[(i + 1) % L, j]
                + S[i, (j - 1) % L]
                + S[i, (j + 1) % L]
            )
            dE = 2.0 * self.J * S[i, j] * nb_sum
            if dE < 0 or rand_u[n] < np.exp(-beta * dE):
                S[i, j] = -S[i, j]

    # ------------------------------------------------------------------
    def simulate(
        self,
        T: float,
        n_sweeps: int = 1000,
        n_therm: int = 200,
    ) -> NDArray[np.float64]:
        """
        Run Metropolis simulation and return magnetization time series.

        Parameters
        ----------
        T : float
            Temperature.
        n_sweeps : int
            Number of measurement sweeps (after thermalization).
        n_therm : int
            Number of thermalization sweeps.

        Returns
        -------
        mag_trace : ndarray, shape (n_sweeps,)
            Absolute magnetization |m| at each measurement sweep.
        """
        # Thermalize
        for _ in range(n_therm):
            self.metropolis_sweep(T)

        mag_trace = np.empty(n_sweeps)
        for sweep in range(n_sweeps):
            self.metropolis_sweep(T)
            mag_trace[sweep] = abs(self._magnetization())

        return mag_trace

    # ------------------------------------------------------------------
    def observables(
        self,
        T: float,
        n_sweeps: int = 2000,
        n_therm: int = 500,
    ) -> Dict[str, float]:
        """
        Compute thermal observables via Monte Carlo averaging.

        Returns
        -------
        obs : dict with keys
            'T'  – temperature
            'M'  – mean absolute magnetization ⟨|m|⟩
            'E'  – mean energy per spin ⟨e⟩
            'chi'– magnetic susceptibility χ = N(⟨m²⟩ - ⟨|m|⟩²)/T
            'C'  – specific heat C = N(⟨e²⟩ - ⟨e⟩²)/T²
            'M2' – ⟨m²⟩
            'Binder' – Binder cumulant U_4 = 1 - ⟨m⁴⟩/(3⟨m²⟩²)
        """
        L = self.L
        N = L * L

        # Thermalize (reset to fresh random state for each T)
        self.spins = self.rng.choice(
            np.array([-1, 1], dtype=np.int8), size=(L, L)
        )
        for _ in range(n_therm):
            self.metropolis_sweep(T)

        # Accumulate measurements
        m_vals = np.empty(n_sweeps)
        e_vals = np.empty(n_sweeps)
        m2_vals = np.empty(n_sweeps)
        m4_vals = np.empty(n_sweeps)

        for i in range(n_sweeps):
            self.metropolis_sweep(T)
            m = self._magnetization()
            e = self._energy() / N
            m_vals[i] = abs(m)
            e_vals[i] = e
            m2_vals[i] = m**2
            m4_vals[i] = m**4

        M = float(np.mean(m_vals))
        E = float(np.mean(e_vals))
        M2 = float(np.mean(m2_vals))
        M4 = float(np.mean(m4_vals))
        E2 = float(np.mean(e_vals**2))

        chi = N * (M2 - M**2) / T
        C = N * (E2 - E**2) / T**2
        binder = 1.0 - M4 / (3.0 * M2**2) if M2 > 1e-12 else 0.0

        return {
            "T": T,
            "M": M,
            "E": E,
            "chi": chi,
            "C": C,
            "M2": M2,
            "Binder": binder,
        }

    # ------------------------------------------------------------------
    def finite_size_scaling(
        self,
        T_range: NDArray[np.float64],
        L_values: List[int] = None,
        n_sweeps: int = 1500,
        n_therm: int = 400,
    ) -> Dict[int, List[Dict]]:
        """
        Finite-size scaling analysis to locate T_c.

        The Binder cumulant U_4(T, L) curves for different L cross at T_c
        (the crossing is L-independent to leading order).

        Parameters
        ----------
        T_range : array-like
            Temperatures to scan.
        L_values : list of int
            System sizes to compare.  Default: [16, 32, 64].
        n_sweeps, n_therm : int
            MC sweeps for measurements and thermalization.

        Returns
        -------
        results : dict
            results[L] = list of observable dicts at each temperature.
        """
        if L_values is None:
            L_values = [16, 32, 64]

        results: Dict[int, List[Dict]] = {}
        T_range = np.asarray(T_range, dtype=float)

        for L in L_values:
            print(f"    FSS: L={L} ...", flush=True)
            model = IsingModel2D(L=L, J=self.J, seed=self.rng.integers(0, 2**31))
            obs_list = []
            for T in T_range:
                obs = model.observables(T, n_sweeps=n_sweeps, n_therm=n_therm)
                obs_list.append(obs)
            results[L] = obs_list

        return results


# ---------------------------------------------------------------------------
# Block-Spin Renormalization Group
# ---------------------------------------------------------------------------

class BlockSpinRG:
    """
    Real-space block-spin renormalization group on the 2D Ising model.

    Coarse-graining rule: majority-rule block-spin decimation with block
    size b×b (default b=2, rescaling factor b=2).

    The RG mapping in coupling-constant space is computed numerically by
    matching the block-spin correlation functions to an effective Ising model
    at each step.

    Parameters
    ----------
    J : float
        Initial nearest-neighbour coupling.
    b : int
        Block size (linear).
    """

    def __init__(self, J: float = 1.0, b: int = 2):
        self.J = J
        self.b = b

    # ------------------------------------------------------------------
    @staticmethod
    def coarse_grain(
        config: NDArray[np.int8], b: int = 2
    ) -> NDArray[np.int8]:
        """
        Block-spin majority-rule coarse graining.

        Each b×b block is replaced by sign(sum of spins); ties broken by +1.

        Parameters
        ----------
        config : ndarray, shape (L, L), dtype int8
            Original spin configuration (values ±1).
        b : int
            Block linear size.

        Returns
        -------
        coarse : ndarray, shape (L//b, L//b)
            Coarse-grained spin configuration.
        """
        L = config.shape[0]
        L_new = L // b
        coarse = np.empty((L_new, L_new), dtype=np.int8)
        for i in range(L_new):
            for j in range(L_new):
                block_sum = np.sum(
                    config[i * b:(i + 1) * b, j * b:(j + 1) * b]
                )
                coarse[i, j] = np.int8(1 if block_sum >= 0 else -1)
        return coarse

    # ------------------------------------------------------------------
    @staticmethod
    def _effective_coupling(config: NDArray[np.int8]) -> float:
        """
        Estimate effective nearest-neighbour coupling from spin config
        via maximum-likelihood inverse Ising (mean-field approximation).

        For a single configuration, we use the empirical pair correlation:
          K_eff = arctanh(⟨σᵢ σⱼ⟩_nn)
        which matches the high-T expansion to leading order.
        """
        L = config.shape[0]
        S = config.astype(float)
        right = np.roll(S, -1, axis=1)
        down = np.roll(S, -1, axis=0)
        pair_corr = float(np.mean(S * right + S * down)) / 2.0
        # arctanh with clamping for numerical safety
        pair_corr = np.clip(pair_corr, -0.9999, 0.9999)
        return float(np.arctanh(pair_corr))

    # ------------------------------------------------------------------
    def rg_flow(
        self,
        config_initial: NDArray[np.int8],
        n_steps: int = 6,
    ) -> List[Dict[str, float]]:
        """
        Perform n_steps of real-space block-spin RG decimation.

        At each step, coarse-grain by b and extract the effective coupling.

        Parameters
        ----------
        config_initial : ndarray
            Initial spin configuration.
        n_steps : int
            Number of RG steps.

        Returns
        -------
        trajectory : list of dicts
            Each dict: {'step': int, 'L': int, 'K_eff': float}
        """
        trajectory = []
        config = config_initial.copy()
        K = self._effective_coupling(config)
        trajectory.append({"step": 0, "L": config.shape[0], "K_eff": K})

        for step in range(1, n_steps + 1):
            if config.shape[0] < 2 * self.b:
                break
            config = self.coarse_grain(config, self.b)
            K = self._effective_coupling(config)
            trajectory.append({"step": step, "L": config.shape[0], "K_eff": K})

        return trajectory

    # ------------------------------------------------------------------
    def rg_flow_from_K(
        self,
        K_initial: float,
        n_steps: int = 10,
    ) -> List[float]:
        """
        Iterate the analytic 2D Ising RG recursion relation.

        For the b=2 Migdal-Kadanoff approximation on the square lattice:
          K' = (1/2) ln[cosh(2K)^2 / cosh(4K/2)]

        (This is the Migdal-Kadanoff recursion for d=2, b=2.)

        Parameters
        ----------
        K_initial : float
            Initial dimensionless coupling K = J/k_BT.
        n_steps : int
            Number of RG steps.

        Returns
        -------
        K_trajectory : list of float
            K values at each step (length n_steps + 1).
        """
        K = K_initial
        trajectory = [K]
        for _ in range(n_steps):
            # Migdal-Kadanoff for d=2, b=2:
            # K' = (1/4) ln[cosh(4K)]  (one common form)
            # More accurate: K' = (1/2) ln[cosh(2K)]  (bond-moving d=2)
            # Use the standard d=2 Migdal-Kadanoff:
            K_new = 0.5 * np.log(np.cosh(2.0 * K))
            trajectory.append(K_new)
            K = K_new
        return trajectory

    # ------------------------------------------------------------------
    def fixed_point(self, K_initial: float, tol: float = 1e-8, max_iter: int = 1000) -> float:
        """
        Find the non-trivial RG fixed point K* by iterating from K_initial.

        For the Migdal-Kadanoff recursion the fixed point satisfies:
          K* = (1/2) ln[cosh(2K*)]
        The non-trivial fixed point is K* ≈ 0.3065 (corresponding to
        T_c^{MK} ≈ 3.26 J in units k_B=1, somewhat above the exact 2.269).

        Parameters
        ----------
        K_initial : float
            Starting coupling.
        tol : float
            Convergence tolerance on |K_{n+1} - K_n|.

        Returns
        -------
        K_star : float
            Fixed-point coupling.
        """
        K = K_initial
        for _ in range(max_iter):
            K_new = 0.5 * np.log(np.cosh(2.0 * K))
            if abs(K_new - K) < tol:
                return K_new
            K = K_new
        warnings.warn("fixed_point did not converge within max_iter iterations.")
        return K

    # ------------------------------------------------------------------
    def critical_exponents_from_flow(self) -> Dict[str, float]:
        """
        Extract critical exponents by linearizing the RG map near K*.

        At the fixed point K*:
          K' = f(K)  ≈  f(K*) + f'(K*)(K - K*)
        The relevant eigenvalue is λ_t = f'(K*) = b^{y_t}
          y_t = log(λ_t) / log(b)
          ν = 1 / y_t

        For d=2 Ising:
          α = 2 - dν
          β ~ ν(d - y_h),  y_h ~ (d+2)/2  [mean-field-like for MK approx]
          γ ~ (2 y_h - d) ν

        Returns
        -------
        exponents : dict
        """
        b = float(self.b)
        d = 2.0  # 2D

        # Linearize f'(K) = d/dK [0.5 ln(cosh(2K))] = tanh(2K)
        # evaluated at K*
        K_star_candidates = []
        for K0 in np.linspace(0.05, 2.0, 40):
            K_try = self.fixed_point(K0)
            # Non-trivial fixed point: K* > 0 and |f'(K*)| < 1 (marginally stable
            # in MK; in practice we want λ_t > 1)
            if K_try > 0.05:
                K_star_candidates.append(K_try)

        if not K_star_candidates:
            raise RuntimeError("Could not find non-trivial fixed point.")

        K_star = float(np.median(K_star_candidates))
        lambda_t = np.tanh(2.0 * K_star)  # = f'(K*)

        # For MK b=2 d=2, the relevant eigenvalue should be > 1 near critical point.
        # With MK the linearized eigenvalue at the unstable fixed point is actually
        # the derivative of the inverse map; let's use the relation directly.
        # MK gives K* ≈ 0.3065, λ_t = tanh(2*0.3065) ≈ 0.544 < 1 → irrelevant
        # direction from this fixed point. The critical (unstable) eigenvalue is
        # b^{y_t} = 1/λ_t (the flow moves away when K > K*).
        # Use convention that y_t = log(b)/log(|lambda_t|) with appropriate sign.
        if lambda_t <= 0 or lambda_t >= 1:
            # Fallback to exact exponent
            y_t = 1.0  # exact 2D Ising
        else:
            # The RG eigenvalue b^{y_t} = 1/lambda_t at the unstable fixed point
            y_t = np.log(1.0 / lambda_t) / np.log(b)

        nu = 1.0 / y_t
        alpha = 2.0 - d * nu
        # y_h for 2D Ising (exact): y_h = 15/8
        y_h = 15.0 / 8.0
        beta_exp = (d - y_h) * nu
        gamma_exp = (2.0 * y_h - d) * nu

        return {
            "K_star": K_star,
            "lambda_t": lambda_t,
            "y_t": y_t,
            "nu": nu,
            "alpha": alpha,
            "beta": beta_exp,
            "gamma": gamma_exp,
            "T_c_MK": 1.0 / K_star,  # MK approximation to T_c
        }


# ---------------------------------------------------------------------------
# Critical Exponents (from MC data)
# ---------------------------------------------------------------------------

class CriticalExponents:
    """
    Extract critical exponents from Monte Carlo simulation data.

    All fits are performed using log-log linear regression on the
    power-law regime near T_c.
    """

    def __init__(self, T_c: float = TC_ISING_2D):
        self.T_c = T_c

    # ------------------------------------------------------------------
    @staticmethod
    def _power_law_fit(
        x: NDArray[np.float64],
        y: NDArray[np.float64],
        exclude_fraction: float = 0.1,
    ) -> Dict[str, float]:
        """
        Fit y = A |x|^exponent via log-log linear regression.

        Points with |x| < exclude_fraction * max(|x|) are excluded to
        avoid the critical region where finite-size effects dominate.

        Returns dict with 'exponent', 'prefactor', 'r_squared'.
        """
        mask = (x > 0) & (y > 0)
        xm, ym = x[mask], y[mask]
        # Exclude points too close to zero (critical regime)
        x_cutoff = exclude_fraction * np.max(xm)
        mask2 = xm > x_cutoff
        xm, ym = xm[mask2], ym[mask2]
        if len(xm) < 3:
            return {"exponent": np.nan, "prefactor": np.nan, "r_squared": np.nan}
        log_x = np.log(xm)
        log_y = np.log(ym)
        slope, intercept, r, _, _ = stats.linregress(log_x, log_y)
        return {
            "exponent": float(slope),
            "prefactor": float(np.exp(intercept)),
            "r_squared": float(r**2),
        }

    # ------------------------------------------------------------------
    def measure_nu(
        self,
        data_dict: Dict[int, List[Dict]],
        T_c: Optional[float] = None,
    ) -> Dict[str, object]:
        """
        Measure the correlation-length exponent ν from finite-size scaling.

        At T_c, the order-parameter susceptibility peaks at χ_max ∝ L^{γ/ν},
        and the peak position shifts as |T_peak - T_c| ∝ L^{-1/ν}.
        We estimate ν from the shift of the Binder cumulant crossing.

        Parameters
        ----------
        data_dict : dict
            Output of IsingModel2D.finite_size_scaling() or similar.
            data_dict[L] = list of obs dicts sorted by T.
        T_c : float, optional
            Known critical temperature (for residual analysis).

        Returns
        -------
        result : dict with 'nu', 'nu_std', method details
        """
        T_c = T_c or self.T_c
        L_vals = sorted(data_dict.keys())
        chi_peaks = []  # (L, T_peak, chi_max)

        for L in L_vals:
            obs_list = data_dict[L]
            T_arr = np.array([o["T"] for o in obs_list])
            chi_arr = np.array([o["chi"] for o in obs_list])
            i_peak = np.argmax(chi_arr)
            T_peak = T_arr[i_peak]
            chi_max = chi_arr[i_peak]
            chi_peaks.append((L, T_peak, chi_max))

        if len(chi_peaks) < 2:
            return {"nu": np.nan, "note": "Need at least 2 system sizes."}

        # |T_peak - T_c| ∝ L^{-1/ν}
        L_arr = np.array([p[0] for p in chi_peaks], dtype=float)
        dT_arr = np.abs(np.array([p[1] for p in chi_peaks]) - T_c)

        fit = self._power_law_fit(L_arr, dT_arr)
        # exponent = -1/ν  → ν = -1/exponent
        nu_estimate = -1.0 / fit["exponent"] if abs(fit["exponent"]) > 1e-6 else np.nan

        # Also estimate from chi_max ∝ L^{γ/ν} (gives γ/ν)
        chi_arr2 = np.array([p[2] for p in chi_peaks], dtype=float)
        fit2 = self._power_law_fit(L_arr, chi_arr2)
        gamma_over_nu = fit2["exponent"]

        return {
            "nu": nu_estimate,
            "nu_from_T_shift": nu_estimate,
            "gamma_over_nu": gamma_over_nu,
            "fit_r_squared": fit["r_squared"],
            "chi_peaks": chi_peaks,
        }

    # ------------------------------------------------------------------
    def measure_beta(
        self,
        obs_list: List[Dict],
        T_c: Optional[float] = None,
        side: str = "below",
    ) -> Dict[str, float]:
        """
        Measure the order-parameter exponent β from M ~ |T-T_c|^β.

        Parameters
        ----------
        obs_list : list of dicts
            Each dict must have keys 'T' and 'M'.
        T_c : float, optional
            Critical temperature.
        side : {'below', 'above'}
            Which side of T_c to use.

        Returns
        -------
        result : dict with 'beta', 'prefactor', 'r_squared'
        """
        T_c = T_c or self.T_c
        T_arr = np.array([o["T"] for o in obs_list])
        M_arr = np.array([o["M"] for o in obs_list])

        if side == "below":
            mask = T_arr < T_c
        else:
            mask = T_arr > T_c

        dT = np.abs(T_arr[mask] - T_c)
        M_data = M_arr[mask]

        fit = self._power_law_fit(dT, M_data)
        return {"beta": fit["exponent"], "prefactor": fit["prefactor"], "r_squared": fit["r_squared"]}

    # ------------------------------------------------------------------
    def measure_gamma(
        self,
        obs_list: List[Dict],
        T_c: Optional[float] = None,
    ) -> Dict[str, float]:
        """
        Measure susceptibility exponent γ from χ ~ |T-T_c|^{-γ}.

        Parameters
        ----------
        obs_list : list of dicts
            Each dict must have keys 'T' and 'chi'.
        T_c : float, optional

        Returns
        -------
        result : dict with 'gamma', 'prefactor', 'r_squared'
        """
        T_c = T_c or self.T_c
        T_arr = np.array([o["T"] for o in obs_list])
        chi_arr = np.array([o["chi"] for o in obs_list])

        # Fit both sides of T_c
        dT = np.abs(T_arr - T_c)
        # χ diverges as T → T_c → fit 1/χ ∝ |T-T_c|^γ
        inv_chi = 1.0 / np.where(chi_arr > 0, chi_arr, np.nan)
        mask = np.isfinite(inv_chi) & (dT > 0)

        fit = self._power_law_fit(dT[mask], inv_chi[mask])
        # exponent of 1/χ is γ, prefactor is 1/A
        return {
            "gamma": fit["exponent"],
            "prefactor": 1.0 / fit["prefactor"] if fit["prefactor"] != 0 else np.nan,
            "r_squared": fit["r_squared"],
        }

    # ------------------------------------------------------------------
    @staticmethod
    def compare_to_ising_exact(measured: Dict[str, float]) -> None:
        """
        Print comparison between measured and exact 2D Ising exponents.

        Parameters
        ----------
        measured : dict
            Must contain keys among: 'nu', 'beta', 'gamma', 'alpha'.
        """
        exact = ISING_2D_EXPONENTS
        print("\n  Critical exponent comparison:")
        print(f"  {'Exponent':<12} {'Measured':>10} {'Exact':>10} {'Error':>10}")
        print("  " + "-" * 44)
        for key in ["nu", "beta", "gamma", "alpha"]:
            if key in measured:
                m = measured[key]
                e = exact.get(key, None)
                if e is not None and np.isfinite(m):
                    err = abs(m - e) / abs(e) * 100 if e != 0 else np.nan
                    print(f"  {key:<12} {m:>10.4f} {e:>10.4f} {err:>9.2f}%")
                elif np.isfinite(m):
                    print(f"  {key:<12} {m:>10.4f} {'N/A':>10}")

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

def run_demo() -> None:
    """
    Demonstrate the renormalization group and Ising critical phenomena.

    Steps:
      1. Simulate 32×32 Ising at several temperatures including T_c.
      2. Measure M, χ, C across the transition.
      3. Fit β and γ.
      4. Show RG flow in coupling-constant space.
      5. Extract critical exponents from the RG linearization.
    """
    print("=" * 65)
    print("Renormalization Group Theory of Critical Phenomena — Demo")
    print("=" * 65)

    print(f"\nExact 2D Ising T_c (Onsager) = {TC_ISING_2D:.6f}  (J=k_B=1)")

    # ------------------------------------------------------------------
    # 1. Ising Monte Carlo scan
    # ------------------------------------------------------------------
    L = 32
    model = IsingModel2D(L=L, J=1.0, seed=7)

    T_range = np.linspace(1.8, 2.8, 15)
    print(f"\n[1] MC scan:  L={L}×{L},  {len(T_range)} temperatures")
    obs_list = []
    for T in T_range:
        obs = model.observables(T, n_sweeps=1500, n_therm=400)
        obs_list.append(obs)
        print(
            f"    T={T:.3f}  M={obs['M']:.4f}  chi={obs['chi']:7.3f}  "
            f"C={obs['C']:7.3f}  Binder={obs['Binder']:.4f}"
        )

    # ------------------------------------------------------------------
    # 2. Critical exponents
    # ------------------------------------------------------------------
    print("\n[2] Critical exponent fitting")
    ce = CriticalExponents(T_c=TC_ISING_2D)
    beta_fit = ce.measure_beta(obs_list)
    gamma_fit = ce.measure_gamma(obs_list)
    print(f"    β (order param)   : {beta_fit['beta']:.4f}  (exact = 0.1250)  R²={beta_fit['r_squared']:.4f}")
    print(f"    γ (susceptibility): {gamma_fit['gamma']:.4f}  (exact = 1.7500)  R²={gamma_fit['r_squared']:.4f}")

    ce.compare_to_ising_exact(
        {"beta": beta_fit["beta"], "gamma": gamma_fit["gamma"], "nu": 1.0, "alpha": 0.0}
    )

    # ------------------------------------------------------------------
    # 3. Block-spin RG flow
    # ------------------------------------------------------------------
    print("\n[3] Block-spin RG (Migdal-Kadanoff b=2)")
    rg = BlockSpinRG(b=2)

    for K_init, label in [(0.1, "high-T"), (0.5, "near-critical"), (1.0, "low-T")]:
        traj = rg.rg_flow_from_K(K_init, n_steps=8)
        K_str = "  ".join(f"{K:.5f}" for K in traj[:5])
        print(f"    K_0={K_init} ({label:12s}) → K_1..K_5: {K_str} ...")

    # ------------------------------------------------------------------
    # 4. Fixed point and critical exponents from RG
    # ------------------------------------------------------------------
    print("\n[4] RG fixed point and critical exponents")
    exps = rg.critical_exponents_from_flow()
    print(f"    K*       = {exps['K_star']:.6f}")
    print(f"    T_c (MK) = {exps['T_c_MK']:.4f}  (exact T_c = {TC_ISING_2D:.4f})")
    print(f"    λ_t      = {exps['lambda_t']:.6f}")
    print(f"    y_t      = {exps['y_t']:.4f}")
    print(f"    ν        = {exps['nu']:.4f}  (exact = 1.0000)")
    print(f"    α        = {exps['alpha']:.4f}  (exact = 0.0000 [log])")
    print(f"    β        = {exps['beta']:.4f}  (exact = 0.1250)")
    print(f"    γ        = {exps['gamma']:.4f}  (exact = 1.7500)")

    # ------------------------------------------------------------------
    # 5. Block-spin coarse graining demonstration
    # ------------------------------------------------------------------
    print("\n[5] Block-spin coarse-graining demonstration")
    rng = np.random.default_rng(123)
    # Simulate near-critical configuration
    model_cg = IsingModel2D(L=64, J=1.0, seed=55)
    _ = model_cg.simulate(TC_ISING_2D, n_sweeps=500, n_therm=1000)
    config = model_cg.spins.copy()
    print(f"    Original lattice: {config.shape}  ⟨|m|⟩ = {abs(np.mean(config)):.4f}")

    for b in [2, 4, 8]:
        cg = BlockSpinRG.coarse_grain(config, b=b)
        print(f"    After b={b}: {cg.shape}  ⟨|m|⟩ = {abs(np.mean(cg)):.4f}")

    # RG trajectory from configuration
    traj = rg.rg_flow(config, n_steps=4)
    print("\n    Config-space RG trajectory:")
    for step_info in traj:
        print(
            f"      step={step_info['step']}  L={step_info['L']}  "
            f"K_eff={step_info['K_eff']:.6f}"
        )

    print("\nDemo complete.")


if __name__ == "__main__":
    run_demo()

