#!/usr/bin/env python3
"""QirdPrimateEvolution: Qiradah (apes) phylogenetic distance model.

Qiradah (قردة) — apes mentioned in Al-Baqarah:65 and Al-Maidah:60. Modelled
as molecular phylogenetics: Jukes-Cantor distance and divergence time estimation
from nucleotide substitution rates.
"""
from typing import Any, Dict, List, Optional
import math


class QirdPrimateEvolution:
    """Phylogenetic distance model based on Jukes-Cantor correction.

    Islamic source: Al-Baqarah:65; Al-Maidah:60.
    Framework: Jukes-Cantor model, divergence time, neutral substitution rate.
    """

    model_id = "QSM-635"
    islamic_source = "Quran Al-Baqarah:65; Al-Maidah:60"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Neutral substitution rate mu (per site per year)
    MU_NEUTRAL = 1.3e-9  # human-chimp rate estimate

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qird Primate Evolution"
        self.framework = "Jukes-Cantor model, phylogenetic distance, divergence time estimation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Jukes-Cantor distance: d = -0.75 * ln(1 - (4/3)*p)",
            "Divergence time: t = d / (2 * mu)",
            "Proportion different sites: p = divergent_sites / total_sites",
            "Human-chimp: p ~ 0.012, t ~ 6 Mya",
            "mu_neutral ~ 1.3e-9 substitutions/site/year",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "d = -0.75 * ln(1 - (4/3) * p)",
            "t = d / (2 * mu)",
            "p = n_diff / n_total",
            "JC limit: p < 0.75",
            "human-chimp d ~ 0.012, t ~ 6e6 years",
        ]

    def jukes_cantor_distance(self, p: float) -> float:
        """Jukes-Cantor corrected distance from proportion differing sites p."""
        p = min(p, 0.7499)  # must be < 0.75
        p = max(p, 0.0)
        arg = 1.0 - (4.0 / 3.0) * p
        if arg <= 0:
            return float('inf')
        return -0.75 * math.log(arg)

    def divergence_time_years(self, d: float, mu: float = None) -> float:
        """Divergence time t = d / (2 * mu) in years."""
        if mu is None:
            mu = self.MU_NEUTRAL
        return d / (2.0 * max(mu, 1e-20))

    def proportion_different(self, n_diff: int, n_total: int) -> float:
        """p = n_diff / n_total."""
        return n_diff / max(n_total, 1)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute phylogenetic distance and divergence time.

        Parameters
        ----------
        inputs:
            p_observed     : float — proportion of different nucleotide sites (default 0.012)
            mu_per_site_yr : float — substitution rate (default 1.3e-9)

        Returns
        -------
        dict with jc_distance, divergence_time_years, divergence_time_mya.
        """
        p = float(inputs.get("p_observed", 0.012))
        mu = float(inputs.get("mu_per_site_yr", self.MU_NEUTRAL))

        d = self.jukes_cantor_distance(p)
        t = self.divergence_time_years(d, mu)

        return {
            "p_observed": p,
            "jc_distance": d,
            "divergence_time_years": t,
            "divergence_time_mya": t / 1e6,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # JC distance > raw p for p > 0 (correction for multiple hits)
        p = 0.05
        d = self.jukes_cantor_distance(p)
        checks.append({
            "name": "jc_corrects_upward",
            "passed": d > p,
            "detail": "JC correction increases raw distance for multiple-hit correction",
        })

        # Human-chimp: p=0.012 -> t ~ 6 Mya
        result = self.compute({"p_observed": 0.012})
        t_mya = result["divergence_time_mya"]
        checks.append({
            "name": "human_chimp_divergence",
            "passed": 4.0 < t_mya < 10.0,
            "detail": f"Human-chimp divergence ~{t_mya:.1f} Mya (expected ~6 Mya)",
        })

        # Distance monotone with p
        d1 = self.jukes_cantor_distance(0.01)
        d2 = self.jukes_cantor_distance(0.1)
        checks.append({
            "name": "distance_monotone",
            "passed": d2 > d1,
            "detail": "Higher p gives higher JC distance",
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
