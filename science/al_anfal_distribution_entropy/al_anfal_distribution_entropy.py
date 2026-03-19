#!/usr/bin/env python3
"""AlAnfalDistributionEntropy: Maximum entropy model of Al-Anfal distribution.

Surah Al-Anfal (8:1, 8:41) specifies that one-fifth (khums) of spoils go to
Allah/Prophet/designated parties and four-fifths go to the fighters. This
model applies the maximum entropy principle to the resulting allocation,
measuring the fairness and information content of the distribution.
"""
from typing import Any, Dict, List, Optional
import math


class AlAnfalDistributionEntropy:
    """Maximum entropy distribution model for Al-Anfal allocation.

    Islamic source: Quran 8:1, 8:41 — spoils of war: 1/5 for Allah/Prophet,
    4/5 for fighters.
    """

    model_id = "QSM-308"
    islamic_source = "Quran 8:1, 8:41 — spoils: 1/5 for Allah/Prophet, 4/5 for fighters"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Anfal Distribution Entropy"
        self.framework = "Maximum entropy distribution, fair allocation analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon entropy: H(p) = -sum_i p_i * log(p_i)",
            "Uniform distribution maximises entropy for fixed total",
            "Gini coefficient: G = (2*sum(i*v_i) - (n+1)*sum(v_i)) / (n*sum(v_i))",
            "Khums fraction: w = 0.2 (1/5 rule of Al-Anfal)",
            "Fighter share: (1-w)*total / n_fighters each",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "khums = khums_fraction * total",
            "fighter_share = (1 - khums_fraction) * total / n_fighters",
            "H(p) = -sum p_i * log(p_i)  (Shannon entropy of share distribution)",
            "G = Gini coefficient of distribution",
            "anfal_score = H(p) / log(n+1) * (1 - G)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Al-Anfal allocation and entropy statistics.

        Parameters
        ----------
        inputs:
            total          : float — total spoils/resources (default 100.0).
            n_fighters     : int   — number of fighters sharing 4/5 (default 10).
            khums_fraction : float — fraction for khums (default 0.2).

        Returns
        -------
        dict with keys:
            khums        : float — amount reserved as khums.
            fighter_share: float — share per fighter.
            entropy      : float — Shannon entropy of the allocation distribution.
            gini         : float — Gini coefficient of distribution.
            anfal_score  : float — normalised fairness-entropy measure [0,1].
        """
        total: float = float(inputs.get("total", 100.0))
        n_fighters: int = max(1, int(inputs.get("n_fighters", 10)))
        khums_fraction: float = float(inputs.get("khums_fraction", 0.2))

        khums_fraction = max(0.0, min(1.0, khums_fraction))

        khums = khums_fraction * total
        remainder = (1.0 - khums_fraction) * total
        fighter_share = remainder / n_fighters

        # Build probability distribution over (n_fighters + 1) recipients
        # 1 khums recipient + n_fighters
        total_val = total if total != 0 else 1.0
        probs = [khums / total_val] + [fighter_share / total_val] * n_fighters

        # Shannon entropy
        entropy = 0.0
        for p in probs:
            if p > 0:
                entropy -= p * math.log(p)

        # Gini coefficient
        n = len(probs)
        sorted_probs = sorted(probs)
        gini_num = sum((2 * (i + 1) - n - 1) * v for i, v in enumerate(sorted_probs))
        gini = abs(gini_num) / (n * sum(sorted_probs)) if sum(sorted_probs) > 0 else 0.0

        # Anfal score
        max_entropy = math.log(n) if n > 1 else 1.0
        anfal_score = min(1.0, (entropy / max_entropy) * (1.0 - gini)) if max_entropy > 0 else 0.0

        return {
            "khums": khums,
            "fighter_share": fighter_share,
            "entropy": entropy,
            "gini": gini,
            "anfal_score": anfal_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"total": 100.0, "n_fighters": 10, "khums_fraction": 0.2})

        checks.append({
            "name": "khums_correct",
            "passed": abs(r["khums"] - 20.0) < 1e-9,
            "detail": "Khums = 0.2 * 100 = 20",
        })
        checks.append({
            "name": "fighter_share_correct",
            "passed": abs(r["fighter_share"] - 8.0) < 1e-9,
            "detail": "Fighter share = 80/10 = 8",
        })
        checks.append({
            "name": "entropy_positive",
            "passed": r["entropy"] > 0,
            "detail": "Shannon entropy is positive for non-uniform distribution",
        })
        checks.append({
            "name": "anfal_score_range",
            "passed": 0.0 <= r["anfal_score"] <= 1.0,
            "detail": "Anfal score is in [0,1]",
        })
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
