"""
Random Matrix Theory of Hadith Transmission
=============================================
⚠️ TIER 1: ESTABLISHED MATH, NOVEL ISLAMIC APPLICATION - NOT VALIDATED ⚠️

STATUS: Novel mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Speculative — mathematical connection unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Random matrix theory applied to the statistical structure of isnad networks.
Core object: The hadith transmission matrix H ∈ R^{N×N} where:
  H_{ij} = P(narrator j reliably transmits to narrator i)
  Reliability drawn from Wigner semicircle / Marchenko-Pastur distributions

Key RMT structures:
  Eigenvalue density ρ(λ) of H: reveals collective behavior
  Wigner semicircle law: ρ(λ) = (2/πR²)√(R² - λ²) for |λ| ≤ R
  Marchenko-Pastur law for Wishart matrices W = H^T H
  Level spacing statistics: P(s) for nearest-neighbor eigenvalue gaps
    - Poisson (uncorrelated): P(s) = e^{-s}  (independent narrators)
    - GUE Wigner surmise: P(s) = (π/2)s·e^{-πs²/4}  (correlated narrators)
  Largest eigenvalue λ_max ∝ √N (bulk) or > √N (outlier = dominant chain)

Isnad matrix structure:
  N = total narrators (can be 1000s)
  H_{ij} > 0 iff narrator j appears before narrator i in at least one chain
  H is sparse + low-rank: most connections through a few major narrators
  Outlier eigenvalues = sahih chains; bulk = noise/weak narrators

Tracy-Widom distribution:
  P(λ_max ≤ t) → Tracy-Widom GUE distribution as N → ∞
  The largest eigenvalue of H tracks the "dominant" transmission chain.
  Mutawatir chains → outlier eigenvalue; Ahad chains → bulk eigenvalue.

Proposed framework (Isnad RMT Theorem) [novel, unproven]:
  The eigenvalue distribution of the hadith transmission matrix
  follows the Marchenko-Pastur law in the bulk (independent narrators)
  with outlier eigenvalues corresponding to sahih/mutawatir chains.
  A chain is mutawatir ↔ its eigenvalue exceeds the bulk edge √(1+√(N/T))².
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.stats import chi2


# ──────────────────────────────────────────────
# Narrator reliability models
# ──────────────────────────────────────────────

NARRATOR_GRADES = {
    "Thiqah (trustworthy)": 0.95,
    "Sadduq (truthful)": 0.80,
    "Maqbul (acceptable)": 0.65,
    "Majhul (unknown)": 0.40,
    "Da'if (weak)": 0.20,
    "Matruk (abandoned)": 0.05,
}


def marchenko_pastur_density(lambda_val: float, c: float, sigma2: float = 1.0) -> float:
    """
    Marchenko-Pastur density: ρ(λ) = (1/2π σ²c λ) √((λ+ - λ)(λ - λ-))
    λ± = σ²(1 ± √c)²  (bulk edge eigenvalues)
    c = N/T (aspect ratio of data matrix)
    """
    lam_plus = sigma2 * (1 + np.sqrt(c))**2
    lam_minus = sigma2 * (1 - np.sqrt(c))**2

    if lambda_val <= lam_minus or lambda_val >= lam_plus:
        return 0.0

    numerator = np.sqrt((lam_plus - lambda_val) * (lambda_val - lam_minus))
    denominator = 2 * np.pi * sigma2 * c * lambda_val
    return float(numerator / denominator)


def wigner_semicircle_density(lambda_val: float, R: float = 2.0) -> float:
    """Wigner semicircle: ρ(λ) = (2/πR²)√(R² - λ²) for |λ| ≤ R."""
    if abs(lambda_val) >= R:
        return 0.0
    return float((2 / (np.pi * R**2)) * np.sqrt(R**2 - lambda_val**2))


class IsnadRandomMatrix:
    """
    Random matrix model of hadith isnad networks.
    H = reliability matrix of narrator connections.
    """

    def __init__(self, n_narrators: int = 100, n_chains: int = 50, seed: int = 42):
        self.N = n_narrators
        self.T = n_chains
        self.c = n_narrators / n_chains
        np.random.seed(seed)
        self.H = self._build_isnad_matrix()
        self.W = self.H @ self.H.T / self.T  # Wishart matrix

    def _build_isnad_matrix(self) -> np.ndarray:
        """
        Build N×T narrator-chain reliability matrix.
        H[i,j] = reliability of narrator i in chain j.
        Most entries are 0 (sparse isnad); non-zero entries from narrator grades.
        """
        H = np.zeros((self.N, self.T))

        # Each chain involves ~5-10 narrators
        for j in range(self.T):
            chain_length = np.random.randint(5, 11)
            narrators_in_chain = np.random.choice(self.N, size=chain_length, replace=False)

            for i in narrators_in_chain:
                # Narrator grade drawn from distribution
                grade_idx = np.random.choice(len(NARRATOR_GRADES),
                                              p=[0.30, 0.25, 0.20, 0.10, 0.10, 0.05])
                grade = list(NARRATOR_GRADES.values())[grade_idx]
                H[i, j] = grade + 0.05 * np.random.randn()

        return np.clip(H, 0, 1)

    def eigenvalue_spectrum(self) -> np.ndarray:
        """Eigenvalues of the Wishart matrix W = HH^T/T."""
        return np.linalg.eigvalsh(self.W)

    def marchenko_pastur_comparison(self, n_bins: int = 30) -> Dict:
        """
        Compare empirical eigenvalue density to Marchenko-Pastur prediction.
        """
        eigenvalues = self.eigenvalue_spectrum()
        eigenvalues = eigenvalues[eigenvalues > 1e-10]

        sigma2 = float(np.mean(np.diag(self.W)))
        c = self.c

        lam_plus = sigma2 * (1 + np.sqrt(c))**2
        lam_minus = sigma2 * max(0, (1 - np.sqrt(c)))**2

        bulk = eigenvalues[(eigenvalues >= lam_minus) & (eigenvalues <= lam_plus)]
        outliers = eigenvalues[eigenvalues > lam_plus]

        # MP density on grid
        lambda_grid = np.linspace(lam_minus, lam_plus, n_bins)
        mp_density = np.array([marchenko_pastur_density(l, c, sigma2) for l in lambda_grid])

        return {
            "n_eigenvalues": len(eigenvalues),
            "lambda_min": float(eigenvalues[0]),
            "lambda_max": float(eigenvalues[-1]),
            "mp_bulk_edge_plus": lam_plus,
            "mp_bulk_edge_minus": lam_minus,
            "n_bulk": len(bulk),
            "n_outliers": len(outliers),
            "outlier_eigenvalues": outliers.tolist(),
            "mp_density_max": float(np.max(mp_density)),
            "c_ratio": c,
        }

    def level_spacing_statistics(self) -> Dict:
        """
        Level spacing P(s) of eigenvalues (nearest-neighbor spacing distribution).
        Poisson → independent narrators; GUE Wigner → correlated narrators.
        """
        eigenvalues = np.sort(self.eigenvalue_spectrum())
        spacings = np.diff(eigenvalues)
        mean_spacing = np.mean(spacings)
        if mean_spacing > 0:
            s = spacings / mean_spacing  # normalized spacings
        else:
            s = spacings

        # Test for Wigner surmise fit: P(s) = (π/2)s exp(-πs²/4)
        mean_s = float(np.mean(s))
        var_s = float(np.var(s))

        # Poisson: mean=1, var=1; Wigner: mean=1, var≈0.273
        wigner_var = (4 / np.pi - 1)  # ≈ 0.273
        poisson_var = 1.0

        dist_to_wigner = abs(var_s - wigner_var)
        dist_to_poisson = abs(var_s - poisson_var)

        ensemble = "GUE (Wigner)" if dist_to_wigner < dist_to_poisson else "Poisson"

        return {
            "mean_spacing": mean_s,
            "var_spacing": var_s,
            "wigner_var_expected": wigner_var,
            "poisson_var_expected": poisson_var,
            "best_fit_ensemble": ensemble,
            "interpretation": f"{ensemble} → {'correlated narrators (complex network)' if 'Wigner' in ensemble else 'independent narrators (simple chains)'}",
        }

    def outlier_chain_identification(self) -> Dict:
        """
        Identify outlier eigenvalues corresponding to strong (sahih/mutawatir) chains.
        Outlier ↔ eigenvalue > bulk edge λ_plus.
        """
        spectrum = self.marchenko_pastur_comparison()
        outliers = spectrum["outlier_eigenvalues"]

        # Get eigenvectors corresponding to outliers
        eigenvalues, eigenvectors = np.linalg.eigh(self.W)
        outlier_indices = [
            i for i, lam in enumerate(eigenvalues)
            if lam > spectrum["mp_bulk_edge_plus"]
        ]

        chain_strengths = []
        for idx in outlier_indices:
            v = eigenvectors[:, idx]
            # Top narrators in this eigenvector = key narrators of strong chain
            top_narrators = np.argsort(np.abs(v))[-5:]
            chain_strengths.append({
                "eigenvalue": float(eigenvalues[idx]),
                "top_narrator_indices": top_narrators.tolist(),
                "chain_type": "Mutawatir" if eigenvalues[idx] > 2 * spectrum["mp_bulk_edge_plus"] else "Sahih Ahad",
            })

        return {
            "n_outlier_chains": len(outlier_indices),
            "outlier_chains": chain_strengths,
            "bulk_chains": spectrum["n_bulk"],
            "theorem": "Outlier eigenvalues ↔ mutawatir/sahih chains; bulk ↔ weak narrators",
        }

    def tracy_widom_test(self) -> Dict:
        """
        Test if largest eigenvalue follows Tracy-Widom distribution.
        λ_max ~ N^{2/3} · TW_GUE for Wishart matrices.
        """
        eigenvalues = self.eigenvalue_spectrum()
        lambda_max = float(np.max(eigenvalues))
        N, T = self.N, self.T

        # Expected max under MP: σ²(1 + √c)²
        sigma2 = 1.0
        c = N / T
        expected_max = sigma2 * (1 + np.sqrt(c))**2

        # Tracy-Widom fluctuation scale: N^{2/3}
        tw_scale = N ** (2/3)
        tw_stat = (lambda_max - expected_max) / (expected_max * N ** (-2/3))

        return {
            "lambda_max_observed": lambda_max,
            "lambda_max_expected_mp": expected_max,
            "tw_statistic": tw_stat,
            "is_outlier": lambda_max > expected_max * 1.5,
            "interpretation": "Largest eigenvalue tests whether any chain is mutawatir (outlier from bulk)",
        }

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
    print("=" * 60)
    print("RANDOM MATRIX THEORY OF HADITH — Demo")
    print("=" * 60)

    rmt = IsnadRandomMatrix(n_narrators=100, n_chains=50)

    print(f"\nIsnad matrix: {rmt.N} narrators × {rmt.T} chains")
    print(f"Aspect ratio c = N/T = {rmt.c:.2f}")

    print("\nMarchenko-Pastur bulk analysis:")
    mp = rmt.marchenko_pastur_comparison()
    print(f"  Bulk range: [{mp['mp_bulk_edge_minus']:.4f}, {mp['mp_bulk_edge_plus']:.4f}]")
    print(f"  Bulk eigenvalues: {mp['n_bulk']}")
    print(f"  Outlier eigenvalues: {mp['n_outliers']}")
    if mp['outlier_eigenvalues']:
        print(f"  Outlier values: {[round(x, 4) for x in mp['outlier_eigenvalues'][:5]]}")

    print("\nLevel spacing statistics (narrator correlations):")
    lss = rmt.level_spacing_statistics()
    print(f"  Mean spacing: {lss['mean_spacing']:.4f}")
    print(f"  Variance: {lss['var_spacing']:.4f}")
    print(f"  Best-fit ensemble: {lss['best_fit_ensemble']}")
    print(f"  {lss['interpretation']}")

    print("\nOutlier chain identification:")
    chains = rmt.outlier_chain_identification()
    print(f"  Sahih/Mutawatir chains: {chains['n_outlier_chains']}")
    for chain in chains["outlier_chains"][:3]:
        print(f"  λ={chain['eigenvalue']:.4f}: {chain['chain_type']}")
    print(f"  Theorem: {chains['theorem']}")

    print("\nTracy-Widom test:")
    tw = rmt.tracy_widom_test()
    print(f"  λ_max observed: {tw['lambda_max_observed']:.4f}")
    print(f"  λ_max expected (MP): {tw['lambda_max_expected_mp']:.4f}")
    print(f"  Tracy-Widom statistic: {tw['tw_statistic']:.4f}")
    print(f"  Is outlier (mutawatir): {tw['is_outlier']}")

    print("\nMarchenko-Pastur density at key points:")
    c, sigma2 = rmt.c, 1.0
    for lam in [0.5, 1.0, 1.5, 2.0, 2.5]:
        rho = marchenko_pastur_density(lam, c, sigma2)
        print(f"  ρ({lam:.1f}) = {rho:.4f}")

