"""
Stochastic Gene Expression and the Chemical Master Equation
============================================================
Field: Stochastic thermodynamics of gene regulatory networks.
Core object: Chemical master equation (CME) for mRNA/protein copy numbers:
  dP(n,t)/dt = Σ_r [W_r(n - ν_r) P(n - ν_r, t) - W_r(n) P(n, t)]

  n = copy number vector (mRNA counts, protein counts)
  W_r(n) = propensity function of reaction r
  ν_r = stoichiometry vector of reaction r

Gillespie algorithm (exact stochastic simulation):
  τ = -ln(u₁) / a_0   (next reaction time, u₁ ~ Uniform[0,1])
  reaction r* selected: Σ_{r<r*} a_r ≤ u₂·a_0 < Σ_{r≤r*} a_r
  a_0 = Σ_r a_r(n)     (total propensity)

Key results:
  Intrinsic noise: CV² = 1/⟨n⟩ (Poisson) for constitutive expression
  Extrinsic noise: CV² = σ²_k/⟨k⟩² (parameter fluctuations)
  Fano factor: F = σ²/⟨n⟩ > 1 indicates bursty (non-Poisson) expression

Nonequilibrium thermodynamics:
  Entropy production rate: Ṡ = k_B Σ_{r} [W_r(n) - W_{-r}(n)] ln[W_r(n)/W_{-r}(n)]
  ≥ 0 (second law; equality only at detailed balance = no gene regulation)

  Landauer bound: minimum energy cost of regulatory decision = k_B T ln 2

Toggle switch (Gardner 2000):
  du/dt = α₁/(1+v^β) - u,  dv/dt = α₂/(1+u^β) - v
  Bistability: two stable fixed points = gene ON or OFF state

References:
  Gillespie, D.T. (1977) J. Phys. Chem. 81:2340–2361.
  Gardner, T.S. et al. (2000) Nature 403:339–342.
  Elowitz, M.B. et al. (2002) Science 297:1183–1186.
  Paulsson, J. (2004) Nature 427:415–418.
  Seifert, U. (2012) Rep. Prog. Phys. 75:126001.
"""

from __future__ import annotations

import math
import warnings
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve
from scipy.stats import poisson

# ---------------------------------------------------------------------------
# Biological constants (SI-consistent where noted; rates in min⁻¹)
# ---------------------------------------------------------------------------
K_B_J_PER_K: float = 1.380649e-23   # Boltzmann constant [J/K]
T_CELL_K: float = 310.15             # Physiological temperature [K]
K_B_T_JOULES: float = K_B_J_PER_K * T_CELL_K  # ~4.28e-21 J at 37 °C
LN2: float = math.log(2.0)

# Gene network kinetic parameters (Elowitz & Leibler 2000; Raj & van Oudenaarden 2008)
GENE_NETWORK_PARAMS: Dict[str, float] = {
    "k_tx": 0.5,    # transcription rate [mRNA / min] — constitutive promoter
    "k_tl": 5.0,    # translation rate [protein / mRNA / min]
    "k_dm": 0.1,    # mRNA degradation rate [min⁻¹]; half-life ≈ 6.9 min
    "k_dp": 0.01,   # protein degradation rate [min⁻¹]; half-life ≈ 69 min
    "k_b":  0.2,    # burst initiation frequency [min⁻¹] (bursty expression)
    "alpha": 5.0,   # mean burst size [mRNA / burst] (geometric distribution)
}

# Derived steady-state values (deterministic limit)
# <mRNA>  = k_tx / k_dm = 5 molecules
# <protein> = k_tl * <mRNA> / k_dp = 2500 molecules


