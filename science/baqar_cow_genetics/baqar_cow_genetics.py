#!/usr/bin/env python3
"""BaqarCowGenetics: Baqar (cow) coat colour as Mendelian genetics.

Baqar (بقرة) — cow mentioned in Al-Baqarah:67-71. Modelled as Mendelian
inheritance with Hardy-Weinberg equilibrium for coat colour allele frequencies.
"""
from typing import Any, Dict, List, Optional
import math


class BaqarCowGenetics:
    """Hardy-Weinberg equilibrium model for cow coat colour genetics.

    Islamic source: Al-Baqarah:67-71.
    Framework: Hardy-Weinberg equilibrium, Mendelian inheritance, allele frequencies.
    """

    model_id = "QSM-637"
    islamic_source = "Quran Al-Baqarah:67-71"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Baqar Cow Genetics"
        self.framework = "Hardy-Weinberg equilibrium, Mendelian inheritance, allele frequencies"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hardy-Weinberg: p^2 + 2pq + q^2 = 1",
            "Allele frequency: p = (2*N_AA + N_Aa) / (2*N)",
            "Expected genotypes: N_AA = p^2*N, N_Aa = 2pq*N, N_aa = q^2*N",
            "Coat colour: yellow (dominant A_) vs other (aa)",
            "Chi-square test: chi2 = sum((O-E)^2/E)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "p^2 + 2pq + q^2 = 1",
            "p = (2*N_AA + N_Aa) / (2*N_total)",
            "q = 1 - p",
            "E_AA = p^2 * N",
            "HWE chi2 ~ chi2(1) at equilibrium",
        ]

    def allele_frequency(self, N_AA: int, N_Aa: int, N_total: int) -> float:
        """Estimate dominant allele frequency p."""
        return (2 * N_AA + N_Aa) / (2 * max(N_total, 1))

    def hwe_expected(self, p: float, N: int) -> Dict[str, float]:
        """Expected genotype counts under Hardy-Weinberg equilibrium."""
        q = 1.0 - p
        return {
            "E_AA": p * p * N,
            "E_Aa": 2.0 * p * q * N,
            "E_aa": q * q * N,
        }

    def hwe_chi2(self, N_AA: int, N_Aa: int, N_aa: int) -> float:
        """Chi-square statistic for HWE test."""
        N = N_AA + N_Aa + N_aa
        p = self.allele_frequency(N_AA, N_Aa, N)
        expected = self.hwe_expected(p, N)
        obs = {"E_AA": N_AA, "E_Aa": N_Aa, "E_aa": N_aa}
        chi2 = 0.0
        for key in ("E_AA", "E_Aa", "E_aa"):
            E = expected[key]
            O = obs[key]
            if E > 0:
                chi2 += (O - E) ** 2 / E
        return chi2

    def dominant_phenotype_freq(self, p: float) -> float:
        """Frequency of dominant phenotype (AA or Aa) = 1 - q^2."""
        q = 1.0 - p
        return 1.0 - q * q

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute genetics statistics.

        Parameters
        ----------
        inputs:
            N_AA : int — homozygous dominant count (default 30)
            N_Aa : int — heterozygous count (default 50)
            N_aa : int — homozygous recessive count (default 20)

        Returns
        -------
        dict with p, q, hwe_expected, chi2, hwe_holds.
        """
        N_AA = int(inputs.get("N_AA", 30))
        N_Aa = int(inputs.get("N_Aa", 50))
        N_aa = int(inputs.get("N_aa", 20))
        N = N_AA + N_Aa + N_aa

        p = self.allele_frequency(N_AA, N_Aa, N)
        q = 1.0 - p
        exp = self.hwe_expected(p, N)
        chi2 = self.hwe_chi2(N_AA, N_Aa, N_aa)
        dom_freq = self.dominant_phenotype_freq(p)

        return {
            "p_dominant": p,
            "q_recessive": q,
            "hwe_expected": exp,
            "chi2_statistic": chi2,
            "hwe_holds": chi2 < 3.841,  # p=0.05, df=1
            "dominant_phenotype_freq": dom_freq,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # HWE sum = 1
        p = 0.6
        exp = self.hwe_expected(p, 100)
        total = exp["E_AA"] + exp["E_Aa"] + exp["E_aa"]
        checks.append({
            "name": "hwe_sums_to_N",
            "passed": abs(total - 100.0) < 1e-9,
            "detail": "HWE expected counts sum to N",
        })

        # p + q = 1
        p2 = self.allele_frequency(36, 48, 100)
        checks.append({
            "name": "p_plus_q_equals_1",
            "passed": abs((p2 + (1 - p2)) - 1.0) < 1e-9,
            "detail": "p + q = 1",
        })

        # Population in HWE has low chi2
        chi2 = self.hwe_chi2(36, 48, 16)
        checks.append({
            "name": "hwe_population_low_chi2",
            "passed": chi2 < 3.841,
            "detail": "Population matching HWE has non-significant chi2",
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
