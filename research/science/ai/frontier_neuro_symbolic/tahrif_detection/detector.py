"""
Tahrif Detection
================
Statistical detection of textual interpolations and distortions
in manuscript variants using string similarity and outlier detection.

Implements:
- Levenshtein (edit) distance between manuscript variants
- Character n-gram cosine similarity
- Statistical outlier detection for interpolation candidates
- Manuscript variant alignment scoring
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from collections import Counter


class TahrifDetector:
    """Detect textual distortion (tahrif) across manuscript variants.

    Uses string similarity metrics and statistical outlier detection
    to identify potential interpolations or corruptions in text traditions.
    """

    def __init__(self, ngram_size: int = 3, outlier_threshold: float = 2.0):
        """Initialize the tahrif detector.

        Args:
            ngram_size: Size of character n-grams for similarity computation.
            outlier_threshold: Z-score threshold for flagging outliers.
        """
        self.ngram_size = ngram_size
        self.outlier_threshold = outlier_threshold

    # ------------------------------------------------------------------ #
    #  Levenshtein distance                                               #
    # ------------------------------------------------------------------ #

    def levenshtein_distance(self, s1: str, s2: str) -> int:
        """Compute Levenshtein (edit) distance between two strings.

        Uses dynamic programming. O(nm) time and space.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Minimum number of single-character edits.
        """
        n, m = len(s1), len(s2)
        dp = np.zeros((n + 1, m + 1), dtype=int)
        dp[:, 0] = np.arange(n + 1)
        dp[0, :] = np.arange(m + 1)

        for i in range(1, n + 1):
            for j in range(1, m + 1):
                cost = 0 if s1[i - 1] == s2[j - 1] else 1
                dp[i, j] = min(
                    dp[i - 1, j] + 1,      # deletion
                    dp[i, j - 1] + 1,      # insertion
                    dp[i - 1, j - 1] + cost # substitution
                )
        return int(dp[n, m])

    def normalized_edit_distance(self, s1: str, s2: str) -> float:
        """Normalized Levenshtein distance in [0, 1].

        0 = identical, 1 = completely different.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Normalized distance.
        """
        if not s1 and not s2:
            return 0.0
        dist = self.levenshtein_distance(s1, s2)
        return dist / max(len(s1), len(s2))

    # ------------------------------------------------------------------ #
    #  Character n-gram similarity                                        #
    # ------------------------------------------------------------------ #

    def char_ngrams(self, text: str) -> Counter:
        """Extract character n-grams from text.

        Args:
            text: Input string.

        Returns:
            Counter of n-gram frequencies.
        """
        n = self.ngram_size
        if len(text) < n:
            return Counter({text: 1}) if text else Counter()
        return Counter(text[i:i + n] for i in range(len(text) - n + 1))

    def cosine_similarity(self, text1: str, text2: str) -> float:
        """Cosine similarity between character n-gram frequency vectors.

        Args:
            text1: First text.
            text2: Second text.

        Returns:
            Cosine similarity in [0, 1].
        """
        ngrams1 = self.char_ngrams(text1)
        ngrams2 = self.char_ngrams(text2)

        if not ngrams1 or not ngrams2:
            return 0.0

        all_ngrams = set(ngrams1.keys()) | set(ngrams2.keys())
        v1 = np.array([ngrams1.get(ng, 0) for ng in all_ngrams], dtype=float)
        v2 = np.array([ngrams2.get(ng, 0) for ng in all_ngrams], dtype=float)

        dot = np.dot(v1, v2)
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)

        if norm1 == 0 or norm2 == 0:
            return 0.0
        return float(dot / (norm1 * norm2))

    # ------------------------------------------------------------------ #
    #  Jaccard similarity                                                 #
    # ------------------------------------------------------------------ #

    def jaccard_similarity(self, text1: str, text2: str) -> float:
        """Jaccard similarity on character n-gram sets.

        J(A,B) = |A ∩ B| / |A ∪ B|

        Args:
            text1: First text.
            text2: Second text.

        Returns:
            Jaccard index in [0, 1].
        """
        set1 = set(self.char_ngrams(text1).keys())
        set2 = set(self.char_ngrams(text2).keys())
        if not set1 and not set2:
            return 1.0
        intersection = set1 & set2
        union = set1 | set2
        return len(intersection) / len(union)

    # ------------------------------------------------------------------ #
    #  Pairwise distance matrix                                           #
    # ------------------------------------------------------------------ #

    def pairwise_distances(
        self, variants: List[str], metric: str = "edit"
    ) -> np.ndarray:
        """Compute pairwise distance matrix across variants.

        Args:
            variants: List of text variants.
            metric: 'edit' for normalized Levenshtein, 'cosine' for 1-cosine.

        Returns:
            n x n distance matrix.
        """
        n = len(variants)
        D = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                if metric == "edit":
                    d = self.normalized_edit_distance(variants[i], variants[j])
                elif metric == "cosine":
                    d = 1.0 - self.cosine_similarity(variants[i], variants[j])
                else:
                    raise ValueError(f"Unknown metric: {metric}")
                D[i, j] = d
                D[j, i] = d
        return D

    # ------------------------------------------------------------------ #
    #  Outlier detection for interpolations                               #
    # ------------------------------------------------------------------ #

    def detect_outliers(self, variants: List[str], metric: str = "edit") -> Dict:
        """Detect interpolation candidates using statistical outlier detection.

        For each variant, compute its mean distance to all other variants.
        Variants whose mean distance exceeds μ + threshold * σ are flagged.

        Args:
            variants: List of text variants.
            metric: Distance metric ('edit' or 'cosine').

        Returns:
            Dict with distances, z-scores, and flagged outliers.
        """
        D = self.pairwise_distances(variants, metric)
        n = len(variants)

        # Mean distance of each variant to all others
        mean_dists = np.array([
            np.sum(D[i]) / (n - 1) if n > 1 else 0.0
            for i in range(n)
        ])

        mu = np.mean(mean_dists)
        sigma = np.std(mean_dists)

        if sigma < 1e-12:
            z_scores = np.zeros(n)
        else:
            z_scores = (mean_dists - mu) / sigma

        outliers = []
        for i in range(n):
            if z_scores[i] > self.outlier_threshold:
                outliers.append({
                    "index": i,
                    "text_preview": variants[i][:80],
                    "mean_distance": float(mean_dists[i]),
                    "z_score": float(z_scores[i]),
                })

        return {
            "n_variants": n,
            "metric": metric,
            "mean_distances": mean_dists.tolist(),
            "z_scores": z_scores.tolist(),
            "global_mean": float(mu),
            "global_std": float(sigma),
            "threshold": self.outlier_threshold,
            "outliers": outliers,
            "n_outliers": len(outliers),
        }

    # ------------------------------------------------------------------ #
    #  Segment-level interpolation detection                              #
    # ------------------------------------------------------------------ #

    def segment_analysis(
        self,
        reference: str,
        variant: str,
        window_size: int = 20,
        step: int = 5,
    ) -> Dict:
        """Sliding-window similarity to detect localized interpolations.

        Compares overlapping segments of the variant against the reference
        to find regions of anomalous dissimilarity.

        Args:
            reference: Reference text.
            variant: Variant text to analyze.
            window_size: Character window size.
            step: Step size for sliding window.

        Returns:
            Dict with per-segment scores and anomalous regions.
        """
        segments = []
        ref_len = len(reference)
        var_len = len(variant)

        positions = list(range(0, max(1, var_len - window_size + 1), step))
        similarities = []

        for pos in positions:
            seg = variant[pos:pos + window_size]
            # Find best matching segment in reference
            best_sim = 0.0
            for ref_pos in range(0, max(1, ref_len - window_size + 1), step):
                ref_seg = reference[ref_pos:ref_pos + window_size]
                sim = self.cosine_similarity(seg, ref_seg)
                best_sim = max(best_sim, sim)
            similarities.append(best_sim)
            segments.append({
                "position": pos,
                "text": seg,
                "best_similarity": float(best_sim),
            })

        sims = np.array(similarities)
        mu = np.mean(sims) if len(sims) > 0 else 0.0
        sigma = np.std(sims) if len(sims) > 0 else 0.0

        anomalous = []
        for i, seg in enumerate(segments):
            if sigma > 1e-12:
                z = (mu - sims[i]) / sigma  # low similarity = high z
                if z > self.outlier_threshold:
                    seg["z_score"] = float(z)
                    anomalous.append(seg)

        return {
            "window_size": window_size,
            "n_segments": len(segments),
            "mean_similarity": float(mu),
            "std_similarity": float(sigma),
            "anomalous_segments": anomalous,
            "n_anomalous": len(anomalous),
        }

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        reference: str = "",
        variants: Optional[List[str]] = None,
    ) -> Dict:
        """Run full tahrif detection analysis.

        If no texts provided, uses a built-in example with known interpolation.

        Args:
            reference: Reference (canonical) text.
            variants: List of manuscript variants to compare.

        Returns:
            Comprehensive detection results.
        """
        if not reference and not variants:
            # Demo: Arabic-like text with a known interpolation in variant 3
            reference = "bismillah al-rahman al-rahim alhamdulillahi rabbil alamin"
            variants = [
                "bismillah al-rahman al-rahim alhamdulillahi rabbil alamin",
                "bismillah al-rahman al-raheem alhamdulillahi rabbil aalamin",
                "bismillah alrahman alrahim alhamdulillahi rabbil alamin",
                "bismillah al-rahman al-rahim INSERTED_GLOSS alhamdulillahi rabbil alamin",
                "bismillah al-rahman al-rahim alhamdulillahi rabb al-alamin",
            ]

        all_texts = [reference] + (variants or [])

        # Pairwise analysis
        edit_outliers = self.detect_outliers(all_texts, metric="edit")
        cosine_outliers = self.detect_outliers(all_texts, metric="cosine")

        # Per-variant similarity to reference
        variant_scores = []
        for i, var in enumerate(variants or []):
            variant_scores.append({
                "variant_index": i,
                "text_preview": var[:80],
                "edit_distance": self.levenshtein_distance(reference, var),
                "normalized_edit": self.normalized_edit_distance(reference, var),
                "cosine_similarity": self.cosine_similarity(reference, var),
                "jaccard_similarity": self.jaccard_similarity(reference, var),
            })

        # Segment analysis on most distant variant
        seg_result = None
        if variants and edit_outliers["outliers"]:
            worst_idx = edit_outliers["outliers"][0]["index"]
            if worst_idx > 0:
                seg_result = self.segment_analysis(
                    reference, variants[worst_idx - 1]
                )

        return {
            "reference_preview": reference[:80],
            "n_variants": len(variants or []),
            "variant_scores": variant_scores,
            "edit_distance_outliers": edit_outliers,
            "cosine_outliers": cosine_outliers,
            "segment_analysis": seg_result,
        }
