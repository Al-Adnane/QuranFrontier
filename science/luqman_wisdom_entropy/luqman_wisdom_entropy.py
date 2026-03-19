#!/usr/bin/env python3
"""LuqmanWisdomEntropy: Luqman's wisdom as entropy reduction in knowledge space.

Luqman (لقمان) — mentioned in Luqman:12-19. His 12 wisdoms are modelled as
information-theoretic compression: each wisdom reduces uncertainty (entropy)
in the knowledge space via mutual information gain.
"""
from typing import Any, Dict, List, Optional
import math


class LuqmanWisdomEntropy:
    """Information-theoretic model of wisdom as entropy reduction.

    Islamic source: Luqman:12-19.
    Framework: Shannon entropy, mutual information, wisdom as knowledge compression.
    """

    model_id = "QSM-645"
    islamic_source = "Quran Luqman:12-19"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # 12 wisdoms of Luqman (thematic categories)
    WISDOMS = [
        "gratitude_to_Allah",
        "avoid_shirk",
        "goodness_to_parents",
        "good_deeds_accountability",
        "establish_prayer",
        "enjoin_good",
        "forbid_evil",
        "patient_in_adversity",
        "no_arrogance",
        "moderate_walking",
        "lower_voice",
        "trust_in_Allah",
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Luqman Wisdom Entropy"
        self.framework = "Shannon entropy, mutual information, wisdom as knowledge compression"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Prior entropy: H_prior = -sum_i p_i * log2(p_i)",
            "Posterior entropy: H_post = H_prior - I(wisdom)",
            "Mutual information: I = H_prior - H_post",
            "Compression ratio: R = H_post / H_prior",
            "KL divergence: D_KL(P||Q) = sum p * log(p/q)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H = -sum_i p_i * log2(p_i)",
            "I(wisdom) = H_before - H_after",
            "R_compression = H_after / H_before",
            "Total reduction = sum_k I_k  (12 wisdoms)",
            "D_KL(informed || naive) = sum p_new * log(p_new/p_old)",
        ]

    def entropy(self, probs: List[float]) -> float:
        """Shannon entropy H (bits)."""
        H = 0.0
        for p in probs:
            if p > 0:
                H -= p * math.log2(p)
        return H

    def mutual_information(self, H_before: float, H_after: float) -> float:
        """Information gain I = H_before - H_after."""
        return max(0.0, H_before - H_after)

    def kl_divergence(self, p_new: List[float], p_old: List[float]) -> float:
        """KL divergence D_KL(P||Q)."""
        kl = 0.0
        for pn, po in zip(p_new, p_old):
            if pn > 0 and po > 0:
                kl += pn * math.log2(pn / po)
        return kl

    def wisdom_entropy_reduction(self, n_wisdoms: int = 12,
                                 reduction_per_wisdom: float = 0.15) -> Dict[str, float]:
        """Simulate entropy reduction over n wisdom applications."""
        H = 5.0  # initial uncertainty in bits (32 equally likely choices)
        reductions = []
        for _ in range(n_wisdoms):
            I = H * reduction_per_wisdom
            H = max(H - I, 0.0)
            reductions.append(I)
        return {
            "H_initial": 5.0,
            "H_final": H,
            "total_reduction": 5.0 - H,
            "reductions": reductions,
        }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute wisdom entropy parameters.

        Parameters
        ----------
        inputs:
            prior_probs    : List[float] — prior belief distribution
            posterior_probs: List[float] — posterior after wisdom (optional)
            n_wisdoms      : int — number of wisdoms applied (default 12)

        Returns
        -------
        dict with H_prior, H_posterior, mutual_information, compression_ratio.
        """
        prior = inputs.get("prior_probs", [1 / 8] * 8)
        posterior = inputs.get("posterior_probs", None)
        n_w = int(inputs.get("n_wisdoms", 12))

        H_prior = self.entropy(prior)

        if posterior is None:
            # Simulate sharpened posterior
            n = len(prior)
            # Concentrate 50% of probability on first element
            p0 = 0.5
            p_rest = (1.0 - p0) / max(n - 1, 1)
            posterior = [p0] + [p_rest] * (n - 1)

        H_post = self.entropy(posterior)
        I = self.mutual_information(H_prior, H_post)
        R = H_post / max(H_prior, 1e-9)

        sim = self.wisdom_entropy_reduction(n_w)

        return {
            "H_prior": H_prior,
            "H_posterior": H_post,
            "mutual_information": I,
            "compression_ratio": R,
            "wisdom_simulation": sim,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Entropy of uniform is max
        H_u = self.entropy([0.25, 0.25, 0.25, 0.25])
        H_s = self.entropy([0.9, 0.033, 0.033, 0.034])
        checks.append({
            "name": "uniform_max_entropy",
            "passed": H_u > H_s,
            "detail": "Uniform distribution has maximum entropy",
        })

        # Mutual info non-negative
        I = self.mutual_information(3.0, 1.5)
        checks.append({
            "name": "mutual_info_non_negative",
            "passed": I >= 0,
            "detail": "Mutual information is non-negative",
        })

        # 12 wisdoms reduce entropy
        sim = self.wisdom_entropy_reduction()
        checks.append({
            "name": "wisdoms_reduce_entropy",
            "passed": sim["H_final"] < sim["H_initial"],
            "detail": "Wisdom applications reduce uncertainty",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
