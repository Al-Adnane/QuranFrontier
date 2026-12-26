#!/usr/bin/env python3
"""
Rahma Mercy Kernel Model (QSM-052)

Mathematical Framework: Reproducing Kernel Hilbert Space (RKHS),
mercy-weighted Parzen window density estimation.

Application: Modelling Allah's Rahma (mercy) as a kernel function that
measures similarity/closeness between beings in need and distributes
compassion according to need-weighted Gaussian kernel allocation.

Islamic Source:
  Quran 6:12 ("kataba 'ala nafsih al-rahma" — He has decreed mercy upon Himself);
  Quran 7:156 ("wa rahmatī wasi'at kull shay'" — My mercy encompasses all things);
  Hadith (Bukhari 5999): "al-rahimun yarhamuhum al-Rahman; irhamū man fi al-ard
    yarhamkum man fi al-sama'" — those who show mercy, the Most Merciful will
    show mercy to them; show mercy to those on earth and He in heaven will
    show mercy to you.

The Gaussian (RBF) kernel K(x,y) = exp(-||x-y||²/2σ²) models how mercy
"flows" between beings: those with similar need receive similar treatment
(Quran 2:286 — Allah does not burden a soul beyond capacity). The kernel
bandwidth σ is the "mercy bandwidth" — wider σ means mercy reaches more beings.

Mercy allocation is computed via kernel-weighted normalisation (Parzen window):
  rahma_i = sum_j K(need_i, need_j) · need_j / Z
where Z is the normalisation constant, ensuring total mercy = 1 (finite,
distributed justly).
"""

from typing import Any, Dict, List, Optional
import math


