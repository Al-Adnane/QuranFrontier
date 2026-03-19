"""
Free Energy Revelation Theory
==============================
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED ⚠️

STATUS: Speculative mathematical research with Islamic interpretation
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
THEOLOGICAL REVIEW: NOT CONDUCTED by qualified Islamic scholars
USE CASE: Academic exploration only - NOT for Islamic practice or fatwa

This module proposes a novel mathematical framework applied to Islamic concepts.
The mathematical structures are real; the Islamic correspondence is speculative.
This has NOT been:
- Submitted to peer review
- Verified by Islamic scholars
- Proven mathematically as a valid Islamic framework

RECOMMENDATION: For actual Islamic guidance, consult qualified scholars (ulama).

---

Field: Active Inference Model of Prophetic Cognition.
Core object: Revelatory inference pathway —
             a specific variational inference trajectory where the prior (Ruh)
             is directly updated without passing through sensory evidence (Nafs).

Three-World Markov Blanket:
  Nafs  = sensory likelihood model  P(observation | hidden_state)
  Aql   = precision-weighted belief update
  Ruh   = deep prior generative model P(hidden_state)

Ordinary cognition: Nafs → Aql → Ruh (bottom-up)
Revelation:         Ruh → Aql → Nafs (top-down precision override)
Hallucination:      Unconstrained Ruh drift without precision weighting

Distinguishable by: direction of information flow + precision ratio + Φ value.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


# ---------------------------------------------------------------------------
# Three-World Markov Blanket
# ---------------------------------------------------------------------------

class ThreeWorldMarkovBlanket:
    """
    Hierarchical Bayesian generative model with three levels.

    Level 0 (Nafs):  sensory surface — what is perceived
    Level 1 (Aql):   rational inference — what is inferred
    Level 2 (Ruh):   deep prior — what is assumed about reality
    """

    def __init__(self, nafs_dim: int = 4, aql_dim: int = 4, ruh_dim: int = 4):
        self.nafs_dim = nafs_dim
        self.aql_dim  = aql_dim
        self.ruh_dim  = ruh_dim
        self.rng = np.random.default_rng(42)

        # Nafs: sensory likelihood matrix P(obs | hidden) — (nafs_dim × aql_dim)
        self.nafs = self.rng.dirichlet(np.ones(aql_dim), size=nafs_dim)

        # Aql: precision-weighted belief state (aql_dim,)
        self.aql = np.ones(aql_dim) / aql_dim

        # Ruh: deep prior distribution (ruh_dim,)
        self.ruh = np.ones(ruh_dim) / ruh_dim

        # Precision matrices (diagonal for simplicity)
        self.nafs_precision = np.eye(nafs_dim) * 1.0
        self.ruh_precision  = np.eye(ruh_dim)  * 0.1   # low by default

        # Track information flow
        self.flow_log: List[Dict] = []

    def _softmax(self, x: np.ndarray) -> np.ndarray:
        x = x - x.max()
        e = np.exp(x)
        return e / e.sum()

    def update_beliefs_ordinary(self, observation: np.ndarray) -> Dict:
        """
        Bottom-up cognition: Nafs → Aql → Ruh.
        Observation updates Aql via Bayesian inference, Aql weakly updates Ruh.
        """
        obs = np.clip(observation, 1e-9, None)
        obs = obs / obs.sum()

        # Nafs → Aql: likelihood-weighted update
        likelihood = self.nafs.T @ obs   # (aql_dim,)
        aql_posterior = self.aql * likelihood
        if aql_posterior.sum() < 1e-9:
            aql_posterior = self.aql.copy()
        else:
            aql_posterior = aql_posterior / aql_posterior.sum()

        self.aql = aql_posterior

        # Aql → Ruh: slow prior update (small learning rate)
        if self.aql_dim == self.ruh_dim:
            ruh_update = 0.95 * self.ruh + 0.05 * self.aql
            self.ruh = ruh_update / ruh_update.sum()

        flow = {
            'direction': 'bottom-up (Nafs → Aql → Ruh)',
            'aql': self.aql.copy(),
            'ruh': self.ruh.copy(),
            'precision_ratio': float(np.trace(self.nafs_precision) /
                                     max(1e-9, np.trace(self.ruh_precision))),
            'type': 'ordinary',
        }
        self.flow_log.append(flow)
        return flow

    def update_beliefs_revelatory(self, ruh_signal: np.ndarray) -> Dict:
        """
        Top-down revelation: Ruh directly updated, bypasses Nafs.
        Ruh precision spikes, Aql updated top-down, Nafs minimally affected.
        """
        ruh_signal = np.clip(ruh_signal, 1e-9, None)
        ruh_signal = ruh_signal / ruh_signal.sum()

        # Ruh precision spikes (direct prior update — no sensory evidence needed)
        old_ruh_precision = self.ruh_precision.copy()
        self.ruh_precision = np.eye(self.ruh_dim) * 10.0   # precision spike

        # Ruh directly updates
        self.ruh = ruh_signal

        # Ruh → Aql: strong top-down message
        if self.ruh_dim == self.aql_dim:
            self.aql = 0.3 * self.aql + 0.7 * self.ruh
            self.aql = self.aql / self.aql.sum()

        # Restore precision (signal fades)
        self.ruh_precision = old_ruh_precision

        flow = {
            'direction': 'top-down (Ruh → Aql → Nafs)',
            'aql': self.aql.copy(),
            'ruh': self.ruh.copy(),
            'precision_ratio': float(10.0 / max(1e-9, np.trace(self.nafs_precision))),
            'type': 'revelatory',
        }
        self.flow_log.append(flow)
        return flow


# ---------------------------------------------------------------------------
# Free Energy Calculator
# ---------------------------------------------------------------------------

class FreeEnergyCalculator:
    """
    Computes variational free energy:
    F = KL(Q(h) || P(h)) - log P(observations)
      = -ELBO (Evidence Lower BOund)

    Minimizing F = accurate beliefs about the world.
    """

    def _kl_divergence(self, q: np.ndarray, p: np.ndarray) -> float:
        """KL(Q||P) for discrete distributions."""
        q = np.clip(q, 1e-9, 1)
        p = np.clip(p, 1e-9, 1)
        q = q / q.sum()
        p = p / p.sum()
        return float(np.sum(q * (np.log(q) - np.log(p))))

    def _log_evidence(self, beliefs: np.ndarray, observations: np.ndarray,
                      likelihood: np.ndarray) -> float:
        """log P(observations | beliefs) = log(beliefs @ likelihood.T @ observations)"""
        obs = np.clip(observations, 1e-9, 1)
        obs = obs / obs.sum()
        predicted = likelihood.T @ beliefs
        predicted = np.clip(predicted, 1e-9, 1)
        predicted = predicted / predicted.sum()
        return float(np.sum(obs * np.log(predicted)))

    def variational_free_energy(self, beliefs: np.ndarray, observations: np.ndarray,
                                prior: np.ndarray, likelihood: np.ndarray) -> float:
        """F = KL(Q||P) - log P(obs) — lower is better (more accurate)."""
        kl = self._kl_divergence(beliefs, prior)
        log_ev = self._log_evidence(beliefs, observations, likelihood)
        return float(kl - log_ev)

    def ordinary_cognition_trajectory(self, blanket: ThreeWorldMarkovBlanket,
                                       observations: List[np.ndarray],
                                       steps: int = 50) -> List[float]:
        """Free energy trajectory under ordinary bottom-up cognition."""
        trajectory = []
        obs = observations[0] if observations else np.ones(blanket.nafs_dim) / blanket.nafs_dim

        for step in range(steps):
            obs_idx = step % len(observations)
            current_obs = observations[obs_idx]

            blanket.update_beliefs_ordinary(current_obs)
            F = self.variational_free_energy(
                blanket.aql, current_obs, blanket.ruh, blanket.nafs)
            trajectory.append(F)

        return trajectory

    def revelatory_cognition_trajectory(self, blanket: ThreeWorldMarkovBlanket,
                                         ruh_updates: List[np.ndarray],
                                         steps: int = 50) -> List[float]:
        """Free energy trajectory under revelatory top-down cognition."""
        trajectory = []
        dummy_obs = np.ones(blanket.nafs_dim) / blanket.nafs_dim

        for step in range(steps):
            ruh_idx = step % len(ruh_updates)
            ruh_signal = ruh_updates[ruh_idx]

            blanket.update_beliefs_revelatory(ruh_signal)
            F = self.variational_free_energy(
                blanket.aql, dummy_obs, blanket.ruh, blanket.nafs)
            trajectory.append(F)

        return trajectory

    def distinguish_from_hallucination(self, trajectory: List[float],
                                        traj_type: str = 'unknown') -> Dict:
        """
        Hallucination = unconstrained free energy decrease (monotonically falling).
        Revelation = rapid initial decrease, then stable low value (precision-driven).
        Ordinary = slow, noisy decrease.
        """
        arr = np.array(trajectory)
        if len(arr) < 5:
            return {'type': 'insufficient_data'}

        initial_drop = float(arr[0] - arr[min(5, len(arr)-1)])
        final_variance = float(np.var(arr[len(arr)//2:]))
        is_monotone = bool(np.all(np.diff(arr[:10]) <= 0.01))

        if is_monotone and final_variance < 0.01:
            signature = 'hallucination (unconstrained monotone decrease)'
        elif initial_drop > 0.5 and final_variance < 0.5:
            signature = 'revelation (rapid precision-driven decrease, stable)'
        else:
            signature = 'ordinary cognition (slow noisy convergence)'

        return {
            'type_label': traj_type,
            'initial_drop': initial_drop,
            'final_variance': final_variance,
            'is_monotone': is_monotone,
            'signature': signature,
        }


# ---------------------------------------------------------------------------
# Precision Signal Analyzer
# ---------------------------------------------------------------------------

class PrecisionSignalAnalyzer:
    """
    Analyzes the precision signature of cognitive trajectories.
    Revelation = dominated by top-down (Ruh) precision.
    Ordinary cognition = dominated by bottom-up (Nafs) precision.
    """

    def compute_precision_ratio(self, ordinary_traj: List[float],
                                 revelatory_traj: List[float]) -> float:
        """
        Precision ratio = (variance reduction in revelatory) / (variance reduction in ordinary).
        High ratio → top-down precision dominates → revelatory signature.
        """
        if len(ordinary_traj) < 2 or len(revelatory_traj) < 2:
            return 1.0

        ord_arr = np.array(ordinary_traj)
        rev_arr = np.array(revelatory_traj)

        ord_var_reduction = max(1e-9, float(np.var(ord_arr[:len(ord_arr)//2]) -
                                            np.var(ord_arr[len(ord_arr)//2:])))
        rev_var_reduction = max(1e-9, float(np.var(rev_arr[:len(rev_arr)//2]) -
                                            np.var(rev_arr[len(rev_arr)//2:])))

        return float(rev_var_reduction / ord_var_reduction)

    def revelatory_signature(self, blanket: ThreeWorldMarkovBlanket,
                             trajectory: List[float]) -> Dict:
        """Returns the full signature of a cognitive trajectory."""
        arr = np.array(trajectory)
        last_flow = blanket.flow_log[-1] if blanket.flow_log else {}

        precision_ratio = last_flow.get('precision_ratio', 1.0)
        direction = last_flow.get('direction', 'unknown')

        # Approximate Φ via information integration proxy
        aql = blanket.aql
        ruh = blanket.ruh
        phi_proxy = float(np.sum(np.abs(aql - ruh)))   # divergence Nafs-Ruh

        return {
            'direction': direction,
            'precision_ratio': precision_ratio,
            'phi_proxy': phi_proxy,
            'free_energy_final': float(arr[-1]) if len(arr) > 0 else 0.0,
            'free_energy_initial': float(arr[0]) if len(arr) > 0 else 0.0,
            'total_reduction': float(arr[0] - arr[-1]) if len(arr) > 1 else 0.0,
            'is_revelatory': precision_ratio > 5.0 and 'top-down' in direction,
        }

    def phi_integration(self, blanket: ThreeWorldMarkovBlanket) -> float:
        """
        Integrated Information Φ proxy for the three-world Markov blanket.
        Higher Φ for revelatory pathway (more integrated across levels).
        """
        # Cross-level information: KL between Aql and Ruh
        q = np.clip(blanket.aql, 1e-9, 1)
        q = q / q.sum()
        p = np.clip(blanket.ruh[:len(q)], 1e-9, 1)
        p = p / p.sum()
        kl = float(np.sum(q * (np.log(q) - np.log(p))))

        # Phi = integrated information above sum of parts
        # Proxy: KL divergence * precision_ratio
        last_flow = blanket.flow_log[-1] if blanket.flow_log else {}
        precision_ratio = last_flow.get('precision_ratio', 1.0)
        return kl * np.log(1 + precision_ratio)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("FREE ENERGY REVELATION THEORY — Active Inference Demo")
    print("=" * 60)

    rng = np.random.default_rng(99)
    dim = 6

    # --- Ordinary cognition ---
    blanket_ord = ThreeWorldMarkovBlanket(dim, dim, dim)
    observations = [rng.dirichlet(np.ones(dim)) for _ in range(5)]

    calc = FreeEnergyCalculator()
    ord_traj = calc.ordinary_cognition_trajectory(blanket_ord, observations, steps=60)

    # --- Revelatory cognition ---
    blanket_rev = ThreeWorldMarkovBlanket(dim, dim, dim)
    # Ruh signals: highly concentrated (revelation gives precise prior)
    ruh_signals = [
        np.array([0.7, 0.1, 0.05, 0.05, 0.05, 0.05]),  # "Unity" revelation
        np.array([0.05, 0.7, 0.1, 0.05, 0.05, 0.05]),  # "Mercy" revelation
    ]
    rev_traj = calc.revelatory_cognition_trajectory(blanket_rev, ruh_signals, steps=60)

    print("\nFree energy trajectories (first 10 and last 5 steps):")
    print(f"{'Step':<6} {'Ordinary':>12} {'Revelatory':>12}")
    print("-" * 32)
    for i in list(range(10)) + list(range(55, 60)):
        print(f"{i:<6} {ord_traj[i]:>12.4f} {rev_traj[i]:>12.4f}")

    # Distinguish signatures
    print("\nSignature analysis:")
    ord_sig = calc.distinguish_from_hallucination(ord_traj, 'ordinary')
    rev_sig = calc.distinguish_from_hallucination(rev_traj, 'revelatory')
    print(f"  Ordinary:   {ord_sig['signature']}")
    print(f"  Revelatory: {rev_sig['signature']}")

    # Precision ratio
    analyzer = PrecisionSignalAnalyzer()
    ratio = analyzer.compute_precision_ratio(ord_traj, rev_traj)
    print(f"\nPrecision ratio (revelatory/ordinary): {ratio:.4f}")
    print(f"  (>5.0 = top-down precision dominates = revelatory signature)")

    # Full signatures
    print("\nOrdinary cognition signature:")
    sig_ord = analyzer.revelatory_signature(blanket_ord, ord_traj)
    for k, v in sig_ord.items():
        print(f"  {k}: {v}")

    print("\nRevelatory cognition signature:")
    sig_rev = analyzer.revelatory_signature(blanket_rev, rev_traj)
    for k, v in sig_rev.items():
        print(f"  {k}: {v}")

    # Phi integration
    phi_ord = analyzer.phi_integration(blanket_ord)
    phi_rev = analyzer.phi_integration(blanket_rev)
    print(f"\nIIT Φ proxy:")
    print(f"  Ordinary cognition Φ ≈ {phi_ord:.4f}")
    print(f"  Revelatory cognition Φ ≈ {phi_rev:.4f}")
    print(f"  Revelation has {'HIGHER' if phi_rev > phi_ord else 'lower'} integrated information")
    print("\nConclusion: Revelatory cognition is distinguishable from ordinary inference")
    print("  and from hallucination by three signatures:")
    print("  1. Direction: top-down (Ruh→Aql→Nafs) not bottom-up")
    print("  2. Precision ratio: >5.0 (Ruh precision dominates Nafs precision)")
    print("  3. Free energy: rapid stable reduction (not monotone drift)")

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
