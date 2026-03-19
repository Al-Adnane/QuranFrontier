#!/usr/bin/env python3
"""AdlIsomorphismJustice: Adl (justice) as isomorphism between rights and duties.

An-Nisa 135 commands believers to stand firmly for justice; Al-Hadid 25 states
that prophets were sent with justice (mizan). Modelled as an isomorphism
f: Rights -> Duties — a structure-preserving bijection. Justice is achieved
when every right maps to a corresponding duty and vice versa, with no surplus
or deficit (kernel = 0). The justice index measures deviation from perfect
bijection.
"""
from typing import Any, Dict, List, Optional


class AdlIsomorphismJustice:
    """Isomorphism model of Quranic adl (justice).

    Islamic source: Quran An-Nisa:135; Al-Hadid:25 (adl as
    structure-preserving bijection between rights and duties).
    """

    model_id = "QSM-669"
    islamic_source = "Quran An-Nisa:135; Al-Hadid:25 (adl as bijective isomorphism: rights <-> duties)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Adl Isomorphism Justice"
        self.framework = "Isomorphism, bijection, kernel, rights-duties balance, structural justice"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Isomorphism: f: Rights -> Duties bijective and structure-preserving",
            "Kernel: ker(f) = {r in Rights : f(r) = 0} = empty (no unmatched rights)",
            "Cokernel: coker(f) = Duties / Im(f) = 0 (no unmatched duties)",
            "Justice measure: J = 1 - |imbalance| / |total claims|",
            "Symmetry: f(r1 + r2) = f(r1) + f(r2)  (linearity of obligations)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f: Rights -> Duties bijective",
            "ker(f) = 0  (no right without duty)",
            "J = 1 - sum|r_i - d_i| / sum(r_i + d_i)",
            "imbalance = sum_i |rights_i - duties_i|",
            "justice_index = 1 - imbalance / total_claims",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute justice isomorphism metrics.

        Parameters
        ----------
        inputs:
            rights : List[float] — magnitudes of rights claims.
            duties : List[float] — magnitudes of corresponding duties.
                     If lengths differ, shorter list is zero-padded.

        Returns
        -------
        dict with keys:
            justice_index   : J in [0,1]; 1 = perfect isomorphism.
            imbalance       : total absolute mismatch.
            total_claims    : sum of rights + duties.
            is_isomorphism  : True iff justice_index == 1.
            kernel_size     : number of rights with no corresponding duty.
        """
        rights: List[float] = [float(x) for x in inputs.get("rights", [1.0, 0.8, 0.9])]
        duties: List[float] = [float(x) for x in inputs.get("duties", [1.0, 0.8, 0.9])]

        n = max(len(rights), len(duties))
        rights = rights + [0.0] * (n - len(rights))
        duties = duties + [0.0] * (n - len(duties))

        imbalance = sum(abs(rights[i] - duties[i]) for i in range(n))
        total_claims = sum(rights) + sum(duties)
        if total_claims <= 0:
            total_claims = 1.0

        justice_index = max(0.0, 1.0 - imbalance / total_claims)
        kernel_size = sum(1 for i in range(n) if rights[i] > 0 and duties[i] == 0)
        is_isomorphism = imbalance < 1e-9

        return {
            "justice_index": justice_index,
            "imbalance": imbalance,
            "total_claims": total_claims,
            "is_isomorphism": is_isomorphism,
            "kernel_size": kernel_size,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: equal rights and duties -> perfect isomorphism
        r = self.compute({"rights": [1.0, 0.8, 0.9], "duties": [1.0, 0.8, 0.9]})
        checks.append({
            "name": "equal_claims_perfect_justice",
            "passed": r["is_isomorphism"] is True and abs(r["justice_index"] - 1.0) < 1e-9,
            "detail": "Equal rights and duties yield perfect justice isomorphism",
        })

        # Check 2: mismatch -> J < 1
        r2 = self.compute({"rights": [1.0, 1.0], "duties": [0.5, 0.5]})
        checks.append({
            "name": "mismatch_reduces_justice",
            "passed": r2["justice_index"] < 1.0,
            "detail": "Rights-duties mismatch reduces justice index",
        })

        # Check 3: J in [0,1]
        checks.append({
            "name": "justice_index_range",
            "passed": 0.0 <= r2["justice_index"] <= 1.0,
            "detail": "Justice index in [0,1]",
        })

        # Check 4: islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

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
