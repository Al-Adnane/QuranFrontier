#!/usr/bin/env python3
"""HalalHaramTypeTheory: Islamic ahkam classification via type theory.

The five-category ahkam system of Islamic jurisprudence — wajib, mandub,
mubah, makruh, haram — is formalised as a type universe. Each action receives
a type judgment Γ ⊢ a : τ, and the halal/haram distinction maps to a
subtyping hierarchy: halal ⊃ {wajib, mandub, mubah}.
"""
from typing import Any, Dict, List, Optional


class HalalHaramTypeTheory:
    """Type-theoretic classification of actions under Islamic jurisprudence."""

    model_id = "QSM-255"
    islamic_source = (
        "Quran 2:173 (forbidden), 5:3 (categories); "
        "Usul al-Fiqh 5-category ahkam system"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    CATEGORIES: List[str] = ["wajib", "mandub", "mubah", "makruh", "haram"]
    CATEGORY_SCORES: Dict[str, float] = {
        "wajib": 1.0,
        "mandub": 0.75,
        "mubah": 0.5,
        "makruh": 0.25,
        "haram": 0.0,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Halal Haram Type Theory"
        self.framework = "Type theory, dependent types, 5-category ahkam classification, judgment Γ ⊢ a:τ"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Type context Γ: a mapping from actions to their ahkam types",
            "Type judgment Γ ⊢ a : τ — action a has ruling type τ under context Γ",
            "5-type universe U = {wajib, mandub, mubah, makruh, haram}",
            "Subtyping: halal ⊃ {wajib, mandub, mubah} — halal is the supertype of permissible rulings",
            "Haram is the bottom type for prohibition — no halal action subtypes haram",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Γ ⊢ a : τ where τ ∈ {wajib, mandub, mubah, makruh, haram}",
            "halal = wajib ∪ mandub ∪ mubah",
            "classification_score = Σ score(τᵢ) / n",
            "type_consistency = 1 if no action in both halal and haram else 0",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify actions by ahkam type and compute consistency scores.

        Parameters
        ----------
        inputs:
            actions      : List[str] — action names to classify.
            category_map : Dict[str, str] — mapping from action to ahkam category.

        Returns
        -------
        dict with keys:
            wajib               : List[str].
            mandub              : List[str].
            mubah               : List[str].
            makruh              : List[str].
            haram               : List[str].
            classification_score: float in [0, 1].
            type_consistency    : float (1.0 or 0.0).
            n_halal             : int.
            n_haram             : int.
        """
        default_actions = ["prayer", "charity", "eating_halal", "music", "alcohol"]
        default_map = {
            "prayer": "wajib",
            "charity": "mandub",
            "eating_halal": "mubah",
            "music": "makruh",
            "alcohol": "haram",
        }

        actions: List[str] = inputs.get("actions", default_actions)
        category_map: Dict[str, str] = inputs.get("category_map", default_map)

        wajib_list: List[str] = []
        mandub_list: List[str] = []
        mubah_list: List[str] = []
        makruh_list: List[str] = []
        haram_list: List[str] = []

        for action in actions:
            cat = category_map.get(action, "mubah")
            if cat == "wajib":
                wajib_list.append(action)
            elif cat == "mandub":
                mandub_list.append(action)
            elif cat == "mubah":
                mubah_list.append(action)
            elif cat == "makruh":
                makruh_list.append(action)
            elif cat == "haram":
                haram_list.append(action)
            else:
                mubah_list.append(action)

        halal_actions = wajib_list + mandub_list + mubah_list
        haram_actions = haram_list

        if actions:
            classification_score = sum(
                self.CATEGORY_SCORES.get(category_map.get(a, "mubah"), 0.5)
                for a in actions
            ) / len(actions)
        else:
            classification_score = 0.0

        # In a consistent type system, no action can be both halal and haram
        halal_set = set(halal_actions)
        haram_set = set(haram_actions)
        type_consistency = 1.0 if halal_set.isdisjoint(haram_set) else 0.0

        return {
            "wajib": wajib_list,
            "mandub": mandub_list,
            "mubah": mubah_list,
            "makruh": makruh_list,
            "haram": haram_list,
            "classification_score": classification_score,
            "type_consistency": type_consistency,
            "n_halal": len(halal_actions),
            "n_haram": len(haram_actions),
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "classification_score_range",
            "passed": 0.0 <= result["classification_score"] <= 1.0,
            "detail": "Classification score is in [0, 1]",
        })
        checks.append({
            "name": "all_categories_present",
            "passed": all(k in result for k in ["wajib", "mandub", "mubah", "makruh", "haram"]),
            "detail": "All 5 ahkam categories are present in output",
        })
        checks.append({
            "name": "default_haram_alcohol",
            "passed": "alcohol" in result["haram"],
            "detail": "Default input correctly classifies alcohol as haram",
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
