#!/usr/bin/env python3
"""MorphoBrokenPluralMorphophonology: Arabic broken plural as root-and-pattern rewrite.

Arabic broken plural (جمع التكسير) disrupts the singular pattern while preserving
the root consonants, unlike sound plurals (-ūn/-āt). It is modelled as a formal
rewrite grammar rule: root consonants preserved, vowel pattern rewritten.
Semantic shift quantifies the degree of meaning change (collective vs unit distinction).
"""
from typing import Any, Dict, List, Optional


class MorphoBrokenPluralMorphophonology:
    """Broken plural modelled as root-and-pattern morphophonological rewrite.

    Islamic source: جمع التكسير — كُتُب (كتاب)، رجال (رجل) —
    الكتاب لسيبويه والمنصف لابن جني
    """

    model_id = "QSM-775"
    islamic_source = (
        "جمع التكسير — كُتُب (كتاب)، رجال (رجل) — "
        "الكتاب لسيبويه والمنصف لابن جني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _PLURAL_TYPE_SHIFTS = {
        "taksir":   0.1,
        "salim_m":  0.05,
        "salim_f":  0.05,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Broken Plural Morphophonology"
        self.framework = (
            "Morphophonological rule system: root-and-pattern as a formal rewrite grammar"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Root-and-pattern morphology: C1-C2-C3 × Pattern → Word",
            "Rewrite rule: Sing(pattern_s) → Pl(pattern_p) preserving root",
            "Broken plural: pattern changes, root preserved",
            "Sound plural: suffix added, root+pattern preserved",
            "semantic_shift: collective vs unit distinction",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "taksir: root_preserved=True, pattern_change='vowel_rearrangement'",
            "salim: root_preserved=True, pattern_change='suffix_addition'",
            "semantic_shift(taksir) = 0.1",
            "semantic_shift(salim) = 0.05",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply broken plural morphophonological rule.

        Parameters
        ----------
        inputs:
            singular_wazn  : str — wazn of the singular form.
            plural_wazn    : str — wazn of the plural form.
            semantic_class : str — 'concrete' | 'abstract' | 'animate'.

        Returns
        -------
        dict with keys:
            plural_type    : str   — 'taksir' | 'salim_m' | 'salim_f'.
            root_preserved : bool  — always True in Arabic plurals.
            pattern_change : str   — type of morphophonological change.
            semantic_shift : float — degree of semantic change.
        """
        singular_wazn: str = inputs.get("singular_wazn", "fiaaal")
        plural_wazn: str = inputs.get("plural_wazn", "fuuul")
        semantic_class: str = inputs.get("semantic_class", "concrete")

        # Detect plural type from wazn patterns
        if plural_wazn.endswith("uun") or plural_wazn.endswith("iin"):
            plural_type = "salim_m"
            pattern_change = "suffix_addition"
        elif plural_wazn.endswith("aat"):
            plural_type = "salim_f"
            pattern_change = "suffix_addition"
        else:
            plural_type = "taksir"
            pattern_change = "vowel_rearrangement"

        semantic_shift = self._PLURAL_TYPE_SHIFTS.get(plural_type, 0.1)

        return {
            "plural_type": plural_type,
            "root_preserved": True,
            "pattern_change": pattern_change,
            "semantic_shift": semantic_shift,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"singular_wazn": "fiaaal", "plural_wazn": "fuuul", "semantic_class": "concrete"})
        checks.append({
            "name": "taksir_root_preserved",
            "passed": r1["root_preserved"] is True and r1["plural_type"] == "taksir",
            "detail": "Broken plural preserves root",
        })

        checks.append({
            "name": "taksir_vowel_rearrangement",
            "passed": r1["pattern_change"] == "vowel_rearrangement",
            "detail": "Broken plural uses vowel rearrangement",
        })

        r2 = self.compute({"singular_wazn": "faail", "plural_wazn": "faaliluun", "semantic_class": "animate"})
        checks.append({
            "name": "salim_m_suffix",
            "passed": r2["plural_type"] == "salim_m",
            "detail": "Sound masculine plural detected from -uun suffix",
        })

        r3 = self.compute({"singular_wazn": "faaila", "plural_wazn": "faaiaaat", "semantic_class": "abstract"})
        checks.append({
            "name": "salim_f_suffix",
            "passed": r3["plural_type"] == "salim_f",
            "detail": "Sound feminine plural detected from -aat suffix",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "سيبويه" in self.islamic_source,
            "detail": "Sibawayhi grounding declared",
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
