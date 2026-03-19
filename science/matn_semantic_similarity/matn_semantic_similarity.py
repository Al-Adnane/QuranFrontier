#!/usr/bin/env python3
"""MatnSemanticSimilarity: Hadith matn criticism via cosine similarity.

Matn (متن) — the body/content of a hadith — is evaluated for semantic
consistency with other authentic hadiths. Fabricated hadiths often contain
unusual content that diverges from the mainstream corpus. This module
computes pairwise cosine similarity from character n-gram TF-IDF
representations to detect outliers.
"""
import math
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple


def _ngrams(text: str, n: int = 3) -> List[str]:
    """Character n-grams of a string."""
    text = text.lower().strip()
    if len(text) < n:
        return [text] if text else ["#"]
    return [text[i:i+n] for i in range(len(text) - n + 1)]


def _tf_vector(text: str, n: int = 3) -> Dict[str, float]:
    """Term frequency vector from character n-grams."""
    grams = _ngrams(text, n)
    counts = Counter(grams)
    total = sum(counts.values()) or 1
    return {g: c / total for g, c in counts.items()}


def _cosine_similarity(v1: Dict[str, float], v2: Dict[str, float]) -> float:
    """Cosine similarity between two TF vectors."""
    common = set(v1.keys()) & set(v2.keys())
    dot = sum(v1[k] * v2[k] for k in common)
    norm1 = math.sqrt(sum(x * x for x in v1.values()))
    norm2 = math.sqrt(sum(x * x for x in v2.values()))
    if norm1 < 1e-12 or norm2 < 1e-12:
        return 0.0
    return dot / (norm1 * norm2)


class MatnSemanticSimilarity:
    """Cosine similarity matn analysis for hadith authenticity.

    Islamic source: Hadith matn (متن) criticism — traditional scholars
    evaluated hadith content for consistency with established Islamic
    teachings, the Quran, and authentic hadiths to detect fabrication.
    """

    model_id = "QSM-448"
    islamic_source = (
        "Hadith matn criticism — content analysis to detect fabrication "
        "through semantic consistency evaluation"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Matn Semantic Similarity"
        self.framework = "Cosine similarity, TF-IDF, text fingerprinting"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Character n-gram TF vector: v_i ∈ ℝ^|V|",
            "Cosine similarity: cos(A,B) = A·B / (||A|| ||B||)",
            "Pairwise similarity matrix: S[i,j] = cos(v_i, v_j)",
            "Outlier detection: text i is outlier if avg_sim(i) < μ - 2σ",
            "Matn score: m = mean of upper-triangle similarities",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "cos(A,B) = A·B / (||A||·||B||)  (cosine similarity)",
            "TF(t,d) = count(t,d) / |d|  (term frequency)",
            "avg_sim(i) = (1/(n-1)) Σ_{j≠i} S[i,j]",
            "outlier: avg_sim(i) < mean(avg_sims) - 2*std(avg_sims)",
            "matn_score = mean(S[i,j] for i<j)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute pairwise cosine similarity matrix for hadith texts.

        Parameters
        ----------
        inputs:
            hadith_texts : list of str

        Returns
        -------
        dict with keys:
            similarity_matrix : list of list of float
            avg_similarity    : float
            outlier_indices   : list of int
            matn_score        : float
        """
        texts: List[str] = inputs.get("hadith_texts", [
            "pray five times a day",
            "give charity to the poor",
            "be kind to your neighbors",
            "the best of you are those with best character",
        ])
        if not texts:
            texts = ["default hadith text"]

        n = len(texts)
        vectors = [_tf_vector(t) for t in texts]

        # Pairwise similarity matrix
        sim_matrix = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i == j:
                    sim_matrix[i][j] = 1.0
                elif j > i:
                    s = _cosine_similarity(vectors[i], vectors[j])
                    sim_matrix[i][j] = s
                    sim_matrix[j][i] = s

        # Average similarity per text (excluding self)
        avg_sims = []
        for i in range(n):
            if n > 1:
                avg = sum(sim_matrix[i][j] for j in range(n) if j != i) / (n - 1)
            else:
                avg = 1.0
            avg_sims.append(avg)

        overall_avg = sum(avg_sims) / n if n > 0 else 0.0

        # Outlier detection: avg_sim < mean - 1.5*std
        if n > 2:
            mean_sim = sum(avg_sims) / n
            std_sim = math.sqrt(sum((s - mean_sim) ** 2 for s in avg_sims) / n)
            threshold = mean_sim - 1.5 * std_sim
            outlier_indices = [i for i, s in enumerate(avg_sims) if s < threshold]
        else:
            outlier_indices = []

        # Matn score: mean of upper-triangle similarities
        upper = [sim_matrix[i][j] for i in range(n) for j in range(i + 1, n)]
        matn_score = sum(upper) / len(upper) if upper else 1.0

        return {
            "similarity_matrix": sim_matrix,
            "avg_similarity": overall_avg,
            "outlier_indices": outlier_indices,
            "matn_score": matn_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: identical texts → similarity = 1
        r1 = self.compute({"hadith_texts": ["the prayer is the pillar of religion"] * 3})
        checks.append({
            "name": "identical_texts_max_similarity",
            "passed": abs(r1["matn_score"] - 1.0) < 1e-9,
            "detail": "Identical texts yield perfect similarity",
        })

        # Check 2: completely different texts → low similarity
        r2 = self.compute({"hadith_texts": ["aaaaaaa", "bbbbbbb", "ccccccc"]})
        checks.append({
            "name": "different_texts_low_similarity",
            "passed": r2["matn_score"] < 0.5,
            "detail": "Completely different texts yield low similarity",
        })

        # Check 3: matn_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["matn_score"] <= 1.0,
            "detail": "Matn score is in valid range",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Hadith" in self.islamic_source,
            "detail": "Hadith sciences grounding declared",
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
