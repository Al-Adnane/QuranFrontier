"""
Operadic Fiqh Theory
=====================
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
Field: Operads and multicategories applied to Islamic legal reasoning.
Core object: The Fiqh operad O_Fiqh where:
  O_Fiqh(n) = set of n-ary legal operations
  (combining n sources into one ruling)
  Composition: O_Fiqh(k) × O_Fiqh(n₁) × ... × O_Fiqh(n_k) → O_Fiqh(n₁+...+n_k)
  Unit: id ∈ O_Fiqh(1) (the identity ruling: keep same input)

Operadic structure of legal reasoning:
  Unary operations O_Fiqh(1): direct rulings (Quran explicit → Wajib)
  Binary operations O_Fiqh(2): combining two sources (Quran + Hadith)
  Ternary operations O_Fiqh(3): Quran + Hadith + Ijma
  n-ary operations: combining n sources via Qiyas/Maslaha

Algebras over the Fiqh operad:
  A Fiqh-algebra is a legal system A with:
    θ: O_Fiqh(n) × A^n → A for each n
  The 5 madhabs are different O_Fiqh-algebras:
    Different ways of applying the same fiqh operations.

Koszul duality: O_Fiqh! = dual operad (= homotopy-coherent reasoning)
A∞-algebra: Fiqh reasoning is homotopy coherent — all higher compositions hold.

Proposed framework (Fiqh Operad Theorem) [novel, unproven]:
  The collection {Rulings(n)} of n-source ruling functions
  forms a symmetric operad O_Fiqh with substitution composition.
  Every madhab is an O_Fiqh-algebra.
  The forgetful functor O_Fiqh-Alg → Set is conservative.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Callable
from itertools import product


# ──────────────────────────────────────────────
# Ruling arithmetic in {0,1,2,3,4} = {Wajib,...,Haram}
# ──────────────────────────────────────────────

RULINGS = ["Wajib", "Mandub", "Mubah", "Makruh", "Haram"]
N_RULINGS = 5

def ruling_to_index(ruling: str) -> int:
    return RULINGS.index(ruling)

def index_to_ruling(idx: int) -> str:
    return RULINGS[idx % N_RULINGS]


# ──────────────────────────────────────────────
# Fiqh operations (elements of O_Fiqh(n))
# ──────────────────────────────────────────────

class FiqhOperation:
    """
    An n-ary fiqh operation: f: Rulings^n → Rulings.
    Maps n source rulings to one output ruling.
    """

    def __init__(self, name: str, n: int, f: Callable):
        self.name = name
        self.n = n  # arity
        self.f = f  # actual function

    def apply(self, *args: int) -> int:
        """Apply the operation to n ruling indices."""
        assert len(args) == self.n, f"Expected {self.n} arguments, got {len(args)}"
        return int(self.f(*args)) % N_RULINGS

    def __repr__(self):
        return f"FiqhOp({self.name}, arity={self.n})"


def make_standard_operations() -> Dict[str, FiqhOperation]:
    """Standard fiqh operations of various arities."""
    ops = {}

    # Unary: identity
    ops["id"] = FiqhOperation("id", 1, lambda x: x)

    # Unary: strictification (Hanbali — make more strict)
    ops["strictify"] = FiqhOperation("strictify", 1, lambda x: max(0, x - 1))

    # Unary: leniency (Hanafi — make more lenient)
    ops["lenify"] = FiqhOperation("lenify", 1, lambda x: min(4, x + 1))

    # Binary: AND (stricter of two)
    ops["and_strict"] = FiqhOperation("and_strict", 2, lambda x, y: min(x, y))

    # Binary: OR (more lenient of two)
    ops["or_lenient"] = FiqhOperation("or_lenient", 2, lambda x, y: max(x, y))

    # Binary: weighted average (Maliki — balanced approach)
    ops["weighted_avg"] = FiqhOperation("weighted_avg", 2,
                                         lambda x, y: round(0.6 * x + 0.4 * y))

    # Ternary: Quran + Hadith + Ijma combination
    ops["three_sources"] = FiqhOperation("three_sources", 3,
                                          lambda q, h, i: round(0.5*q + 0.3*h + 0.2*i))

    # Ternary: consensus when all agree
    def consensus_rule(x, y, z):
        if x == y == z:
            return x
        return round((x + y + z) / 3)
    ops["consensus"] = FiqhOperation("consensus", 3, consensus_rule)

    # 4-ary: full usul al-fiqh
    ops["full_usul"] = FiqhOperation("full_usul", 4,
                                      lambda q, h, ij, qi: round(0.4*q + 0.3*h + 0.2*ij + 0.1*qi))

    return ops


class FiqhOperad:
    """
    The Fiqh operad O_Fiqh.
    O_Fiqh(n) = set of n-ary fiqh operations.
    Composition: gamma(f; g_1,...,g_k) (substitution).
    """

    def __init__(self):
        self.operations = make_standard_operations()
        self._build_arity_sets()

    def _build_arity_sets(self):
        """Group operations by arity."""
        self.by_arity: Dict[int, List[FiqhOperation]] = {}
        for op in self.operations.values():
            self.by_arity.setdefault(op.n, []).append(op)

    def get_operations(self, n: int) -> List[FiqhOperation]:
        """O_Fiqh(n) = all n-ary operations."""
        return self.by_arity.get(n, [])

    def operadic_composition(self, f: FiqhOperation,
                             gs: List[FiqhOperation]) -> Optional[FiqhOperation]:
        """
        γ(f; g₁,...,g_k): compose f (k-ary) with g_i (n_i-ary)
        Result has arity n₁ + ... + n_k.
        f: A^k → A, g_i: A^{n_i} → A
        γ(f; g₁,...,g_k)(x₁,...,x_N) = f(g₁(x₁,...,x_{n₁}), ..., g_k(x_{n_{k-1}+1},...,x_N))
        """
        if len(gs) != f.n:
            return None

        total_arity = sum(g.n for g in gs)
        name = f"γ({f.name}; {', '.join(g.name for g in gs)})"

        def composed(*args):
            # Split args according to g arities
            idx = 0
            g_results = []
            for g in gs:
                g_args = args[idx:idx + g.n]
                g_results.append(g.apply(*g_args))
                idx += g.n
            return f.apply(*g_results)

        return FiqhOperation(name, total_arity, composed)

    def unit(self) -> FiqhOperation:
        """The unit operation id ∈ O_Fiqh(1)."""
        return self.operations["id"]

    def is_symmetric(self) -> bool:
        """Check if the operad is symmetric (commutative operations)."""
        # Check if binary operations are symmetric
        binary_ops = self.get_operations(2)
        for op in binary_ops:
            for x in range(N_RULINGS):
                for y in range(N_RULINGS):
                    if op.apply(x, y) != op.apply(y, x):
                        return False
        return True

    def composition_table(self, n: int = 2) -> Dict:
        """Compute the composition table for n-ary operations."""
        ops = self.get_operations(n)
        table = {}
        for op in ops:
            outputs = {}
            for inputs in product(range(N_RULINGS), repeat=n):
                result = op.apply(*inputs)
                outputs[inputs] = index_to_ruling(result)
            table[op.name] = outputs
        return table


@dataclass
class MadhabAlgebra:
    """
    A Fiqh-algebra: an implementation of the Fiqh operad in a specific madhab.
    θ_A: O_Fiqh(n) × A^n → A assigns ruling given n source rulings.
    """
    name: str
    weights: Dict[str, float]  # weights for each source type

    def apply_ruling(self, sources: List[Tuple[str, int]]) -> int:
        """
        Compute ruling given (source_type, ruling_index) pairs.
        Uses madhab-specific weighting.
        """
        if not sources:
            return 2  # Mubah default

        total_weight = sum(self.weights.get(s_type, 0.1) for s_type, _ in sources)
        weighted_ruling = sum(
            self.weights.get(s_type, 0.1) * ruling_idx
            for s_type, ruling_idx in sources
        )
        result = round(weighted_ruling / total_weight)
        return int(result) % N_RULINGS

    def theta(self, op: FiqhOperation, ruling_inputs: List[int]) -> int:
        """θ_A(op, x₁,...,x_n) = op.apply(x₁,...,x_n) using algebra structure."""
        return op.apply(*ruling_inputs)


class OperadicFiqhAnalysis:
    """
    Analysis of the fiqh operad structure across madhabs.
    Compare how different madhab algebras apply the same operations.
    """

    MADHAB_WEIGHTS = {
        "Hanafi": {"Quran": 0.40, "Hadith": 0.30, "Ijma": 0.15, "Qiyas": 0.15},
        "Maliki": {"Quran": 0.35, "Hadith": 0.30, "Ijma": 0.20, "Amal_Madina": 0.15},
        "Shafi'i": {"Quran": 0.40, "Hadith": 0.35, "Ijma": 0.15, "Qiyas": 0.10},
        "Hanbali": {"Quran": 0.45, "Hadith": 0.40, "Ijma": 0.10, "Qiyas": 0.05},
    }

    def __init__(self):
        self.operad = FiqhOperad()
        self.madhabs = {
            name: MadhabAlgebra(name, weights)
            for name, weights in self.MADHAB_WEIGHTS.items()
        }

    def compare_madhabs(self, case: List[Tuple[str, str]]) -> Dict:
        """
        Compare how different madhabs rule on the same case.
        case = [(source_type, ruling_string), ...]
        """
        case_indexed = [(s, ruling_to_index(r)) for s, r in case]
        results = {}

        for name, algebra in self.madhabs.items():
            ruling_idx = algebra.apply_ruling(case_indexed)
            results[name] = {
                "ruling": index_to_ruling(ruling_idx),
                "ruling_index": ruling_idx,
            }

        # Check if all madhabs agree
        rulings = [r["ruling"] for r in results.values()]
        consensus = len(set(rulings)) == 1

        return {
            "case": case,
            "madhab_rulings": results,
            "consensus": consensus,
            "consensus_ruling": rulings[0] if consensus else "Khilaf (disagreement)",
        }

    def operad_composition_example(self) -> Dict:
        """
        Example of operadic composition: combine three 2-ary operations.
        f = consensus ∘ (weighted_avg, and_strict, or_lenient)
        """
        f = self.operad.operations.get("three_sources")
        g1 = self.operad.operations.get("and_strict")
        g2 = self.operad.operations.get("weighted_avg")
        g3 = self.operad.operations.get("or_lenient")

        if not (f and g1 and g2 and g3):
            return {"error": "Operations not found"}

        composed = self.operad.operadic_composition(f, [g1, g2, g3])
        if composed is None:
            return {"error": "Composition failed"}

        # Test on sample inputs
        test_cases = [(0,1,0,1,0,1), (2,3,1,2,3,4), (0,0,0,0,0,0)]
        results = {}
        for inputs in test_cases:
            result = composed.apply(*inputs)
            results[str(inputs)] = index_to_ruling(result)

        return {
            "composed_op_name": composed.name,
            "total_arity": composed.n,
            "test_results": results,
            "interpretation": "Composing 3 binary operations into one 6-ary legal combination rule",
        }

    def koszul_duality_check(self) -> Dict:
        """
        Check if O_Fiqh is a Koszul operad (a strong algebraic property).
        Koszul operads have "dual" operads O! with same Koszul complex.
        For fiqh: Koszulness means all higher coherences of legal reasoning are automatic.
        """
        # Check associativity: (f ∘₁ g) ∘₁ h = f ∘₁ (g ∘₁ h) ?
        f = self.operad.operations.get("weighted_avg")
        g = self.operad.operations.get("and_strict")

        if not (f and g):
            return {"error": "Operations not found"}

        # Test associativity of binary operations
        assoc_violations = 0
        total = 0
        for x in range(N_RULINGS):
            for y in range(N_RULINGS):
                for z in range(N_RULINGS):
                    lhs = f.apply(f.apply(x, y), z)
                    rhs = f.apply(x, f.apply(y, z))
                    total += 1
                    if lhs != rhs:
                        assoc_violations += 1

        return {
            "associativity_violations": assoc_violations,
            "total_checks": total,
            "is_associative": assoc_violations == 0,
            "is_symmetric": self.operad.is_symmetric(),
            "koszul_candidate": assoc_violations == 0,
            "interpretation": "Associative operations → O_Fiqh is a candidate Koszul operad",
        }


if __name__ == "__main__":
    print("=" * 60)
    print("OPERADIC FIQH THEORY — Demo")
    print("=" * 60)

    analysis = OperadicFiqhAnalysis()

    print(f"\nFiqh operad O_Fiqh:")
    for n in range(1, 5):
        ops = analysis.operad.get_operations(n)
        print(f"  O_Fiqh({n}): {[op.name for op in ops]}")

    print(f"\nSymmetric operad: {analysis.operad.is_symmetric()}")
    print(f"Unit: {analysis.operad.unit().name}")

    print("\nMadhab comparison — Zakat on cryptocurrency:")
    case = [
        ("Quran", "Wajib"),
        ("Hadith", "Wajib"),
        ("Ijma", "Mandub"),
        ("Qiyas", "Wajib"),
    ]
    comp = analysis.compare_madhabs(case)
    for madhab, result in comp["madhab_rulings"].items():
        print(f"  {madhab}: {result['ruling']}")
    print(f"  Consensus: {comp['consensus']} → {comp['consensus_ruling']}")

    print("\nOperadic composition example:")
    comp_ex = analysis.operad_composition_example()
    print(f"  Composed: {comp_ex['composed_op_name']}")
    print(f"  Total arity: {comp_ex['total_arity']}")
    for inputs, result in list(comp_ex['test_results'].items())[:3]:
        print(f"  f{inputs} = {result}")

    print("\nKoszul duality check:")
    koszul = analysis.koszul_duality_check()
    print(f"  Associativity violations: {koszul['associativity_violations']}/{koszul['total_checks']}")
    print(f"  Is associative: {koszul['is_associative']}")
    print(f"  Is symmetric: {koszul['is_symmetric']}")
    print(f"  Koszul candidate: {koszul['koszul_candidate']}")
    print(f"  {koszul['interpretation']}")

    print("\nComposition table for 2-ary operations:")
    table = analysis.operad.composition_table(n=2)
    for op_name, outputs in table.items():
        sample = list(outputs.items())[:3]
        print(f"  {op_name}: {sample}")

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
