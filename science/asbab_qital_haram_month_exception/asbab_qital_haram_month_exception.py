#!/usr/bin/env python3
"""AsbabQitalHaramMonthException: Deontic logic with exceptions model (QSM-757).

Occasion of Revelation: Al-Baqarah 2:217. The expedition of Abdullah ibn Jahsh
fought during Rajab (a sacred month), killing an enemy. The verse addressed the
apparent violation by establishing that the greater evil of fitnah (persecution
of Muslims) outweighs the sanctity of the sacred month in certain circumstances.
Modelled using deontic logic with prima facie duties and overriding circumstances.
"""
from typing import Any, Dict, List, Optional


class AsbabQitalHaramMonthException:
    """Deontic logic model for sacred-month warfare exceptions.

    Islamic source: أسباب نزول البقرة:٢١٧ — سرية عبدالله بن جحش والقتال في
    رجب — أسباب النزول للواحدي.
    """

    model_id = "QSM-757"
    islamic_source = (
        "أسباب نزول البقرة:٢١٧ — سرية عبدالله بن جحش والقتال في رجب "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    HARAM_MONTHS = {"muharram", "rajab", "dhulqadah", "dhulhijjah"}

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Qital Haram Month Exception"
        self.framework = (
            "Deontic logic with exceptions: prima facie duty vs overriding circumstance"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Prima facie duty: FORB(qital) during haram months",
            "Overriding condition: fitna > sacred_month_violation",
            "Deontic status: OBL | PERM | FORB",
            "Severity sin: S = 0.8 for offensive, 0.3 for defensive in haram month",
            "Greater evil: GE = fitna_severity > sin_severity → PERM or OBL",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "in_haram_month = month.lower() in HARAM_MONTHS",
            "permitted = False if (in_haram_month and offensive and not prior_aggression)",
            "severity_sin = 0.8 if offensive and in_haram_month else 0.3",
            "deontic_status = 'FORB' | 'PERM' | 'OBL'",
            "greater_evil = fitna_level (fitna > haram month violation)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute deontic ruling for fighting in sacred months.

        Parameters
        ----------
        inputs:
            month           : str  — name of the Islamic month.
            attack_type     : str  — 'offensive' or 'defensive'.
            prior_aggression: bool — whether the enemy attacked first.

        Returns
        -------
        dict with keys:
            permitted      : bool  — whether fighting is permitted.
            deontic_status : str   — 'OBL', 'PERM', or 'FORB'.
            severity_sin   : float — degree of sin if prohibited action taken.
            greater_evil   : float — relative magnitude of fitna (greater evil).
        """
        month: str = str(inputs.get("month", "rajab")).lower()
        attack_type: str = str(inputs.get("attack_type", "offensive")).lower()
        prior_aggression: bool = bool(inputs.get("prior_aggression", False))

        in_haram_month = month in self.HARAM_MONTHS
        is_offensive = attack_type == "offensive"

        if not in_haram_month:
            # Normal month: permitted unless other restrictions
            permitted = True
            deontic_status = "PERM"
            severity_sin = 0.0
            greater_evil = 0.0
        elif is_offensive and not prior_aggression:
            # Offensive in haram month without cause → forbidden
            permitted = False
            deontic_status = "FORB"
            severity_sin = 0.8
            greater_evil = 0.0
        elif prior_aggression:
            # Prior aggression (fitna) overrides haram month prohibition
            permitted = True
            deontic_status = "PERM"
            severity_sin = 0.3  # lesser sin of response
            greater_evil = 0.9  # fitna is greater evil than haram month violation
        else:
            # Defensive without prior aggression in haram month
            permitted = True
            deontic_status = "PERM"
            severity_sin = 0.2
            greater_evil = 0.5

        return {
            "permitted": permitted,
            "deontic_status": deontic_status,
            "severity_sin": severity_sin,
            "greater_evil": greater_evil,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_offensive = self.compute({"month": "rajab", "attack_type": "offensive",
                                    "prior_aggression": False})
        r_defensive = self.compute({"month": "rajab", "attack_type": "defensive",
                                    "prior_aggression": True})
        r_normal = self.compute({"month": "ramadan", "attack_type": "offensive",
                                 "prior_aggression": False})

        # Check 1: offensive in haram month → forbidden
        checks.append({
            "name": "offensive_haram_forbidden",
            "passed": r_offensive["permitted"] is False and r_offensive["deontic_status"] == "FORB",
            "detail": "Offensive fighting in sacred month without cause is forbidden",
        })

        # Check 2: defensive with prior aggression → permitted
        checks.append({
            "name": "defensive_aggression_permitted",
            "passed": r_defensive["permitted"] is True,
            "detail": "Response to prior aggression is permitted in haram month",
        })

        # Check 3: fitna is greater evil when prior aggression exists
        checks.append({
            "name": "fitna_greater_evil",
            "passed": r_defensive["greater_evil"] > r_offensive["greater_evil"],
            "detail": "Fitna (persecution) is a greater evil than fighting in haram month",
        })

        # Check 4: normal month allows fighting
        checks.append({
            "name": "normal_month_permitted",
            "passed": r_normal["permitted"] is True,
            "detail": "Fighting is permitted in non-sacred months",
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
