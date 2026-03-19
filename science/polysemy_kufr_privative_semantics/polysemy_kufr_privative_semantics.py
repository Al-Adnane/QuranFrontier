#!/usr/bin/env python3
"""PolysemyKufrPrivativeSemantics: Privative semantics for Quranic kufr.

Kufr (كفر) in Lisan al-Arab: covering/concealing (ستر), ingratitude/rejection (جحود/إنكار),
refusal (امتناع). The theological sense is privative — negation/absence of iman.
The agricultural sense (farmers covering seeds) is positive — not privative.
"""
from typing import Any, Dict, List, Optional


class PolysemyKufrPrivativeSemantics:
    """Privative semantics model for kufr.

    Islamic source: وَاللَّهُ لَا يَرْضَىٰ لِعِبَادِهِ الْكُفْرَ (الزمر:٧) — لسان العرب: كفر: جحود، ستر، إنكار، امتناع
    """

    model_id = "QSM-737"
    islamic_source = "وَاللَّهُ لَا يَرْضَىٰ لِعِبَادِهِ الْكُفْرَ (الزمر:٧) — لسان العرب: كفر: جحود، ستر، إنكار، امتناع"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    CONTEXT_MAP = {
        "theological": {
            "kufr_sense":      "disbelief",
            "privative_reading": True,
            "semantic_field":  "negation_of_iman",
            "coverage_index":  0.0,  # absence, not physical covering
        },
        "agricultural": {
            "kufr_sense":      "covering_seeds",
            "privative_reading": False,
            "semantic_field":  "physical_covering",
            "coverage_index":  1.0,  # full physical coverage
        },
        "social": {
            "kufr_sense":      "ingratitude",
            "privative_reading": True,   # privation of shukr
            "semantic_field":  "negation_of_shukr",
            "coverage_index":  0.2,
        },
    }

    OBJECT_MODIFIERS = {
        "seeds":    "agricultural",
        "earth":    "agricultural",
        "soil":     "agricultural",
        "farming":  "agricultural",
        "allah":    "theological",
        "god":      "theological",
        "iman":     "theological",
        "faith":    "theological",
        "blessing": "social",
        "favor":    "social",
        "grace":    "social",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Kufr Privative Semantics"
        self.framework = "Privative semantics: absence of iman as logical negation; physical covering as separate positive meaning"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Privative negation: kufr = ¬iman in theological domain",
            "Positive reading: kufr = covering in agricultural domain (not privative)",
            "Coverage index: [0,1] where 1=full physical covering, 0=absence",
            "Semantic field: {negation_of_iman, physical_covering, negation_of_shukr}",
            "Privative test: kufr_theological = iman⁻ (logical complement)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "kufr_sense = CONTEXT_MAP[context].kufr_sense",
            "privative_reading = True iff kufr = negation of positive concept",
            "coverage_index: agricultural=1.0, theological=0.0, social=0.2",
            "semantic_field: negation_of_iman | physical_covering | negation_of_shukr",
            "object detection: seeds/soil → agricultural; allah/iman → theological",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute privative semantic analysis for kufr.

        Parameters
        ----------
        inputs:
            context : str — 'theological', 'agricultural', 'social'.
            object  : str — the object of kufr (for domain override detection).

        Returns
        -------
        dict with keys:
            kufr_sense       : str   — specific meaning.
            privative_reading: bool  — True if kufr is a privative (negation) operation.
            semantic_field   : str   — activated semantic field.
            coverage_index   : float — degree of physical covering [0,1].
        """
        context: str = inputs.get("context", "theological")
        obj: str = inputs.get("object", "").lower()

        # Check if object overrides context
        if obj in self.OBJECT_MODIFIERS:
            context = self.OBJECT_MODIFIERS[obj]

        context_data = self.CONTEXT_MAP.get(context, self.CONTEXT_MAP["theological"])

        return {
            "kufr_sense": context_data["kufr_sense"],
            "privative_reading": context_data["privative_reading"],
            "semantic_field": context_data["semantic_field"],
            "coverage_index": context_data["coverage_index"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: theological → privative_reading=True
        r = self.compute({"context": "theological"})
        checks.append({
            "name": "theological_is_privative",
            "passed": r["privative_reading"] is True,
            "detail": "Theological kufr should be a privative reading (negation of iman)",
        })

        # Check 2: agricultural → privative_reading=False
        r2 = self.compute({"context": "agricultural"})
        checks.append({
            "name": "agricultural_not_privative",
            "passed": r2["privative_reading"] is False,
            "detail": "Agricultural kufr (covering seeds) should not be privative",
        })

        # Check 3: agricultural → coverage_index=1.0
        checks.append({
            "name": "agricultural_full_coverage",
            "passed": r2["coverage_index"] == 1.0,
            "detail": "Agricultural context should have full coverage_index=1.0",
        })

        # Check 4: theological → coverage_index=0.0
        checks.append({
            "name": "theological_zero_coverage",
            "passed": r["coverage_index"] == 0.0,
            "detail": "Theological context should have coverage_index=0.0 (absence)",
        })

        # Check 5: object 'seeds' → agricultural
        r3 = self.compute({"context": "theological", "object": "seeds"})
        checks.append({
            "name": "seeds_object_agricultural",
            "passed": r3["kufr_sense"] == "covering_seeds",
            "detail": "Object 'seeds' should override to agricultural context",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الزمر" in self.islamic_source,
            "detail": "Surah Al-Zumar reference is declared",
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
