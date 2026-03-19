#!/usr/bin/env python3
"""PolysemyQaraASemanticSpectrum: 6-dimensional semantic simplex for the Quranic root qara'a.

The root q-r-a' (قرأ) carries a rich semantic spectrum documented in Lisan al-Arab:
recite, read, collect, convey, announce, understand. This module implements a
Naive Bayes context classifier that distributes probability mass across the simplex
based on context words and grammatical form.
"""
from typing import Any, Dict, List, Optional
import math


class PolysemyQaraASemanticSpectrum:
    """6-dimensional semantic simplex with Naive Bayes disambiguation for root qara'a.

    Islamic source: اقْرَأْ بِاسْمِ رَبِّكَ (العلق:١) — لسان العرب: قرأ: جمع، تلا، أعلم، قال، بدا
    The first revealed word 'Iqra' encapsulates the full semantic richness of this root.
    """

    model_id = "QSM-720"
    islamic_source = "اقْرَأْ بِاسْمِ رَبِّكَ (العلق:١) — لسان العرب: قرأ: جمع، تلا، أعلم، قال، بدا"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    MEANINGS = ["recite", "read", "collect", "convey", "announce", "understand"]

    # Context word clues for each meaning
    CLUE_MAP = {
        "recite":     ["aloud", "voice", "quran", "prayer", "salah", "loud", "chant", "tilawa"],
        "read":       ["book", "text", "kitab", "scripture", "write", "pen", "qalam", "letter"],
        "collect":    ["gather", "jama", "together", "group", "assembly", "crowd", "congregation"],
        "convey":     ["message", "deliver", "send", "transmit", "risala", "prophet", "messenger"],
        "announce":   ["proclaim", "declare", "public", "tell", "inform", "news", "warn"],
        "understand": ["meaning", "comprehend", "insight", "grasp", "tadabbur", "reflect", "ponder"],
    }

    # Grammatical form priors
    FORM_PRIORS = {
        "imperative":    {"recite": 0.35, "read": 0.25, "understand": 0.15, "convey": 0.10, "announce": 0.10, "collect": 0.05},
        "past":          {"read": 0.30, "recite": 0.20, "convey": 0.20, "collect": 0.15, "announce": 0.10, "understand": 0.05},
        "present":       {"recite": 0.30, "read": 0.25, "understand": 0.20, "convey": 0.10, "collect": 0.10, "announce": 0.05},
        "verbal_noun":   {"recite": 0.30, "read": 0.30, "collect": 0.15, "understand": 0.10, "convey": 0.10, "announce": 0.05},
        "default":       {"recite": 0.25, "read": 0.20, "collect": 0.15, "convey": 0.15, "announce": 0.15, "understand": 0.10},
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Qara'a Semantic Spectrum"
        self.framework = "6-dimensional semantic simplex; Naive Bayes context classifier"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Semantic simplex: Δ⁵ = {p ∈ R⁶ | Σpᵢ = 1, pᵢ ≥ 0}",
            "Naive Bayes: P(mᵢ|ctx) ∝ P(mᵢ) · Π P(wⱼ|mᵢ)",
            "Shannon entropy: H = -Σ pᵢ log(pᵢ)",
            "Disambiguation confidence: max(pᵢ) after normalization",
            "Context likelihood: count(clues∩context) / |clues| per meaning",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "score(mᵢ) = prior(mᵢ | form) × (1 + clue_hits(mᵢ, ctx))",
            "p(mᵢ) = score(mᵢ) / Σ score(mⱼ)",
            "entropy = -Σ p(mᵢ) · log₂(p(mᵢ))",
            "confidence = max(p(mᵢ))",
            "dominant_meaning = argmax p(mᵢ)",
        ]

    def _count_clue_hits(self, meaning: str, context_words: List[str]) -> int:
        """Count how many clue words for a meaning appear in the context."""
        clues = set(self.CLUE_MAP.get(meaning, []))
        ctx_lower = {w.lower() for w in context_words}
        return len(clues & ctx_lower)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute semantic disambiguation for qara'a.

        Parameters
        ----------
        inputs:
            context_words    : list[str] — words surrounding the usage of qara'a.
            grammatical_form : str       — form of the verb (imperative/past/present/verbal_noun).

        Returns
        -------
        dict with keys:
            dominant_meaning         : str   — highest-probability meaning.
            meaning_scores           : dict  — probability for each of the 6 meanings.
            entropy                  : float — Shannon entropy of distribution (bits).
            disambiguation_confidence: float — max probability (confidence in dominant).
        """
        context_words: List[str] = inputs.get("context_words", [])
        grammatical_form: str = inputs.get("grammatical_form", "default")

        priors = self.FORM_PRIORS.get(grammatical_form, self.FORM_PRIORS["default"])

        # Compute unnormalised scores
        raw_scores = {}
        for meaning in self.MEANINGS:
            hits = self._count_clue_hits(meaning, context_words)
            raw_scores[meaning] = priors[meaning] * (1.0 + hits)

        total = sum(raw_scores.values())
        if total == 0:
            total = 1.0

        meaning_scores = {m: raw_scores[m] / total for m in self.MEANINGS}

        dominant_meaning = max(meaning_scores, key=lambda m: meaning_scores[m])
        disambiguation_confidence = meaning_scores[dominant_meaning]

        # Shannon entropy in bits
        entropy = 0.0
        for p in meaning_scores.values():
            if p > 0:
                entropy -= p * math.log2(p)

        return {
            "dominant_meaning": dominant_meaning,
            "meaning_scores": meaning_scores,
            "entropy": entropy,
            "disambiguation_confidence": disambiguation_confidence,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: strong clue reduces entropy
        r_no_ctx = self.compute({"context_words": [], "grammatical_form": "default"})
        r_with_ctx = self.compute({"context_words": ["book", "text", "kitab"], "grammatical_form": "default"})
        checks.append({
            "name": "clue_reduces_entropy",
            "passed": r_with_ctx["entropy"] <= r_no_ctx["entropy"],
            "detail": "Providing book/text clues should lower entropy toward 'read'",
        })

        # Check 2: meaning_scores sums to ~1
        total = sum(r_no_ctx["meaning_scores"].values())
        checks.append({
            "name": "simplex_constraint",
            "passed": abs(total - 1.0) < 1e-9,
            "detail": "Probability simplex must sum to 1",
        })

        # Check 3: confidence in [0,1]
        checks.append({
            "name": "confidence_range",
            "passed": 0.0 <= r_no_ctx["disambiguation_confidence"] <= 1.0,
            "detail": "Disambiguation confidence must be a probability",
        })

        # Check 4: book clue → 'read' is dominant
        checks.append({
            "name": "book_clue_dominant_read",
            "passed": r_with_ctx["dominant_meaning"] == "read",
            "detail": "Context words book/text/kitab should select 'read' meaning",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "العلق" in self.islamic_source,
            "detail": "Surah Al-Alaq reference is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    # ------------------------------------------------------------------
    # Corpus-connected data retrieval
    # ------------------------------------------------------------------

    def get_corpus_data(self) -> Dict[str, Any]:
        """Retrieve real corpus data for the root qara'a (قرأ).

        Returns
        -------
        dict with keys:
            verse_96_1       : dict       — verse record for Al-Alaq 96:1 ('Iqra').
            root_derivations : list[dict] — all word-corpus entries for root قرأ.
            derivation_count : int        — number of word tokens with this root.
            word_occurrences : list[dict] — occurrences of the exact word 'قرأ'.
            search_hits      : list[dict] — verses containing 'ٱقْرَأْ'.
        """
        from science.corpus_connector import CorpusConnector
        cc = CorpusConnector()
        verse = cc.get_verse(96, 1)
        root_derivs = cc.get_root_derivations("قرأ")
        word_occ = cc.get_word_occurrences("قرأ")
        search_hits = cc.search_arabic("ٱقْرَأْ")

        return {
            "verse_96_1": verse,
            "root_derivations": root_derivs,
            "derivation_count": len(root_derivs),
            "word_occurrences": word_occ,
            "search_hits": search_hits,
        }
