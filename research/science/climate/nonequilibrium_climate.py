"""
Nonequilibrium Thermodynamics of Earth's Climate
==================================================
Field: Statistical mechanics of driven-dissipative climate dynamics.
Core object: Earth as nonequilibrium thermodynamic system driven by solar radiation:
  T_solar = 5778 K (effective solar temperature)
  T_Earth = 255 K  (Earth's effective emission temperature)
  T_surface = 288 K (actual surface temperature)

  Entropy production rate:
  S_dot_irr = Q_abs/T_solar + Q_em/T_Earth >= 0  [total irreversible entropy production]

  where Q_abs ~ 240 W/m^2 (absorbed solar flux)
        Q_em  ~ 240 W/m^2  (emitted LW flux, balanced)

Energy balance model (EBM):
  C dT/dt = S0*(1-alpha)/4 - eps*sigma*T^4 + dF_forcing

  C = 4e8 J/m^2/K (effective heat capacity: ocean mixed layer)
  S0 = 1361 W/m^2 (solar constant)
  alpha = 0.30 (planetary albedo)
  eps = 0.78 (effective emissivity)
  sigma = 5.67e-8 W/m^2/K^4

Ice-albedo feedback (Budyko-Sellers):
  alpha(T) = alpha_ice = 0.6   for T < T_freeze = 263 K
             interpolated      (T_freeze < T < T_ocean)
             alpha_ocean = 0.1 for T > T_ocean = 280 K

  Bistability: warm (T~288 K) and snowball (T~230 K) attractors

Maximum Entropy Production (MEP) principle:
  Turbulent heat transport maximizes entropy production
  Optimal transport coefficient D* = argmax S_dot_irr(D)

Stochastic climate model (Hasselmann 1976):
  dT = [-lambda*T_anom + F_forcing] dt + sigma_noise dW_t
  lambda = climate sensitivity parameter = 0.3 W/m^2/K
  sigma_noise = weather noise amplitude
"""

import numpy as np
from scipy.optimize import brentq
from scipy.signal import periodogram
from typing import Dict, List, Optional, Tuple


# ── Physical constants and climate parameters ────────────────────────────────
CLIMATE_PARAMS: Dict[str, float] = {
    'S0':          1361.0,      # Solar constant [W/m^2]
    'alpha_ocean': 0.10,        # Ocean albedo
    'alpha_ice':   0.60,        # Ice/snow albedo
    'T_freeze':    263.0,       # Freezing transition [K]
    'T_ocean':     280.0,       # Full ocean temperature [K]
    'epsilon':     0.78,        # Effective emissivity
    'sigma_SB':    5.67e-8,     # Stefan-Boltzmann [W/m^2/K^4]
    'C':           4.0e8,       # Heat capacity [J/m^2/K]
    'T_solar':     5778.0,      # Effective solar temperature [K]
    'T_Earth':     255.0,       # Earth effective emission temperature [K]
    'lambda_fb':   0.30,        # Climate feedback parameter [W/m^2/K]
    'sigma_noise': 0.5,         # Weather noise [K/sqrt(year)]
}


