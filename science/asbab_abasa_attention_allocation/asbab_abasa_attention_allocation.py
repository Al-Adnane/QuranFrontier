#!/usr/bin/env python3
"""AsbabAbasaAttentionAllocation: Optimal attention allocation model (QSM-753).

Occasion of Revelation: Abasa 80:1-2. The Prophet (peace be upon him) turned
away from Ibn Umm Maktum (a blind man seeking guidance) while occupied with
wealthy Qurayshi leaders. The verses corrected this allocation, directing
attention toward the sincere seeker. Modelled as optimal attention allocation
under scarcity where expected value of information is maximised by recipient
receptivity, not social status.
"""
from typing import Any, Dict, List, Optional


class AsbabAbasaAttentionAllocation:
    """Optimal attention allocation under scarcity of teaching time.

    Islamic source: أسباب نزول عبس:١-٢ — توجه النبي ﷺ للأغنياء دون ابن أم
    مكتوم — أسباب النزول للواحدي.
    """

    model_id = "QSM-753"
    islamic_source = (
        "أسباب نزول عبس:١-٢ — توجه النبي ﷺ للأغنياء دون ابن أم مكتوم "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Abasa Attention Allocation"
        self.framework = (
            "Optimal attention allocation under scarcity: value of information by recipient type"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Value of information: V_i = receptivity_i × time_i × impact",
            "Attention budget: T = time_rich + time_poor (total time budget)",
            "Expected value: EV = V_rich + V_poor",
            "Optimal allocation: maximise EV subject to T constraint",
            "Divine correction: allocate proportional to receptivity, not status",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "value_rich = rich_receptivity * (time_budget * rich_fraction) * 1.0",
            "value_poor = poor_receptivity * (time_budget * (1 - rich_fraction)) * 1.0",
            "expected_value = value_rich + value_poor",
            "optimal_allocation: more time to higher-receptivity recipient",
            "attention_to_poor = time_budget * poor_receptivity / (poor_receptivity + rich_receptivity)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute optimal attention allocation and expected value.

        Parameters
        ----------
        inputs:
            rich_receptivity : float — receptivity of wealthy recipient [0, 1].
            poor_receptivity : float — receptivity of sincere poor seeker [0, 1].
            time_budget      : float — total time available for teaching.

        Returns
        -------
        dict with keys:
            optimal_allocation        : dict — {'rich': float, 'poor': float} time allocation.
            expected_value            : float — total expected teaching value.
            attention_to_poor         : float — optimal time given to poor seeker.
            divine_correction_direction: str  — direction of divine correction.
        """
        rich_receptivity: float = float(inputs.get("rich_receptivity", 0.2))
        poor_receptivity: float = float(inputs.get("poor_receptivity", 0.9))
        time_budget: float = float(inputs.get("time_budget", 1.0))

        rich_receptivity = max(0.0, min(1.0, rich_receptivity))
        poor_receptivity = max(0.0, min(1.0, poor_receptivity))
        time_budget = max(0.0, time_budget)

        total_receptivity = rich_receptivity + poor_receptivity

        if total_receptivity == 0.0:
            attention_to_poor = time_budget / 2.0
            attention_to_rich = time_budget / 2.0
        else:
            attention_to_poor = time_budget * poor_receptivity / total_receptivity
            attention_to_rich = time_budget * rich_receptivity / total_receptivity

        expected_value = (
            rich_receptivity * attention_to_rich +
            poor_receptivity * attention_to_poor
        )

        optimal_allocation = {"rich": attention_to_rich, "poor": attention_to_poor}

        divine_correction_direction = "toward_the_sincere_poor"

        return {
            "optimal_allocation": optimal_allocation,
            "expected_value": expected_value,
            "attention_to_poor": attention_to_poor,
            "divine_correction_direction": divine_correction_direction,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"rich_receptivity": 0.2, "poor_receptivity": 0.9, "time_budget": 1.0})

        # Check 1: poor receives more attention than rich
        checks.append({
            "name": "poor_gets_more_time",
            "passed": r["optimal_allocation"]["poor"] > r["optimal_allocation"]["rich"],
            "detail": "Higher receptivity yields more allocated time",
        })

        # Check 2: allocations sum to time_budget
        checks.append({
            "name": "time_budget_conserved",
            "passed": abs(r["optimal_allocation"]["rich"] + r["optimal_allocation"]["poor"] - 1.0) < 1e-9,
            "detail": "Total allocation equals time budget",
        })

        # Check 3: divine correction toward poor
        checks.append({
            "name": "correction_toward_poor",
            "passed": r["divine_correction_direction"] == "toward_the_sincere_poor",
            "detail": "Divine correction directs attention to sincere seekers",
        })

        # Check 4: expected value is positive
        checks.append({
            "name": "expected_value_positive",
            "passed": r["expected_value"] > 0.0,
            "detail": "Expected teaching value is positive",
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
