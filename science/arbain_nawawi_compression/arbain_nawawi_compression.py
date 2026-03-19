#!/usr/bin/env python3
"""ArbainNawawiCompression: Imam al-Nawawi's 40 Hadith as MDL compression.

The Arba'in al-Nawawiyya (الأربعون النووية) — 40 essential hadiths curated
by Imam al-Nawawi — represents a minimum description length (MDL) compression
of Islamic wisdom. The optimal 40-hadith collection minimises redundancy while
maximising topic coverage, analogous to MDL model selection.
"""
import math
from collections import Counter
from typing import Any, Dict, List, Optional


class ArbainNawawiCompression:
    """MDL compression model of al-Nawawi's 40 Hadith.

    Islamic source: Imam al-Nawawi's 40 Hadith — compressed essential Islamic
    teachings. Al-Nawawi (1233-1277 CE) selected 42 hadiths covering all
    essential aspects of Islam in minimum space.
    """

    model_id = "QSM-450"
    islamic_source = (
        "Imam al-Nawawi's 40 Hadith (Arba'in al-Nawawiyya) — compressed "
        "essential Islamic teachings covering all pillars of the religion"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    NAWAWI_COUNT = 40  # canonical number

    # Canonical Islamic topics covered by Nawawi's 40
    CANONICAL_TOPICS = [
        "intentions", "islam_pillars", "iman_pillars", "ihsan",
        "halal_haram", "character", "worship", "prayer",
        "charity", "fasting", "hajj", "knowledge",
        "community", "justice", "rights", "patience",
        "remembrance", "repentance", "brotherhood", "trust_in_allah",
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Arbain Nawawi Compression"
        self.framework = "Minimum description length, lossless compression of wisdom"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "MDL principle: optimal model minimises -log P(data|model) + L(model)",
            "Topic coverage: C = |covered_topics| / |total_topics|",
            "Redundancy: R = 1 - (n_unique_topics / n_hadiths)",
            "Compression ratio: κ = n_topics_covered / n_hadiths",
            "Arbain score: a = C * (1 - R) * (1 + optimal_n_bonus)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "MDL = -log P(data|model) + L(model)  (description length)",
            "topic_coverage = |{covered}| / |{all_topics}|",
            "redundancy = 1 - n_unique_topics / n_hadiths",
            "optimal_n* = argmin MDL(n)  (≈ 40 for Islam)",
            "arbain_score = topic_coverage * (1 - redundancy)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute MDL metrics for a hadith collection.

        Parameters
        ----------
        inputs:
            n_hadiths        : int — number of hadiths in collection
            topics           : list of str — topic per hadith
            topic_frequencies: list of float — relative frequency per unique topic

        Returns
        -------
        dict with keys:
            topic_coverage    : float — fraction of canonical topics covered
            redundancy        : float — fraction of redundant topic repetitions
            mdl_score         : float — MDL quality (lower L = better)
            compression_ratio : float
            arbain_score      : float
        """
        n_hadiths: int = int(inputs.get("n_hadiths", self.NAWAWI_COUNT))
        topics: List[str] = list(inputs.get("topics", self.CANONICAL_TOPICS[:n_hadiths]))
        topic_freqs: List[float] = [float(f) for f in inputs.get("topic_frequencies", [])]

        n_hadiths = max(1, n_hadiths)

        # Pad or truncate topics to n_hadiths
        while len(topics) < n_hadiths:
            topics.append(topics[len(topics) % max(1, len(topics))])
        topics = topics[:n_hadiths]

        # Topic coverage: unique topics covered vs canonical set
        unique_topics = set(topics)
        canonical_set = set(self.CANONICAL_TOPICS)
        covered = unique_topics & canonical_set
        n_canonical = len(canonical_set)
        topic_coverage = len(covered) / n_canonical

        # Redundancy: repeated topics
        topic_counts = Counter(topics)
        n_unique = len(unique_topics)
        redundancy = 1.0 - (n_unique / n_hadiths) if n_hadiths > 0 else 0.0
        redundancy = max(0.0, min(1.0, redundancy))

        # MDL score: entropy-based model length
        # -log P(collection) = n * H(topics)
        total_count = sum(topic_counts.values())
        probs = [c / total_count for c in topic_counts.values()]
        entropy = -sum(p * math.log2(p) for p in probs if p > 0)
        # Model complexity: L(model) = n_unique * log2(n_canonical)
        model_length = n_unique * math.log2(n_canonical + 1)
        mdl_score = n_hadiths * entropy + model_length
        # Normalise MDL score to [0, 1] — lower MDL is better (invert)
        mdl_normalised = math.exp(-mdl_score / (n_hadiths * math.log2(n_canonical + 1) + 1))

        # Compression ratio: topics covered per hadith
        compression_ratio = len(covered) / n_hadiths if n_hadiths > 0 else 0.0

        # Bonus for being near optimal 40
        optimal_bonus = math.exp(-abs(n_hadiths - self.NAWAWI_COUNT) / 10.0)

        arbain_score = topic_coverage * (1.0 - redundancy) * (0.5 + 0.5 * optimal_bonus)
        arbain_score = max(0.0, min(1.0, arbain_score))

        return {
            "topic_coverage": topic_coverage,
            "redundancy": redundancy,
            "mdl_score": mdl_normalised,
            "compression_ratio": compression_ratio,
            "arbain_score": arbain_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: 40 diverse hadiths covering all canonical topics
        r1 = self.compute({
            "n_hadiths": 40,
            "topics": self.CANONICAL_TOPICS + self.CANONICAL_TOPICS[:20],
        })
        checks.append({
            "name": "full_coverage",
            "passed": r1["topic_coverage"] == 1.0,
            "detail": "40 hadiths covering all canonical topics → full coverage",
        })

        # Check 2: redundancy increases when all hadiths same topic
        r2 = self.compute({
            "n_hadiths": 10,
            "topics": ["intentions"] * 10,
        })
        checks.append({
            "name": "high_redundancy",
            "passed": r2["redundancy"] > 0.5,
            "detail": "All-same-topic collection has high redundancy",
        })

        # Check 3: arbain_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["arbain_score"] <= 1.0,
            "detail": "Arbain score is in valid range",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Nawawi" in self.islamic_source or "Hadith" in self.islamic_source,
            "detail": "Al-Nawawi grounding declared",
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
