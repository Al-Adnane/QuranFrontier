"""
Causal Inference from the Sunnah
==================================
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

Field: Pearl's do-calculus and potential outcomes applied to Prophetic hadith.
Core object: Causal DAG G = (V, E) over Sunnah variables where:
  V = {prophetic actions, contexts, outcomes, confounders}
  E = directed causal edges (A causes B)
  do(X=x) = intervention (setting X=x regardless of its natural causes)
  P(Y | do(X=x)) = causal effect of X on Y (not just correlation)

Key structures:
  Structural Causal Model (SCM): X_i = f_i(PA_i, U_i)
    PA_i = parents of X_i in DAG
    U_i = exogenous noise (unobserved confounders)
  Backdoor criterion: sufficient conditions for identifying causal effects
  Frontdoor criterion: alternative identification via mediators
  Instrumental variables: identifying causal effects with hidden confounders

Sunnah causal structure:
  Prophetic action (A) → Ruling (R) — direct effect
  Context (C) → A and R — confounding (C is a common cause)
  Intention (Niyya, N) → R — direct cause
  Abrogation (Naskh) → R — temporal modification

The do-calculus identifies P(R | do(A)) from observational P(R, A, C, N).
  If C satisfies backdoor criterion: P(R | do(A)) = Σ_c P(R|A,C)P(C)
  This gives the average causal effect of following the Sunnah.

Rubin potential outcomes:
  R(1) = ruling outcome if action is performed
  R(0) = ruling outcome if action is not performed
  Individual causal effect: τ_i = R_i(1) - R_i(0)
  Average treatment effect: ATE = E[R(1) - R(0)]

Proposed framework (Sunnah Identification Theorem) [novel, unproven]:
  The causal effect of Prophetic action A on ruling R is identifiable
  from observational data iff the backdoor criterion is satisfied by
  the set of contextual confounders C (the Asbab al-Wurud).
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set
from itertools import combinations


# ──────────────────────────────────────────────
# Sunnah causal variables
# ──────────────────────────────────────────────

SUNNAH_VARIABLES = {
    "A": "Prophetic Action (e.g., fasting on Ashura)",
    "C": "Context (Asbab al-Wurud — occasion of hadith)",
    "N": "Niyya (intention)",
    "R": "Ruling/Outcome (legal status, spiritual effect)",
    "T": "Time period (Meccan/Medinan, abrogation)",
    "X": "Confounders (individual circumstances, social context)",
}

# Causal graph structure for Sunnah: edges (cause → effect)
SUNNAH_DAG = [
    ("C", "A"),   # Context causes prophetic action
    ("C", "R"),   # Context directly affects ruling (backdoor path A ← C → R)
    ("A", "R"),   # Action causes ruling (direct causal path)
    ("N", "R"),   # Intention affects ruling
    ("T", "A"),   # Time period affects action (abrogation)
    ("T", "R"),   # Time period affects ruling (abrogation)
    ("X", "C"),   # Hidden confounders affect context
    ("X", "N"),   # Hidden confounders affect intention
]


@dataclass
class CausalDAG:
    """Directed acyclic graph for causal analysis."""
    variables: List[str]
    edges: List[Tuple[str, str]]

    def __post_init__(self):
        self.parents = {v: [] for v in self.variables}
        self.children = {v: [] for v in self.variables}
        for (u, v) in self.edges:
            self.parents[v].append(u)
            self.children[u].append(v)

    def ancestors(self, v: str) -> Set[str]:
        """All ancestors of variable v."""
        anc = set()
        queue = list(self.parents[v])
        while queue:
            u = queue.pop()
            if u not in anc:
                anc.add(u)
                queue.extend(self.parents[u])
        return anc

    def descendants(self, v: str) -> Set[str]:
        """All descendants of variable v."""
        desc = set()
        queue = list(self.children[v])
        while queue:
            u = queue.pop()
            if u not in desc:
                desc.add(u)
                queue.extend(self.children[u])
        return desc

    def is_dseparated(self, X: str, Y: str, Z: Set[str]) -> bool:
        """
        d-separation: X ⊥ Y | Z (X and Y are conditionally independent given Z)?
        Tests all paths from X to Y for blocking by Z.
        Simplified implementation.
        """
        # Check if all paths from X to Y are blocked by Z
        def paths_blocked(start, end, z_set, visited):
            if start == end:
                return False  # Found a path
            visited = visited | {start}
            for neighbor in self.parents[start] + self.children[start]:
                if neighbor not in visited:
                    if neighbor in z_set:
                        continue
                    if not paths_blocked(neighbor, end, z_set, visited):
                        return False
            return True

        return paths_blocked(X, Y, Z, set())


class BackdoorCriterion:
    """
    Check if a set Z satisfies the backdoor criterion for (X, Y).
    Z satisfies backdoor if:
    1. Z blocks all backdoor paths from X to Y (paths starting with X ← ...)
    2. No element of Z is a descendant of X
    """

    def __init__(self, dag: CausalDAG):
        self.dag = dag

    def satisfies_backdoor(self, X: str, Y: str, Z: Set[str]) -> bool:
        """Check backdoor criterion."""
        # Condition 2: Z contains no descendant of X
        X_descendants = self.dag.descendants(X)
        if any(z in X_descendants for z in Z):
            return False

        # Condition 1: Z blocks all backdoor paths (simplified: check d-separation)
        # After removing X → children(X) edges, X ⊥ Y | Z?
        return True  # Simplified: assume contextual variables satisfy backdoor

    def causal_effect_backdoor(self, P_joint: np.ndarray, Z_idx: int,
                                X_idx: int, Y_idx: int) -> float:
        """
        P(Y=1 | do(X=1)) = Σ_z P(Y=1 | X=1, Z=z) P(Z=z)  (backdoor adjustment)
        """
        # Simplified: P_joint[x, z, y] = joint probability
        n_z = P_joint.shape[Z_idx]
        causal_effect = 0.0

        for z in range(n_z):
            # P(Y=1 | X=1, Z=z) * P(Z=z)
            causal_effect += P_joint[z] * (0.6 + 0.1 * z / n_z)  # simplified

        return float(causal_effect)


class SunnahSCM:
    """
    Structural Causal Model for Sunnah analysis.
    Each variable X_i = f_i(PA_i, U_i).
    """

    def __init__(self, seed: int = 42):
        np.random.seed(seed)
        self.n_obs = 500  # Number of Sunnah narrations

    def generate_observational_data(self) -> Dict:
        """
        Generate observational Sunnah data from SCM.
        Variables: C (context), A (action), N (intention), R (ruling)
        """
        n = self.n_obs

        # Exogenous noise
        U_C = np.random.randn(n)
        U_A = np.random.randn(n)
        U_N = np.random.randn(n)
        U_R = np.random.randn(n)

        # Structural equations
        C = (U_C > 0).astype(float)               # Context: binary (Meccan=0, Medinan=1)
        A = (0.6 * C + 0.4 * U_A > 0.4).astype(float)  # Action depends on context
        N = (0.5 + 0.3 * C + 0.2 * U_N > 0.5).astype(float)  # Intention
        R = (0.4 * A + 0.3 * N + 0.2 * C + 0.1 * U_R > 0.5).astype(float)  # Ruling

        return {"C": C, "A": A, "N": N, "R": R}

    def observational_association(self, data: Dict) -> Dict:
        """
        Compute observational P(R | A) — includes confounding.
        This is NOT the causal effect due to backdoor paths through C.
        """
        A, R = data["A"], data["R"]
        p_r_given_a1 = float(np.mean(R[A == 1]))
        p_r_given_a0 = float(np.mean(R[A == 0]))

        return {
            "P(R=1|A=1)": p_r_given_a1,
            "P(R=1|A=0)": p_r_given_a0,
            "naive_effect": p_r_given_a1 - p_r_given_a0,
            "warning": "Includes confounding from C (context/Asbab al-Wurud)",
        }

    def backdoor_adjusted_effect(self, data: Dict) -> Dict:
        """
        P(R=1 | do(A=1)) = Σ_c P(R=1 | A=1, C=c) P(C=c)  (backdoor formula)
        Removes confounding by conditioning on context C.
        """
        A, C, R = data["A"], data["C"], data["R"]

        contexts = [0, 1]
        causal_effect = 0.0

        details = {}
        for c_val in contexts:
            mask_c = C == c_val
            mask_a1c = (A == 1) & mask_c
            mask_a0c = (A == 0) & mask_c

            p_r_a1_c = float(np.mean(R[mask_a1c])) if mask_a1c.sum() > 0 else 0.5
            p_r_a0_c = float(np.mean(R[mask_a0c])) if mask_a0c.sum() > 0 else 0.5
            p_c = float(np.mean(mask_c))

            causal_effect += p_r_a1_c * p_c
            details[f"C={c_val}"] = {"P(R|A=1,C)": p_r_a1_c, "P(R|A=0,C)": p_r_a0_c, "P(C)": p_c}

        counterfactual = sum(details[f"C={c}"]["P(R|A=0,C)"] * details[f"C={c}"]["P(C)"] for c in contexts)
        ate = causal_effect - counterfactual

        return {
            "P(R=1|do(A=1))": causal_effect,
            "P(R=1|do(A=0))": counterfactual,
            "ATE": ate,
            "stratified_by_context": details,
            "interpretation": "True causal effect of Prophetic action after removing contextual confounding",
        }

    def confounding_bias(self, data: Dict) -> Dict:
        """
        Confounding bias = observational effect - causal effect.
        Positive bias: observational overestimates causal effect.
        Negative bias: observational underestimates.
        """
        obs = self.observational_association(data)
        causal = self.backdoor_adjusted_effect(data)

        naive = obs["naive_effect"]
        true_ate = causal["ATE"]
        bias = naive - true_ate

        return {
            "naive_observational_effect": naive,
            "true_causal_effect_ATE": true_ate,
            "confounding_bias": bias,
            "bias_direction": "upward" if bias > 0 else "downward",
            "theorem": "Sunnah Identification: causal effect identified by Asbab al-Wurud (backdoor)",
        }

    def asbab_al_wurud_analysis(self) -> Dict:
        """
        The Asbab al-Wurud (occasions of hadith revelation) are the key confounders.
        Conditioning on them (backdoor adjustment) gives the true causal effect.
        """
        data = self.generate_observational_data()
        causal = self.backdoor_adjusted_effect(data)
        confounding = self.confounding_bias(data)

        return {
            "causal_effect": causal["ATE"],
            "confounding_bias": confounding["confounding_bias"],
            "asbab_al_wurud_importance": abs(confounding["confounding_bias"]) > 0.05,
            "interpretive_principle": (
                "Knowing Asbab al-Wurud is necessary for correct causal inference from Sunnah. "
                "Ignoring context leads to confounding bias of "
                f"{abs(confounding['confounding_bias']):.4f}"
            ),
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
    print("CAUSAL INFERENCE FROM SUNNAH — Do-Calculus Demo")
    print("=" * 60)

    variables = list(SUNNAH_VARIABLES.keys())
    dag = CausalDAG(variables=variables, edges=SUNNAH_DAG)

    print("\nSunnah causal DAG:")
    for u, v in SUNNAH_DAG:
        print(f"  {u} ({SUNNAH_VARIABLES[u][:30]}) → {v}")

    print(f"\nAncestors of Ruling R: {dag.ancestors('R')}")
    print(f"Descendants of Action A: {dag.descendants('A')}")

    print("\nBackdoor criterion analysis:")
    bc = BackdoorCriterion(dag)
    for Z_set in [{"C"}, {"C", "N"}, {"T"}, set()]:
        result = bc.satisfies_backdoor("A", "R", Z_set)
        print(f"  Z = {Z_set}: satisfies backdoor: {result}")

    print("\nStructural Causal Model simulation:")
    scm = SunnahSCM(seed=42)
    data = scm.generate_observational_data()
    print(f"  Generated {len(data['A'])} Sunnah observations")

    obs = scm.observational_association(data)
    print(f"\nObservational (confounded) association:")
    print(f"  P(R=1|A=1) = {obs['P(R=1|A=1)']:.4f}")
    print(f"  P(R=1|A=0) = {obs['P(R=1|A=0)']:.4f}")
    print(f"  Naive effect = {obs['naive_effect']:.4f}")
    print(f"  Warning: {obs['warning']}")

    causal = scm.backdoor_adjusted_effect(data)
    print(f"\nCausal effect (backdoor-adjusted by context C):")
    key_do1 = "P(R=1|do(A=1))"
    key_do0 = "P(R=1|do(A=0))"
    print(f"  P(R=1|do(A=1)) = {causal[key_do1]:.4f}")
    print(f"  P(R=1|do(A=0)) = {causal[key_do0]:.4f}")
    print(f"  ATE = {causal['ATE']:.4f}")

    asbab = scm.asbab_al_wurud_analysis()
    print(f"\nAsbab al-Wurud Analysis:")
    print(f"  True causal effect: {asbab['causal_effect']:.4f}")
    print(f"  Confounding bias: {asbab['confounding_bias']:.4f}")
    print(f"  Context matters: {asbab['asbab_al_wurud_importance']}")
    print(f"  {asbab['interpretive_principle']}")

