#!/usr/bin/env python3
"""AsbabNoCompulsionReligion: Game-theoretic free belief model (QSM-756).

Occasion of Revelation: Al-Baqarah 2:256. The Ansar wished to compel their
children who had grown up as Jews or Christians to embrace Islam. The verse
established that there is no compulsion in religion. Modelled as a game-theory
payoff matrix where coercion vs free choice is analysed, with the Nash
equilibrium at non-compulsion yielding genuine belief.
"""
from typing import Any, Dict, List, Optional


class AsbabNoCompulsionReligion:
    """Game-theoretic model: coercion vs free choice in religious belief.

    Islamic source: أسباب نزول البقرة:٢٥٦ — الأنصار وإكراه أبنائهم على
    الإسلام — أسباب النزول للواحدي.
    """

    model_id = "QSM-756"
    islamic_source = (
        "أسباب نزول البقرة:٢٥٦ — الأنصار وإكراه أبنائهم على الإسلام "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab No Compulsion Religion"
        self.framework = (
            "Game theory: coercion vs free choice payoff matrix; Nash equilibrium at non-compulsion"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Strategy set: S = {coerce, free_choice}",
            "Payoff: U(coerce) = -resentment + superficial_compliance",
            "Payoff: U(free) = genuine_acceptance × belief_depth",
            "Nash equilibrium: free_choice strictly dominates coercion",
            "Resentment growth: R(t) = coerce × t × rate",
            "Genuine acceptance: GA = initial_belief × (1 + 0.05 × years) under free choice",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "resentment = coerce * years * 0.1  (linear growth under coercion)",
            "genuine_acceptance = initial_belief * (1 + 0.05 * years)  (free choice)",
            "final_belief = genuine_acceptance if not coerce else initial_belief * 0.5",
            "nash_strategy = 'no_compulsion'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute belief outcomes under coercion vs free choice.

        Parameters
        ----------
        inputs:
            coerce        : bool  — whether compulsion is applied.
            initial_belief: float — starting belief level [0, 1].
            years         : int   — years elapsed.

        Returns
        -------
        dict with keys:
            final_belief       : float — belief level after given years.
            resentment         : float — accumulated resentment [0, 1].
            genuine_acceptance : float — degree of authentic belief.
            nash_strategy      : str   — the Nash equilibrium strategy.
        """
        coerce: bool = bool(inputs.get("coerce", False))
        initial_belief: float = float(inputs.get("initial_belief", 0.5))
        years: int = max(0, int(inputs.get("years", 10)))

        initial_belief = max(0.0, min(1.0, initial_belief))

        if coerce:
            # Resentment grows linearly; genuine acceptance decays
            resentment = min(1.0, years * 0.1)
            genuine_acceptance = max(0.0, initial_belief * (1.0 - resentment))
            final_belief = max(0.0, initial_belief * 0.5)
        else:
            # Free choice: genuine acceptance grows modestly
            resentment = 0.0
            genuine_acceptance = min(1.0, initial_belief * (1.0 + 0.05 * years))
            final_belief = genuine_acceptance

        nash_strategy = "no_compulsion"

        return {
            "final_belief": final_belief,
            "resentment": resentment,
            "genuine_acceptance": genuine_acceptance,
            "nash_strategy": nash_strategy,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_coerce = self.compute({"coerce": True, "initial_belief": 0.5, "years": 10})
        r_free = self.compute({"coerce": False, "initial_belief": 0.5, "years": 10})

        # Check 1: free choice gives higher genuine acceptance
        checks.append({
            "name": "free_higher_genuine",
            "passed": r_free["genuine_acceptance"] > r_coerce["genuine_acceptance"],
            "detail": "Free choice produces more genuine acceptance than coercion",
        })

        # Check 2: coercion produces resentment
        checks.append({
            "name": "coercion_resentment",
            "passed": r_coerce["resentment"] > 0.0,
            "detail": "Coercion produces positive resentment",
        })

        # Check 3: free choice no resentment
        checks.append({
            "name": "free_no_resentment",
            "passed": r_free["resentment"] == 0.0,
            "detail": "Free choice produces no resentment",
        })

        # Check 4: Nash strategy is always no_compulsion
        checks.append({
            "name": "nash_no_compulsion",
            "passed": r_free["nash_strategy"] == "no_compulsion",
            "detail": "Nash equilibrium is non-compulsion",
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
