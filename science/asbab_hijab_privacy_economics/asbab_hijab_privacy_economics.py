#!/usr/bin/env python3
"""AsbabHijabPrivacyEconomics: Privacy screening mechanism model (QSM-751).

Occasion of Revelation: Al-Ahzab 33:53. The Companions would remain long in
the Prophet's home after meals, causing him discomfort. The verse established
the hijab (screen/curtain) as a social boundary mechanism optimising privacy
while preserving necessary access. Modelled as a privacy economics problem
finding the optimal screening mechanism.
"""
from typing import Any, Dict, List, Optional


class AsbabHijabPrivacyEconomics:
    """Privacy economics model: optimal screening mechanism for Prophet's household.

    Islamic source: أسباب نزول الأحزاب:٥٣ — ازدحام الصحابة في بيت النبي ﷺ
    وإيذاؤه — أسباب النزول للواحدي.
    """

    model_id = "QSM-751"
    islamic_source = (
        "أسباب نزول الأحزاب:٥٣ — ازدحام الصحابة في بيت النبي ﷺ وإيذاؤه "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    SCREEN_PARAMS = {
        "hijab": {"privacy_score": 0.95, "cost_intrusion": 0.1},
        "door": {"privacy_score": 0.70, "cost_intrusion": 0.3},
        "time_limit": {"privacy_score": 0.60, "cost_intrusion": 0.4},
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Hijab Privacy Economics"
        self.framework = (
            "Privacy economics: optimal screening mechanism minimising intrusion cost"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Privacy score: P(screen) ∈ {0.95, 0.70, 0.60} for {hijab, door, time_limit}",
            "Net utility: U = privacy_score - cost_intrusion + 0.3 × benefit_access",
            "Cost-benefit: B = privacy_score / cost_intrusion (ratio)",
            "Optimal screen: argmax_s U(s)",
            "Intrusion externality: E = intrusion_level × (1 - privacy_score)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "privacy_score = SCREEN_PARAMS[screen_type]['privacy_score']",
            "cost_intrusion = SCREEN_PARAMS[screen_type]['cost_intrusion'] * intrusion_level",
            "benefit_access = visitors / (visitors + 1)  # diminishing returns",
            "net_utility = privacy_score - cost_intrusion + 0.3 * benefit_access",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute privacy economics metrics for a given screening mechanism.

        Parameters
        ----------
        inputs:
            visitors      : int   — number of visitors.
            intrusion_level: float — severity of privacy intrusion [0, 1].
            screen_type   : str   — 'hijab', 'door', or 'time_limit'.

        Returns
        -------
        dict with keys:
            privacy_score  : float — privacy achieved by this screen type.
            cost_intrusion : float — weighted intrusion cost.
            benefit_access : float — access benefit to visitors.
            net_utility    : float — overall utility of the screening choice.
        """
        visitors: int = max(0, int(inputs.get("visitors", 10)))
        intrusion_level: float = float(inputs.get("intrusion_level", 0.7))
        screen_type: str = str(inputs.get("screen_type", "hijab"))

        intrusion_level = max(0.0, min(1.0, intrusion_level))

        if screen_type not in self.SCREEN_PARAMS:
            screen_type = "hijab"

        params = self.SCREEN_PARAMS[screen_type]
        privacy_score = params["privacy_score"]
        cost_intrusion = params["cost_intrusion"] * intrusion_level

        # Diminishing returns on access benefit
        benefit_access = visitors / (visitors + 1) if visitors >= 0 else 0.0

        net_utility = privacy_score - cost_intrusion + 0.3 * benefit_access

        return {
            "privacy_score": privacy_score,
            "cost_intrusion": cost_intrusion,
            "benefit_access": benefit_access,
            "net_utility": net_utility,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_hijab = self.compute({"visitors": 10, "intrusion_level": 0.8, "screen_type": "hijab"})
        r_door = self.compute({"visitors": 10, "intrusion_level": 0.8, "screen_type": "door"})
        r_time = self.compute({"visitors": 10, "intrusion_level": 0.8, "screen_type": "time_limit"})

        # Check 1: hijab has highest privacy score
        checks.append({
            "name": "hijab_highest_privacy",
            "passed": r_hijab["privacy_score"] > r_door["privacy_score"] > r_time["privacy_score"],
            "detail": "Hijab provides more privacy than door or time limit",
        })

        # Check 2: hijab has lowest cost intrusion
        checks.append({
            "name": "hijab_lowest_cost",
            "passed": r_hijab["cost_intrusion"] < r_door["cost_intrusion"],
            "detail": "Hijab incurs lower intrusion cost than door",
        })

        # Check 3: net utility is numeric
        checks.append({
            "name": "net_utility_numeric",
            "passed": isinstance(r_hijab["net_utility"], float),
            "detail": "Net utility is a real number",
        })

        # Check 4: benefit_access in (0, 1)
        checks.append({
            "name": "benefit_access_range",
            "passed": 0.0 < r_hijab["benefit_access"] < 1.0,
            "detail": "Benefit of access is in valid range",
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
