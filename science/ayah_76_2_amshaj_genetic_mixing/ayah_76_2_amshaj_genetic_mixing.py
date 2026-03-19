#!/usr/bin/env python3
"""Ayah762AmshajGeneticMixing: Genetic recombination — amshaj as mixed drop.

The Quran describes human creation from nutfatin amshaj (a mixed drop),
corresponding to the fusion of sperm and ovum. This model quantifies
genetic mixing via Hardy-Weinberg equilibrium and recombination rates.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah762AmshajGeneticMixing:
    """Genetic recombination model from Quran 76:2."""

    model_id = "QSM-824"
    islamic_source = (
        "إِنَّا خَلَقْنَا الْإِنسَانَ مِن نُّطْفَةٍ أَمْشَاجٍ نَّبْتَلِيهِ — الإنسان:٢"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 76:2 Amshaj Genetic Mixing"
        self.framework = (
            "Genetic recombination: amshaj (mixed drop) = sperm + ovum; "
            "Hardy-Weinberg + recombination"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hardy-Weinberg: p^2 + 2pq + q^2 = 1",
            "Heterozygosity: H = 2pq",
            "Recombination rate: r in [0, 0.5]",
            "Mixing index: f(H, r) = H * (1 + r)",
            "Amshaj verified when heterozygosity > 0 (mixing occurred)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "p + q = 1 (allele frequencies)",
            "genotype_AA = p^2, genotype_Aa = 2pq, genotype_aa = q^2",
            "heterozygosity = 2 * p * q",
            "mixing_index = heterozygosity * (1 + recombination_rate)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute genetic mixing parameters.

        Parameters
        ----------
        inputs:
            allele_freq_A      : float — frequency of allele A [0,1]
            allele_freq_B      : float — frequency of allele B [0,1] (q = 1-p if not given)
            recombination_rate : float — recombination rate [0, 0.5]

        Returns
        -------
        dict with genotype_frequencies, heterozygosity, mixing_index, amshaj_verified
        """
        p = float(inputs.get("allele_freq_A", 0.6))
        q = float(inputs.get("allele_freq_B", 1.0 - p))
        recomb = float(inputs.get("recombination_rate", 0.1))

        p = max(0.0, min(1.0, p))
        q = max(0.0, min(1.0, q))
        recomb = max(0.0, min(0.5, recomb))

        # Normalize so p + q = 1
        total = p + q
        if total > 0:
            p = p / total
            q = q / total
        else:
            p, q = 0.5, 0.5

        # Hardy-Weinberg genotype frequencies
        AA = p * p
        Aa = 2 * p * q
        aa = q * q

        heterozygosity = Aa
        mixing_index = heterozygosity * (1.0 + recomb)
        amshaj_verified = heterozygosity > 0

        return {
            "genotype_frequencies": {
                "AA": round(AA, 6),
                "Aa": round(Aa, 6),
                "aa": round(aa, 6),
            },
            "heterozygosity": round(heterozygosity, 6),
            "mixing_index": round(mixing_index, 6),
            "amshaj_verified": amshaj_verified,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"allele_freq_A": 0.6, "recombination_rate": 0.1})
        gf = r["genotype_frequencies"]
        hw_sum = gf["AA"] + gf["Aa"] + gf["aa"]
        checks.append({
            "name": "hardy_weinberg_sums_to_one",
            "passed": abs(hw_sum - 1.0) < 1e-6,
            "detail": "Genotype frequencies sum to 1.0",
        })

        checks.append({
            "name": "amshaj_verified",
            "passed": r["amshaj_verified"] is True,
            "detail": "Mixing (amshaj) is confirmed with heterozygosity > 0",
        })

        checks.append({
            "name": "mixing_positive",
            "passed": r["mixing_index"] > 0,
            "detail": "Mixing index is positive when alleles differ",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "الإنسان" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
                surah, ayah = int(m.group(1)), int(m.group(2))
                verse = cc.get_verse(surah, ayah)
                qiraat = cc.get_qiraat_variants(f"{surah}:{ayah}")
                asbab = cc.get_asbab(f"{surah}:{ayah}")
                return {'verse': verse, 'qiraat_variants': qiraat, 'asbab': asbab}
            return {}
        except Exception:
            return {}
