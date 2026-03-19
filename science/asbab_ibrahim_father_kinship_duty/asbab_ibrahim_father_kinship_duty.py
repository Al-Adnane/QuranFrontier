#!/usr/bin/env python3
"""AsbabIbrahimFatherKinshipDuty: Kinship vs religious boundary model (QSM-754).

Occasion of Revelation: Al-Tawbah 9:113. The Prophet (peace be upon him)
sought forgiveness for Abu Talib after his death, and for his mother. The
verse prohibited seeking forgiveness for deceased polytheists regardless of
kinship ties. Modelled as a dominance ordering where religious boundary
overrides kinship preference when the deceased died without iman.
"""
from typing import Any, Dict, List, Optional


class AsbabIbrahimFatherKinshipDuty:
    """Utility dominance model: kinship duty vs religious boundary in intercession.

    Islamic source: أسباب نزول التوبة:١١٣ — استغفار النبي ﷺ لأبي طالب ونهيه
    عن ذلك — أسباب النزول للواحدي.
    """

    model_id = "QSM-754"
    islamic_source = (
        "أسباب نزول التوبة:١١٣ — استغفار النبي ﷺ لأبي طالب ونهيه عن ذلك "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Ibrahim Father Kinship Duty"
        self.framework = (
            "Utility tradeoff: kinship preference vs religious boundary; dominance ordering"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Utility kinship: U_k = 1 / kinship_degree (closer kin → higher utility)",
            "Utility religious: U_r = iman × 1.0 (full value only if believer)",
            "Dominance: U_r ≻ U_k when deceased_iman = False",
            "Intercession permitted: only when deceased_iman = True",
            "Dominant value = 'religious_boundary' when deceased_iman = False else 'both'",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "intercession_permitted = deceased_iman",
            "utility_kinship = 1.0 / kinship_degree",
            "utility_religious = 1.0 if deceased_iman else 0.0",
            "dominant_value = 'religious_boundary' if not deceased_iman else 'kinship_and_faith'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute intercession permissibility and utility dominance.

        Parameters
        ----------
        inputs:
            kinship_degree    : int — 1=parent/child, 2=sibling, etc.
            deceased_iman     : bool — whether deceased died as a believer.
            intercession_type : str — type of intercession sought.

        Returns
        -------
        dict with keys:
            intercession_permitted: bool  — whether intercession is allowed.
            utility_kinship       : float — kinship utility value.
            utility_religious     : float — religious boundary utility.
            dominant_value        : str   — which value takes precedence.
        """
        kinship_degree: int = max(1, int(inputs.get("kinship_degree", 1)))
        deceased_iman: bool = bool(inputs.get("deceased_iman", False))
        _intercession_type: str = str(inputs.get("intercession_type", "forgiveness"))

        utility_kinship = 1.0 / kinship_degree
        utility_religious = 1.0 if deceased_iman else 0.0

        intercession_permitted = deceased_iman

        if not deceased_iman:
            dominant_value = "religious_boundary"
        else:
            dominant_value = "kinship_and_faith"

        return {
            "intercession_permitted": intercession_permitted,
            "utility_kinship": utility_kinship,
            "utility_religious": utility_religious,
            "dominant_value": dominant_value,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_no_iman = self.compute({"kinship_degree": 1, "deceased_iman": False})
        r_with_iman = self.compute({"kinship_degree": 1, "deceased_iman": True})
        r_distant = self.compute({"kinship_degree": 2, "deceased_iman": False})

        # Check 1: no iman → intercession not permitted
        checks.append({
            "name": "no_iman_no_intercession",
            "passed": r_no_iman["intercession_permitted"] is False,
            "detail": "Intercession for a deceased non-believer is not permitted",
        })

        # Check 2: with iman → intercession permitted
        checks.append({
            "name": "with_iman_permitted",
            "passed": r_with_iman["intercession_permitted"] is True,
            "detail": "Intercession for a deceased believer is permitted",
        })

        # Check 3: religious boundary dominates without iman
        checks.append({
            "name": "religious_dominates",
            "passed": r_no_iman["dominant_value"] == "religious_boundary",
            "detail": "Religious boundary dominates kinship duty when deceased had no iman",
        })

        # Check 4: closer kin has higher utility_kinship
        checks.append({
            "name": "kin_utility_closer",
            "passed": r_no_iman["utility_kinship"] > r_distant["utility_kinship"],
            "detail": "Closer kinship degree yields higher kinship utility",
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
