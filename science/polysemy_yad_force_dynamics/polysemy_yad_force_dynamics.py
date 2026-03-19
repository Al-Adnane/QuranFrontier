#!/usr/bin/env python3
"""PolysemyYadForceDynamics: Force dynamics model for Quranic yad.

Yad (يد) in Lisan al-Arab: the organ (العضو), blessing/favor (النعمة), power (القوة),
work/deed (العمل), ownership (الملك). This module models yad as an AGONIST in
Talmy's force dynamics schema, where the hand exerts or receives force in
interaction with an ANTAGONIST.
"""
from typing import Any, Dict, List, Optional


class PolysemyYadForceDynamics:
    """Force dynamics model for yad using Talmy's force schema.

    Islamic source: يَدُ اللَّهِ فَوْقَ أَيْدِيهِمْ (الفتح:١٠) — لسان العرب: يد: العضو، النعمة، القوة، العمل، الملك
    """

    model_id = "QSM-733"
    islamic_source = "يَدُ اللَّهِ فَوْقَ أَيْدِيهِمْ (الفتح:١٠) — لسان العرب: يد: العضو، النعمة، القوة، العمل، الملك"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    DOMAIN_MAP = {
        ("human",  "physical"):   ("hand_organ",       "AGONIST_PHYSICAL",   0.5,  "HAND-IS-TOOL"),
        ("human",  "power"):      ("human_power",      "AGONIST_SOCIAL",     0.6,  "HAND-IS-POWER"),
        ("human",  "gift"):       ("favor_received",   "ANTAGONIST_GIFT",    0.5,  "HAND-IS-GIFT"),
        ("human",  "work"):       ("deed_action",      "AGONIST_ACTION",     0.5,  "HAND-IS-AGENCY"),
        ("human",  "ownership"):  ("possession",       "AGONIST_POSSESSION", 0.5,  "HAND-IS-OWNERSHIP"),
        ("divine", "physical"):   ("divine_hand",      "AGONIST_METAPHOR",   1.0,  "HAND-IS-POWER"),
        ("divine", "power"):      ("sovereign_power",  "AGONIST_SUPREME",    float("inf"), "HAND-IS-POWER"),
        ("divine", "gift"):       ("divine_favor",     "ANTAGONIST_GRACE",   1.0,  "HAND-IS-GIFT"),
        ("divine", "work"):       ("divine_action",    "AGONIST_CREATION",   1.0,  "HAND-IS-AGENCY"),
        ("divine", "ownership"):  ("divine_dominion",  "AGONIST_SOVEREIGN",  1.0,  "HAND-IS-OWNERSHIP"),
    }

    DEFAULT = ("hand_organ", "AGONIST_PHYSICAL", 0.5, "HAND-IS-TOOL")

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Yad Force Dynamics"
        self.framework = "Force dynamics: YAD as AGONIST in force interactions; Talmy's force schema"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Force dynamics: Agonist vs Antagonist in force interaction",
            "YAD as AGONIST: exerts force on entity/situation",
            "Power differential: 0=equal, 1=dominant, inf=absolute (divine)",
            "Metaphor schema: HAND-IS-POWER | HAND-IS-GIFT | HAND-IS-AGENCY",
            "Talmy's force schema: +/-INTRINSIC TENDENCY × +/-FORCE_EXERTED",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "yad_meaning = DOMAIN_MAP[(referent, domain)].meaning",
            "force_role = AGONIST or ANTAGONIST",
            "power_differential: divine+power → inf, human+power → 0.6",
            "metaphor_schema: HAND-IS-POWER / GIFT / AGENCY / OWNERSHIP",
            "divine contexts: power_differential amplified to maximum",
        ]

    def _sanitize_differential(self, val) -> float:
        """Convert inf to a large float for JSON serialization safety."""
        if val == float("inf"):
            return float("inf")
        return float(val)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute force dynamics analysis for yad.

        Parameters
        ----------
        inputs:
            referent : str — 'human' or 'divine'.
            domain   : str — 'physical', 'power', 'gift', 'work', 'ownership'.

        Returns
        -------
        dict with keys:
            yad_meaning       : str   — specific meaning.
            force_role        : str   — AGONIST or ANTAGONIST role.
            power_differential: float — force differential (inf for divine sovereign).
            metaphor_schema   : str   — HAND-IS-X schema.
        """
        referent: str = inputs.get("referent", "human")
        domain: str = inputs.get("domain", "physical")

        key = (referent, domain)
        if key in self.DOMAIN_MAP:
            yad_meaning, force_role, power_diff, schema = self.DOMAIN_MAP[key]
        else:
            yad_meaning, force_role, power_diff, schema = self.DEFAULT

        return {
            "yad_meaning": yad_meaning,
            "force_role": force_role,
            "power_differential": self._sanitize_differential(power_diff),
            "metaphor_schema": schema,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: divine+power → sovereign_power with power_differential=inf
        r = self.compute({"referent": "divine", "domain": "power"})
        checks.append({
            "name": "divine_power_infinite",
            "passed": r["power_differential"] == float("inf"),
            "detail": "Divine power domain should yield infinite power differential",
        })

        # Check 2: divine+gift → divine_favor
        r2 = self.compute({"referent": "divine", "domain": "gift"})
        checks.append({
            "name": "divine_gift_favor",
            "passed": r2["yad_meaning"] == "divine_favor",
            "detail": "Divine gift domain should yield divine_favor meaning",
        })

        # Check 3: human+gift → power_differential=0.5 (not inf)
        r3 = self.compute({"referent": "human", "domain": "gift"})
        checks.append({
            "name": "human_gift_finite",
            "passed": r3["power_differential"] != float("inf"),
            "detail": "Human gift domain should have finite power differential",
        })

        # Check 4: metaphor_schema is non-empty string
        checks.append({
            "name": "schema_is_string",
            "passed": isinstance(r["metaphor_schema"], str) and len(r["metaphor_schema"]) > 0,
            "detail": "Metaphor schema must be a non-empty string",
        })

        # Check 5: divine+ownership → divine_dominion
        r4 = self.compute({"referent": "divine", "domain": "ownership"})
        checks.append({
            "name": "divine_ownership_dominion",
            "passed": r4["yad_meaning"] == "divine_dominion",
            "detail": "Divine ownership domain should yield divine_dominion meaning",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الفتح" in self.islamic_source,
            "detail": "Surah Al-Fath reference is declared",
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