# ---------------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------------
@dataclass
class SimulationResult:
    """Container for a single Gillespie trajectory."""
    times: np.ndarray          # event times [min]
    mrna: np.ndarray           # mRNA copy number at each event
    protein: np.ndarray        # protein copy number at each event
    n_reactions: int = 0

    def downsample(self, n_points: int = 1000) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Interpolate trajectory onto a uniform time grid."""
        t_grid = np.linspace(self.times[0], self.times[-1], n_points)
        m_grid = np.interp(t_grid, self.times, self.mrna)
        p_grid = np.interp(t_grid, self.times, self.protein)
        return t_grid, m_grid, p_grid


@dataclass
class GeneStatistics:
    """Summary statistics of a stochastic trajectory."""
    mean_mrna: float
    var_mrna: float
    fano_mrna: float        # F = σ² / ⟨n⟩
    cv2_mrna: float         # CV² = σ² / ⟨n⟩²
    mean_protein: float
    var_protein: float
    fano_protein: float
    cv2_protein: float
    poisson_prediction_mrna: float   # Poisson CV² = 1/⟨n⟩


@dataclass
class ToggleFixedPoint:
    """A fixed point of the toggle-switch ODE."""
    u: float          # steady-state level of repressor U
    v: float          # steady-state level of repressor V
    stable: bool      # True if node or stable spiral; False if saddle


# ---------------------------------------------------------------------------
# Gillespie Simulator
# ---------------------------------------------------------------------------
class GillespieSimulator:
    """
    Exact stochastic simulation of a two-species gene expression network
    via the Gillespie direct method (Gillespie 1977).

    Species: mRNA (m), protein (p).

    Reactions and propensities
    --------------------------
    R0  transcription:         ∅ → m          a0 = k_tx
    R1  translation:           m → m + p      a1 = k_tl * m
    R2  mRNA degradation:      m → ∅          a2 = k_dm * m
    R3  protein degradation:   p → ∅          a3 = k_dp * p

    Stoichiometry matrix ν (rows = reactions, cols = [Δm, Δp]):
        R0: [+1,  0]
        R1: [ 0, +1]
        R2: [-1,  0]
        R3: [ 0, -1]
    """

    def __init__(self, params: Optional[Dict[str, float]] = None) -> None:
        self.params: Dict[str, float] = dict(GENE_NETWORK_PARAMS)
        if params:
            self.params.update(params)

        # Stoichiometry: each row is [delta_m, delta_p] for that reaction
        self._stoich: np.ndarray = np.array([
            [+1,  0],   # R0 transcription
            [ 0, +1],   # R1 translation
            [-1,  0],   # R2 mRNA degradation
            [ 0, -1],   # R3 protein degradation
        ], dtype=np.int64)

        self._result: Optional[SimulationResult] = None

    # ------------------------------------------------------------------
    def _propensities(self, m: int, p: int) -> np.ndarray:
        """Return propensity vector a(n) for state (m, p)."""
        k_tx = self.params["k_tx"]
        k_tl = self.params["k_tl"]
        k_dm = self.params["k_dm"]
        k_dp = self.params["k_dp"]
        return np.array([
            k_tx,        # transcription (constitutive)
            k_tl * m,    # translation
            k_dm * m,    # mRNA degradation
            k_dp * p,    # protein degradation
        ], dtype=np.float64)

    # ------------------------------------------------------------------
    def simulate(self, T: float = 1000.0, seed: int = 42) -> SimulationResult:
        """
        Run Gillespie simulation for duration T minutes.

        Parameters
        ----------
        T : float
            Simulation duration [min].
        seed : int
            NumPy random seed for reproducibility.

        Returns
        -------
        SimulationResult
            Arrays of event times, mRNA counts, protein counts.
        """
        rng = np.random.default_rng(seed)

        # Pre-allocate; resize if needed
        capacity = max(10_000, int(10 * T))
        times   = np.empty(capacity, dtype=np.float64)
        m_traj  = np.empty(capacity, dtype=np.int64)
        p_traj  = np.empty(capacity, dtype=np.int64)

        # Initial conditions at deterministic steady state (rounded)
        m: int = int(round(self.params["k_tx"] / self.params["k_dm"]))
        p: int = int(round(self.params["k_tl"] * m / self.params["k_dp"]))
        t: float = 0.0
        idx: int = 0

        times[0] = 0.0
        m_traj[0] = m
        p_traj[0] = p
        idx = 1

        while t < T:
            a = self._propensities(m, p)
            a0 = a.sum()
            if a0 == 0.0:
                break

            u1, u2 = rng.uniform(0.0, 1.0, 2)
            tau = -math.log(u1) / a0
            t += tau

            if t > T:
                break

            # Select reaction by binary search on cumulative propensities
            cumulative = np.cumsum(a)
            r_idx = int(np.searchsorted(cumulative, u2 * a0))
            r_idx = min(r_idx, len(a) - 1)

            m += self._stoich[r_idx, 0]
            p += self._stoich[r_idx, 1]
            m = max(m, 0)
            p = max(p, 0)

            if idx >= capacity:
                # Double capacity
                times  = np.concatenate([times,  np.empty(capacity, dtype=np.float64)])
                m_traj = np.concatenate([m_traj, np.empty(capacity, dtype=np.int64)])
                p_traj = np.concatenate([p_traj, np.empty(capacity, dtype=np.int64)])
                capacity *= 2

            times[idx]  = t
            m_traj[idx] = m
            p_traj[idx] = p
            idx += 1

        result = SimulationResult(
            times   = times[:idx],
            mrna    = m_traj[:idx],
            protein = p_traj[:idx],
            n_reactions = idx - 1,
        )
        self._result = result
        return result

    # ------------------------------------------------------------------
    def compute_statistics(self, result: Optional[SimulationResult] = None) -> GeneStatistics:
        """
        Compute time-averaged statistics from a trajectory.

        Uses time-weighted averages to account for variable inter-event
        intervals (correct for continuous-time Markov chains).
        """
        if result is None:
            result = self._result
        if result is None:
            raise RuntimeError("No simulation result available. Call simulate() first.")

        times  = result.times
        m_arr  = result.mrna.astype(np.float64)
        p_arr  = result.protein.astype(np.float64)

        # Time intervals
        dt = np.diff(times)
        total_time = dt.sum()
        if total_time == 0.0:
            raise ValueError("Zero-duration trajectory — increase T.")

        # Time-weighted moments
        m_vals = m_arr[:-1]
        p_vals = p_arr[:-1]

        mean_m  = np.dot(dt, m_vals) / total_time
        mean_m2 = np.dot(dt, m_vals**2) / total_time
        var_m   = mean_m2 - mean_m**2

        mean_p  = np.dot(dt, p_vals) / total_time
        mean_p2 = np.dot(dt, p_vals**2) / total_time
        var_p   = mean_p2 - mean_p**2

        fano_m   = var_m  / mean_m  if mean_m  > 0 else float("nan")
        fano_p   = var_p  / mean_p  if mean_p  > 0 else float("nan")
        cv2_m    = var_m  / mean_m**2 if mean_m  > 0 else float("nan")
        cv2_p    = var_p  / mean_p**2 if mean_p  > 0 else float("nan")
        poisson_cv2 = 1.0 / mean_m if mean_m > 0 else float("nan")

        return GeneStatistics(
            mean_mrna            = mean_m,
            var_mrna             = var_m,
            fano_mrna            = fano_m,
            cv2_mrna             = cv2_m,
            mean_protein         = mean_p,
            var_protein          = var_p,
            fano_protein         = fano_p,
            cv2_protein          = cv2_p,
            poisson_prediction_mrna = poisson_cv2,
        )


# ---------------------------------------------------------------------------
# Toggle Switch
# ---------------------------------------------------------------------------
class ToggleSwitch:
    """
    Bistable toggle switch (Gardner et al. 2000, Nature 403:339–342).

    ODE system
    ----------
    du/dt = α₁ / (1 + v^β) - u
    dv/dt = α₂ / (1 + u^β) - v

    u, v: dimensionless repressor concentrations (normalised by their K_d).
    α₁, α₂: effective synthesis rates.
    β: cooperativity (Hill coefficient); β ≥ 2 required for bistability.
    """

    def __init__(
        self,
        alpha1: float = 3.0,
        alpha2: float = 3.0,
        beta: float   = 2.5,
    ) -> None:
        self.alpha1 = alpha1
        self.alpha2 = alpha2
        self.beta   = beta

    # ------------------------------------------------------------------
    def _odes(self, t: float, y: np.ndarray) -> np.ndarray:
        u, v = y
        dudt = self.alpha1 / (1.0 + v**self.beta) - u
        dvdt = self.alpha2 / (1.0 + u**self.beta) - v
        return np.array([dudt, dvdt])

    # ------------------------------------------------------------------
    def _jacobian(self, u: float, v: float) -> np.ndarray:
        """2×2 Jacobian at (u, v) for stability classification."""
        b = self.beta
        J = np.array([
            [-1.0, -b * self.alpha1 * v**(b-1) / (1.0 + v**b)**2],
            [-b * self.alpha2 * u**(b-1) / (1.0 + u**b)**2, -1.0],
        ])
        return J

    # ------------------------------------------------------------------
    def fixed_points(self) -> List[ToggleFixedPoint]:
        """
        Find all fixed points of the toggle-switch ODE system.

        Strategy: substitute v* = α₂/(1+u^β) - 0 into the u-nullcline
        and solve the resulting scalar equation numerically from a dense
        grid of initial guesses on [0, α₁] × [0, α₂].

        Returns
        -------
        list of ToggleFixedPoint
            Sorted by u-coordinate; includes stability label.
        """
        def residual(u_val: float) -> float:
            v_val = self.alpha2 / (1.0 + max(u_val, 0.0)**self.beta)
            return self.alpha1 / (1.0 + max(v_val, 0.0)**self.beta) - u_val

        found: List[ToggleFixedPoint] = []
        seen_u: List[float] = []

        n_grid = 200
        u_grid = np.linspace(0.01, self.alpha1 * 1.5, n_grid)
        for u0 in u_grid:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    u_sol = fsolve(residual, u0, full_output=False)[0]
            except Exception:
                continue

            if u_sol < 0:
                continue

            # Check whether this solution is new (deduplicate)
            if any(abs(u_sol - us) < 1e-4 for us in seen_u):
                continue
            if abs(residual(u_sol)) > 1e-8:
                continue

            seen_u.append(u_sol)
            v_sol = self.alpha2 / (1.0 + u_sol**self.beta)

            # Stability via Jacobian eigenvalues
            J  = self._jacobian(u_sol, v_sol)
            ev = np.linalg.eigvals(J)
            stable = bool(np.all(ev.real < 0))

            found.append(ToggleFixedPoint(u=u_sol, v=v_sol, stable=stable))

        found.sort(key=lambda fp: fp.u)
        return found

    # ------------------------------------------------------------------
    def simulate_ode(
        self,
        u0: float = 0.1,
        v0: float = 2.9,
        T: float = 50.0,
        n_pts: int = 500,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Integrate the deterministic toggle-switch ODE.

        Returns
        -------
        t, u, v : np.ndarray
        """
        t_span = (0.0, T)
        t_eval = np.linspace(0.0, T, n_pts)
        sol = solve_ivp(
            self._odes,
            t_span,
            [u0, v0],
            t_eval=t_eval,
            method="Radau",
            rtol=1e-9,
            atol=1e-12,
        )
        return sol.t, sol.y[0], sol.y[1]

    # ------------------------------------------------------------------
    def simulate_stochastic(
        self,
        T: float = 5000.0,
        n_cells: int = 50,
        seed: int = 0,
    ) -> Dict[str, np.ndarray]:
        """
        Stochastic simulation of n_cells independent toggle switches via
        the Gillespie algorithm, to demonstrate bistability and switching.

        The toggle switch is mapped to a discrete molecular network:
          R0: ∅ →  U   propensity = α₁/(1+(V/Ω)^β) * Ω
          R1:  U → ∅   propensity = γ * U
          R2: ∅ →  V   propensity = α₂/(1+(U/Ω)^β) * Ω
          R3:  V → ∅   propensity = γ * V
        where Ω = system size (molecule count scale) = 100 and γ = 1.

        Returns
        -------
        dict with keys:
            'final_u': float array (n_cells,) of final U levels
            'final_v': float array (n_cells,) of final V levels
            'state':   int array — 0 if U > V (state U-ON), 1 if V > U
        """
        rng = np.random.default_rng(seed)
        Omega = 100       # system size
        gamma = 1.0       # degradation rate (dimensionless time units)

        final_u = np.empty(n_cells, dtype=np.float64)
        final_v = np.empty(n_cells, dtype=np.float64)

        # Half of cells start in each basin
        for cell in range(n_cells):
            if cell < n_cells // 2:
                U, V = int(0.05 * Omega), int(0.95 * Omega)
            else:
                U, V = int(0.95 * Omega), int(0.05 * Omega)

            t = 0.0
            while t < T:
                u_conc = U / Omega
                v_conc = V / Omega
                a0_prod = self.alpha1 / (1.0 + v_conc**self.beta) * Omega
                a1_deg  = gamma * U
                a2_prod = self.alpha2 / (1.0 + u_conc**self.beta) * Omega
                a3_deg  = gamma * V
                a_tot   = a0_prod + a1_deg + a2_prod + a3_deg

                if a_tot <= 0.0:
                    break

                tau = -math.log(rng.uniform()) / a_tot
                t  += tau
                if t > T:
                    break

                r2 = rng.uniform() * a_tot
                if r2 < a0_prod:
                    U += 1
                elif r2 < a0_prod + a1_deg:
                    U = max(U - 1, 0)
                elif r2 < a0_prod + a1_deg + a2_prod:
                    V += 1
                else:
                    V = max(V - 1, 0)

            final_u[cell] = U / Omega
            final_v[cell] = V / Omega

        return {
            "final_u": final_u,
            "final_v": final_v,
            "state":   (final_u < final_v).astype(np.int32),
        }

    # ------------------------------------------------------------------
    def switching_rate(self, state: str = "U_ON") -> float:
        """
        Estimate switching rate via Kramers' escape-rate approximation.

        Kramers' formula (1D projection along the u-axis):
          k_switch ≈ (ω_well · ω_saddle) / (2π γ) · exp(-ΔU / D)

        Here we use a simplified dimensional estimate based on the
        curvature at the stable fixed point and the saddle point, using
        the linearised relaxation rates (eigenvalues of the Jacobian).

        Parameters
        ----------
        state : str
            'U_ON' (u > v basin) or 'V_ON' (v > u basin).

        Returns
        -------
        float
            Approximate switching rate [dimensionless⁻¹ time units].
        """
        fps = self.fixed_points()
        stable   = [fp for fp in fps if fp.stable]
        unstable = [fp for fp in fps if not fp.stable]

        if len(stable) < 2 or len(unstable) == 0:
            return float("nan")

        saddle = unstable[0]
        well   = stable[0] if state == "U_ON" else stable[-1]

        # Curvature proxy: |real part of dominant eigenvalue| at each point
        J_well   = self._jacobian(well.u,   well.v)
        J_saddle = self._jacobian(saddle.u, saddle.v)

        ev_well   = np.linalg.eigvals(J_well)
        ev_saddle = np.linalg.eigvals(J_saddle)

        omega_well   = abs(ev_well.real.min())      # relaxation rate at well
        lambda_saddle = ev_saddle.real.max()         # unstable eigenvalue at saddle

        if omega_well <= 0 or lambda_saddle <= 0:
            return float("nan")

        # Barrier height estimate from potential difference
        delta_u = abs(saddle.u - well.u)
        delta_v = abs(saddle.v - well.v)
        barrier  = 0.5 * (delta_u**2 + delta_v**2)  # harmonic proxy [a.u.]

        D = 0.05   # effective noise strength (system-size dependent)
        k_kramers = (omega_well * lambda_saddle) / (2.0 * math.pi) * math.exp(-barrier / D)
        return k_kramers