class RahmaMercyKernel:
    """
    Rahma (mercy) modelled as a Gaussian kernel function in feature space.

    Mercy allocation follows the RKHS inner product structure:
    similar levels of need attract proportionally distributed mercy.

    Islamic Source: Quran 6:12, 7:156; Hadith (Bukhari 5999) on al-rahimun;
    Ibn Kathir, Tafsir of Surah al-Anam (on divine mercy as universal attribute).
    """

    model_id = "QSM-052"
    islamic_source = (
        "Quran 6:12 (kataba 'ala nafsih al-rahma), 7:156 (rahmatī wasi'at kull shay'); "
        "Hadith Bukhari 5999: al-rahimun yarhamuhum al-Rahman"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    DEFAULT_BANDWIDTH = 1.0  # σ — mercy bandwidth

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Rahma Mercy Kernel Model"
        self.framework = "Reproducing Kernel Hilbert Space (RKHS) + Parzen Window"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Reproducing Kernel Hilbert Space H_K with kernel K: X x X -> R",
            "Gaussian (RBF) kernel K(x,y) = exp(-||x-y||^2 / 2*sigma^2)",
            "Kernel matrix K_ij = K(x_i, x_j) (symmetric positive semi-definite)",
            "Parzen window density estimate: p(x) = (1/N) sum_i K(x, x_i)",
            "Mercy allocation: rahma_i = sum_j K(need_i, need_j) * need_j / Z",
            "Mercy-weighted mean (Nadaraya-Watson): E[need | x] = sum K(x,x_i) * need_i / sum K(x,x_i)",
            "Total rahma: sum_i rahma_i = 1 (normalised distribution of mercy)",
            "Kernel bandwidth sigma controls mercy radius of influence",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Gaussian kernel: K(x,y) = exp(-||x-y||^2 / (2 * sigma^2))",
            "Kernel matrix entry: K_ij = exp(-(x_i - x_j)^2 / (2 * sigma^2))",
            "Normalised mercy: rahma_i = (sum_j K_ij * need_j) / Z, Z = sum_i sum_j K_ij * need_j",
            "Kernel density: p(x) = (1 / (N * sigma * sqrt(2*pi))) * sum_i exp(-(x-x_i)^2/2*sigma^2)",
            "Total rahma conservation: sum_i rahma_i = 1",
            "Mercy bandwidth condition: sigma > 0 (all beings receive some mercy)",
            "RKHS inner product: <f,g>_K = sum_ij alpha_i alpha_j K(x_i, x_j)",
            "Mercy-entropy: H = -sum_i rahma_i * log(rahma_i) (diversity of mercy distribution)",
        ]

    def _rbf_kernel(self, x: float, y: float, sigma: float) -> float:
        """Gaussian RBF kernel K(x,y) = exp(-|x-y|^2 / (2*sigma^2))."""
        if sigma <= 0:
            return 1.0 if abs(x - y) < 1e-10 else 0.0
        return math.exp(-((x - y) ** 2) / (2.0 * sigma * sigma))

    def _build_kernel_matrix(self, needs: List[float], sigma: float) -> List[List[float]]:
        """Build n x n kernel matrix K_ij = K(need_i, need_j)."""
        n = len(needs)
        return [
            [self._rbf_kernel(needs[i], needs[j], sigma) for j in range(n)]
            for i in range(n)
        ]

    def _mercy_allocation(self, needs: List[float], kernel_matrix: List[List[float]]) -> List[float]:
        """
        Compute mercy allocation via Parzen window:
        rahma_i = sum_j K(need_i, need_j) * need_j / Z
        If all needs are zero, distribute mercy equally.
        """
        n = len(needs)
        if n == 0:
            return []

        raw = []
        for i in range(n):
            weighted_sum = sum(kernel_matrix[i][j] * needs[j] for j in range(n))
            raw.append(weighted_sum)

        total = sum(raw)
        if total <= 0:
            # If all needs are zero, equal mercy distribution
            return [1.0 / n] * n
        return [r / total for r in raw]

    def _entropy(self, distribution: List[float]) -> float:
        """Shannon entropy of a distribution."""
        h = 0.0
        for p in distribution:
            if p > 1e-12:
                h -= p * math.log(p)
        return h

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute mercy allocation using the Gaussian kernel.

        Args:
            inputs: dict with:
                - agents (list of dicts with 'need' float >= 0): agents and their needs.
                  Agents with higher need receive proportionally weighted mercy.
                - mercy_bandwidth (float > 0): sigma for Gaussian kernel, default 1.0.
                  Larger sigma => mercy spreads more broadly across different need levels.

        Returns:
            dict with:
                - mercy_allocation: list of floats (normalised, sums to 1)
                - kernel_matrix: n x n kernel similarity matrix
                - total_rahma: sum of mercy_allocation (always 1.0 when valid)
                - mercy_entropy: Shannon entropy of allocation (higher = more evenly distributed)
                - gini_mercy: Gini coefficient of mercy distribution
                - max_need_agent: index of agent with highest need
                - verse_reference: Islamic source
        """
        if not isinstance(inputs, dict):
            inputs = {}

        agents = inputs.get("agents", [])
        if not isinstance(agents, list) or len(agents) == 0:
            agents = [{"need": 0.5}, {"need": 0.8}, {"need": 0.3}]

        mercy_bandwidth = float(inputs.get("mercy_bandwidth", self.DEFAULT_BANDWIDTH))
        mercy_bandwidth = max(1e-6, mercy_bandwidth)

        needs = []
        for agent in agents:
            if isinstance(agent, dict):
                needs.append(max(0.0, float(agent.get("need", 0.0))))
            elif isinstance(agent, (int, float)):
                needs.append(max(0.0, float(agent)))
            else:
                needs.append(0.0)

        n = len(needs)
        kernel_matrix = self._build_kernel_matrix(needs, mercy_bandwidth)
        allocation = self._mercy_allocation(needs, kernel_matrix)

        total_rahma = sum(allocation)
        mercy_entropy = self._entropy(allocation)

        # Gini coefficient of mercy distribution
        if n > 0:
            sorted_alloc = sorted(allocation)
            alloc_sum = sum(sorted_alloc) or 1.0
            gini_num = sum(
                (2 * (i + 1) - n - 1) * v for i, v in enumerate(sorted_alloc)
            )
            gini_mercy = abs(gini_num / (n * alloc_sum))
        else:
            gini_mercy = 0.0

        max_need_agent = needs.index(max(needs)) if needs else 0

        # Round kernel matrix for readability
        km_rounded = [
            [round(kernel_matrix[i][j], 4) for j in range(n)]
            for i in range(n)
        ]

        return {
            "mercy_allocation": [round(a, 6) for a in allocation],
            "kernel_matrix": km_rounded,
            "total_rahma": round(total_rahma, 6),
            "mercy_entropy": round(mercy_entropy, 6),
            "gini_mercy": round(gini_mercy, 6),
            "max_need_agent": max_need_agent,
            "n_agents": n,
            "mercy_bandwidth": mercy_bandwidth,
            "verse_reference": "Quran 6:12, 7:156; Hadith Bukhari 5999",
            "islamic_source": self.islamic_source,
            "framework": self.framework,
        }

    def verify(self) -> Dict[str, Any]:
        """Verify model correctness via internal consistency checks."""
        checks = []

        # Check 1: Kernel matrix is symmetric
        needs = [0.2, 0.5, 0.8]
        km = self._build_kernel_matrix(needs, 1.0)
        symmetric = all(
            abs(km[i][j] - km[j][i]) < 1e-10
            for i in range(len(needs)) for j in range(len(needs))
        )
        checks.append({"name": "kernel_matrix_symmetric", "passed": symmetric})

        # Check 2: Diagonal of kernel matrix is 1.0 (K(x,x) = 1)
        diagonal_ones = all(abs(km[i][i] - 1.0) < 1e-10 for i in range(len(needs)))
        checks.append({"name": "kernel_diagonal_is_one", "passed": diagonal_ones})

        # Check 3: Mercy allocation sums to 1
        result = self.compute({"agents": [{"need": 0.3}, {"need": 0.7}, {"need": 0.5}]})
        sums_to_one = abs(result["total_rahma"] - 1.0) < 1e-4
        checks.append({"name": "mercy_allocation_sums_to_one", "passed": sums_to_one})

        # Check 4: Higher need attracts more mercy (with narrow bandwidth)
        result2 = self.compute({
            "agents": [{"need": 0.1}, {"need": 0.9}],
            "mercy_bandwidth": 0.5,
        })
        high_need_gets_more = result2["mercy_allocation"][1] > result2["mercy_allocation"][0]
        checks.append({"name": "higher_need_gets_more_mercy", "passed": high_need_gets_more})

        # Check 5: Entropy >= 0
        checks.append({"name": "entropy_nonnegative", "passed": result["mercy_entropy"] >= 0})

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    model = RahmaMercyKernel()
    result = model.compute({
        "agents": [
            {"need": 0.2},
            {"need": 0.8},
            {"need": 0.5},
            {"need": 0.9},
        ],
        "mercy_bandwidth": 0.5,
    })
    print(f"Mercy allocation: {result['mercy_allocation']}")
    print(f"Total rahma: {result['total_rahma']}")
    print(f"Mercy entropy: {result['mercy_entropy']}")
    print(f"Gini mercy: {result['gini_mercy']}")
    v = model.verify()
    print(f"Verification: {v['valid']}")

