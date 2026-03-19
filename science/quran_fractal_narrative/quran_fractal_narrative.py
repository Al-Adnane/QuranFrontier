#!/usr/bin/env python3
"""QuranFractalNarrative: L-system / fractal model of Quranic narrative self-similarity.

The Quran returns repeatedly to a small set of master narrative templates — prophet
cycles, creation-judgment arcs, covenant-betrayal sequences — at multiple scales.
This module measures the fractal dimension of narrative repetition, the self-similarity
index, compression ratio, and whether narrative frequencies follow Zipf's law.
"""
from typing import Any, Dict, List, Optional
import math


class QuranFractalNarrative:
    """Fractal dimension and self-similarity analysis of Quranic narrative templates.

    Islamic source: Quran 11:120 (prophet stories for heart's firmness),
    18:1-8 (Kahf as meta-narrative), 12:3 (best of stories). Seven master templates
    are identified; their occurrence counts are used to compute D = log(N)/log(1/r).
    """

    model_id = "QSM-531"
    islamic_source = "Quran 11:120 (prophet stories); 18:1-8 (kahf meta-narrative); 12:3 (best of stories)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    MASTER_TEMPLATES = [
        "warning_cycle",
        "creation_judgment",
        "covenant_betrayal",
        "nature_signs",
        "eschatology",
        "virtue_story",
        "divine_names",
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Quran Fractal Narrative"
        self.framework = (
            "L-system / fractal dimension, self-similarity index, "
            "compression ratio, Zipf's law, narrative template analysis"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Fractal dimension: D = log(N) / log(1/r)",
            "Self-similarity index: S = max_template / total_narratives",
            "Compression ratio: C = unique_templates / total_narrative_instances",
            "Zipf law: rank * frequency = const",
            "Entropy: H = -Σ p_i * log(p_i)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Fractal dimension D = log(N)/log(1/r) where N=copies, r=scale",
            "Self-similarity index S = max_template / total_narratives",
            "Compression ratio C = unique_templates / total_narrative_instances",
            "Zipf law: rank * frequency = const",
            "Narrative entropy H = -Σ p_i * log2(p_i)",
        ]

    def _fractal_dimension(self, counts: List[int]) -> float:
        """Estimate box-counting fractal dimension from occurrence counts.

        Uses N = number of distinct templates, r = 1/total as scale,
        so D = log(N) / log(total).
        """
        n = len([c for c in counts if c > 0])
        total = sum(counts)
        if n <= 1 or total <= 1:
            return 0.0
        return math.log(n) / math.log(total)

    def _zipf_fit(self, counts: List[int]) -> Dict[str, float]:
        """Check how well the frequency distribution fits Zipf's law.

        Zipf: f(r) ∝ 1/r. Fit: log(f) = C - alpha * log(r).
        Returns alpha (should be ≈ 1 for pure Zipf) and R² of log-log fit.
        """
        sorted_counts = sorted(counts, reverse=True)
        n = len([c for c in sorted_counts if c > 0])
        if n < 2:
            return {"zipf_alpha": 0.0, "zipf_r2": 0.0, "zipf_const": 0.0}

        log_ranks = [math.log(r + 1) for r in range(n)]
        log_freqs = [math.log(max(1, sorted_counts[r])) for r in range(n)]

        # Simple linear regression on log-log
        lr = sum(log_ranks) / n
        lf = sum(log_freqs) / n
        ss_xy = sum((log_ranks[i] - lr) * (log_freqs[i] - lf) for i in range(n))
        ss_xx = sum((log_ranks[i] - lr) ** 2 for i in range(n))
        alpha = -ss_xy / ss_xx if ss_xx != 0 else 0.0
        intercept = lf - alpha * lr

        # R²
        predicted = [intercept + alpha * log_ranks[i] for i in range(n)]
        ss_res = sum((log_freqs[i] - predicted[i]) ** 2 for i in range(n))
        ss_tot = sum((log_freqs[i] - lf) ** 2 for i in range(n))
        r2 = 1.0 - ss_res / ss_tot if ss_tot != 0 else 1.0

        return {"zipf_alpha": alpha, "zipf_r2": r2, "zipf_const": math.exp(intercept)}

    def _narrative_entropy(self, counts: List[int]) -> float:
        """Compute Shannon entropy of narrative template distribution."""
        total = sum(counts)
        if total == 0:
            return 0.0
        entropy = 0.0
        for c in counts:
            if c > 0:
                p = c / total
                entropy -= p * math.log2(p)
        return entropy

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse narrative template structure for fractal self-similarity.

        Parameters
        ----------
        inputs:
            template_occurrences: Dict[str, int] -- counts per template.
            surah_count         : int             -- total number of surahs (default 114).

        Returns
        -------
        dict with keys:
            fractal_dimension   : D = log(N)/log(total).
            self_similarity     : S = max_count / total_instances.
            compression_ratio   : C = unique_templates / total_instances.
            narrative_entropy   : Shannon entropy of template distribution.
            zipf_alpha          : Zipf exponent (≈1 for ideal Zipf).
            zipf_r2             : R² of Zipf log-log fit.
            dominant_template   : template with highest occurrence count.
            total_instances     : sum of all occurrence counts.
            template_proportions: normalised probability per template.
        """
        default_occurrences = {
            "warning_cycle": 25,
            "creation_judgment": 18,
            "covenant_betrayal": 12,
            "nature_signs": 30,
            "eschatology": 20,
            "virtue_story": 15,
            "divine_names": 99,
        }
        template_occurrences: Dict[str, int] = dict(
            inputs.get("template_occurrences", default_occurrences)
        )
        surah_count: int = int(inputs.get("surah_count", 114))

        counts = [max(0, int(v)) for v in template_occurrences.values()]
        templates = list(template_occurrences.keys())
        total = sum(counts)
        n_unique = len([c for c in counts if c > 0])

        fractal_dim = self._fractal_dimension(counts)
        max_count = max(counts) if counts else 0
        self_similarity = max_count / total if total > 0 else 0.0
        compression_ratio = n_unique / total if total > 0 else 0.0
        entropy = self._narrative_entropy(counts)
        zipf = self._zipf_fit(counts)

        dominant_idx = counts.index(max_count) if counts else 0
        dominant_template = templates[dominant_idx] if templates else "unknown"

        proportions = {t: c / total if total > 0 else 0.0 for t, c in zip(templates, counts)}

        # Surah coverage: ratio of surahs covered by templates
        surah_coverage = min(1.0, total / surah_count) if surah_count > 0 else 0.0

        return {
            "fractal_dimension": fractal_dim,
            "self_similarity": self_similarity,
            "compression_ratio": compression_ratio,
            "narrative_entropy": entropy,
            "zipf_alpha": zipf["zipf_alpha"],
            "zipf_r2": zipf["zipf_r2"],
            "dominant_template": dominant_template,
            "total_instances": total,
            "template_proportions": proportions,
            "surah_coverage": surah_coverage,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({
            "template_occurrences": {
                "warning_cycle": 25, "creation_judgment": 18,
                "covenant_betrayal": 12, "nature_signs": 30,
                "eschatology": 20, "virtue_story": 15, "divine_names": 99,
            },
            "surah_count": 114,
        })

        # Check 1: fractal dimension is positive
        checks.append({
            "name": "fractal_dim_positive",
            "passed": r["fractal_dimension"] > 0,
            "detail": "Fractal dimension is positive for multi-template distribution",
        })

        # Check 2: self-similarity in (0, 1]
        checks.append({
            "name": "self_similarity_range",
            "passed": 0.0 < r["self_similarity"] <= 1.0,
            "detail": "Self-similarity index is in (0, 1]",
        })

        # Check 3: compression ratio in (0, 1]
        checks.append({
            "name": "compression_ratio_range",
            "passed": 0.0 < r["compression_ratio"] <= 1.0,
            "detail": "Compression ratio is in (0, 1]",
        })

        # Check 4: narrative entropy is positive
        checks.append({
            "name": "entropy_positive",
            "passed": r["narrative_entropy"] > 0,
            "detail": "Non-uniform distribution has positive entropy",
        })

        # Check 5: dominant template is divine_names (highest count = 99)
        checks.append({
            "name": "dominant_template",
            "passed": r["dominant_template"] == "divine_names",
            "detail": "Template with highest count (99) is correctly identified",
        })

        # Check 6: proportions sum to 1
        prop_sum = sum(r["template_proportions"].values())
        checks.append({
            "name": "proportions_sum",
            "passed": abs(prop_sum - 1.0) < 1e-9,
            "detail": "Template proportions sum to 1.0",
        })

        # Check 7: Islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
