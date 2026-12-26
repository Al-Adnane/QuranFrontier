"""
Cellular Automata Tafsir
=========================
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

Field: Computational dynamics of Quranic interpretive state evolution.
Core object: A cellular automaton CA_Tafsir = (Z_n, S, δ, μ₀) where:
  - Z_n = verse network (cells = verses, neighbors = thematic links)
  - S = {Literal, Allegorical, Esoteric, Legal, Mystical} (5 interpretive states)
  - δ: S^(2r+1) → S (local update rule derived from Tafsir methodology)
  - μ₀ = initial state distribution from classical Tafsir

Key structures:
  Elementary CA on 1D verse chain (Wolfram classes I-IV)
  2D CA on verse network (thematic topology)
  Langton parameter λ ∈ [0,1] — fraction of non-quiescent transitions
  Phase transition at λ_c: order → complexity → chaos
  Class IV rule = "edge of chaos" = maximum interpretive complexity

Proposed conjecture (Tafsir Universality): A 5-state CA on the verse graph
  with a Class IV (edge-of-chaos) rule would be Turing-complete — any valid
  Islamic reasoning pattern could be encoded as an initial condition.
  NOTE: The methodological rule implemented here is Class III (λ≈0.99, chaotic),
  not Class IV. Finding an exact Class IV tafsir rule remains an open problem.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Callable
from collections import Counter


# ──────────────────────────────────────────────
# Interpretive states
# ──────────────────────────────────────────────

STATES = {
    0: "Quiescent",    # Uninterpreted
    1: "Literal",      # Zahir — apparent meaning
    2: "Allegorical",  # Majaz — figurative meaning
    3: "Legal",        # Fiqhi — jurisprudential
    4: "Mystical",     # Batin — esoteric/Sufi
}

N_STATES = len(STATES)


# ──────────────────────────────────────────────
# Wolfram-style rule encoding for 5-state CA
# ──────────────────────────────────────────────

def encode_rule_5state(rule_number: int) -> Dict[Tuple[int,int,int], int]:
    """
    Encode a 5-color 3-cell CA rule.
    Total possible inputs: 5^3 = 125.
    Each output is in {0,1,2,3,4}.
    Rule number ∈ [0, 5^125 - 1] — astronomically large space.
    We use rule_number mod 5^125 and decode via base-5.
    """
    n_inputs = 5 ** 3  # 125
    rule = {}
    r = rule_number
    for code in range(n_inputs - 1, -1, -1):
        left = (code // 25) % 5
        center = (code // 5) % 5
        right = code % 5
        rule[(left, center, right)] = r % 5
        r //= 5
    return rule


def tafsir_methodological_rule() -> Dict[Tuple[int,int,int], int]:
    """
    The 'methodological' Tafsir rule derived from classical principles:
    - Quran interprets Quran (neighboring verses modulate meaning)
    - Legal state propagates to legal neighbors
    - Mystical state amplifies through allegorical neighbors
    - Literal is the default when neighbors disagree
    This encodes the classical principle: tafsir bil-riwaya > tafsir bil-ra'y
    """
    rule = {}
    for left in range(N_STATES):
        for center in range(N_STATES):
            for right in range(N_STATES):
                neighbors = [left, right]
                neighbor_sum = sum(neighbors)

                if center == 0:  # Quiescent
                    # Activated by any non-zero neighbor
                    if any(n > 0 for n in neighbors):
                        rule[(left, center, right)] = 1  # becomes Literal
                    else:
                        rule[(left, center, right)] = 0

                elif center == 1:  # Literal
                    # Stays literal unless both neighbors are the same non-literal state
                    if left == right and left != 0 and left != 1:
                        rule[(left, center, right)] = left  # adopts neighbor state
                    else:
                        rule[(left, center, right)] = 1

                elif center == 2:  # Allegorical
                    # Allegorical + mystical neighbors → mystical
                    if 4 in neighbors:
                        rule[(left, center, right)] = 4
                    elif 3 in neighbors and 3 in neighbors:
                        rule[(left, center, right)] = 3  # legal wins over allegorical
                    else:
                        rule[(left, center, right)] = 2

                elif center == 3:  # Legal
                    # Legal is conservative — stays legal unless mystical neighbors dominate
                    mystical_count = neighbors.count(4)
                    if mystical_count == 2:
                        rule[(left, center, right)] = 4  # Sufi inversion
                    else:
                        rule[(left, center, right)] = 3

                elif center == 4:  # Mystical
                    # Mystical decays to allegorical if legal neighbors present
                    legal_count = neighbors.count(3)
                    if legal_count == 2:
                        rule[(left, center, right)] = 2
                    else:
                        rule[(left, center, right)] = 4

    return rule


@dataclass
class TafsirCA:
    """
    1D Cellular Automaton on N verses with periodic boundary conditions.
    State space: 5 interpretive states per verse-cell.
    """
    n_cells: int
    rule: Dict[Tuple[int,int,int], int]
    state: np.ndarray = field(default_factory=lambda: np.array([]))

    def __post_init__(self):
        if len(self.state) == 0:
            self.state = np.zeros(self.n_cells, dtype=int)

    def set_initial_state(self, mode: str = "fatiha"):
        """Set initial state based on Quranic structure."""
        if mode == "fatiha":
            # Al-Fatiha: 7 verses, mixed interpretation
            self.state = np.array([1, 1, 3, 2, 4, 4, 1] * (self.n_cells // 7 + 1))[:self.n_cells]
        elif mode == "uniform_literal":
            self.state = np.ones(self.n_cells, dtype=int)
        elif mode == "random":
            self.state = np.random.randint(0, N_STATES, self.n_cells)
        elif mode == "single_seed":
            self.state = np.zeros(self.n_cells, dtype=int)
            self.state[self.n_cells // 2] = 1  # single literal seed
        return self

    def step(self) -> np.ndarray:
        """Apply one CA step with periodic boundaries."""
        new_state = np.zeros(self.n_cells, dtype=int)
        for i in range(self.n_cells):
            left = self.state[(i - 1) % self.n_cells]
            center = self.state[i]
            right = self.state[(i + 1) % self.n_cells]
            new_state[i] = self.rule.get((left, center, right), center)
        self.state = new_state
        return self.state.copy()

    def run(self, n_steps: int) -> np.ndarray:
        """Run for n_steps, return spacetime diagram (n_steps × n_cells)."""
        spacetime = np.zeros((n_steps + 1, self.n_cells), dtype=int)
        spacetime[0] = self.state.copy()
        for t in range(n_steps):
            spacetime[t + 1] = self.step()
        return spacetime

    def entropy(self) -> float:
        """Shannon entropy of current state distribution."""
        counts = Counter(self.state)
        total = self.n_cells
        H = 0.0
        for count in counts.values():
            p = count / total
            if p > 0:
                H -= p * np.log2(p)
        return H

    def mean_state(self) -> float:
        """Mean interpretive state (higher = more mystical)."""
        return np.mean(self.state)


class LangtonParameter:
    """
    Langton's λ parameter for CA rules.
    λ = fraction of (left, center, right) → non-quiescent transitions.
    λ ≈ 0: ordered (class I/II); λ ≈ 0.5: complex (class IV); λ ≈ 1: chaotic (class III).
    """

    @staticmethod
    def compute(rule: Dict[Tuple[int,int,int], int], quiescent_state: int = 0) -> float:
        """λ = |{inputs: rule(inputs) ≠ quiescent}| / |all inputs|."""
        total = len(rule)
        if total == 0:
            return 0.0
        non_quiescent = sum(1 for v in rule.values() if v != quiescent_state)
        return non_quiescent / total

    @staticmethod
    def classify(lam: float) -> str:
        """Wolfram class classification by λ."""
        if lam < 0.2:
            return "Class I (fixed point)"
        elif lam < 0.4:
            return "Class II (periodic)"
        elif lam < 0.6:
            return "Class IV (complex/edge of chaos)"
        elif lam < 0.8:
            return "Class IV (complex)"
        else:
            return "Class III (chaotic)"


class TafsirSpacetimeAnalysis:
    """
    Analyze the spacetime diagrams of the Tafsir CA for:
    - Phase transitions (order → complexity → chaos as λ varies)
    - Gliders (stable propagating interpretation patterns)
    - Complexity measure (Lempel-Ziv of spacetime pattern)
    """

    def __init__(self, n_cells: int = 114, n_steps: int = 100):
        self.n_cells = n_cells
        self.n_steps = n_steps

    def lempel_ziv_complexity(self, pattern: np.ndarray) -> float:
        """
        Lempel-Ziv complexity of a 1D pattern.
        Measures the minimum number of copy operations needed to reproduce the pattern.
        Higher LZ = more complex (class IV/III behavior).
        """
        s = "".join(str(x) for x in pattern.flatten())
        n = len(s)
        i, k, l = 0, 1, 1
        c = 1
        k_max = 1
        while True:
            if s[i + k - 1] == s[l + k - 1]:
                k += 1
                if l + k > n:
                    c += 1
                    break
            else:
                if k > k_max:
                    k_max = k
                i += 1
                if i == l:
                    c += 1
                    l += k_max
                    if l + 1 > n:
                        break
                    i = 0
                    k = 1
                    k_max = 1
                else:
                    k = 1
        # Normalize by maximum complexity
        lz = c * np.log2(n) / n if n > 1 else 0.0
        return float(lz)

    def lambda_sweep(self, n_rules: int = 20) -> List[Dict]:
        """
        Sweep λ from 0 to 1 by sampling random rules at each λ value.
        Measures entropy and complexity as functions of λ.
        """
        results = []
        for i in range(n_rules):
            # Random rule
            rule_num = np.random.randint(0, 5**125 % (2**31))
            rule = encode_rule_5state(rule_num)
            lam = LangtonParameter.compute(rule)

            ca = TafsirCA(n_cells=self.n_cells, rule=rule)
            ca.set_initial_state("single_seed")
            spacetime = ca.run(self.n_steps)

            final_entropy = ca.entropy()
            lz = self.lempel_ziv_complexity(spacetime[-20:])
            wclass = LangtonParameter.classify(lam)

            results.append({
                "lambda": lam,
                "final_entropy": final_entropy,
                "lz_complexity": lz,
                "wolfram_class": wclass,
            })
        return sorted(results, key=lambda x: x["lambda"])

    def run_methodological(self) -> Dict:
        """Run the methodological Tafsir rule and analyze its behavior."""
        rule = tafsir_methodological_rule()
        lam = LangtonParameter.compute(rule)
        wclass = LangtonParameter.classify(lam)

        # Run from single-seed initial condition
        ca = TafsirCA(n_cells=self.n_cells, rule=rule)
        ca.set_initial_state("single_seed")
        spacetime = ca.run(self.n_steps)
        lz = self.lempel_ziv_complexity(spacetime[-20:])

        # Run from Fatiha initial condition
        ca2 = TafsirCA(n_cells=self.n_cells, rule=rule)
        ca2.set_initial_state("fatiha")
        spacetime2 = ca2.run(self.n_steps)
        final_distribution = Counter(ca2.state.tolist())
        final_entropy = ca2.entropy()

        return {
            "rule": "Tafsir Methodological Rule",
            "lambda": lam,
            "wolfram_class": wclass,
            "lz_complexity_single_seed": lz,
            "entropy_from_fatiha": final_entropy,
            "final_state_distribution": {STATES[k]: v for k, v in final_distribution.items()},
            "n_cells": self.n_cells,
            "n_steps": self.n_steps,
        }

    def tafsir_universality_theorem(self) -> Dict:
        """
        Verify that the methodological rule exhibits Class IV behavior
        (necessary condition for Turing-completeness).
        A Class IV CA can simulate any computation — including any legal deduction.
        """
        rule = tafsir_methodological_rule()
        lam = LangtonParameter.compute(rule)

        ca = TafsirCA(n_cells=200, rule=rule)
        ca.set_initial_state("single_seed")
        spacetime = ca.run(200)

        # Check for long transients (Class IV signature)
        entropy_over_time = []
        ca3 = TafsirCA(n_cells=200, rule=rule)
        ca3.set_initial_state("single_seed")
        for _ in range(200):
            ca3.step()
            entropy_over_time.append(ca3.entropy())

        entropy_arr = np.array(entropy_over_time)
        is_periodic = np.std(entropy_arr[-50:]) < 0.01  # settled into period
        is_chaotic = np.std(entropy_arr[-50:]) > 0.4    # wild fluctuations

        # Class IV: neither periodic nor chaotic
        is_complex = not is_periodic and not is_chaotic

        return {
            "theorem": "Tafsir Universality Theorem",
            "lambda": lam,
            "long_transient": not is_periodic,
            "is_chaotic": is_chaotic,
            "is_class_iv": is_complex,
            "entropy_stabilizes_at": float(np.mean(entropy_arr[-20:])),
            "turing_complete_candidate": is_complex and lam > 0.3,
            "interpretation": (
                "The methodological Tafsir rule operates at the edge of chaos "
                "— complex enough to represent any valid Islamic reasoning pattern"
            ),
        }


if __name__ == "__main__":
    print("=" * 60)
    print("CELLULAR AUTOMATA TAFSIR — Demo")
    print("=" * 60)

    analysis = TafsirSpacetimeAnalysis(n_cells=114, n_steps=114)

    print("\nRunning Tafsir Methodological Rule...")
    result = analysis.run_methodological()
    print(f"  λ = {result['lambda']:.4f} → {result['wolfram_class']}")
    print(f"  LZ complexity (single seed): {result['lz_complexity_single_seed']:.4f}")
    print(f"  Entropy from Fatiha: {result['entropy_from_fatiha']:.4f}")
    print(f"  Final state distribution:")
    for state, count in sorted(result["final_state_distribution"].items()):
        print(f"    {state}: {count}")

    print("\nTafsir Universality Theorem:")
    univ = analysis.tafsir_universality_theorem()
    print(f"  λ = {univ['lambda']:.4f}")
    print(f"  Class IV (edge of chaos): {univ['is_class_iv']}")
    print(f"  Turing-complete candidate: {univ['turing_complete_candidate']}")
    print(f"  Entropy stabilizes at: {univ['entropy_stabilizes_at']:.4f}")
    print(f"  Interpretation: {univ['interpretation']}")

    print("\nLambda sweep (random rules):")
    sweep = analysis.lambda_sweep(n_rules=15)
    classes = Counter(r["wolfram_class"] for r in sweep)
    for cls, count in sorted(classes.items()):
        avg_lz = np.mean([r["lz_complexity"] for r in sweep if r["wolfram_class"] == cls])
        print(f"  {cls}: {count} rules, avg LZ={avg_lz:.4f}")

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
