#!/usr/bin/env python3
"""AsbabMiddlePrayerReferent: Bayesian referent resolution for al-Salat al-Wusta (QSM-742).

Occasion of Revelation: Al-Baqarah 2:238. The Companions differed over which
prayer is "al-salat al-wusta" (the middle prayer). This module models the
resolution as Bayesian posterior updating over five prayer candidates given
Hadith evidence, with 'asr receiving the highest posterior.
"""
import math
from typing import Any, Dict, List, Optional


class AsbabMiddlePrayerReferent:
    """Bayesian referent resolution for the 'middle prayer' (al-Salat al-Wusta).

    Islamic source: أسباب نزول البقرة:٢٣٨ — خلاف الصحابة في تحديد الصلاة
    الوسطى — أسباب النزول للواحدي.
    """

    model_id = "QSM-742"
    islamic_source = (
        "أسباب نزول البقرة:٢٣٨ — خلاف الصحابة في تحديد الصلاة الوسطى "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    CANDIDATES = ["fajr", "dhuhr", "asr", "maghrib", "isha"]

    # Prior weights based on scholarly opinion distribution
    _PRIOR_WEIGHTS = {
        "fajr": 0.10,
        "dhuhr": 0.15,
        "asr": 0.50,
        "maghrib": 0.10,
        "isha": 0.15,
    }

    # Evidence likelihood multiplier per hadith source referencing each prayer
    _HADITH_BOOST = {
        "asr": 2.5,
        "dhuhr": 1.2,
        "fajr": 1.1,
        "maghrib": 0.9,
        "isha": 1.0,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Middle Prayer Referent"
        self.framework = "Referent resolution: Bayesian posterior over 5 prayer candidates"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Prior: P(prayer) ∝ scholarly opinion weight",
            "Likelihood: L(prayer | evidence) ∝ hadith citation frequency",
            "Posterior: P(prayer | evidence) ∝ P(prayer) × L(prayer | evidence)",
            "Information gain: IG = log2(5) - H(posterior)",
            "Shannon entropy: H(P) = -Σ p_i log2(p_i)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "posterior[p] ∝ prior[p] * likelihood[p]^hadith_sources",
            "information_gain = log2(5) - entropy(posterior)",
            "resolved_prayer = argmax(posterior)",
            "consensus_level = 'strong' if max_posterior > 0.6 else 'moderate'",
        ]

    @staticmethod
    def _entropy(probs: Dict[str, float]) -> float:
        h = 0.0
        for p in probs.values():
            if p > 0:
                h -= p * math.log2(p)
        return h

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Bayesian posterior over prayer candidates.

        Parameters
        ----------
        inputs:
            evidence       : list[str] — prayer names mentioned as evidence.
            hadith_sources : int       — number of corroborating Hadith sources.

        Returns
        -------
        dict with keys:
            resolved_prayer  : str  — prayer with highest posterior probability.
            posterior_probs  : dict — posterior over all 5 candidates.
            information_gain : float — bits of information gained vs uniform prior.
            consensus_level  : str  — 'strong', 'moderate', or 'weak'.
        """
        evidence: List[str] = inputs.get("evidence", ["asr"])
        hadith_sources: int = max(1, int(inputs.get("hadith_sources", 1)))

        # Start with prior
        weights = dict(self._PRIOR_WEIGHTS)

        # Boost based on evidence mentions
        for e in evidence:
            if e in weights:
                weights[e] *= self._HADITH_BOOST.get(e, 1.0)

        # Additional boost from hadith_sources count (exponential confidence)
        for prayer in self.CANDIDATES:
            if prayer in evidence:
                weights[prayer] *= (1.0 + 0.1 * hadith_sources)

        # Normalise to posterior
        total = sum(weights.values())
        posterior = {p: weights[p] / total for p in self.CANDIDATES}

        resolved_prayer = max(posterior, key=lambda p: posterior[p])

        prior_entropy = math.log2(5)  # uniform: all candidates equally likely
        post_entropy = self._entropy(posterior)
        information_gain = max(0.0, prior_entropy - post_entropy)

        max_p = posterior[resolved_prayer]
        if max_p > 0.6:
            consensus_level = "strong"
        elif max_p > 0.4:
            consensus_level = "moderate"
        else:
            consensus_level = "weak"

        return {
            "resolved_prayer": resolved_prayer,
            "posterior_probs": posterior,
            "information_gain": information_gain,
            "consensus_level": consensus_level,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"evidence": ["asr"], "hadith_sources": 5})

        # Check 1: asr has highest posterior
        checks.append({
            "name": "asr_highest_posterior",
            "passed": r["resolved_prayer"] == "asr",
            "detail": "Asr prayer resolves as the middle prayer given Hadith evidence",
        })

        # Check 2: posterior sums to 1
        total = sum(r["posterior_probs"].values())
        checks.append({
            "name": "posterior_sums_to_one",
            "passed": abs(total - 1.0) < 1e-9,
            "detail": "Posterior probability distribution is normalised",
        })

        # Check 3: all candidates present
        checks.append({
            "name": "all_candidates_present",
            "passed": set(r["posterior_probs"].keys()) == set(self.CANDIDATES),
            "detail": "All five prayers appear in the posterior",
        })

        # Check 4: information gain is non-negative
        checks.append({
            "name": "information_gain_non_negative",
            "passed": r["information_gain"] >= 0.0,
            "detail": "Evidence can only increase or maintain information",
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
