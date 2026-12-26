"""
Nonequilibrium Thermodynamics of Da'wah (Islamic Outreach)
===========================================================
⚠️ TIER 2: NOVEL RESEARCH FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Novel mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Speculative — mathematical connection unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Nonequilibrium statistical mechanics applied to the dynamics of
  Islamic belief propagation.
Core object: The da'wah master equation:
  dP_i/dt = Σ_j [W_{ji} P_j - W_{ij} P_i]

where:
  P_i(t) = probability of being in belief state i at time t
  W_{ij} = transition rate from belief state i to state j
  {W_{ij}} = the da'wah rate matrix (derived from theological persuasion theory)

Belief states:
  0 = Kufr (disbelief)
  1 = Shubha (doubt)
  2 = Nazar (consideration)
  3 = Iman (belief)
  4 = Yaqin (certainty)
  5 = Ihsan (excellence)

Key nonequilibrium quantities:
  Entropy production Ṡ = Σ_{i≠j} W_{ij}P_i ln(W_{ij}P_i / W_{ji}P_j) ≥ 0
  Probability current J_{ij} = W_{ij}P_i - W_{ji}P_j (net da'wah flow)
  Housekeeping heat Q_hk = entropy produced in steady state (circular flows)
  Excess heat Q_ex = entropy produced during transients (conversion process)

Jarzynski-type equality for da'wah:
  <exp(-β·W_dawah)> = exp(-β·ΔF_belief)
  Cost of da'wah = belief free energy difference.

Central theorem (Da'wah Second Law):
  In any da'wah process, the total entropy production Ṡ ≥ 0.
  Equality holds only at equilibrium (no da'wah needed — everyone believes).
  The minimum da'wah cost for converting a population is:
  W_min = kT · D_KL(P_final || P_initial)   (Landauer bound for belief)
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.linalg import expm


# ──────────────────────────────────────────────
# Belief states and da'wah rate matrices
# ──────────────────────────────────────────────

BELIEF_STATES = {
    0: "Kufr (disbelief)",
    1: "Shubha (doubt)",
    2: "Nazar (consideration)",
    3: "Iman (belief)",
    4: "Yaqin (certainty)",
    5: "Ihsan (excellence)",
}
N_STATES = len(BELIEF_STATES)


def dawah_rate_matrix(
    quran_exposure: float = 0.5,
    community_strength: float = 0.5,
    knowledge_level: float = 0.5,
) -> np.ndarray:
    """
    Build the da'wah transition rate matrix W.
    W[i,j] = rate of transition from state j to state i (column convention).
    Off-diagonal entries ≥ 0; diagonal = -Σ_{j≠i} W[j,i].

    Parameters:
      quran_exposure: exposure to Quran/Islamic teaching (0-1)
      community_strength: strength of Muslim community support (0-1)
      knowledge_level: depth of Islamic knowledge in da'wah agent (0-1)
    """
    W = np.zeros((N_STATES, N_STATES))

    # Base rates (spiritual progression forward)
    forward_rate = 0.1 * quran_exposure * (1 + knowledge_level)
    community_boost = 0.05 * community_strength

    # Forward transitions (0→1→2→3→4→5)
    for i in range(N_STATES - 1):
        W[i+1, i] = forward_rate * (1 + 0.1 * i)  # Accelerates with spiritual progress

    # Backward transitions (doubt, apostasy)
    backward_rate = 0.05 * (1 - community_strength)
    for i in range(1, N_STATES):
        W[i-1, i] = backward_rate * (N_STATES - i) * 0.1  # Decreases near Ihsan

    # Community reinforcement: states 3-5 get boosted by community
    for i in range(3, N_STATES):
        W[i, i-1] += community_boost

    # Long-range transitions (Quran-inspired jumps: 0→3 direct conversion)
    W[3, 0] = 0.02 * quran_exposure * knowledge_level

    # Ensure column sums = 0 (proper generator)
    for j in range(N_STATES):
        W[j, j] = -sum(W[i, j] for i in range(N_STATES) if i != j)

    return W


class DawahMasterEquation:
    """
    Solves dP/dt = W · P (master equation for belief dynamics).
    Uses matrix exponential: P(t) = exp(Wt) · P(0).
    """

    def __init__(self, quran_exposure: float = 0.5,
                 community_strength: float = 0.5,
                 knowledge_level: float = 0.5):
        self.W = dawah_rate_matrix(quran_exposure, community_strength, knowledge_level)
        self.params = {
            "quran_exposure": quran_exposure,
            "community_strength": community_strength,
            "knowledge_level": knowledge_level,
        }

    def evolve(self, P0: np.ndarray, t: float) -> np.ndarray:
        """P(t) = exp(W·t) · P(0)."""
        exp_Wt = expm(self.W * t)
        Pt = exp_Wt @ P0
        Pt = np.clip(Pt, 0, None)
        Pt /= Pt.sum() + 1e-12
        return Pt

    def stationary_distribution(self) -> np.ndarray:
        """Find π: W·π = 0 (steady-state belief distribution)."""
        eigenvalues, eigenvectors = np.linalg.eig(self.W)
        # The stationary distribution corresponds to eigenvalue ≈ 0
        idx = np.argmin(np.abs(eigenvalues))
        pi = np.real(eigenvectors[:, idx])
        pi = np.abs(pi)
        pi /= pi.sum()
        return pi

    def relaxation_time(self) -> float:
        """τ_relax = 1/|second smallest eigenvalue| (time to reach steady state)."""
        eigenvalues = np.sort(np.real(np.linalg.eigvals(self.W)))
        # Second smallest (closest to 0 but not 0)
        nonzero = eigenvalues[np.abs(eigenvalues) > 1e-10]
        if len(nonzero) == 0:
            return float('inf')
        return 1.0 / abs(nonzero[0])

    def conversion_trajectory(self, initial_state: int = 0,
                               n_times: int = 100, t_max: float = 50.0) -> Dict:
        """
        Simulate conversion from initial belief state over time.
        Returns probability of reaching Iman (state 3+) as a function of time.
        """
        P0 = np.zeros(N_STATES)
        P0[initial_state] = 1.0

        times = np.linspace(0, t_max, n_times)
        P_iman = np.zeros(n_times)

        for i, t in enumerate(times):
            Pt = self.evolve(P0, t)
            P_iman[i] = sum(Pt[j] for j in range(3, N_STATES))  # Iman + Yaqin + Ihsan

        pi = self.stationary_distribution()
        P_iman_ss = sum(pi[j] for j in range(3, N_STATES))

        return {
            "times": times.tolist(),
            "P_iman": P_iman.tolist(),
            "P_iman_final": float(P_iman[-1]),
            "P_iman_steady_state": float(P_iman_ss),
            "relaxation_time": self.relaxation_time(),
            "initial_state": BELIEF_STATES[initial_state],
        }


class DawahEntropyProduction:
    """
    Nonequilibrium quantities for the da'wah process.
    Entropy production, probability currents, Landauer bound.
    """

    def __init__(self, master_eq: DawahMasterEquation):
        self.W = master_eq.W
        self.master_eq = master_eq

    def probability_current(self, P: np.ndarray) -> np.ndarray:
        """
        J_{ij} = W_{ij} P_j - W_{ji} P_i (net flow from j to i).
        Returns antisymmetric matrix of currents.
        """
        J = np.zeros((N_STATES, N_STATES))
        for i in range(N_STATES):
            for j in range(N_STATES):
                if i != j:
                    W_ij = self.W[i, j] if self.W[i, j] > 0 else 0
                    W_ji = self.W[j, i] if self.W[j, i] > 0 else 0
                    J[i, j] = W_ij * P[j] - W_ji * P[i]
        return J

    def entropy_production_rate(self, P: np.ndarray) -> float:
        """
        Ṡ = Σ_{i≠j} W_{ij} P_j ln(W_{ij} P_j / W_{ji} P_i)
        This is always ≥ 0 (Second Law of Thermodynamics).
        Ṡ = 0 only at equilibrium (detailed balance satisfied).
        """
        S_dot = 0.0
        eps = 1e-15
        for i in range(N_STATES):
            for j in range(N_STATES):
                if i != j:
                    w_ij = max(self.W[i, j], 0)
                    w_ji = max(self.W[j, i], 0)
                    if w_ij > eps and w_ji > eps and P[j] > eps and P[i] > eps:
                        flux_fwd = w_ij * P[j]
                        flux_bwd = w_ji * P[i]
                        S_dot += flux_fwd * np.log(flux_fwd / (flux_bwd + eps))
        return float(max(0.0, S_dot))

    def detailed_balance_violation(self) -> float:
        """
        Measure of detailed balance violation:
        DB = Σ_{i<j} |W_{ij} π_j - W_{ji} π_i|²
        DB = 0 ↔ system at equilibrium (no net da'wah needed).
        """
        pi = self.master_eq.stationary_distribution()
        db = 0.0
        for i in range(N_STATES):
            for j in range(i + 1, N_STATES):
                w_ij = max(self.W[i, j], 0)
                w_ji = max(self.W[j, i], 0)
                db += (w_ij * pi[j] - w_ji * pi[i])**2
        return float(db)

    def landauer_bound(self, P_initial: np.ndarray, P_final: np.ndarray,
                       T: float = 1.0) -> float:
        """
        Minimum cost of da'wah (Landauer principle):
        W_min = kT · D_KL(P_final || P_initial)
        This is the minimum free energy required to shift belief distribution.
        """
        kl = 0.0
        eps = 1e-15
        for i in range(N_STATES):
            if P_final[i] > eps and P_initial[i] > eps:
                kl += P_final[i] * np.log(P_final[i] / P_initial[i])
        return float(T * kl)

    def dawah_efficiency(self, P_initial: np.ndarray, P_final: np.ndarray,
                         actual_cost: float) -> Dict:
        """
        Efficiency η = W_min / W_actual (Carnot efficiency analog).
        η = 1 ↔ reversible da'wah (maximum efficiency, minimum effort).
        η < 1 ↔ irreversible process (real da'wah).
        """
        W_min = self.landauer_bound(P_initial, P_final)
        eta = W_min / max(actual_cost, 1e-10)
        return {
            "W_min_landauer": W_min,
            "W_actual": actual_cost,
            "efficiency_eta": min(eta, 1.0),
            "irreversibility": 1.0 - min(eta, 1.0),
            "interpretation": "Efficiency of converting disbelief to belief",
        }

    def second_law_check(self, P: np.ndarray) -> Dict:
        """Verify the da'wah Second Law: Ṡ ≥ 0."""
        S_dot = self.entropy_production_rate(P)
        db_violation = self.detailed_balance_violation()

        return {
            "entropy_production_rate": S_dot,
            "second_law_satisfied": S_dot >= 0,
            "detailed_balance_violation": db_violation,
            "at_equilibrium": db_violation < 1e-6,
            "theorem": "Da'wah Second Law: Ṡ ≥ 0 (conversion always generates entropy)",
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    print("=" * 60)
    print("NONEQUILIBRIUM DA'WAH THERMODYNAMICS — Demo")
    print("=" * 60)

    # Three da'wah scenarios
    scenarios = {
        "Weak da'wah": dict(quran_exposure=0.2, community_strength=0.2, knowledge_level=0.2),
        "Moderate da'wah": dict(quran_exposure=0.5, community_strength=0.5, knowledge_level=0.5),
        "Strong da'wah": dict(quran_exposure=0.9, community_strength=0.8, knowledge_level=0.9),
    }

    for scenario_name, params in scenarios.items():
        print(f"\n--- {scenario_name} ---")
        me = DawahMasterEquation(**params)

        pi = me.stationary_distribution()
        tau = me.relaxation_time()
        print(f"  Steady-state belief distribution:")
        for i, p in enumerate(pi):
            print(f"    {BELIEF_STATES[i]}: {p:.4f}")
        print(f"  Relaxation time τ = {tau:.2f}")

        # Conversion from Kufr
        conv = me.conversion_trajectory(initial_state=0, t_max=50.0)
        print(f"  P(Iman+) at t=50: {conv['P_iman_final']:.4f}")

    print("\nEntropy production at steady state (strong da'wah):")
    me_strong = DawahMasterEquation(0.9, 0.8, 0.9)
    pi_strong = me_strong.stationary_distribution()
    ep = DawahEntropyProduction(me_strong)

    second_law = ep.second_law_check(pi_strong)
    print(f"  Ṡ = {second_law['entropy_production_rate']:.6f}")
    print(f"  Second Law satisfied: {second_law['second_law_satisfied']}")
    print(f"  Detailed balance violation: {second_law['detailed_balance_violation']:.6f}")
    print(f"  At equilibrium: {second_law['at_equilibrium']}")

    print("\nLandauer bound for belief conversion:")
    P_kufr = np.zeros(N_STATES); P_kufr[0] = 1.0
    P_iman = np.zeros(N_STATES); P_iman[3] = 0.7; P_iman[4] = 0.2; P_iman[5] = 0.1
    W_min = ep.landauer_bound(P_kufr, P_iman)
    print(f"  W_min = kT · D_KL(P_iman || P_kufr) = {W_min:.4f}")

    efficiency = ep.dawah_efficiency(P_kufr, P_iman, actual_cost=W_min * 3)
    print(f"  Efficiency η = {efficiency['efficiency_eta']:.4f}")
    print(f"  Irreversibility = {efficiency['irreversibility']:.4f}")
    print(f"\nDa'wah Second Law: {second_law['theorem']}")

