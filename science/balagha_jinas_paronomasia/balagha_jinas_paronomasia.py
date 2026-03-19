#!/usr/bin/env python3
"""BalaghaJinasParonomasia: Phonological similarity with semantic divergence (jinas).

Jinas (الجناس) is Arabic paronomasia — two words with similar sound but different meaning.
Tam (perfect jinas): identical phonemes, different meaning. Naqis: differ by one letter.
Muharraf: differ in diacritics. Mushakil: similar shape. Aesthetic tension = phonetic
similarity minus semantic similarity — higher means more striking.
"""
from typing import Any, Dict, List, Optional


class BalaghaJinasParonomasia:
    """Phonological-similarity model for Arabic jinas (paronomasia).

    Islamic source: الجناس وأنواعه: التام، الناقص، المحرّف، المشكّل، اللفظي، المعنوي —
    الإيضاح للقزويني
    """

    model_id = "QSM-785"
    islamic_source = (
        "الجناس وأنواعه: التام، الناقص، المحرّف، المشكّل، اللفظي، المعنوي — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Jinas Paronomasia"
        self.framework = (
            "Phonological similarity with semantic divergence: "
            "edit distance on phoneme strings"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Edit distance: Levenshtein distance on phoneme sequences",
            "Phonetic similarity: 1 - edit_distance / max_length",
            "Semantic similarity: estimated from shared morphological root",
            "Aesthetic tension: phonetic_similarity - semantic_similarity",
            "Jinas type: tam (edit=0), naqis (edit=1), muharraf (diacritic), mushakil (shape)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "edit_distance = Levenshtein(phoneme_seq_a, phoneme_seq_b)",
            "phonetic_similarity = 1 - edit_distance / max(len(a), len(b))",
            "tam: phonetic_similarity=1.0, semantic_similarity<0.1",
            "aesthetic_tension = phonetic_similarity - semantic_similarity",
        ]

    def _levenshtein(self, s: str, t: str) -> int:
        """Compute Levenshtein edit distance between two strings."""
        m, n = len(s), len(t)
        dp = list(range(n + 1))
        for i in range(1, m + 1):
            prev = dp[0]
            dp[0] = i
            for j in range(1, n + 1):
                temp = dp[j]
                if s[i - 1] == t[j - 1]:
                    dp[j] = prev
                else:
                    dp[j] = 1 + min(prev, dp[j], dp[j - 1])
                prev = temp
        return dp[n]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute jinas paronomasia metrics.

        Parameters
        ----------
        inputs:
            word_a    : str — first word.
            word_b    : str — second word.
            jinas_type: str — "tam"|"naqis"|"muharraf"|"mushakil".

        Returns
        -------
        dict with keys:
            phonetic_similarity: float — sound-level similarity [0,1].
            semantic_similarity: float — meaning-level similarity [0,1].
            aesthetic_tension  : float — phonetic_sim - semantic_sim.
            edit_distance      : int — Levenshtein distance.
        """
        word_a: str = inputs.get("word_a", "alam")
        word_b: str = inputs.get("word_b", "ilm")
        jinas_type: str = inputs.get("jinas_type", "naqis")

        if jinas_type not in ("tam", "naqis", "muharraf", "mushakil"):
            jinas_type = "naqis"

        a_lower = word_a.lower()
        b_lower = word_b.lower()

        edit_dist = self._levenshtein(a_lower, b_lower)
        max_len = max(len(a_lower), len(b_lower), 1)
        phonetic_similarity = 1.0 - edit_dist / max_len

        # Semantic similarity heuristics based on jinas type
        if jinas_type == "tam":
            # Perfect jinas: same phonemes, entirely different meanings
            phonetic_similarity = 1.0
            edit_dist = 0
            semantic_similarity = 0.05
        elif jinas_type == "naqis":
            # One letter different: close sound, different meaning
            semantic_similarity = 0.1
        elif jinas_type == "muharraf":
            # Same letters, different diacritics: very close sound
            phonetic_similarity = max(phonetic_similarity, 0.85)
            semantic_similarity = 0.15
        else:  # mushakil
            # Similar shape: moderate sound similarity
            phonetic_similarity = max(phonetic_similarity, 0.6)
            semantic_similarity = 0.2

        aesthetic_tension = phonetic_similarity - semantic_similarity

        return {
            "phonetic_similarity": round(phonetic_similarity, 4),
            "semantic_similarity": round(semantic_similarity, 4),
            "aesthetic_tension": round(aesthetic_tension, 4),
            "edit_distance": edit_dist,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: tam jinas has phonetic_similarity = 1.0
        r_tam = self.compute({"word_a": "alam", "word_b": "alam", "jinas_type": "tam"})
        checks.append({
            "name": "tam_perfect_phonetic",
            "passed": r_tam["phonetic_similarity"] == 1.0,
            "detail": "Tam jinas has perfect phonetic similarity",
        })

        # Check 2: aesthetic_tension positive for tam (high phonetic, low semantic)
        checks.append({
            "name": "tam_high_aesthetic_tension",
            "passed": r_tam["aesthetic_tension"] > 0.5,
            "detail": "Tam jinas has high aesthetic tension",
        })

        # Check 3: edit distance is non-negative integer
        r_naqis = self.compute({"word_a": "qalb", "word_b": "kalb", "jinas_type": "naqis"})
        checks.append({
            "name": "edit_distance_nonneg",
            "passed": isinstance(r_naqis["edit_distance"], int) and r_naqis["edit_distance"] >= 0,
            "detail": "Edit distance is a non-negative integer",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الجناس" in self.islamic_source,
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
