#!/usr/bin/env python3
"""NamlEusocialEvolution: Naml (ant) eusociality via Hamilton's rule.

An-Naml 18 presents a namlah (ant) warning her community, demonstrating
sophisticated social communication. An-Nahl 68 notes divine instruction to
bees. Hamilton's rule r*B > C explains altruistic eusociality: genetic
relatedness r multiplied by the benefit B to kin must exceed the personal
cost C. In Hymenoptera (ants, bees), haplodiploidy yields r=0.75 among
sisters, favouring extreme cooperation.
"""
from typing import Any, Dict, List, Optional


class NamlEusocialEvolution:
    """Hamilton's rule model of Quranic ant/bee eusocial behaviour.

    Islamic source: Quran An-Naml:18; An-Nahl:68 (naml and nahl as
    eusocial organisms explained by kin selection and Hamilton's rule).
    """

    model_id = "QSM-672"
    islamic_source = "Quran An-Naml:18; An-Nahl:68 (naml eusociality via Hamilton's rule r*B > C)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Naml Eusocial Evolution"
        self.framework = "Hamilton's rule, kin selection, inclusive fitness, haplodiploidy, altruism"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hamilton's rule: r*B > C",
            "Relatedness: r = 0.75 (haplodiploidy sisters); r = 0.5 (diploid siblings)",
            "Inclusive fitness: W = w_direct + r * w_kin",
            "Altruism condition: delta_W_actor < 0 but r*delta_W_recipient > |delta_W_actor|",
            "Colony fitness: W_colony = sum_i W_i  (additive across workers)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "r*B > C  (Hamilton's rule for altruism to evolve)",
            "W_inclusive = W_personal + r * W_kin",
            "relatedness r = 2*F_ST / (1 + F_IT)",
            "net_benefit = r*B - C  (>0 means altruism favoured)",
            "eusocial_index = net_benefit / (C + 1)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Hamilton's rule metrics.

        Parameters
        ----------
        inputs:
            relatedness : float — genetic relatedness r (default 0.75 haplodiploidy).
            benefit     : float — fitness benefit B to recipient.
            cost        : float — fitness cost C to actor.

        Returns
        -------
        dict with keys:
            hamiltons_condition: True iff r*B > C.
            net_benefit        : r*B - C.
            inclusive_fitness_gain: net_benefit per unit cost.
            eusocial_index     : normalised index.
            altruism_favoured  : same as hamiltons_condition.
        """
        r: float = float(inputs.get("relatedness", 0.75))
        B: float = float(inputs.get("benefit", 2.0))
        C: float = float(inputs.get("cost", 1.0))

        r = max(0.0, min(1.0, r))
        B = max(0.0, B)
        C = max(0.0, C)

        rB = r * B
        net_benefit = rB - C
        hamiltons_condition = net_benefit > 0
        inc_fitness_gain = net_benefit / max(C, 1e-9)
        eusocial_index = net_benefit / (C + 1.0)

        return {
            "hamiltons_condition": hamiltons_condition,
            "net_benefit": net_benefit,
            "inclusive_fitness_gain": inc_fitness_gain,
            "eusocial_index": eusocial_index,
            "altruism_favoured": hamiltons_condition,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: r=0.75, B=2, C=1 -> Hamilton satisfied
        r = self.compute({"relatedness": 0.75, "benefit": 2.0, "cost": 1.0})
        checks.append({
            "name": "haplodiploidy_rule_satisfied",
            "passed": r["hamiltons_condition"] is True,
            "detail": "r=0.75, B=2, C=1 satisfies Hamilton's rule",
        })

        # Check 2: low relatedness, high cost -> rule not satisfied
        r2 = self.compute({"relatedness": 0.1, "benefit": 1.0, "cost": 2.0})
        checks.append({
            "name": "low_relatedness_not_altruistic",
            "passed": r2["hamiltons_condition"] is False,
            "detail": "Low r with high cost violates Hamilton's rule",
        })

        # Check 3: net_benefit sign agrees with condition
        checks.append({
            "name": "net_benefit_sign_consistent",
            "passed": (r["net_benefit"] > 0) == r["hamiltons_condition"],
            "detail": "Net benefit sign matches Hamilton's condition",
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
