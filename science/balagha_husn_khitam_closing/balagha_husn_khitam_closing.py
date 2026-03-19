#!/usr/bin/env python3
"""BalaghaHusnKhitamClosing: Closing structure optimization (husn al-khitam).

Husn al-khitam (حسن الختام) is the art of the memorable conclusion. A strong
closing resolves the theme, provides prosodic closure (rhyme), and ends on a
divine attribute for transcendence. The final impression is shaped by all three.
"""
from typing import Any, Dict, List, Optional


class BalaghaHusnKhitamClosing:
    """Closing optimization model for Arabic husn al-khitam rhetoric.

    Islamic source: حسن الختام — براعة المقطع — نهاية السور القرآنية —
    الإيضاح للقزويني
    """

    model_id = "QSM-798"
    islamic_source = (
        "حسن الختام — براعة المقطع — نهاية السور القرآنية — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Husn Khitam Closing"
        self.framework = (
            "Closing structure: memorable conclusion with thematic resolution "
            "and prosodic closure"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Thematic resolution: theme_resolved=True → resolution=1.0",
            "Memorability: base + prosodic_rhyme bonus (0.3)",
            "Divine attribute: elevates final impression to 'transcendent'",
            "Closure quality: (closure_base + memorability) / 2",
            "Final impression: function of (theme_resolved, prosodic_rhyme, divine_attribute)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "thematic_resolution = 1.0 if theme_resolved else 0.5",
            "memorability = base_memorability + (0.3 if prosodic_rhyme else 0.0)",
            "final_impression = 'transcendent' if divine_attribute else 'resolved'",
            "closure_quality = (thematic_resolution + memorability) / 2",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute husn al-khitam closing structure metrics.

        Parameters
        ----------
        inputs:
            closing_words  : list[str] — final words of the discourse.
            theme_resolved : bool — True if the main theme is concluded.
            prosodic_rhyme : bool — True if closing has sound-level rhyme.
            divine_attribute: bool — True if a divine name/attribute closes the text.

        Returns
        -------
        dict with keys:
            closure_quality    : float — overall closing excellence [0,1].
            memorability       : float — how memorable the closing is [0,1].
            thematic_resolution: float — degree of thematic closure [0,1].
            final_impression   : str — qualitative label for the ending.
        """
        closing_words: List[str] = inputs.get("closing_words", ["alim", "hakim"])
        theme_resolved: bool = bool(inputs.get("theme_resolved", True))
        prosodic_rhyme: bool = bool(inputs.get("prosodic_rhyme", True))
        divine_attribute: bool = bool(inputs.get("divine_attribute", True))

        thematic_resolution = 1.0 if theme_resolved else 0.5

        base_memorability = 0.6
        memorability = base_memorability + (0.3 if prosodic_rhyme else 0.0)
        memorability = min(1.0, memorability)

        if divine_attribute:
            final_impression = "transcendent"
        elif theme_resolved:
            final_impression = "resolved"
        else:
            final_impression = "incomplete"

        closure_quality = (thematic_resolution + memorability) / 2.0

        return {
            "closure_quality": round(closure_quality, 4),
            "memorability": round(memorability, 4),
            "thematic_resolution": thematic_resolution,
            "final_impression": final_impression,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: theme_resolved=True → thematic_resolution=1.0
        r = self.compute({"theme_resolved": True, "prosodic_rhyme": True, "divine_attribute": True})
        checks.append({
            "name": "theme_resolved_gives_one",
            "passed": r["thematic_resolution"] == 1.0,
            "detail": "theme_resolved=True gives thematic_resolution=1.0",
        })

        # Check 2: divine_attribute=True → final_impression='transcendent'
        checks.append({
            "name": "divine_attribute_transcendent",
            "passed": r["final_impression"] == "transcendent",
            "detail": "Divine attribute gives transcendent final impression",
        })

        # Check 3: prosodic rhyme boosts memorability
        r_no_rhyme = self.compute({"theme_resolved": True, "prosodic_rhyme": False})
        checks.append({
            "name": "prosodic_rhyme_boosts_memorability",
            "passed": r["memorability"] > r_no_rhyme["memorability"],
            "detail": "Prosodic rhyme adds to memorability",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الختام" in self.islamic_source,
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
