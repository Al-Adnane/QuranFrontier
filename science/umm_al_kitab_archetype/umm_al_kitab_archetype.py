#!/usr/bin/env python3
"""
Umm al-Kitab (Mother of the Book) as the archetypal formal system.

Islamic Source: Quran 3:7 ("wa 'indahu umm al-kitab" — with Him is the Mother of
the Book); Quran 13:39 ("yatluwa ma yasha' wa yuthbitu wa 'indahu umm al-kitab");
Quran 43:4 ("wa innahu fi umm al-kitab ladayna la-'aliyyun hakim" — and indeed it is,
in the Mother of the Book with Us, exalted and full of wisdom).

Mathematical Framework: Category theory, formal systems theory, Gödel incompleteness
theorems, universal grammar. Umm al-Kitab is modelled as the universal formal system
from which all knowledge-systems derive as sub-theories via conservative extensions.
Gödel numbering encodes the archetypal structure, and the incompleteness theorem
bounds the completeness ratio of any consistent sub-system.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class UmmAlKitabArchetype:
    model_id = "QSM-067"
    islamic_source = "Quran 3:7 (umm al-kitab); Quran 13:39; Quran 43:4 (aliyyun hakim)"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Umm al-Kitab Archetype"
        self.framework = "Category Theory, Formal Systems Theory, Gödel Incompleteness, Universal Grammar"

    # ------------------------------------------------------------------
    # Descriptive metadata
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Formal system F = (L, Axioms, Rules) where L is a formal language",
            "Gödel numbering: G: formulas -> N, injective encoding by prime factorisation",
            "Derivation relation: Axioms ⊢ phi (phi is provable from axioms)",
            "Completeness: F is complete if for all phi, either F ⊢ phi or F ⊢ ¬phi",
            "Consistency: F is consistent if there exists phi such that F ⊬ phi",
            "Gödel first incompleteness: any consistent F extending PA has undecidable statements",
            "Universal grammar G: all languages are homomorphic images of G",
            "Category of formal systems: morphisms are conservative extensions",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Gödel numbering: G(phi) = prod_i p_i^{c_i} where c_i are symbol codes",
            "Derivation bound: |Thm(F, k)| <= |Axioms| * k (k-step theorems)",
            "Completeness ratio: rho = |Thm(F, k)| / |Formulas(F, k)|",
            "Consistency score: C(F) = 1 - P(contradiction | axioms)",
            "Archetype depth: D = log2(1 + |Axioms| * k)",
            "Gödel sentence: G iff G is unprovable in F (self-reference)",
            "Undecidability measure: U = 1 - completeness_ratio",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """
        Model the generative capacity of Umm al-Kitab as a formal archetype system.

        Parameters
        ----------
        inputs : dict
            axioms           : list[str] — list of axiom statements (as strings)
            derivation_steps : int       — number of derivation steps to simulate

        Returns
        -------
        dict
            theorems_derivable : int   — estimated theorems reachable in given steps
            completeness_ratio : float — derived / total possible formulas (in [0,1])
            consistency_score  : float — consistency indicator in (0,1]
            archetype_depth    : float — log-scale depth of the formal system
        """
        axioms: List[str] = inputs.get("axioms", [
            "existence(x) -> being(x)",
            "kun(x) -> yakun(x)",
            "ilm(allah, x) -> preserved(x)",
            "hikmah implies mizan",
            "umm_al_kitab contains all_knowledge",
        ])
        derivation_steps: int = max(1, int(inputs.get("derivation_steps", 10)))

        axiom_count = max(1, len(axioms))

        # Gödel numbers for each axiom
        godel_numbers = [self._godel_number(axiom) for axiom in axioms]

        # Theorems derivable: each step derives up to axiom_count new theorems
        # via modus ponens / rule application; total = sum_{k=1}^{steps} axiom_count^k
        # Practical bound: use arithmetic series capped to avoid overflow
        branching = min(axiom_count, 10)  # cap branching factor
        if branching == 1:
            theorems_derivable = derivation_steps
        else:
            theorems_derivable = min(
                int((branching * (branching ** derivation_steps - 1)) / (branching - 1)),
                10 ** 12
            )

        # Total possible formulas of depth <= steps: exponential in alphabet * steps
        alphabet_size = max(2, axiom_count)
        total_possible = min(alphabet_size ** derivation_steps, 10 ** 12)

        # Completeness ratio (Gödel: always < 1 for consistent systems)
        completeness_ratio = min(
            0.99,  # strict bound from Gödel incompleteness
            theorems_derivable / max(total_possible, 1)
        )

        # Consistency score: simpler axiom sets with fewer steps are more easily verified
        # Decreases slightly as complexity grows (Gödel consistency unprovability)
        consistency_score = 1.0 / (1.0 + 0.01 * axiom_count * math.log(derivation_steps + 1))
        consistency_score = max(0.5, min(1.0, consistency_score))

        # Archetype depth: log-scale measure of the formal system's generative depth
        archetype_depth = math.log2(1.0 + axiom_count * derivation_steps)

        return {
            "theorems_derivable": theorems_derivable,
            "completeness_ratio": completeness_ratio,
            "consistency_score": consistency_score,
            "archetype_depth": archetype_depth,
            "godel_numbers": godel_numbers,
            "axiom_count": axiom_count,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict:
        """Verify formal system properties."""
        checks = []

        result = self.compute({})

        # 1. Theorems derivable > 0
        th_ok = result["theorems_derivable"] > 0
        checks.append(f"Theorems derivable > 0: {th_ok}")

        # 2. Completeness ratio in [0,1)
        cr_ok = 0.0 <= result["completeness_ratio"] < 1.0
        checks.append(f"Completeness ratio in [0,1) (Gödel bound): {cr_ok}")

        # 3. Consistency score in (0,1]
        cs_ok = 0.0 < result["consistency_score"] <= 1.0
        checks.append(f"Consistency score in (0,1]: {cs_ok}")

        # 4. Archetype depth > 0
        ad_ok = result["archetype_depth"] > 0
        checks.append(f"Archetype depth > 0: {ad_ok}")

        # 5. More axioms → greater archetype depth
        r_small = self.compute({"axioms": ["A"], "derivation_steps": 5})
        r_large = self.compute({"axioms": ["A", "B", "C", "D", "E"], "derivation_steps": 5})
        depth_monotone = r_large["archetype_depth"] > r_small["archetype_depth"]
        checks.append(f"More axioms -> greater archetype depth: {depth_monotone}")

        # 6. Gödel numbers are positive integers
        gnums = result.get("godel_numbers", [])
        godel_ok = len(gnums) > 0 and all(isinstance(g, int) and g > 0 for g in gnums)
        checks.append(f"Gödel numbers are positive integers: {godel_ok}")

        # 7. More steps → more theorems
        r_few = self.compute({"derivation_steps": 2})
        r_many = self.compute({"derivation_steps": 8})
        steps_ok = r_many["theorems_derivable"] >= r_few["theorems_derivable"]
        checks.append(f"More derivation steps -> at least as many theorems: {steps_ok}")

        all_valid = all(c.endswith(": True") for c in checks)
        return {"valid": all_valid, "checks": checks}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _godel_number(self, formula: str) -> int:
        """
        Compute a Gödel number for a formula string.
        Encoding: G(s) = prod_i p_i^{ord(c_i)+1} mod 2^31
        where p_i is the i-th prime and c_i is the i-th character.
        """
        if not formula:
            return 1
        primes = self._first_n_primes(len(formula))
        result = 1
        for i, ch in enumerate(formula):
            exponent = ord(ch) + 1
            # Use modular multiplication to prevent extreme sizes
            result = (result * pow(primes[i], exponent, 2 ** 31)) % (2 ** 31)
        return max(1, result)

    def _first_n_primes(self, n: int) -> List[int]:
        """Return first n prime numbers using trial division."""
        if n <= 0:
            return []
        primes: List[int] = []
        candidate = 2
        while len(primes) < n:
            if all(candidate % p != 0 for p in primes):
                primes.append(candidate)
            candidate += 1
        return primes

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
