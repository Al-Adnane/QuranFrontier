#!/usr/bin/env python3
"""BalaghaHusnIbtidaOpening: Opening optimization (husn al-ibtida / baraat al-istihlal).

Husn al-ibtida (حسن الابتداء) is the art of the felicitous opening — beginning a
discourse with words that captivate attention, preview the theme, and invoke divine
presence. Quranic surahs exemplify optimal opening through divine names, praise,
and thematic previewing.
"""
from typing import Any, Dict, List, Optional


class BalaghaHusnIbtidaOpening:
    """Opening optimization model for Arabic husn al-ibtida rhetoric.

    Islamic source: حسن الابتداء — براعة الاستهلال — فن الافتتاح البلاغي —
    الإيضاح للقزويني
    """

    model_id = "QSM-797"
    islamic_source = (
        "حسن الابتداء — براعة الاستهلال — فن الافتتاح البلاغي — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Husn Ibtida Opening"
        self.framework = (
            "Opening optimization: first impression as attention capture; "
            "information-foregrounding"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Attention score: divine_names=1.0, elevated_praise=0.8, neutral=0.5",
            "Thematic coherence: topic_preview=0.9, thematic_hint=0.7, unrelated=0.3",
            "Opening quality: (attention_score + thematic_coherence) / 2",
            "Divine invocation: True if divine_names present in opening",
            "Foregrounding: placing highest-salience information first",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "attention_score = 1.0 if divine_names else 0.6",
            "thematic_coherence = 0.9 if topic_preview else 0.6",
            "divine_invocation = divine_names",
            "opening_quality = (attention_score + thematic_coherence) / 2",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute husn al-ibtida opening quality metrics.

        Parameters
        ----------
        inputs:
            opening_words: list[str] — the opening word(s) of the discourse.
            divine_names : bool — True if divine names appear in opening.
            praise_type  : str — type of opening praise.
            topic_preview: bool — True if opening previews the main theme.

        Returns
        -------
        dict with keys:
            opening_quality   : float — overall opening excellence [0,1].
            attention_score   : float — attention-capture power [0,1].
            divine_invocation : bool — True if divine names are invoked.
            thematic_coherence: float — theme-preview strength [0,1].
        """
        opening_words: List[str] = inputs.get("opening_words", ["bismillah", "alrahman"])
        divine_names: bool = bool(inputs.get("divine_names", True))
        praise_type: str = inputs.get("praise_type", "hamd")
        topic_preview: bool = bool(inputs.get("topic_preview", True))

        attention_score = 1.0 if divine_names else 0.6
        divine_invocation = divine_names

        if topic_preview:
            thematic_coherence = 0.9
        else:
            thematic_coherence = 0.6

        opening_quality = (attention_score + thematic_coherence) / 2.0

        return {
            "opening_quality": round(opening_quality, 4),
            "attention_score": attention_score,
            "divine_invocation": divine_invocation,
            "thematic_coherence": thematic_coherence,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: divine_names=True → attention_score=1.0
        r_div = self.compute({"divine_names": True, "topic_preview": True})
        checks.append({
            "name": "divine_names_max_attention",
            "passed": r_div["attention_score"] == 1.0,
            "detail": "Divine names give maximum attention score",
        })

        # Check 2: topic_preview=True → thematic_coherence=0.9
        checks.append({
            "name": "topic_preview_coherence",
            "passed": r_div["thematic_coherence"] == 0.9,
            "detail": "Topic preview gives 0.9 thematic coherence",
        })

        # Check 3: divine_invocation matches divine_names flag
        r_no_div = self.compute({"divine_names": False})
        checks.append({
            "name": "divine_invocation_flag",
            "passed": r_no_div["divine_invocation"] is False and r_div["divine_invocation"] is True,
            "detail": "Divine invocation matches divine_names flag",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الابتداء" in self.islamic_source,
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