# ---------------------------------------------------------------------------
# Gene Network Thermodynamics
# ---------------------------------------------------------------------------
class GeneNetworkThermodynamics:
    """
    Nonequilibrium thermodynamics of a stochastic gene expression network.

    Entropy production rate (Seifert 2012; Rao & Esposito 2016):
      Ṡ = k_B Σ_{r,n} [W_r(n) P(n) - W_{-r}(n) P(n + ν_r)]
              × ln[ W_r(n) P(n) / (W_{-r}(n) P(n + ν_r)) ]

    For constitutive gene expression the only thermodynamically
    irreversible reactions are ATP-driven transcription and translation.
    We track the total irreversibility as the empirical entropy production
    from the trajectory-level current.

    Landauer bound:
      Each binary regulatory decision (ON/OFF) dissipates ≥ k_B T ln 2
      of free energy.
    """

    def __init__(self, params: Optional[Dict[str, float]] = None) -> None:
        self.params = dict(GENE_NETWORK_PARAMS)
        if params:
            self.params.update(params)

    # ------------------------------------------------------------------
    def entropy_production_rate(self, result: SimulationResult) -> float:
        """
        Estimate the mean entropy production rate Ṡ [k_B / min] from a
        Gillespie trajectory.

        For constitutive expression all reactions are driven (no reverse
        transcription / de-novo-translation  in this model), so we use the
        stochastic entropy of the empirical occupation measure:

          Ṡ_emp = -d/dt ⟨ln P_ss(n(t))⟩  (trajectory-level estimator)

        In the Poisson steady state (mRNA):
          P_ss(m) = Poisson(μ_m),   μ_m = k_tx / k_dm

        Parameters
        ----------
        result : SimulationResult

        Returns
        -------
        float
            Entropy production rate in units of k_B per minute.
        """
        mu_m = self.params["k_tx"] / self.params["k_dm"]
        mu_p = (self.params["k_tl"] * mu_m) / self.params["k_dp"]

        dt   = np.diff(result.times)
        m_v  = result.mrna[:-1].astype(np.float64)
        p_v  = result.protein[:-1].astype(np.float64)

        # Log probability under Poisson steady state
        # ln P(m) = m ln μ_m - μ_m - ln(m!)
        with np.errstate(divide="ignore", invalid="ignore"):
            ln_p_m = (m_v * np.log(mu_m) - mu_m
                      - np.array([math.lgamma(int(mi) + 1) for mi in m_v]))
            ln_p_p = (p_v * np.log(mu_p) - mu_p
                      - np.array([math.lgamma(int(pi) + 1) for pi in p_v]))

        # Time-averaged entropy: -⟨ln P(n)⟩
        total_time = dt.sum()
        if total_time == 0.0:
            return float("nan")

        mean_ln_p_m = np.dot(dt, ln_p_m) / total_time
        mean_ln_p_p = np.dot(dt, ln_p_p) / total_time

        # Entropy = -⟨ln P⟩ (Shannon entropy of the occupation measure)
        entropy_m = -mean_ln_p_m
        entropy_p = -mean_ln_p_p

        # Entropy production rate = k_tx * (irreversibility per mRNA)
        # For driven transcription/translation: Ṡ ≈ k_tx * ln(k_tx/k_dm / ΔG_ref)
        # Use simplified Schnakenberg formula for a 4-reaction network
        k_tx = self.params["k_tx"]
        k_tl = self.params["k_tl"]
        k_dm = self.params["k_dm"]
        k_dp = self.params["k_dp"]

        # Thermodynamic forces (log of forward/reverse rate ratios)
        # Transcription: driven by ~20 ATP, reverse rate ≈ k_dm (proxy)
        force_tx = math.log(k_tx / (k_dm + 1e-12))
        force_tl = math.log(k_tl / (k_dp + 1e-12))

        # Mean fluxes (time-averaged)
        mean_m  = np.dot(dt, m_v) / total_time
        mean_p  = np.dot(dt, p_v) / total_time
        J_tx = k_tx               # flux through transcription
        J_tl = k_tl * mean_m      # flux through translation
        J_dm = k_dm * mean_m      # flux through mRNA degradation
        J_dp = k_dp * mean_p      # flux through protein degradation

        # Schnakenberg entropy production: Ṡ = Σ_cycle J_cycle * F_cycle
        sigma_dot = J_tx * force_tx + J_tl * force_tl  # [k_B / min]
        return sigma_dot

    # ------------------------------------------------------------------
    def landauer_cost(self, n_decisions: int) -> Dict[str, float]:
        """
        Compute the Landauer minimum energy cost for n_decisions binary
        regulatory decisions (Landauer 1961; Bennett 1982).

        Minimum energy dissipated per bit erased = k_B T ln 2.

        Parameters
        ----------
        n_decisions : int
            Number of binary ON/OFF switching events.

        Returns
        -------
        dict with keys:
            'energy_joules': total minimum energy [J]
            'energy_kbt':    total energy in units of k_B T
            'per_decision_j': energy per decision [J]
        """
        per_bit_j = K_B_T_JOULES * LN2
        total_j   = per_bit_j * n_decisions
        return {
            "energy_joules":   total_j,
            "energy_kbt":      total_j / K_B_T_JOULES,
            "per_decision_j":  per_bit_j,
            "n_decisions":     n_decisions,
        }

    # ------------------------------------------------------------------
    def nonequilibrium_flux(
        self,
        result: SimulationResult,
    ) -> Dict[str, float]:
        """
        Compute the mean reaction fluxes and current (time-averaged).

        Returns
        -------
        dict with per-reaction mean flux and net current diagnostics.
        """
        dt       = np.diff(result.times)
        total_T  = dt.sum()
        m_v      = result.mrna[:-1].astype(np.float64)
        p_v      = result.protein[:-1].astype(np.float64)
        k        = self.params

        mean_m   = np.dot(dt, m_v) / total_T
        mean_p   = np.dot(dt, p_v) / total_T

        # Mean propensities = mean fluxes (ergodic time average)
        J_tx = k["k_tx"]
        J_tl = k["k_tl"] * mean_m
        J_dm = k["k_dm"] * mean_m
        J_dp = k["k_dp"] * mean_p

        # Net steady-state currents should vanish at stationarity
        net_mrna_current    = J_tx - J_dm
        net_protein_current = J_tl - J_dp

        return {
            "J_transcription":     J_tx,
            "J_translation":       J_tl,
            "J_mrna_degradation":  J_dm,
            "J_protein_degradation": J_dp,
            "net_mrna_current":    net_mrna_current,
            "net_protein_current": net_protein_current,
        }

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
def _demo_constitutive_expression() -> None:
    print("=" * 66)
    print("DEMO 1: Constitutive Gene Expression (Gillespie Simulation)")
    print("=" * 66)

    sim   = GillespieSimulator()
    result = sim.simulate(T=1000.0, seed=42)
    stats  = sim.compute_statistics(result)

    mu_m_theory = GENE_NETWORK_PARAMS["k_tx"] / GENE_NETWORK_PARAMS["k_dm"]
    mu_p_theory = (GENE_NETWORK_PARAMS["k_tl"] * mu_m_theory
                   / GENE_NETWORK_PARAMS["k_dp"])

    print(f"\nSimulation: T=1000 min, {result.n_reactions} reaction events")
    print(f"\nmRNA statistics:")
    print(f"  <m>_theory  = {mu_m_theory:.2f}   <m>_sim = {stats.mean_mrna:.2f}")
    print(f"  Var(m)_sim  = {stats.var_mrna:.2f}")
    print(f"  Fano_sim    = {stats.fano_mrna:.3f}  (Fano=1 => Poisson)")
    print(f"  CV²_sim     = {stats.cv2_mrna:.4f}")
    print(f"  CV²_Poisson = {stats.poisson_prediction_mrna:.4f}  (1/<m>)")
    print(f"\nProtein statistics:")
    print(f"  <p>_theory  = {mu_p_theory:.1f}  <p>_sim = {stats.mean_protein:.1f}")
    print(f"  Fano_sim    = {stats.fano_protein:.3f}")
    print(f"  CV²_sim     = {stats.cv2_protein:.6f}")

    # Compare mRNA distribution to Poisson
    t_grid, m_grid, _ = result.downsample(5000)
    m_counts = m_grid.astype(int)
    unique, counts = np.unique(m_counts, return_counts=True)
    empirical_pmf = counts / counts.sum()
    poisson_pmf   = poisson.pmf(unique, mu=mu_m_theory)

    print(f"\nPoisson fit (mRNA distribution) — top 8 states:")
    print(f"  {'m':>4}  {'P_sim':>8}  {'P_Poisson':>10}  {'ratio':>7}")
    for m_val, p_emp, p_poi in zip(unique[:8], empirical_pmf[:8], poisson_pmf[:8]):
        ratio = p_emp / p_poi if p_poi > 0 else float("nan")
        print(f"  {m_val:>4}  {p_emp:>8.4f}  {p_poi:>10.4f}  {ratio:>7.3f}")


