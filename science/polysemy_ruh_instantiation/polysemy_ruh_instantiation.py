#!/usr/bin/env python3
"""PolysemyRuhInstantiation: Typed lambda calculus instantiation for Quranic root ruh.

Ruh (روح) is an abstract type in the Quran with multiple instantiations: Jibreel
(the Faithful Spirit), Rahma (mercy/grace), Wahy (revelation), and Hayat (life).
Using typed lambda calculus, we model ruh as an abstract type that undergoes
specific coercions based on context markers.
"""
from typing import Any, Dict, List, Optional


class PolysemyRuhInstantiation:
    """Typed lambda calculus model for ruh semantic instantiation.

    Islamic source: نَزَلَ بِهِ الرُّوحُ الْأَمِينُ (الشعراء:١٩٣) — لسان العرب: روح: جبريل، النفخة، الرحمة، الوحي، الحياة
    """

    model_id = "QSM-722"
    islamic_source = "نَزَلَ بِهِ الرُّوحُ الْأَمِينُ (الشعراء:١٩٣) — لسان العرب: روح: جبريل، النفخة، الرحمة، الوحي، الحياة"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Marker → (instantiation, type_signature, coercion_path, confidence)
    MARKER_MAP = {
        "amin":        ("Jibreel",  "Angel :: Spirit → Messenger",    ["Spirit", "Trusted", "Angel", "Jibreel"],   1.0),
        "faithful":    ("Jibreel",  "Angel :: Spirit → Messenger",    ["Spirit", "Trusted", "Angel", "Jibreel"],   1.0),
        "mercy":       ("Rahma",    "Grace :: Spirit → Blessing",     ["Spirit", "Divine", "Rahma"],               0.8),
        "grace":       ("Rahma",    "Grace :: Spirit → Blessing",     ["Spirit", "Divine", "Rahma"],               0.8),
        "revelation":  ("Wahy",     "Message :: Spirit → Revelation", ["Spirit", "Divine", "Scripture", "Wahy"],   0.9),
        "quran":       ("Wahy",     "Message :: Spirit → Revelation", ["Spirit", "Divine", "Scripture", "Wahy"],   0.9),
        "life":        ("Hayat",    "Life :: Spirit → Vitality",      ["Spirit", "Breath", "Hayat"],               0.7),
        "breath":      ("Hayat",    "Life :: Spirit → Vitality",      ["Spirit", "Breath", "Hayat"],               0.7),
        "command":     ("Amr",      "Order :: Spirit → Divine Will",  ["Spirit", "Divine", "Amr"],                 0.75),
    }

    DEFAULT_INSTANTIATION = ("Hayat", "Life :: Spirit → Vitality", ["Spirit", "Hayat"], 0.5)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Ruh Instantiation"
        self.framework = "Typed lambda calculus with type coercion; specific instantiation from abstract type"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Abstract type: ρ = RUH :: AbstractSpirit",
            "Type coercion: coerce : RUH → SpecificType given evidence e",
            "Typed lambda: λx:RUH. instantiate(x, markers) : RUH → SpecificType",
            "Specificity score: confidence of coercion given marker evidence",
            "Coercion path: chain of type refinements from abstract to specific",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "instantiate(ruh, markers) = argmax_{t} confidence(t | markers)",
            "confidence(t | markers) = max{conf(m→t) | m ∈ markers ∩ MARKER_MAP}",
            "coercion_path = path from RUH to instantiated type",
            "specificity_score = confidence of dominant instantiation",
            "type_signature = 'TypeName :: Spirit → ConcreteType'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute typed instantiation of ruh from context markers.

        Parameters
        ----------
        inputs:
            context_markers : list[str] — words or concepts present in verse context.
            verse_ref       : str       — Quranic verse reference (for logging).

        Returns
        -------
        dict with keys:
            instantiation    : str   — specific meaning (Jibreel/Rahma/Wahy/Hayat/Amr).
            type_signature   : str   — typed lambda type signature.
            coercion_path    : list  — chain of type refinements.
            specificity_score: float — confidence of this instantiation [0,1].
        """
        context_markers: List[str] = inputs.get("context_markers", [])
        _verse_ref: str = inputs.get("verse_ref", "")

        best_instantiation, best_type, best_path, best_conf = self.DEFAULT_INSTANTIATION

        for marker in context_markers:
            m_lower = marker.lower()
            if m_lower in self.MARKER_MAP:
                inst, typ, path, conf = self.MARKER_MAP[m_lower]
                if conf > best_conf:
                    best_instantiation = inst
                    best_type = typ
                    best_path = path
                    best_conf = conf

        return {
            "instantiation": best_instantiation,
            "type_signature": best_type,
            "coercion_path": best_path,
            "specificity_score": best_conf,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: amin marker → Jibreel
        r = self.compute({"context_markers": ["amin"], "verse_ref": "26:193"})
        checks.append({
            "name": "amin_yields_jibreel",
            "passed": r["instantiation"] == "Jibreel",
            "detail": "Marker 'amin' (faithful/trusted) should resolve ruh to Jibreel",
        })

        # Check 2: specificity=1.0 for amin
        checks.append({
            "name": "amin_max_specificity",
            "passed": r["specificity_score"] == 1.0,
            "detail": "Jibreel instantiation has maximum specificity",
        })

        # Check 3: revelation marker → Wahy
        r2 = self.compute({"context_markers": ["revelation"]})
        checks.append({
            "name": "revelation_yields_wahy",
            "passed": r2["instantiation"] == "Wahy",
            "detail": "Marker 'revelation' should resolve ruh to Wahy",
        })

        # Check 4: coercion path is a list
        checks.append({
            "name": "coercion_path_is_list",
            "passed": isinstance(r["coercion_path"], list) and len(r["coercion_path"]) > 0,
            "detail": "Coercion path must be a non-empty list",
        })

        # Check 5: specificity in [0,1]
        r3 = self.compute({"context_markers": []})
        checks.append({
            "name": "specificity_range",
            "passed": 0.0 <= r3["specificity_score"] <= 1.0,
            "detail": "Specificity score must be in [0,1]",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الشعراء" in self.islamic_source,
            "detail": "Surah Al-Shu'ara reference is declared",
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