# ── 1. EnergyBalanceModel ────────────────────────────────────────────────────
class EnergyBalanceModel:
    """Zero-dimensional Budyko-Sellers energy balance model with ice-albedo
    feedback, producing two stable climate states (bistability)."""

    def __init__(self, params: Optional[Dict] = None) -> None:
        self.p = params if params is not None else CLIMATE_PARAMS.copy()

    # ------------------------------------------------------------------
    def albedo(self, T: float) -> float:
        """Ice-albedo feedback: piecewise linear transition."""
        T_f  = self.p['T_freeze']
        T_o  = self.p['T_ocean']
        a_i  = self.p['alpha_ice']
        a_o  = self.p['alpha_ocean']

        if T <= T_f:
            return a_i
        elif T >= T_o:
            return a_o
        else:
            # Linear interpolation
            return a_i + (a_o - a_i) * (T - T_f) / (T_o - T_f)

    # ------------------------------------------------------------------
    def outgoing_LW(self, T: float) -> float:
        """Outgoing longwave radiation [W/m^2]: F_out = eps * sigma * T^4."""
        return self.p['epsilon'] * self.p['sigma_SB'] * T ** 4

    # ------------------------------------------------------------------
    def net_flux(self, T: float, forcing: float = 0.0) -> float:
        """Net energy flux into climate system [W/m^2].

        F_net = S0*(1-alpha(T))/4  - eps*sigma*T^4 + forcing
        """
        S0    = self.p['S0']
        alpha = self.albedo(T)
        Q_in  = S0 * (1.0 - alpha) / 4.0
        Q_out = self.outgoing_LW(T)
        return Q_in - Q_out + forcing

    # ------------------------------------------------------------------
    def fixed_points(
        self,
        T_range: Tuple[float, float] = (200.0, 320.0),
        forcing: float = 0.0,
        n_scan: int = 1000,
    ) -> List[float]:
        """Find all temperatures T* where net_flux(T*) = 0.

        Uses sign-change scanning to locate all roots (multiple fixed points
        arise from bistability in the ice-albedo feedback).
        """
        T_arr  = np.linspace(*T_range, n_scan)
        F_arr  = np.array([self.net_flux(T, forcing) for T in T_arr])

        roots  = []
        for i in range(len(T_arr) - 1):
            if F_arr[i] * F_arr[i + 1] < 0:
                try:
                    root = brentq(
                        lambda T: self.net_flux(T, forcing),
                        T_arr[i], T_arr[i + 1],
                        xtol=1e-4,
                    )
                    roots.append(root)
                except ValueError:
                    pass
        return sorted(roots)

    # ------------------------------------------------------------------
    def stability(self, T_star: float, delta: float = 0.1) -> bool:
        """Return True if T_star is a stable fixed point.

        Stable <=> d(net_flux)/dT < 0 at T_star.
        """
        dF_dT = (self.net_flux(T_star + delta) - self.net_flux(T_star - delta)) / (2.0 * delta)
        return dF_dT < 0.0

    # ------------------------------------------------------------------
    def time_integrate(
        self,
        T0: float = 288.0,
        t_max: float = 200.0,
        dt: float = 0.5,
        forcing_rate: float = 0.0,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Euler integration of C dT/dt = net_flux(T, forcing(t)).

        Returns (t_arr, T_arr).
        """
        C   = self.p['C']
        sec_per_year = 3.156e7
        dt_sec = dt * sec_per_year

        n_steps = int(t_max / dt)
        T_arr   = np.zeros(n_steps)
        t_arr   = np.zeros(n_steps)

        T = T0
        for i in range(n_steps):
            t         = i * dt
            forcing   = forcing_rate * t        # W/m^2 per year * years
            T        += (self.net_flux(T, forcing) / C) * dt_sec
            T_arr[i]  = T
            t_arr[i]  = t

        return t_arr, T_arr


# ── 2. NonequilibriumClimate ─────────────────────────────────────────────────
class NonequilibriumClimate:
    """Entropy production and Maximum Entropy Production analysis."""

    def __init__(self, params: Optional[Dict] = None) -> None:
        self.p   = params if params is not None else CLIMATE_PARAMS.copy()
        self.ebm = EnergyBalanceModel(self.p)

    # ------------------------------------------------------------------
    def entropy_production_rate(
        self,
        T_surface: float,
        Q_abs: float = 240.0,
    ) -> float:
        """Irreversible entropy production rate [W/m^2/K].

        sigma_irr = Q_abs * (1/T_surface - 1/T_solar) >= 0

        This captures the irreversible degradation of high-T solar photons
        to low-T terrestrial radiation.
        """
        T_solar = self.p['T_solar']
        # Positive because T_surface << T_solar
        return Q_abs * (1.0 / T_surface - 1.0 / T_solar)

    # ------------------------------------------------------------------
    def climate_sensitivity(
        self,
        T_base: float = 288.0,
        eps_perturb: float = 0.01,
        forcing_perturb: float = 1.0,
    ) -> float:
        """Equilibrium climate sensitivity dT*/dF [K / (W/m^2)].

        Numerically: shift emissivity by eps_perturb to induce forcing dF,
        find new T*, return dT/dF.
        """
        ebm_base  = EnergyBalanceModel(self.p)
        T_stars_0 = ebm_base.fixed_points()
        # Warm state
        T0_warm   = max(T_stars_0)

        fps_perturb = ebm_base.fixed_points(forcing=forcing_perturb)
        T1_warm     = max(fps_perturb) if fps_perturb else T0_warm

        return (T1_warm - T0_warm) / forcing_perturb

    # ------------------------------------------------------------------
    def MEP_transport(
        self,
        D_range: Optional[np.ndarray] = None,
        T_eq: float = 288.0,
        T_cold: float = 255.0,
    ) -> Dict[str, np.ndarray]:
        """Find the diffusive transport coefficient D that maximises entropy
        production in a two-box (equator–pole) model.

        Entropy production: sigma(D) = D*(T_eq - T_cold) * (1/T_cold - 1/T_eq)
        Maximised at D* by inspection (linear in D here, so real maximum
        comes from including the temperature response).

        Returns dict with 'D', 'sigma_irr', 'D_optimal'.
        """
        if D_range is None:
            D_range = np.linspace(0.0, 5.0, 200)

        # Two-box MEP: temperatures adjust with transport
        # T_eq(D), T_cold(D) from energy balance with heat flux D*(T_eq-T_cold)
        sigma_arr = np.zeros(len(D_range))
        for idx, D in enumerate(D_range):
            # Heat flux F_transport = D*(T_eq - T_cold) redistributes energy
            # For MEP demo, use approximate sigma ~ D*DeltaT*(1/T_c - 1/T_h)
            DeltaT    = T_eq - T_cold - D * 5.0   # D reduces gradient
            DeltaT    = max(DeltaT, 0.0)
            T_c_eff   = T_cold + D * 2.5
            T_h_eff   = T_eq   - D * 2.5
            T_c_eff   = max(T_c_eff, 200.0)
            T_h_eff   = max(T_h_eff, T_c_eff + 1.0)
            sigma_arr[idx] = D * DeltaT * (1.0 / T_c_eff - 1.0 / T_h_eff)

        D_opt_idx = int(np.argmax(sigma_arr))
        return {
            'D':         D_range,
            'sigma_irr': sigma_arr,
            'D_optimal': float(D_range[D_opt_idx]),
        }


# ── 3. StochasticClimate ─────────────────────────────────────────────────────
class StochasticClimate:
    """Hasselmann (1976) stochastic climate model with linear forcing trend."""

    def __init__(
        self,
        lambda_fb: float = 0.30,
        sigma_noise: float = 0.5,
        params: Optional[Dict] = None,
    ) -> None:
        self.lam   = lambda_fb
        self.sig   = sigma_noise
        self.p     = params if params is not None else CLIMATE_PARAMS.copy()

    # ------------------------------------------------------------------
    def simulate(
        self,
        T0: float = 288.0,
        T_steps: int = 1000,
        forcing_rate: float = 0.003,
        dt: float = 1.0,
        seed: int = 42,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Euler-Maruyama integration of the Hasselmann model.

        dT = [-lambda*(T - T_eq) + F(t)] dt + sigma*sqrt(dt)*xi

        Returns (time_arr, T_arr).
        """
        rng     = np.random.default_rng(seed)
        T_eq    = T0
        T_arr   = np.zeros(T_steps)
        t_arr   = np.arange(T_steps, dtype=float) * dt
        T       = T0

        for i in range(T_steps):
            t      = i * dt
            F_t    = forcing_rate * t          # linear forcing [K]
            dW     = rng.standard_normal() * np.sqrt(dt)
            T      += (-self.lam * (T - T_eq) + F_t) * dt + self.sig * dW
            T_arr[i] = T

        return t_arr, T_arr

    # ------------------------------------------------------------------
    def first_passage_time(
        self,
        T_target: float = 291.0,
        n_trials: int = 200,
        T0: float = 288.0,
        forcing_rate: float = 0.003,
        T_steps: int = 3000,
        seed: int = 0,
    ) -> np.ndarray:
        """Distribution of first-passage times to reach T_target.

        Returns array of passage times (in years); np.inf if never reached.
        """
        rng         = np.random.default_rng(seed)
        T_eq        = T0
        fpt_arr     = np.full(n_trials, np.inf)

        for trial in range(n_trials):
            T = T0
            for step in range(T_steps):
                t   = step * 1.0
                F_t = forcing_rate * t
                dW  = rng.standard_normal()
                T  += (-self.lam * (T - T_eq) + F_t) + self.sig * dW
                if T >= T_target:
                    fpt_arr[trial] = float(step)
                    break

        return fpt_arr

    # ------------------------------------------------------------------
    def power_spectrum(
        self,
        trajectory: np.ndarray,
        dt: float = 1.0,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Compute power spectral density of a temperature trajectory.

        Returns (frequencies, psd).
        Hasselmann model predicts Lorentzian spectrum S(f) ~ 1/(lambda^2 + (2pi f)^2),
        red noise (1/f^2 at high frequencies).
        """
        freqs, psd = periodogram(trajectory - trajectory.mean(), fs=1.0 / dt)
        return freqs, psd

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


# ── Demo ─────────────────────────────────────────────────────────────────────
def demo() -> None:
    print("=" * 65)
    print("Nonequilibrium Thermodynamics of Earth's Climate — Demo")
    print("=" * 65)

    ebm = EnergyBalanceModel()

    # --- 1. Fixed points (bistability) ---
    print("\n[1] Energy Balance Model — stable fixed points:")
    fps = ebm.fixed_points(forcing=0.0)
    for T_star in fps:
        stable = ebm.stability(T_star)
        label  = "STABLE (attractor)" if stable else "UNSTABLE (repeller)"
        state  = "warm" if T_star > 270 else ("snowball" if T_star < 240 else "intermediate")
        print(f"    T* = {T_star:.2f} K  ({state})  [{label}]")
        print(f"         net_flux = {ebm.net_flux(T_star):.4f} W/m^2  (should be ~0)")
    print(f"    Albedo at 288 K: {ebm.albedo(288.0):.3f}  (ocean)")
    print(f"    Albedo at 230 K: {ebm.albedo(230.0):.3f}  (snowball)")

    # --- 2. Forcing shifts the fixed point ---
    print("\n[2] Effect of greenhouse forcing on stable warm state:")
    neq = NonequilibriumClimate()
    cs  = neq.climate_sensitivity()
    print(f"    Climate sensitivity dT/dF = {cs:.3f} K / (W/m^2)")
    print(f"    (Typical observed range: 0.3 – 1.2 K / W/m^2)")

    for forcing in [0.0, 2.0, 4.0, 6.0, 8.0]:
        fps_f = ebm.fixed_points(forcing=forcing)
        warm  = [T for T in fps_f if T > 270]
        T_w   = warm[0] if warm else float('nan')
        print(f"    Forcing = {forcing:4.1f} W/m^2  =>  T_warm* = {T_w:.2f} K")

    # --- 3. Entropy production ---
    print("\n[3] Entropy production rate vs surface temperature:")
    for T_surf in [250, 265, 280, 288, 295, 310]:
        sigma = neq.entropy_production_rate(T_surf)
        print(f"    T = {T_surf} K   sigma_irr = {sigma:.6f} W/m^2/K")

    # --- 4. MEP optimal transport ---
    print("\n[4] Maximum Entropy Production — optimal transport coefficient:")
    mep = neq.MEP_transport()
    print(f"    D_optimal (MEP) = {mep['D_optimal']:.3f}  (arbitrary units)")
    print(f"    sigma_irr(D*)   = {mep['sigma_irr'].max():.6f} W/m^2/K")

    # --- 5. Stochastic climate simulation ---
    print("\n[5] Hasselmann stochastic climate model:")
    sc = StochasticClimate(lambda_fb=0.30, sigma_noise=0.5)
    t_arr, T_arr = sc.simulate(T0=288.0, T_steps=500, forcing_rate=0.005, seed=1)
    print(f"    Initial T  = {T_arr[0]:.2f} K")
    print(f"    Final T    = {T_arr[-1]:.2f} K  (after {int(t_arr[-1])} years)")
    print(f"    Mean T     = {T_arr.mean():.2f} K")
    print(f"    Std T      = {T_arr.std():.3f} K  (noise-driven variability)")

    # --- 6. First-passage times ---
    print("\n[6] First-passage time distribution to T_target = 291 K:")
    fpt = sc.first_passage_time(T_target=291.0, n_trials=150, seed=5)
    finite_fpt = fpt[np.isfinite(fpt)]
    frac_reached = len(finite_fpt) / len(fpt)
    print(f"    Fraction reaching T_target: {frac_reached:.2f}")
    if len(finite_fpt) > 0:
        print(f"    Mean FPT: {finite_fpt.mean():.1f} years")
        print(f"    Std  FPT: {finite_fpt.std():.1f} years")
        q25, q75 = np.percentile(finite_fpt, [25, 75])
        print(f"    IQR  FPT: [{q25:.0f}, {q75:.0f}] years")

    # --- 7. Power spectrum (red noise) ---
    print("\n[7] Power spectrum of Hasselmann climate noise:")
    t2, T2 = sc.simulate(T0=288.0, T_steps=2000, forcing_rate=0.0, seed=99)
    freqs, psd = sc.power_spectrum(T2)
    # Show PSD at low and high frequencies
    mid = len(freqs) // 4
    print(f"    PSD at low  freq ({freqs[2]:.4f}/yr): {psd[2]:.3e} K^2 yr")
    print(f"    PSD at mid  freq ({freqs[mid]:.4f}/yr): {psd[mid]:.3e} K^2 yr")
    print(f"    PSD at high freq ({freqs[-10]:.4f}/yr): {psd[-10]:.3e} K^2 yr")
    print(f"    (Red noise: PSD decreases with frequency)")

    print("\n[Summary]")
    print(f"  Bistable climate: snowball (~230 K) and warm (~288 K) attractors")
    print(f"  Entropy production decreases as T_surface warms toward T_solar")
    print(f"  MEP principle selects optimal poleward heat transport D*")
    print(f"  Hasselmann red noise reproduces observed climate variability spectrum")


if __name__ == "__main__":
    demo()

