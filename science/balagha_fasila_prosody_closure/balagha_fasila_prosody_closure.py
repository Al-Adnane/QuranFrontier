#!/usr/bin/env python3
"""BalaghaFasilaProsodyClosure: Prosodic closure analysis of Quranic verse endings.

Fasila (الفاصلة) refers to the rhythmic endings of Quranic verses — analogous to
rhyme but with deeper phonetic patterning. The dominant ending phoneme, rhyme
consistency, and closure score characterize the prosodic unity of a surah or passage.
"""
from typing import Any, Dict, List, Optional


class BalaghaFasilaProsodyClosure:
    """Prosodic-closure model for Quranic fasila (verse-end rhyme).

    Islamic source: الفاصلة — وقف الآيات القرآنية وخصائصها الصوتية —
    الإتقان للسيوطي، البرهان للزركشي
    """

    model_id = "QSM-786"
    islamic_source = (
        "الفاصلة — وقف الآيات القرآنية وخصائصها الصوتية — "
        "الإتقان للسيوطي، البرهان للزركشي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Fasila Prosody Closure"
        self.framework = (
            "Prosodic closure: verse-ending phonemes as spectral resonance pattern"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Rhyme consistency: fraction of endings sharing dominant phoneme",
            "Dominant rhyme: mode of terminal phoneme distribution",
            "Phoneme frequency: count of each terminal phoneme",
            "Closure score: rhyme_consistency * 2 - 1 (range [-1, 1])",
            "Spectral resonance: harmonic density of repeated phoneme",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "terminal_phoneme = last_char(verse_ending)",
            "rhyme_consistency = count(terminal == dominant) / total_verses",
            "dominant_rhyme = mode(terminal_phonemes)",
            "closure_score = rhyme_consistency * 2 - 1",
        ]

    def _terminal_phoneme(self, word: str) -> str:
        """Extract terminal phoneme (last non-whitespace character)."""
        word = word.strip()
        return word[-1] if word else ""

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute fasila prosodic closure metrics.

        Parameters
        ----------
        inputs:
            verse_endings: list[str] — final words of consecutive verses.
            surah        : str — surah name for context.

        Returns
        -------
        dict with keys:
            dominant_rhyme    : str — most frequent terminal phoneme.
            rhyme_consistency : float — fraction sharing dominant phoneme [0,1].
            phoneme_frequency : dict — frequency of each terminal phoneme.
            closure_score     : float — prosodic closure measure [-1,1].
        """
        verse_endings: List[str] = inputs.get("verse_endings", ["rahman", "rahim", "karim"])
        surah: str = inputs.get("surah", "unspecified")

        if not verse_endings:
            verse_endings = ["a"]

        terminals = [self._terminal_phoneme(w) for w in verse_endings]
        terminals = [t for t in terminals if t]

        if not terminals:
            return {
                "dominant_rhyme": "",
                "rhyme_consistency": 0.0,
                "phoneme_frequency": {},
                "closure_score": -1.0,
            }

        # Frequency count
        freq: Dict[str, int] = {}
        for t in terminals:
            freq[t] = freq.get(t, 0) + 1

        # Dominant rhyme
        dominant = max(freq, key=lambda k: freq[k])

        # Consistency
        rhyme_consistency = freq[dominant] / len(terminals)

        # Closure score
        closure_score = rhyme_consistency * 2 - 1

        return {
            "dominant_rhyme": dominant,
            "rhyme_consistency": round(rhyme_consistency, 4),
            "phoneme_frequency": freq,
            "closure_score": round(closure_score, 4),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: perfect rhyme → consistency=1.0, closure_score=1.0
        # rahim, karim, halim all end in 'm'
        r1 = self.compute({"verse_endings": ["rahim", "karim", "halim"]})
        checks.append({
            "name": "perfect_rhyme_consistency",
            "passed": r1["rhyme_consistency"] == 1.0,
            "detail": "All verses with same ending give consistency=1.0",
        })

        # Check 2: closure_score range [-1, 1]
        checks.append({
            "name": "closure_score_range",
            "passed": -1.0 <= r1["closure_score"] <= 1.0,
            "detail": "Closure score is in [-1, 1]",
        })

        # Check 3: phoneme_frequency sums to total verses
        checks.append({
            "name": "frequency_sums_to_total",
            "passed": sum(r1["phoneme_frequency"].values()) == len(["rahim", "karim", "halim"]),
            "detail": "Phoneme frequencies sum to verse count",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الفاصلة" in self.islamic_source,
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
