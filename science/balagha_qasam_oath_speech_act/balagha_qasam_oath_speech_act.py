#!/usr/bin/env python3
"""BalaghaQasamOathSpeechAct: Oath speech act with illocutionary force analysis.

Qasam (القسم) is the formal oath in Arabic rhetoric — swearing by a high-value
guarantor (Allah, cosmic phenomena) to intensify assertion. The sacredness of the
oath object determines commitment strength. Divine names yield the highest force.
"""
from typing import Any, Dict, List, Optional


class BalaghaQasamOathSpeechAct:
    """Oath speech act model for Arabic qasam (oath) rhetoric.

    Islamic source: القسم وأنواعه وجوابه — وَالشَّمْسِ وَضُحَاهَا —
    الإيضاح للقزويني، البرهان للزركشي
    """

    model_id = "QSM-790"
    islamic_source = (
        "القسم وأنواعه وجوابه — وَالشَّمْسِ وَضُحَاهَا — "
        "الإيضاح للقزويني، البرهان للزركشي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Qasam Oath Speech Act"
        self.framework = (
            "Oath speech act: commitment with high-value guarantor; illocutionary force"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sacredness scale: divine_names=1.0, cosmic_phenomena=0.8, human_values=0.5",
            "Commitment strength: S = muqsam_bihi_sacredness",
            "Divine emphasis: threshold > 0.7",
            "Illocutionary force: oath_force(S) = assertive + commissive with weight S",
            "Logical consequence: if oath then jawab_al_qasam is strongly asserted",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "commitment_strength = muqsam_bihi_sacredness",
            "divine_emphasis = True if muqsam_bihi_sacredness > 0.7",
            "illocutionary_force = f(commitment_strength, polarity)",
            "logical_consequence = 'affirmed' if polarity=='positive' else 'negated'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute qasam oath speech act analysis.

        Parameters
        ----------
        inputs:
            oath_object            : str — what is sworn by.
            muqsam_bihi_sacredness : float — sacredness level [0,1].
            jawab_al_qasam         : str — the sworn proposition.
            polarity               : str — "positive"|"negative".

        Returns
        -------
        dict with keys:
            commitment_strength  : float — force of the oath [0,1].
            divine_emphasis      : bool — True if sacredness > 0.7.
            logical_consequence  : str — how the proposition is asserted.
            illocutionary_force  : str — speech act label.
        """
        oath_object: str = inputs.get("oath_object", "the sun")
        muqsam_bihi_sacredness: float = float(inputs.get("muqsam_bihi_sacredness", 0.8))
        jawab_al_qasam: str = inputs.get("jawab_al_qasam", "the soul will be judged")
        polarity: str = inputs.get("polarity", "positive")

        # Clamp sacredness
        muqsam_bihi_sacredness = max(0.0, min(1.0, muqsam_bihi_sacredness))

        commitment_strength = muqsam_bihi_sacredness
        divine_emphasis = muqsam_bihi_sacredness > 0.7

        if polarity == "negative":
            logical_consequence = f"strongly negated: NOT ({jawab_al_qasam})"
        else:
            logical_consequence = f"strongly affirmed: {jawab_al_qasam}"

        if commitment_strength >= 0.9:
            illocutionary_force = "divine_oath_assertive"
        elif commitment_strength >= 0.7:
            illocutionary_force = "cosmic_oath_assertive"
        elif commitment_strength >= 0.5:
            illocutionary_force = "solemn_commissive"
        else:
            illocutionary_force = "weak_oath_assertive"

        return {
            "commitment_strength": round(commitment_strength, 4),
            "divine_emphasis": divine_emphasis,
            "logical_consequence": logical_consequence,
            "illocutionary_force": illocutionary_force,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: divine names (sacredness=1.0) → divine_emphasis=True
        r_divine = self.compute({"muqsam_bihi_sacredness": 1.0})
        checks.append({
            "name": "divine_sacredness_emphasis",
            "passed": r_divine["divine_emphasis"] is True,
            "detail": "Sacredness=1.0 gives divine_emphasis=True",
        })

        # Check 2: low sacredness → divine_emphasis=False
        r_low = self.compute({"muqsam_bihi_sacredness": 0.3})
        checks.append({
            "name": "low_sacredness_no_emphasis",
            "passed": r_low["divine_emphasis"] is False,
            "detail": "Sacredness<0.7 gives divine_emphasis=False",
        })

        # Check 3: commitment_strength == sacredness
        checks.append({
            "name": "commitment_equals_sacredness",
            "passed": abs(r_divine["commitment_strength"] - 1.0) < 1e-9,
            "detail": "Commitment strength equals sacredness",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "القسم" in self.islamic_source,
            "detail": "Classical source is declared",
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
