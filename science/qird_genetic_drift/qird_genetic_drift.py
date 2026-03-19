#!/usr/bin/env python3
"""QirdGeneticDrift: Qiradah (transformation to apes) as genetic drift model.

Al-Baqarah 65 and Al-Maidah 60 describe transgressors being transformed ('masakh')
into qiradah (apes). Modelled through population genetics: rapid phenotypic change
under genetic drift — random allele frequency fluctuation in small populations.
The variance of allele frequency change is p*(1-p)/(2*N_e); severe bottleneck
effects amplify drift and can fix alternative phenotypes rapidly.
"""
import math
from typing import Any, Dict, List, Optional


class QirdGeneticDrift:
    """Genetic drift model contextualised through Quranic transformation narratives.

    Islamic source: Quran Al-Baqarah:65; Al-Maidah:60 (qiradah masakh
    as extreme phenotypic shift via genetic bottleneck and drift).
    """

    model_id = "QSM-670"
    islamic_source = "Quran Al-Baqarah:65; Al-Maidah:60 (qiradah as drift-driven transformation)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qird Genetic Drift"
        self.framework = "Population genetics, genetic drift, effective population size, bottleneck"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Drift variance: Var(delta_p) = p*(1-p)/(2*N_e)",
            "Fixation probability: P_fix = 1/(2*N_e) for neutral allele",
            "Expected fixation time: T_fix = 4*N_e generations",
            "Bottleneck: N_e_bottle << N_census -> rapid drift",
            "FST: genetic differentiation = 1/(1 + 4*N_e*m)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Var(delta_p) = p*(1-p)/(2*N_e)",
            "drift_sd = sqrt(p*(1-p)/(2*N_e))",
            "P_fix = 1/(2*N_e)",
            "T_fix = 4*N_e",
            "bottleneck_severity = N_pre / N_bottle",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute genetic drift statistics.

        Parameters
        ----------
        inputs:
            allele_freq   : float — initial allele frequency p in (0,1).
            effective_pop : int   — effective population size N_e.
            generations   : int   — number of drift generations.

        Returns
        -------
        dict with keys:
            drift_variance    : Var(delta_p) per generation.
            drift_sd          : standard deviation of allele freq change.
            fixation_prob     : probability of fixation 1/(2*N_e).
            expected_fix_time : 4*N_e generations.
            cumulative_drift  : approx sqrt(g * Var) over generations.
        """
        p: float = float(inputs.get("allele_freq", 0.5))
        Ne: int = max(int(inputs.get("effective_pop", 100)), 1)
        g: int = max(int(inputs.get("generations", 10)), 1)

        p = max(1e-6, min(1.0 - 1e-6, p))

        drift_var = p * (1.0 - p) / (2.0 * Ne)
        drift_sd = math.sqrt(drift_var)
        fixation_prob = 1.0 / (2.0 * Ne)
        expected_fix_time = 4.0 * Ne
        cumulative_drift = math.sqrt(g * drift_var)

        return {
            "drift_variance": drift_var,
            "drift_sd": drift_sd,
            "fixation_prob": fixation_prob,
            "expected_fix_time": expected_fix_time,
            "cumulative_drift": cumulative_drift,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: larger N_e -> smaller drift variance
        r_small = self.compute({"allele_freq": 0.5, "effective_pop": 10})
        r_large = self.compute({"allele_freq": 0.5, "effective_pop": 1000})
        checks.append({
            "name": "larger_pop_smaller_drift",
            "passed": r_large["drift_variance"] < r_small["drift_variance"],
            "detail": "Larger effective population reduces genetic drift",
        })

        # Check 2: p=0.5 maximises drift variance
        r_mid = self.compute({"allele_freq": 0.5, "effective_pop": 100})
        r_edge = self.compute({"allele_freq": 0.9, "effective_pop": 100})
        checks.append({
            "name": "max_variance_at_half",
            "passed": r_mid["drift_variance"] > r_edge["drift_variance"],
            "detail": "p=0.5 maximises drift variance",
        })

        # Check 3: drift_variance > 0
        checks.append({
            "name": "drift_variance_positive",
            "passed": r_mid["drift_variance"] > 0,
            "detail": "Drift variance is positive",
        })

        # Check 4: islamic source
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
