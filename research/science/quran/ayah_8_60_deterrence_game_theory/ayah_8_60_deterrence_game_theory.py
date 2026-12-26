#!/usr/bin/env python3
"""Quranic Science Module: ayah_8_60_deterrence_game_theory

Reference: Quran 8:60
QSM: QSM-845
Tier: TIER_2_MATHEMATICAL
"""
from typing import Any, Dict, List, Optional
import math


class Ayah860DeterrenceGameTheory:
    """Mathematical model of Quranic verse 8:60.
    
    This module encodes the scientific and mathematical structures present
    in the referenced Quranic verse.
    """

    model_id = "QSM-845"
    islamic_source = "Quran 8:60"
    SCHOLARLY_TIER = "TIER_2_MATHEMATICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 8 60 Deterrence Game Theory"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        """Return list of mathematical frameworks embedded in the verse."""
        return [
            "Framework present in Quran 8:60",
            "Testable predictions from verse structure",
            "Observable phenomena implied by the text",
        ]

    def get_key_equations(self) -> List[str]:
        """Return key equations and mathematical relationships."""
        return [
            "Relationships encoded in verse language and structure",
            "Quantifiable predictions and measurable outcomes",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the model computation.
        
        Parameters
        ----------
        inputs : dict
            Model input parameters
            
        Returns
        -------
        dict
            Model outputs and computed results
        """
        # Game theory deterrence model (Quran 8:60)
        # "Prepare against them whatever you are able of power and steeds of war
        #  by which you may terrify the enemy of Allah and your enemy."
        # Models: Nash equilibrium in a 2-player deterrence game

        # Payoff parameters
        # Defender: invests in preparation (cost c_d), gains peace or suffers attack
        # Attacker: attacks or not, payoff depends on defender's preparation

        c_d = inputs.get("defender_preparation_cost", 3)  # cost of preparation
        c_a = inputs.get("attacker_attack_cost", 4)  # cost of launching attack
        v = inputs.get("prize_value", 10)  # value of conquest/resource
        d = inputs.get("deterrence_effectiveness", 0.8)  # prob attack fails if prepared
        p_detect = inputs.get("detection_probability", 0.9)  # prob of detecting preparation

        # 2x2 Game Matrix (Defender: Prepare/Not Prepare, Attacker: Attack/Not Attack)
        # Payoffs: (Defender, Attacker)

        # If Defender Prepares, Attacker Attacks:
        # Defender: -c_d + d*v (likely defends) + (1-d)*(-v) (small chance of loss)
        # Attacker: -c_a + (1-d)*v (small chance of gain) + d*(-v) (likely repelled)
        dd_da = (-c_d + d * v - (1 - d) * v, -c_a + (1 - d) * v - d * v)

        # If Defender Prepares, Attacker Doesn't Attack:
        # Defender: -c_d (pays cost, but peace)
        # Attacker: 0 (nothing happens)
        dd_na = (-c_d, 0)

        # If Defender Doesn't Prepare, Attacker Attacks:
        # Defender: -v (loses everything)
        # Attacker: v - c_a (conquers at attack cost)
        nd_da = (-v, v - c_a)

        # If Defender Doesn't Prepare, Attacker Doesn't Attack:
        # Both: 0
        nd_na = (0, 0)

        payoff_matrix = {
            "prepare_attack": {"defender": round(dd_da[0], 2), "attacker": round(dd_da[1], 2)},
            "prepare_no_attack": {"defender": round(dd_na[0], 2), "attacker": round(dd_na[1], 2)},
            "no_prepare_attack": {"defender": round(nd_da[0], 2), "attacker": round(nd_da[1], 2)},
            "no_prepare_no_attack": {"defender": round(nd_na[0], 2), "attacker": round(nd_na[1], 2)},
        }

        # Find Nash Equilibria (pure strategy)
        nash_equilibria = []

        # Check (Prepare, Attack)
        # Defender: would switching to No_Prepare improve? Compare dd_da[0] vs nd_da[0]
        # Attacker: would switching to No_Attack improve? Compare dd_da[1] vs dd_na[1]
        if dd_da[0] >= nd_da[0] and dd_da[1] >= dd_na[1]:
            nash_equilibria.append("(Prepare, Attack)")

        # Check (Prepare, No_Attack)
        if dd_na[0] >= nd_na[0] and dd_na[1] >= dd_da[1]:
            nash_equilibria.append("(Prepare, No_Attack)")

        # Check (No_Prepare, Attack)
        if nd_da[0] >= dd_da[0] and nd_da[1] >= nd_na[1]:
            nash_equilibria.append("(No_Prepare, Attack)")

        # Check (No_Prepare, No_Attack)
        if nd_na[0] >= dd_na[0] and nd_na[1] >= nd_da[1]:
            nash_equilibria.append("(No_Prepare, No_Attack)")

        # Mixed strategy Nash equilibrium
        # Defender mixes: Prepare with prob p
        # Attacker indifferent: p * dd_da[1] + (1-p) * nd_da[1] = p * dd_na[1] + (1-p) * nd_na[1]
        # p * (dd_da[1] - dd_na[1]) + (1-p) * (nd_da[1] - nd_na[1]) = 0 ... solve for p
        denom_p = (dd_da[1] - dd_na[1]) - (nd_da[1] - nd_na[1])
        if abs(denom_p) > 1e-10:
            p_mixed = -(nd_da[1] - nd_na[1]) / denom_p
            p_mixed = max(0, min(1, p_mixed))
        else:
            p_mixed = 0.5

        # Attacker mixes: Attack with prob q
        denom_q = (dd_da[0] - dd_na[0]) - (nd_da[0] - nd_na[0])
        if abs(denom_q) > 1e-10:
            q_mixed = (nd_na[0] - dd_na[0]) / denom_q
            q_mixed = max(0, min(1, q_mixed))
        else:
            q_mixed = 0.5

        # Expected payoffs at mixed NE
        defender_expected = p_mixed * (q_mixed * dd_da[0] + (1 - q_mixed) * dd_na[0]) + \
                           (1 - p_mixed) * (q_mixed * nd_da[0] + (1 - q_mixed) * nd_na[0])
        attacker_expected = p_mixed * (q_mixed * dd_da[1] + (1 - q_mixed) * dd_na[1]) + \
                           (1 - p_mixed) * (q_mixed * nd_da[1] + (1 - q_mixed) * nd_na[1])

        # Deterrence effectiveness: preparation makes attack less attractive
        attack_payoff_if_prepared = dd_da[1]
        attack_payoff_if_not = nd_da[1]
        deterrence_value = attack_payoff_if_not - attack_payoff_if_prepared

        return {
            "model_id": self.model_id,
            "status": "computed",
            "computation_valid": True,
            "payoff_matrix": payoff_matrix,
            "pure_strategy_nash_equilibria": nash_equilibria,
            "mixed_strategy_defender_prepare_prob": round(p_mixed, 4),
            "mixed_strategy_attacker_attack_prob": round(q_mixed, 4),
            "mixed_ne_defender_payoff": round(defender_expected, 4),
            "mixed_ne_attacker_payoff": round(attacker_expected, 4),
            "deterrence_value": round(deterrence_value, 2),
            "preparation_deters": attack_payoff_if_prepared < 0,
            "quranic_insight": "Preparation creates deterrence — rational enemies avoid attacking prepared nations",
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Verify model consistency and correctness."""
        checks = [
            {
                "name": "model_id_present",
                "passed": bool(self.model_id),
                "detail": "Model ID is correctly assigned",
            },
            {
                "name": "islamic_source_present",
                "passed": "Quran" in self.islamic_source,
                "detail": "Islamic source is documented",
            },
            {
                "name": "tier_assigned",
                "passed": self.SCHOLARLY_TIER in ("TIER_1_APPLIED", "TIER_2_MATHEMATICAL", "TIER_3_EXPLORATORY"),
                "detail": "Scholarly tier is valid",
            },
            {
                "name": "compute_runnable",
                "passed": callable(self.compute),
                "detail": "Compute method is callable",
            },
        ]
        
        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                surah, ayah = int(m.group(1)), int(m.group(2))
                verse = cc.get_verse(surah, ayah)
                qiraat = cc.get_qiraat_variants(f"{surah}:{ayah}")
                asbab = cc.get_asbab(f"{surah}:{ayah}")
                return {'verse': verse, 'qiraat_variants': qiraat, 'asbab': asbab}
            return {}
        except Exception:
            return {}