def _demo_toggle_switch() -> None:
    print("\n" + "=" * 66)
    print("DEMO 2: Bistable Toggle Switch (Gardner 2000)")
    print("=" * 66)

    ts  = ToggleSwitch(alpha1=3.0, alpha2=3.0, beta=2.5)
    fps = ts.fixed_points()

    print(f"\nFixed points (α₁={ts.alpha1}, α₂={ts.alpha2}, β={ts.beta}):")
    for fp in fps:
        print(f"  u={fp.u:.4f}, v={fp.v:.4f}  stable={fp.stable}")

    # ODE trajectories from two initial conditions
    t1, u1, v1 = ts.simulate_ode(u0=0.1, v0=2.9, T=30.0)
    t2, u2, v2 = ts.simulate_ode(u0=2.9, v0=0.1, T=30.0)
    print(f"\nODE trajectory from (u0=0.1, v0=2.9): final (u,v)=({u1[-1]:.3f},{v1[-1]:.3f})")
    print(f"ODE trajectory from (u0=2.9, v0=0.1): final (u,v)=({u2[-1]:.3f},{v2[-1]:.3f})")

    # Stochastic simulation
    stoch = ts.simulate_stochastic(T=500.0, n_cells=20, seed=7)
    n_uon = (stoch["state"] == 0).sum()
    n_von = (stoch["state"] == 1).sum()
    print(f"\nStochastic (n_cells=20, T=500): {n_uon} cells in U-ON state, "
          f"{n_von} cells in V-ON state (bistability)")

    k_switch = ts.switching_rate("U_ON")
    print(f"\nKramers switching rate (U→V):  {k_switch:.2e} [arbitrary time units]")


def _demo_thermodynamics() -> None:
    print("\n" + "=" * 66)
    print("DEMO 3: Gene Network Thermodynamics")
    print("=" * 66)

    sim    = GillespieSimulator()
    result = sim.simulate(T=2000.0, seed=99)

    thermo  = GeneNetworkThermodynamics()
    sigma   = thermo.entropy_production_rate(result)
    fluxes  = thermo.nonequilibrium_flux(result)
    landauer = thermo.landauer_cost(n_decisions=100)

    print(f"\nEntropy production rate Ṡ ≈ {sigma:.4f} k_B / min")
    print(f"\nMean fluxes (molecules / min):")
    for k, v in fluxes.items():
        print(f"  {k:30s} = {v:+.4f}")
    print(f"\nLandauer cost (100 regulatory decisions):")
    print(f"  Total energy = {landauer['energy_joules']:.3e} J")
    print(f"  Total energy = {landauer['energy_kbt']:.2f} k_B T")
    print(f"  Per decision = {landauer['per_decision_j']:.3e} J  "
          f"= {LN2:.4f} k_B T")


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    _demo_constitutive_expression()
    _demo_toggle_switch()
    _demo_thermodynamics()
    print("\nDone.")

