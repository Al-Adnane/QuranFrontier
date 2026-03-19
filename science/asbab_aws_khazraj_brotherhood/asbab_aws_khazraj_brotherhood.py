#!/usr/bin/env python3
"""AsbabAwsKhazrajBrotherhood: Group identity coalescence model (QSM-743).

Occasion of Revelation: Al Imran 3:103. A Jewish man revived old enmities
between the Aws and Khazraj tribes, nearly reigniting tribal conflict. The
verse was revealed commanding them to hold fast to the rope of Allah and
remember their brotherhood. Modelled as a set union of previously warring
groups transitioning to a unified identity through divine intervention.
"""
from typing import Any, Dict, List, Optional


class AsbabAwsKhazrajBrotherhood:
    """Group identity coalescence model for Aws-Khazraj tribal unity.

    Islamic source: أسباب نزول آل عمران:١٠٣ — إحياء الضغائن بين الأوس
    والخزرج من قبل يهودي — أسباب النزول للواحدي.
    """

    model_id = "QSM-743"
    islamic_source = (
        "أسباب نزول آل عمران:١٠٣ — إحياء الضغائن بين الأوس والخزرج من قبل يهودي "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Aws Khazraj Brotherhood"
        self.framework = (
            "Group identity coalescence: set union of warring tribes into brotherhood"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Union: U = A ∪ B (set union of tribal memberships)",
            "Brotherhood index: β = 1 - conflict if divine_intervention else conflict",
            "Polarization: Φ = conflict²",
            "Conflict reduction: ΔC = conflict × divine_intervention",
            "Social capital: SC = brotherhood_index × union_size",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "union_size = tribe_a_size + tribe_b_size",
            "conflict_reduction = conflict_level if divine_intervention else 0.0",
            "brotherhood_index = 1 - conflict_level if divine_intervention else conflict_level",
            "polarization = conflict_level ** 2",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute group coalition metrics after potential divine intervention.

        Parameters
        ----------
        inputs:
            tribe_a_size       : int   — size of first tribe (Aws).
            tribe_b_size       : int   — size of second tribe (Khazraj).
            conflict_level     : float — initial conflict level [0, 1].
            divine_intervention: bool  — whether revelation has occurred.

        Returns
        -------
        dict with keys:
            union_size         : int   — combined population.
            conflict_reduction : float — amount of conflict reduced.
            brotherhood_index  : float — degree of brotherhood achieved [0, 1].
            polarization       : float — residual polarization measure.
        """
        tribe_a_size: int = max(0, int(inputs.get("tribe_a_size", 100)))
        tribe_b_size: int = max(0, int(inputs.get("tribe_b_size", 100)))
        conflict_level: float = float(inputs.get("conflict_level", 0.8))
        divine_intervention: bool = bool(inputs.get("divine_intervention", True))

        conflict_level = max(0.0, min(1.0, conflict_level))

        union_size = tribe_a_size + tribe_b_size

        if divine_intervention:
            conflict_reduction = conflict_level
            brotherhood_index = 1.0 - conflict_level
        else:
            conflict_reduction = 0.0
            brotherhood_index = conflict_level  # conflict stays, brotherhood low

        polarization = conflict_level ** 2

        return {
            "union_size": union_size,
            "conflict_reduction": conflict_reduction,
            "brotherhood_index": brotherhood_index,
            "polarization": polarization,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_divine = self.compute({
            "tribe_a_size": 200, "tribe_b_size": 300,
            "conflict_level": 0.8, "divine_intervention": True
        })
        r_no_divine = self.compute({
            "tribe_a_size": 200, "tribe_b_size": 300,
            "conflict_level": 0.8, "divine_intervention": False
        })

        # Check 1: union_size is correct
        checks.append({
            "name": "union_size",
            "passed": r_divine["union_size"] == 500,
            "detail": "Union size equals sum of tribe sizes",
        })

        # Check 2: divine intervention maximises conflict reduction
        checks.append({
            "name": "divine_maximises_conflict_reduction",
            "passed": r_divine["conflict_reduction"] > r_no_divine["conflict_reduction"],
            "detail": "Divine intervention maximises conflict reduction",
        })

        # Check 3: polarization = conflict^2
        checks.append({
            "name": "polarization_formula",
            "passed": abs(r_divine["polarization"] - 0.8 ** 2) < 1e-9,
            "detail": "Polarization equals conflict_level squared",
        })

        # Check 4: brotherhood_index in [0, 1]
        checks.append({
            "name": "brotherhood_range",
            "passed": 0.0 <= r_divine["brotherhood_index"] <= 1.0,
            "detail": "Brotherhood index is in valid range",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'asbab': cc.get_asbab(verse_key)}
            return {'asbab': {}}
        except Exception:
            return {}
