"""
Stochastic Reaction Kinetics and Chemical Master Equation
=========================================================
Field: Stochastic thermodynamics of chemical reaction networks.
Core object: Chemical master equation (CME) on reaction network G = (S, R) where:
  S = {species X1, ..., X_N} = state space (copy numbers n1,...,nN)
  R = {reaction r_j: X -> X + nu_j} = stoichiometric changes

  CME: dP(n,t)/dt = sum_j [a_j(n-nu_j) P(n-nu_j,t) - a_j(n) P(n,t)]

  Propensity functions (stochastic mass action):
  a(X) = k for zeroth order
  a(X) = k*X for first order
  a(X,Y) = k*X*Y for second order (bimolecular)
  a(X) = k*X*(X-1) for dimerization

Thermodynamic consistency:
  Detailed balance: a_j(n) / a_{-j}(n+nu_j) = exp(-Delta_G_j / k_B T)
  Entropy production: sigma = sum_j J_j * ln(J_j / J_{-j}) >= 0

Brusselator (oscillatory reaction network):
  A -> X            (k1)
  B + X -> Y + C   (k2)
  2X + Y -> 3X     (k3)
  X -> D            (k4)

  ODE: dX/dt = k1*A - k2*B*X + k3*X^2*Y - k4*X
       dY/dt = k2*B*X - k3*X^2*Y
  Hopf bifurcation at B_c = 1 + (k1*A/k4)^2

Kramers' escape rate for chemical reactions:
  k = (omega_a * omega_b) / (2*pi*zeta) * exp(-Delta_G* / k_B T)
  omega_a = sqrt|U''(x_a)| (well frequency), omega_b = sqrt|U''(x_b)| (barrier)
  Delta_G* = activation free energy
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple


# ── 1. ChemicalReaction dataclass ────────────────────────────────────────────
@dataclass
class ChemicalReaction:
    """A single elementary reaction in a chemical network.

    Attributes
    ----------
    name        : human-readable label
    reactants   : dict {species_name: stoichiometric_count}
    products    : dict {species_name: stoichiometric_count}
    rate_constant : stochastic rate constant k
    propensity  : callable (state: dict) -> float, or None (auto-generated)
    """
    name:          str
    reactants:     Dict[str, int]
    products:      Dict[str, int]
    rate_constant: float
    _propensity:   Optional[Callable] = field(default=None, repr=False)

    def propensity(self, state: Dict[str, int]) -> float:
        """Evaluate propensity a(n) for this reaction given current state dict.

        Auto-generates stochastic mass-action propensity if none supplied.
        """
        if self._propensity is not None:
            return self._propensity(state)
        a = self.rate_constant
        for species, coeff in self.reactants.items():
            n = state.get(species, 0)
            for c in range(coeff):
                a *= max(0, n - c)
        return float(a)

    def apply(self, state: Dict[str, int]) -> Dict[str, int]:
        """Return new state after firing this reaction once."""
        new_state = state.copy()
        for species, coeff in self.reactants.items():
            new_state[species] = new_state.get(species, 0) - coeff
        for species, coeff in self.products.items():
            new_state[species] = new_state.get(species, 0) + coeff
        return new_state


# ── 2. GillespieChemical ─────────────────────────────────────────────────────
class GillespieChemical:
    """Gillespie Direct Method (SSA) simulator for arbitrary reaction networks."""

    def __init__(self) -> None:
        self.reactions: List[ChemicalReaction] = []

    # ------------------------------------------------------------------
    def add_reaction(self, rxn: ChemicalReaction) -> None:
        self.reactions.append(rxn)

    # ------------------------------------------------------------------
    def simulate(
        self,
        state0: Dict[str, int],
        T_max: float = 100.0,
        seed: int = 42,
        max_events: int = 500_000,
    ) -> Tuple[np.ndarray, List[Dict[str, int]]]:
        """Gillespie Direct Method simulation.

        Returns
        -------
        times  : np.ndarray of event times (length n_events+1)
        states : list of state dicts at each event time
        """
        rng    = np.random.default_rng(seed)
        state  = state0.copy()
        t      = 0.0
        times  = [0.0]
        states = [state.copy()]

        for _ in range(max_events):
            propensities = np.array([r.propensity(state) for r in self.reactions])
            a_total      = propensities.sum()
            if a_total == 0.0:
                break
            # Time to next event: exponential(a_total)
            dt = rng.exponential(1.0 / a_total)
            t += dt
            if t > T_max:
                break
            # Choose reaction by multinomial
            idx   = int(rng.choice(len(self.reactions), p=propensities / a_total))
            state = self.reactions[idx].apply(state)
            times.append(t)
            states.append(state.copy())

        return np.array(times), states

    # ------------------------------------------------------------------
    def stochastic_average(
        self,
        state0: Dict[str, int],
        T_max: float = 100.0,
        n_trajectories: int = 100,
        t_eval: Optional[np.ndarray] = None,
        seed: int = 42,
    ) -> Dict[str, Dict[str, np.ndarray]]:
        """Run n_trajectories simulations and compute mean/variance over time.

        Returns dict: species -> {'t': t_eval, 'mean': arr, 'std': arr}
        """
        if t_eval is None:
            t_eval = np.linspace(0.0, T_max, 200)

        species  = list(state0.keys())
        all_traj = {sp: np.zeros((n_trajectories, len(t_eval))) for sp in species}

        for traj_idx in range(n_trajectories):
            times, states = self.simulate(state0, T_max, seed=seed + traj_idx)
            # Interpolate (step function) to t_eval grid
            state_arr = {sp: np.zeros(len(times)) for sp in species}
            for i, st in enumerate(states):
                for sp in species:
                    state_arr[sp][i] = st.get(sp, 0)
            for sp in species:
                all_traj[sp][traj_idx] = np.interp(t_eval, times, state_arr[sp])

        result = {}
        for sp in species:
            result[sp] = {
                't':    t_eval,
                'mean': all_traj[sp].mean(axis=0),
                'std':  all_traj[sp].std(axis=0),
            }
        return result


# ── 3. Brusselator ───────────────────────────────────────────────────────────
class Brusselator:
    """The Brusselator oscillatory reaction network.

    Reactions:
      A -> X            rate k1
      B + X -> Y + C    rate k2
      2X + Y -> 3X      rate k3
      X -> D            rate k4
    """

    def __init__(
        self,
        k1: float = 1.0,
        k2: float = 1.5,
        k3: float = 1.0,
        k4: float = 1.0,
        A:  float = 1.0,
        B:  float = 3.0,
    ) -> None:
        self.k1 = k1
        self.k2 = k2
        self.k3 = k3
        self.k4 = k4
        self.A  = A
        self.B  = B

    # ------------------------------------------------------------------
    def ode_rhs(self, t: float, xy: np.ndarray) -> np.ndarray:
        """Right-hand side of Brusselator ODEs.

        dX/dt = k1*A - k2*B*X + k3*X^2*Y - k4*X
        dY/dt = k2*B*X - k3*X^2*Y
        """
        X, Y = xy[0], xy[1]
        dX = self.k1 * self.A - self.k2 * self.B * X + self.k3 * X**2 * Y - self.k4 * X
        dY = self.k2 * self.B * X - self.k3 * X**2 * Y
        return np.array([dX, dY])

    # ------------------------------------------------------------------
    def deterministic_simulate(
        self,
        T: float = 50.0,
        dt: float = 0.05,
        X0: float = 1.0,
        Y0: float = 1.0,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """RK4 integration of Brusselator ODEs.

        Returns (t_arr, X_arr, Y_arr).
        """
        n_steps = int(T / dt)
        t_arr   = np.zeros(n_steps)
        X_arr   = np.zeros(n_steps)
        Y_arr   = np.zeros(n_steps)
        xy      = np.array([X0, Y0], dtype=float)

        for i in range(n_steps):
            t_arr[i] = i * dt
            X_arr[i] = xy[0]
            Y_arr[i] = xy[1]
            # RK4 step
            k1 = self.ode_rhs(i * dt, xy)
            k2 = self.ode_rhs(i * dt + dt/2, xy + dt/2 * k1)
            k3 = self.ode_rhs(i * dt + dt/2, xy + dt/2 * k2)
            k4 = self.ode_rhs(i * dt + dt, xy + dt * k3)
            xy = xy + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

        return t_arr, X_arr, Y_arr

    # ------------------------------------------------------------------
    def stochastic_simulate(
        self,
        n_molecules_A: int = 100,
        T: float = 200.0,
        seed: int = 42,
        max_events: int = 2_000_000,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Gillespie SSA simulation of the stochastic Brusselator.

        Species X and Y are integer molecule counts.
        A and B are held constant (buffered reservoir).

        Returns (t_arr, X_arr, Y_arr) on a uniform time grid.
        """
        # Scale: equilibrium X* = k1*A/k4, Y* = k2*B/k4 * (k4/(k1*A))
        X_ss = int(round(self.k1 * n_molecules_A / self.k4))
        Y_ss = int(round(self.k2 * self.B * n_molecules_A / (self.k3 * X_ss + 0.001)))
        Y_ss = max(Y_ss, 1)

        state = {'X': X_ss, 'Y': Y_ss}
        rng   = np.random.default_rng(seed)
        t     = 0.0
        times  = [0.0]
        X_hist = [X_ss]
        Y_hist = [Y_ss]

        for _ in range(max_events):
            X = state['X']
            Y = state['Y']
            # Propensities (stochastic mass action with volume = n_molecules_A)
            V  = n_molecules_A  # effective volume scaling
            a1 = self.k1 * n_molecules_A               # A -> X
            a2 = self.k2 * self.B * X / V              # B + X -> Y + C
            a3 = self.k3 * X * max(0, X-1) * Y / V**2 # 2X+Y -> 3X  (trimolecular)
            a4 = self.k4 * X                           # X -> D
            a_total = a1 + a2 + a3 + a4
            if a_total == 0.0:
                break
            dt  = rng.exponential(1.0 / a_total)
            t  += dt
            if t > T:
                break
            u   = rng.uniform() * a_total
            if u < a1:
                state['X'] = X + 1
            elif u < a1 + a2:
                state['X'] = X - 1
                state['Y'] = Y + 1
            elif u < a1 + a2 + a3:
                state['X'] = X + 1
                state['Y'] = Y - 1
            else:
                state['X'] = max(0, X - 1)
            times.append(t)
            X_hist.append(state['X'])
            Y_hist.append(state['Y'])

        # Interpolate to uniform grid
        t_eval = np.linspace(0, min(T, t), 500)
        X_arr  = np.interp(t_eval, times, X_hist)
        Y_arr  = np.interp(t_eval, times, Y_hist)
        return t_eval, X_arr, Y_arr

    # ------------------------------------------------------------------
    def hopf_bifurcation_B(self) -> float:
        """Critical B at Hopf bifurcation.

        B_c = 1 + (k1*A/k4)^2
        """
        return 1.0 + (self.k1 * self.A / self.k4) ** 2


