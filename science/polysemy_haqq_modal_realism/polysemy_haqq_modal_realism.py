#!/usr/bin/env python3
"""PolysemyHaqqModalRealism: Modal realism disambiguation for Quranic haqq.

Haqq (حق) in Lisan al-Arab: fixedness/necessity (الثبوت), obligation (الواجب),
justice (العدل), truth/correct (الصحيح), Islam (الإسلام). Modal realism interprets
haqq as truth across all possible worlds (existential), or as deontic necessity
(obligation), or as legal right/due.
"""
from typing import Any, Dict, List, Optional


class PolysemyHaqqModalRealism:
    """Modal realism model for haqq with cross-world truth analysis.

    Islamic source: وَقُلْ جَاءَ الْحَقُّ وَزَهَقَ الْبَاطِلُ (الإسراء:٨١) — لسان العرب: حق: الثبوت، الواجب، العدل، الصحيح، الإسلام
    """

    model_id = "QSM-736"
    islamic_source = "وَقُلْ جَاءَ الْحَقُّ وَزَهَقَ الْبَاطِلُ (الإسراء:٨١) — لسان العرب: حق: الثبوت، الواجب، العدل، الصحيح، الإسلام"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    CONTEXT_MAP = {
        "existential":  {
            "haqq_sense":     "ontological_reality",
            "truth_type":     "necessary_truth",
            "modal_operator": "NECES",
            "stability_score": 1.0,
        },
        "deontic":      {
            "haqq_sense":     "obligation_duty",
            "truth_type":     "deontic_necessity",
            "modal_operator": "OBL",
            "stability_score": 0.85,
        },
        "legal":        {
            "haqq_sense":     "right_due",
            "truth_type":     "normative_claim",
            "modal_operator": "PERM",
            "stability_score": 0.8,
        },
        "theological":  {
            "haqq_sense":     "divine_truth_islam",
            "truth_type":     "absolute_truth",
            "modal_operator": "NECES",
            "stability_score": 1.0,
        },
    }

    POLARITY_MODIFIER = {
        "affirm":  1.0,
        "negate":  0.0,  # baatil = void
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Haqq Modal Realism"
        self.framework = "Modal realism: truth as correspondence across possible worlds; deontic reading as obligation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Modal realism: haqq = proposition true in all accessible worlds W",
            "Kripke semantics: ⟨W, R, V⟩ — worlds, accessibility, valuation",
            "Necessary truth: □p iff p is true in all w ∈ W",
            "Deontic modality: OBL(p) — p is obligatory",
            "Stability score: proportion of worlds where haqq obtains",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "haqq_sense = CONTEXT_MAP[context].haqq_sense",
            "modal_operator: NECES/OBL/PERM by context",
            "stability_score: existential/theological=1.0, deontic=0.85, legal=0.8",
            "polarity negate → stability_score=0.0 (baatil/void)",
            "truth_type: necessary_truth | deontic_necessity | normative_claim | absolute_truth",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute modal semantic analysis for haqq.

        Parameters
        ----------
        inputs:
            context  : str — 'existential', 'deontic', 'legal', 'theological'.
            polarity : str — 'affirm' (haqq present) or 'negate' (baatil = opposite).

        Returns
        -------
        dict with keys:
            haqq_sense     : str   — specific meaning.
            truth_type     : str   — modal type of truth.
            modal_operator : str   — modal logic operator.
            stability_score: float — truth-stability across possible worlds [0,1].
        """
        context: str = inputs.get("context", "existential")
        polarity: str = inputs.get("polarity", "affirm")

        context_data = self.CONTEXT_MAP.get(context, self.CONTEXT_MAP["existential"])
        polarity_mod = self.POLARITY_MODIFIER.get(polarity, 1.0)

        stability_score = context_data["stability_score"] * polarity_mod

        return {
            "haqq_sense": context_data["haqq_sense"],
            "truth_type": context_data["truth_type"],
            "modal_operator": context_data["modal_operator"],
            "stability_score": stability_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: existential+affirm → stability_score=1.0
        r = self.compute({"context": "existential", "polarity": "affirm"})
        checks.append({
            "name": "existential_stability_one",
            "passed": r["stability_score"] == 1.0,
            "detail": "Existential affirm should yield stability_score=1.0",
        })

        # Check 2: any+negate → stability_score=0.0
        r2 = self.compute({"context": "existential", "polarity": "negate"})
        checks.append({
            "name": "negate_stability_zero",
            "passed": r2["stability_score"] == 0.0,
            "detail": "Negation (baatil) should yield stability_score=0.0",
        })

        # Check 3: deontic → OBL operator
        r3 = self.compute({"context": "deontic", "polarity": "affirm"})
        checks.append({
            "name": "deontic_obl_operator",
            "passed": r3["modal_operator"] == "OBL",
            "detail": "Deontic context should yield OBL modal operator",
        })

        # Check 4: stability_score in [0,1]
        checks.append({
            "name": "stability_range",
            "passed": all(
                0.0 <= self.compute({"context": c, "polarity": "affirm"})["stability_score"] <= 1.0
                for c in self.CONTEXT_MAP
            ),
            "detail": "Stability scores must be in [0,1]",
        })

        # Check 5: theological and existential both have NECES operator
        r4 = self.compute({"context": "theological", "polarity": "affirm"})
        checks.append({
            "name": "theological_neces",
            "passed": r4["modal_operator"] == "NECES",
            "detail": "Theological context should yield NECES modal operator",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإسراء" in self.islamic_source,
            "detail": "Surah Al-Isra reference is declared",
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
            src = getattr(self, 'islamic_source', '')
            root = getattr(self, 'root_trilateral', getattr(self, 'root_code', ''))
            results = cc.search_arabic(root) if root else cc.search_arabic(src[:10])
            return {'search_results': results, 'root': root}
        except Exception:
            return {}