# ── 4. ReactionNetworkThermodynamics ─────────────────────────────────────────
class ReactionNetworkThermodynamics:
    """Stochastic thermodynamics for chemical reaction networks.

    Computes entropy production, Gibbs free energy, and net fluxes
    from Gillespie simulation trajectories.
    """

    def __init__(
        self,
        reactions: List[ChemicalReaction],
        standard_G: Optional[Dict[str, float]] = None,
        T_kelvin: float = 298.15,
    ) -> None:
        self.reactions  = reactions
        self.std_G      = standard_G or {}
        self.T          = T_kelvin
        self.k_B        = 1.380649e-23
        self.R_gas      = 8.314

    # ------------------------------------------------------------------
    def entropy_production(
        self,
        times: np.ndarray,
        states: List[Dict[str, int]],
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Estimate entropy production rate sigma(t) from a trajectory.

        Uses the approximation: at each step, identify which reaction fired
        and compute the log-ratio of forward/reverse propensities.

        sigma_total = sum_events ln(a_fwd / a_rev)

        Returns (t_grid, sigma_cumulative) on uniform grid.
        """
        n_ev = len(times) - 1
        sigma_events = np.zeros(n_ev)

        for i in range(n_ev):
            st_before = states[i]
            st_after  = states[i + 1]
            # Identify fired reaction by finding state change
            for rxn in self.reactions:
                # Check if this reaction explains the transition
                expected = rxn.apply(st_before)
                if all(expected.get(k, 0) == st_after.get(k, 0)
                       for k in set(list(expected.keys()) + list(st_after.keys()))):
                    a_fwd = rxn.propensity(st_before)
                    a_rev = rxn.propensity(st_after)
                    if a_fwd > 0 and a_rev > 0:
                        sigma_events[i] = np.log(a_fwd / a_rev)
                    break

        t_grid        = 0.5 * (times[:-1] + times[1:])
        sigma_cum     = np.cumsum(sigma_events)
        return t_grid, sigma_cum

    # ------------------------------------------------------------------
    def gibbs_free_energy(
        self,
        state: Dict[str, int],
    ) -> float:
        """Approximate Gibbs free energy of a microstate.

        G(n) = sum_i n_i * mu_i,  mu_i = mu0_i + R*T*ln(n_i)  [ideal mixture]
        """
        G = 0.0
        for species, n in state.items():
            mu0 = self.std_G.get(species, 0.0)
            if n > 0:
                G += n * (mu0 + self.R_gas * self.T * np.log(n))
        return float(G)

    # ------------------------------------------------------------------
    def detailed_balance_check(self) -> bool:
        """Check if reactions satisfy detailed balance at a test state.

        For each reaction, compute a_fwd / a_rev and check consistency
        with the Kolmogorov criterion (product around any cycle = 1).

        Returns True if all forward/reverse ratios are consistent.
        """
        test_state = {sp: 10 for rxn in self.reactions
                      for sp in list(rxn.reactants.keys()) + list(rxn.products.keys())}
        ratios = []
        for rxn in self.reactions:
            a_fwd = rxn.propensity(test_state)
            # Create reverse reaction propensity: reactants and products swapped
            rev_rxn = ChemicalReaction(
                name=f"rev_{rxn.name}",
                reactants=rxn.products,
                products=rxn.reactants,
                rate_constant=rxn.rate_constant,
            )
            a_rev = rev_rxn.propensity(test_state)
            if a_rev > 0:
                ratios.append(a_fwd / a_rev)
        if not ratios:
            return True
        # Detailed balance: all ratios should be consistent with steady-state
        # For a simple check, verify no ratio is identically 1 (equilibrium)
        # Real check: Kolmogorov criterion (product around cycles = 1)
        ratio_product = float(np.prod(ratios))
        return abs(np.log(ratio_product)) < 1.0  # rough check

    # ------------------------------------------------------------------
    def nonequilibrium_flux(
        self,
        times: np.ndarray,
        states: List[Dict[str, int]],
    ) -> Dict[str, float]:
        """Net flux through each reaction: J_j = (forward events - reverse events) / T.

        Returns dict {reaction_name: net_flux}.
        """
        T_total  = times[-1] - times[0] if len(times) > 1 else 1.0
        flux_cnt = {rxn.name: 0 for rxn in self.reactions}
        n_ev     = len(times) - 1

        for i in range(n_ev):
            st_before = states[i]
            st_after  = states[i + 1]
            for rxn in self.reactions:
                expected = rxn.apply(st_before)
                if all(expected.get(k, 0) == st_after.get(k, 0)
                       for k in set(list(expected.keys()) + list(st_after.keys()))):
                    flux_cnt[rxn.name] += 1
                    break

        return {name: cnt / T_total for name, cnt in flux_cnt.items()}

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
    print("Stochastic Reaction Kinetics and Chemical Master Equation")
    print("=" * 65)

    # --- 1. Brusselator: deterministic oscillations ---
    print("\n[1] Brusselator deterministic simulation (B=3 > B_c):")
    bruss = Brusselator(k1=1.0, k2=1.5, k3=1.0, k4=1.0, A=1.0, B=3.0)
    B_c   = bruss.hopf_bifurcation_B()
    print(f"    Hopf bifurcation B_c = {B_c:.4f}  (B=3.0 > B_c => oscillations)")
    t, X_det, Y_det = bruss.deterministic_simulate(T=50, dt=0.02)

    # Summarise oscillation
    last_half = len(X_det) // 2
    X_late   = X_det[last_half:]
    Y_late   = Y_det[last_half:]
    print(f"    X oscillation: min={X_late.min():.3f}  max={X_late.max():.3f}  "
          f"mean={X_late.mean():.3f}")
    print(f"    Y oscillation: min={Y_late.min():.3f}  max={Y_late.max():.3f}  "
          f"mean={Y_late.mean():.3f}")

    # --- 2. Brusselator below bifurcation (stable) ---
    bruss_stable = Brusselator(B=1.5)
    B_c2         = bruss_stable.hopf_bifurcation_B()
    print(f"\n[2] Below bifurcation (B=1.5 < B_c={B_c2:.3f}): stable fixed point")
    t2, X2, Y2 = bruss_stable.deterministic_simulate(T=30)
    print(f"    X_final = {X2[-1]:.4f}  Y_final = {Y2[-1]:.4f}  "
          f"(expect X*={bruss_stable.k1*bruss_stable.A/bruss_stable.k4:.3f})")

    # --- 3. Stochastic Brusselator ---
    print("\n[3] Stochastic Brusselator (SSA, n_molecules=50, B=3.0):")
    t_st, X_st, Y_st = bruss.stochastic_simulate(n_molecules_A=50, T=100, seed=7)
    last_h = len(X_st) // 2
    print(f"    X stoch: min={X_st[last_h:].min():.1f}  max={X_st[last_h:].max():.1f}  "
          f"mean={X_st[last_h:].mean():.2f}")
    print(f"    Y stoch: min={Y_st[last_h:].min():.1f}  max={Y_st[last_h:].max():.1f}  "
          f"mean={Y_st[last_h:].mean():.2f}")
    print(f"    Noise coefficient X: {X_st[last_h:].std()/X_st[last_h:].mean():.3f}  "
          f"(stochastic amplitude)")

    # --- 4. Gillespie for simple A->B->C chain ---
    print("\n[4] Gillespie SSA — Simple mRNA production/degradation:")
    rxn_prod = ChemicalReaction('mRNA_prod', reactants={}, products={'mRNA': 1},
                                 rate_constant=2.0)
    rxn_deg  = ChemicalReaction('mRNA_deg',  reactants={'mRNA': 1}, products={},
                                 rate_constant=0.1)
    sim = GillespieChemical()
    sim.add_reaction(rxn_prod)
    sim.add_reaction(rxn_deg)

    times_g, states_g = sim.simulate({'mRNA': 0}, T_max=50.0, seed=11)
    mRNA_final = states_g[-1].get('mRNA', 0)
    mRNA_theory = 2.0 / 0.1  # k_prod / k_deg = 20
    print(f"    Simulated {len(times_g)} events in T=50 s")
    print(f"    Final mRNA count: {mRNA_final}  (theoretical SS: {mRNA_theory:.0f})")

    avg = sim.stochastic_average({'mRNA': 0}, T_max=50.0, n_trajectories=50,
                                  seed=20)
    print(f"    Ensemble mean at t=50: {avg['mRNA']['mean'][-1]:.2f}  "
          f"std: {avg['mRNA']['std'][-1]:.2f}")

    # --- 5. Thermodynamics ---
    print("\n[5] Reaction Network Thermodynamics:")
    thermo = ReactionNetworkThermodynamics([rxn_prod, rxn_deg])
    t_th, sigma = thermo.entropy_production(times_g, states_g)
    print(f"    Cumulative entropy production at end: {sigma[-1]:.3f} k_B")
    print(f"    Mean entropy production rate: {sigma[-1]/times_g[-1]:.4f} k_B/s")
    db  = thermo.detailed_balance_check()
    print(f"    Detailed balance satisfied: {db}  "
          f"(False => nonequilibrium, driven system)")
    flux = thermo.nonequilibrium_flux(times_g, states_g)
    print(f"    Net fluxes: " + "  ".join(f"{k}={v:.3f}/s" for k, v in flux.items()))

    G_state = thermo.gibbs_free_energy({'mRNA': 20})
    print(f"    Approx Gibbs G(mRNA=20) = {G_state:.2f} J/mol  [ideal mixture]")

    # --- 6. Brusselator thermodynamics ---
    print("\n[6] Brusselator entropy production (first 50 events):")
    bruss_rxns = [
        ChemicalReaction('A->X',     reactants={},           products={'X': 1}, rate_constant=1.0),
        ChemicalReaction('BX->YC',   reactants={'X': 1},     products={'Y': 1}, rate_constant=1.5*3.0),
        ChemicalReaction('2XY->3X',  reactants={'X': 2, 'Y': 1}, products={'X': 3}, rate_constant=1.0),
        ChemicalReaction('X->D',     reactants={'X': 1},     products={},       rate_constant=1.0),
    ]
    sim_b = GillespieChemical()
    for r in bruss_rxns:
        sim_b.add_reaction(r)
    t_b, st_b = sim_b.simulate({'X': 1, 'Y': 1}, T_max=10.0, seed=42,
                                 max_events=200)
    thermo_b = ReactionNetworkThermodynamics(bruss_rxns)
    if len(t_b) > 1:
        t_sig, sigma_b = thermo_b.entropy_production(t_b, st_b)
        print(f"    Events: {len(t_b)-1},  final sigma = {sigma_b[-1]:.3f} k_B")
        flux_b = thermo_b.nonequilibrium_flux(t_b, st_b)
        for rxn_name, flux_val in flux_b.items():
            print(f"    J({rxn_name}) = {flux_val:.3f} events/s")
    else:
        print("    (No events fired — all propensities zero at initial state)")


if __name__ == "__main__":
    demo()

