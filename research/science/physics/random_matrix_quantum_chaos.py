"""
Random Matrix Theory of Quantum Chaos
======================================
Field: Statistical mechanics of quantum spectra via random matrix ensembles.
Core object: Random Hamiltonian H ∈ GOE/GUE/GSE where:
  GOE (Gaussian Orthogonal Ensemble): H = H^T, H_{ij} ~ N(0,σ²/N)
  GUE (Gaussian Unitary Ensemble): H = H†, H_{ij} ~ CN(0,σ²/N)
  GSE (Gaussian Symplectic Ensemble): H has quaternion entries

  Joint eigenvalue density: p({λ}) ∝ exp(-β/4 Σ λᵢ²) · Π_{i<j} |λᵢ-λⱼ|^β
  β = 1 (GOE), 2 (GUE), 4 (GSE)

Bulk eigenvalue density (Wigner semicircle law):
  ρ(λ) = (2/πR²) √(R² - λ²),  |λ| ≤ R
  R = 2σ√N  (bulk radius)

Level spacing distribution (Wigner surmise):
  P_GOE(s) = (π/2) s exp(-πs²/4)  [chaotic systems — level repulsion]
  P_Poisson(s) = exp(-s)            [integrable systems — no repulsion]
  s = (λ_{i+1} - λᵢ) / ⟨Δλ⟩  (normalized spacing)

Bohigas-Giannoni-Schmit conjecture (1984):
  Quantum-chaotic systems → GOE/GUE level statistics
  Integrable systems → Poisson statistics

Applications:
  - Nuclear energy levels (Wigner 1951)
  - Quantum dots (chaotic billiards)
  - Heavy nuclei (compound nucleus resonances)
  - Random laser modes
  - Neural circuit eigenspectra
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from scipy import stats, optimize, special
from dataclasses import dataclass, field
from typing import Literal, Tuple, Dict, Optional
import warnings


# ---------------------------------------------------------------------------
# GOE Ensemble
# ---------------------------------------------------------------------------

class GOEEnsemble:
    """
    Gaussian Orthogonal Ensemble (GOE).

    Matrices are real symmetric with entries drawn from Gaussian distributions:
      - Diagonal: H_{ii} ~ N(0, 2σ²/N)
      - Off-diagonal: H_{ij} ~ N(0, σ²/N),  i < j,  H_{ji} = H_{ij}

    The factor of 2 on the diagonal preserves the GOE variance convention
    so that the bulk radius is R = 2σ√N regardless of N.

    Parameters
    ----------
    N : int
        Matrix dimension.
    sigma : float
        Overall coupling scale (bulk radius R = 2σ√N).
    seed : int
        Random seed for reproducibility.
    """

    def __init__(self, N: int = 200, sigma: float = 1.0, seed: int = 42):
        self.N = N
        self.sigma = sigma
        self.rng = np.random.default_rng(seed)
        self._H: Optional[NDArray[np.float64]] = None
        self._eigenvalues: Optional[NDArray[np.float64]] = None

    # ------------------------------------------------------------------
    def generate(self) -> NDArray[np.float64]:
        """
        Generate a GOE random matrix.

        Returns
        -------
        H : ndarray, shape (N, N)
            Real symmetric matrix.
        """
        N, sigma = self.N, self.sigma
        # Upper triangle (off-diagonal): variance σ²/N
        A = self.rng.normal(0.0, sigma / np.sqrt(N), size=(N, N))
        H = (A + A.T) / 2.0
        # Diagonal must have variance 2σ²/N in the GOE convention;
        # the symmetrization above gives σ²/(2N) extra on diagonal,
        # so we add extra diagonal noise:
        diag_extra = self.rng.normal(0.0, sigma / np.sqrt(N), size=N)
        np.fill_diagonal(H, H.diagonal() + diag_extra)
        self._H = H
        self._eigenvalues = None  # invalidate cache
        return H

    # ------------------------------------------------------------------
    def eigenvalues(self) -> NDArray[np.float64]:
        """
        Compute and return sorted eigenvalues of the stored matrix.

        Returns
        -------
        lambdas : ndarray, shape (N,)
            Sorted (ascending) eigenvalues.
        """
        if self._H is None:
            self.generate()
        if self._eigenvalues is None:
            self._eigenvalues = np.sort(np.linalg.eigvalsh(self._H))
        return self._eigenvalues

    # ------------------------------------------------------------------
    @staticmethod
    def wigner_semicircle(
        lambdas: NDArray[np.float64], R: float
    ) -> NDArray[np.float64]:
        """
        Wigner semicircle law (bulk density of states).

        ρ(λ) = (2 / π R²) √(R² - λ²)   for |λ| ≤ R
               0                          otherwise

        Parameters
        ----------
        lambdas : array-like
            Values at which to evaluate the density.
        R : float
            Bulk radius (R = 2σ√N).

        Returns
        -------
        rho : ndarray
            Density values at each λ.
        """
        lambdas = np.asarray(lambdas, dtype=float)
        rho = np.zeros_like(lambdas)
        mask = np.abs(lambdas) < R
        rho[mask] = (2.0 / (np.pi * R**2)) * np.sqrt(R**2 - lambdas[mask] ** 2)
        return rho

    # ------------------------------------------------------------------
    def level_spacings(self) -> NDArray[np.float64]:
        """
        Compute unfolded, normalized level spacings.

        Unfolding is performed by mapping eigenvalues through the empirical CDF
        scaled to a mean spacing of 1.

        Returns
        -------
        s : ndarray, shape (N-1,) after unfolding
            Normalized spacings s_i = (λ_{i+1} - λᵢ) / ⟨Δλ⟩.
        """
        ev = self.eigenvalues()
        # Unfold: map to uniform spectrum via empirical CDF
        # (equivalent to integrating the semicircle CDF, but empirical
        #  unfolding is more robust for finite matrices)
        N = len(ev)
        ranks = np.arange(1, N + 1, dtype=float)
        unfolded = ranks  # already uniform spacing of 1 after rank assignment
        # Use polynomial unfolding (degree 5 global fit)
        degree = min(5, N // 10)
        coeffs = np.polyfit(ev, ranks, degree)
        unfolded = np.polyval(coeffs, ev)
        spacings = np.diff(unfolded)
        spacings = spacings[spacings > 0]
        return spacings / np.mean(spacings)


# ---------------------------------------------------------------------------
# GUE Ensemble
# ---------------------------------------------------------------------------

class GUEEnsemble:
    """
    Gaussian Unitary Ensemble (GUE).

    Matrices are complex Hermitian with entries:
      - Diagonal: H_{ii} ~ N(0, σ²/N)  (real)
      - Off-diagonal: H_{ij} = (x + iy)/√2,  x,y ~ N(0, σ²/N)

    The Dyson index β = 2 leads to stronger level repulsion than GOE.

    Parameters
    ----------
    N : int
        Matrix dimension.
    sigma : float
        Overall coupling scale.
    seed : int
        Random seed.
    """

    def __init__(self, N: int = 200, sigma: float = 1.0, seed: int = 42):
        self.N = N
        self.sigma = sigma
        self.rng = np.random.default_rng(seed)
        self._H: Optional[NDArray[np.complex128]] = None
        self._eigenvalues: Optional[NDArray[np.float64]] = None

    # ------------------------------------------------------------------
    def generate(self) -> NDArray[np.complex128]:
        """
        Generate a GUE random matrix.

        Returns
        -------
        H : ndarray, shape (N, N), dtype complex128
            Complex Hermitian matrix.
        """
        N, sigma = self.N, self.sigma
        scale = sigma / np.sqrt(2 * N)
        Re = self.rng.normal(0.0, scale, size=(N, N))
        Im = self.rng.normal(0.0, scale, size=(N, N))
        A = Re + 1j * Im
        H = (A + A.conj().T) / 2.0
        # Diagonal is real; double the diagonal variance to match GUE convention
        diag_extra = self.rng.normal(0.0, scale, size=N)
        np.fill_diagonal(H, H.real.diagonal() + diag_extra)
        self._H = H
        self._eigenvalues = None
        return H

    # ------------------------------------------------------------------
    def eigenvalues(self) -> NDArray[np.float64]:
        """Return sorted real eigenvalues of the Hermitian matrix."""
        if self._H is None:
            self.generate()
        if self._eigenvalues is None:
            self._eigenvalues = np.sort(np.linalg.eigvalsh(self._H))
        return self._eigenvalues

    # ------------------------------------------------------------------
    @staticmethod
    def wigner_semicircle(
        lambdas: NDArray[np.float64], R: float
    ) -> NDArray[np.float64]:
        """Wigner semicircle density (same formula as GOE, universal bulk law)."""
        return GOEEnsemble.wigner_semicircle(lambdas, R)

    # ------------------------------------------------------------------
    def level_spacings(self) -> NDArray[np.float64]:
        """Normalized level spacings using polynomial unfolding."""
        ev = self.eigenvalues()
        N = len(ev)
        degree = min(5, N // 10)
        coeffs = np.polyfit(ev, np.arange(1, N + 1, dtype=float), degree)
        unfolded = np.polyval(coeffs, ev)
        spacings = np.diff(unfolded)
        spacings = spacings[spacings > 0]
        return spacings / np.mean(spacings)

    # ------------------------------------------------------------------
    @staticmethod
    def wigner_surmise_gue(s: NDArray[np.float64]) -> NDArray[np.float64]:
        """
        GUE Wigner surmise for level spacing distribution.

        P_GUE(s) = (32/π²) s² exp(-4s²/π)

        Parameters
        ----------
        s : array-like
            Normalized spacings (s ≥ 0).

        Returns
        -------
        P : ndarray
        """
        s = np.asarray(s, dtype=float)
        return (32.0 / np.pi**2) * s**2 * np.exp(-4.0 * s**2 / np.pi)


# ---------------------------------------------------------------------------
# Level Statistics
# ---------------------------------------------------------------------------

class LevelStatistics:
    """
    Statistical analysis tools for quantum energy-level sequences.

    Methods cover spacing distributions, Brody interpolation between
    Poisson (integrable) and GOE (chaotic) statistics, and goodness-of-fit
    tests via the Kolmogorov-Smirnov statistic.
    """

    # ------------------------------------------------------------------
    @staticmethod
    def spacing_distribution(
        spacings: NDArray[np.float64], n_bins: int = 30
    ) -> Tuple[NDArray[np.float64], NDArray[np.float64]]:
        """
        Compute normalized histogram of level spacings.

        Parameters
        ----------
        spacings : array-like
            Normalized level spacings.
        n_bins : int
            Number of histogram bins.

        Returns
        -------
        bin_centers : ndarray
        density : ndarray
            Probability density (integrates to 1 over finite support).
        """
        spacings = np.asarray(spacings, dtype=float)
        counts, edges = np.histogram(spacings, bins=n_bins, density=True)
        centers = 0.5 * (edges[:-1] + edges[1:])
        return centers, counts

    # ------------------------------------------------------------------
    @staticmethod
    def wigner_surmise_goe(s: NDArray[np.float64]) -> NDArray[np.float64]:
        """
        GOE Wigner surmise.

        P_GOE(s) = (π/2) s exp(-π s²/4)

        Parameters
        ----------
        s : array-like
            Normalized spacings (s ≥ 0).

        Returns
        -------
        P : ndarray
        """
        s = np.asarray(s, dtype=float)
        return (np.pi / 2.0) * s * np.exp(-np.pi * s**2 / 4.0)

    # ------------------------------------------------------------------
    @staticmethod
    def poisson_distribution(s: NDArray[np.float64]) -> NDArray[np.float64]:
        """
        Poisson (integrable) spacing distribution.

        P_Poisson(s) = exp(-s)

        Parameters
        ----------
        s : array-like
            Normalized spacings.

        Returns
        -------
        P : ndarray
        """
        s = np.asarray(s, dtype=float)
        return np.exp(-s)

    # ------------------------------------------------------------------
    @staticmethod
    def _brody_normalization(omega: float) -> float:
        """Normalization constant c(ω) for the Brody distribution."""
        # c = [(1+ω) Γ((ω+2)/(ω+1))]^{ω+1}
        alpha = (omega + 2.0) / (omega + 1.0)
        c = ((1.0 + omega) * special.gamma(alpha)) ** (omega + 1.0)
        return c

    # ------------------------------------------------------------------
    @classmethod
    def brody_distribution(
        cls, s: NDArray[np.float64], omega: float
    ) -> NDArray[np.float64]:
        """
        Brody interpolating distribution.

        P_Brody(s; ω) = (1+ω) c s^ω exp(-c s^{ω+1})

        where c = [(1+ω) Γ((ω+2)/(ω+1))]^{ω+1}.

        ω = 0 → Poisson,  ω = 1 → GOE (Wigner surmise).

        Parameters
        ----------
        s : array-like
            Normalized spacings.
        omega : float
            Brody parameter in [0, 1].

        Returns
        -------
        P : ndarray
        """
        s = np.asarray(s, dtype=float)
        c = cls._brody_normalization(omega)
        return (1.0 + omega) * c * s**omega * np.exp(-c * s ** (omega + 1.0))

    # ------------------------------------------------------------------
    @classmethod
    def brody_parameter(cls, spacings: NDArray[np.float64]) -> Dict[str, float]:
        """
        Fit the Brody parameter ω via maximum-likelihood estimation.

        Parameters
        ----------
        spacings : array-like
            Normalized level spacings.

        Returns
        -------
        result : dict with keys
            'omega'  – best-fit Brody parameter
            'omega_std' – estimated standard error
            'log_likelihood' – log-likelihood at optimum
        """
        spacings = np.asarray(spacings, dtype=float)
        spacings = spacings[spacings > 1e-10]

        def neg_log_likelihood(omega_arr):
            omega = float(omega_arr[0])
            if omega < 0.0 or omega > 2.0:
                return 1e12
            c = cls._brody_normalization(omega)
            log_p = (
                np.log(1.0 + omega)
                + np.log(c)
                + omega * np.log(spacings)
                - c * spacings ** (omega + 1.0)
            )
            return -np.sum(log_p)

        result = optimize.minimize(
            neg_log_likelihood,
            x0=[0.5],
            method="Nelder-Mead",
            options={"xatol": 1e-6, "fatol": 1e-8, "maxiter": 5000},
        )
        omega_best = float(result.x[0])
        # Estimate uncertainty via finite-difference Hessian
        h = 1e-4
        f0 = neg_log_likelihood([omega_best])
        fp = neg_log_likelihood([omega_best + h])
        fm = neg_log_likelihood([omega_best - h])
        d2f = (fp - 2 * f0 + fm) / h**2
        omega_std = 1.0 / np.sqrt(max(d2f, 1e-12))

        return {
            "omega": omega_best,
            "omega_std": omega_std,
            "log_likelihood": -float(result.fun),
        }

    # ------------------------------------------------------------------
    @staticmethod
    def kolmogorov_smirnov_test(
        spacings: NDArray[np.float64],
        ensemble: Literal["GOE", "GUE", "Poisson"] = "GOE",
    ) -> Dict[str, float]:
        """
        Kolmogorov-Smirnov test against a theoretical spacing distribution.

        Parameters
        ----------
        spacings : array-like
            Empirical normalized spacings.
        ensemble : {'GOE', 'GUE', 'Poisson'}
            Target theoretical distribution.

        Returns
        -------
        result : dict with keys
            'statistic' – KS statistic D
            'p_value'   – p-value (large → consistent with ensemble)
            'ensemble'  – label
        """
        spacings = np.asarray(spacings, dtype=float)
        spacings = np.sort(spacings[spacings > 0])

        if ensemble == "GOE":
            # CDF of P_GOE(s) = (π/2) s exp(-πs²/4)
            # ∫_0^s P_GOE(s') ds' = 1 - exp(-πs²/4)
            def cdf(s):
                return 1.0 - np.exp(-np.pi * s**2 / 4.0)

        elif ensemble == "GUE":
            # Approximate GUE CDF via numerical integration
            s_grid = np.linspace(0, spacings.max() * 1.1 + 1, 2000)
            pdf_grid = GUEEnsemble.wigner_surmise_gue(s_grid)
            cdf_grid = np.cumsum(pdf_grid) * (s_grid[1] - s_grid[0])
            cdf_grid /= cdf_grid[-1]

            def cdf(s):
                return np.interp(s, s_grid, cdf_grid)

        elif ensemble == "Poisson":
            # CDF of exp(-s): 1 - exp(-s)
            def cdf(s):
                return 1.0 - np.exp(-s)

        else:
            raise ValueError(f"Unknown ensemble: {ensemble!r}")

        n = len(spacings)
        empirical_cdf = np.arange(1, n + 1) / n
        theoretical_cdf = cdf(spacings)
        D = np.max(np.abs(empirical_cdf - theoretical_cdf))
        # Kolmogorov distribution approximation
        sqrt_n = np.sqrt(n)
        ks_stat_scaled = (sqrt_n + 0.12 + 0.11 / sqrt_n) * D
        p_value = float(stats.kstest(spacings, cdf).pvalue)

        return {"statistic": float(D), "p_value": p_value, "ensemble": ensemble}


# ---------------------------------------------------------------------------
# Quantum Chaos Classifier
# ---------------------------------------------------------------------------

class QuantumChaosClassifier:
    """
    Classify a Hamiltonian's quantum chaos class from spectral statistics.

    The classifier fits the Brody parameter ω and runs KS tests against
    GOE, GUE, and Poisson distributions.  Time-reversal symmetry is probed
    by checking whether the matrix is real symmetric (GOE) or complex
    Hermitian with imaginary parts (GUE).
    """

    # ------------------------------------------------------------------
    @staticmethod
    def _compute_spacings(H: NDArray) -> NDArray[np.float64]:
        """Unfold eigenvalues and return normalized spacings."""
        ev = np.sort(np.linalg.eigvalsh(H))
        N = len(ev)
        degree = min(5, N // 10)
        coeffs = np.polyfit(ev, np.arange(1, N + 1, dtype=float), degree)
        unfolded = np.polyval(coeffs, ev)
        spacings = np.diff(unfolded)
        spacings = spacings[spacings > 0]
        return spacings / np.mean(spacings)

    # ------------------------------------------------------------------
    @classmethod
    def classify(
        cls, H: NDArray
    ) -> Dict[str, object]:
        """
        Classify H into 'GOE', 'GUE', or 'Poisson' based on level statistics.

        Decision rule:
          1. If ω < 0.25 → Poisson (integrable)
          2. If matrix is real symmetric and ω ≥ 0.75 → GOE
          3. If matrix has significant imaginary off-diagonal elements
             and ω ≥ 0.75 → GUE
          4. Otherwise → ambiguous (intermediate Brody parameter)

        Parameters
        ----------
        H : ndarray, shape (N, N)
            Quantum Hamiltonian (real symmetric or complex Hermitian).

        Returns
        -------
        result : dict with keys
            'classification' – 'GOE', 'GUE', 'Poisson', or 'Intermediate'
            'brody_omega'    – fitted Brody parameter
            'ks_goe'         – KS statistic vs GOE
            'ks_poisson'     – KS statistic vs Poisson
            'is_complex'     – whether H has significant imaginary parts
        """
        spacings = cls._compute_spacings(H)
        brody = LevelStatistics.brody_parameter(spacings)
        omega = brody["omega"]

        ks_goe = LevelStatistics.kolmogorov_smirnov_test(spacings, "GOE")
        ks_poisson = LevelStatistics.kolmogorov_smirnov_test(spacings, "Poisson")

        is_complex = np.issubdtype(H.dtype, np.complexfloating) and (
            np.max(np.abs(np.imag(H))) > 1e-10
        )

        if omega < 0.25:
            label = "Poisson"
        elif omega >= 0.75:
            label = "GUE" if is_complex else "GOE"
        else:
            label = "Intermediate"

        return {
            "classification": label,
            "brody_omega": omega,
            "ks_goe": ks_goe["statistic"],
            "ks_goe_pvalue": ks_goe["p_value"],
            "ks_poisson": ks_poisson["statistic"],
            "ks_poisson_pvalue": ks_poisson["p_value"],
            "is_complex": is_complex,
        }

    # ------------------------------------------------------------------
    @staticmethod
    def spectral_rigidity(
        eigenvalues: NDArray[np.float64], L_max: float = 20.0, n_L: int = 40
    ) -> Tuple[NDArray[np.float64], NDArray[np.float64]]:
        """
        Compute the spectral rigidity Δ₃(L) statistic (Dyson-Mehta).

        Δ₃(L) = ⟨min_{A,B} (1/L) ∫_{E-L/2}^{E+L/2} [N̂(e) - Ae - B]² de⟩_E

        where N̂(e) is the unfolded staircase function.

        Theoretical predictions:
          Poisson: Δ₃(L) = L/15
          GOE:     Δ₃(L) ≈ (1/π²)[ln(2πL) + γ_E - 5/4 - π²/8]  for large L

        Parameters
        ----------
        eigenvalues : array-like
            Sorted eigenvalues (will be unfolded internally).
        L_max : float
            Maximum interval length for Δ₃.
        n_L : int
            Number of L values to sample.

        Returns
        -------
        L_vals : ndarray
        delta3 : ndarray
        """
        ev = np.sort(np.asarray(eigenvalues, dtype=float))
        N = len(ev)
        degree = min(5, N // 10)
        coeffs = np.polyfit(ev, np.arange(1, N + 1, dtype=float), degree)
        unfolded = np.polyval(coeffs, ev)

        L_vals = np.linspace(1.0, L_max, n_L)
        delta3 = np.zeros(n_L)

        for i_L, L in enumerate(L_vals):
            # Sample many sub-intervals of length L and average
            n_samples = min(200, N // 2)
            centers = np.linspace(
                unfolded[N // 4], unfolded[3 * N // 4], n_samples
            )
            d3_samples = []
            for E0 in centers:
                mask = (unfolded >= E0 - L / 2) & (unfolded < E0 + L / 2)
                n_in = np.sum(mask)
                if n_in < 3:
                    continue
                e_local = unfolded[mask]
                # Fit best linear staircase A*e + B inside interval
                A_mat = np.column_stack([e_local, np.ones(n_in)])
                # staircase = rank within unfolded (already integer-valued)
                staircase = np.searchsorted(unfolded, e_local, side="right").astype(float)
                coeffs_lin, _, _, _ = np.linalg.lstsq(A_mat, staircase, rcond=None)
                residuals = staircase - (A_mat @ coeffs_lin)
                d3_samples.append(np.mean(residuals**2))
            delta3[i_L] = np.mean(d3_samples) if d3_samples else np.nan

        return L_vals, delta3

    # ------------------------------------------------------------------
    @staticmethod
    def delta3_poisson(L: NDArray[np.float64]) -> NDArray[np.float64]:
        """Theoretical Δ₃ for Poisson (integrable) statistics: L/15."""
        return np.asarray(L, dtype=float) / 15.0

    # ------------------------------------------------------------------
    @staticmethod
    def delta3_goe(L: NDArray[np.float64]) -> NDArray[np.float64]:
        """
        GOE theoretical Δ₃ (large-L asymptotic, Mehta 1991):
          Δ₃(L) ≈ (1/π²)[ln(2πL) + γ_E - 5/4 - π²/8]
        """
        L = np.asarray(L, dtype=float)
        gamma_E = 0.5772156649  # Euler-Mascheroni constant
        return (1.0 / np.pi**2) * (np.log(2 * np.pi * L) + gamma_E - 5.0 / 4.0 - np.pi**2 / 8.0)

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def run_demo() -> None:
    """
    Demonstration of random matrix theory tools.

    Generates:
      1. GOE 200×200 matrix → chaotic spectrum (Wigner surmise)
      2. Diagonal + small off-diagonal → near-Poisson (integrable)

    Prints spectral statistics and classification results.
    """
    print("=" * 65)
    print("Random Matrix Theory of Quantum Chaos — Demo")
    print("=" * 65)

    rng = np.random.default_rng(0)

    # ------------------------------------------------------------------
    # Case 1: GOE (fully chaotic)
    # ------------------------------------------------------------------
    print("\n[1] GOE ensemble  N=200, σ=1.0")
    goe = GOEEnsemble(N=200, sigma=1.0, seed=42)
    H_goe = goe.generate()
    ev_goe = goe.eigenvalues()

    R_goe = 2.0 * goe.sigma * np.sqrt(goe.N)
    print(f"    Bulk radius R = 2σ√N = {R_goe:.4f}")
    print(f"    Empirical eigenvalue range: [{ev_goe.min():.4f}, {ev_goe.max():.4f}]")
    print(f"    Mean eigenvalue (should ≈ 0): {ev_goe.mean():.6f}")

    spacings_goe = goe.level_spacings()
    brody_goe = LevelStatistics.brody_parameter(spacings_goe)
    ks_goe = LevelStatistics.kolmogorov_smirnov_test(spacings_goe, "GOE")
    ks_poi_goe = LevelStatistics.kolmogorov_smirnov_test(spacings_goe, "Poisson")
    print(f"    Brody ω = {brody_goe['omega']:.4f}  (1 = GOE, 0 = Poisson)")
    print(f"    KS vs GOE:     D = {ks_goe['statistic']:.4f},  p = {ks_goe['p_value']:.4f}")
    print(f"    KS vs Poisson: D = {ks_poi_goe['statistic']:.4f},  p = {ks_poi_goe['p_value']:.6f}")

    cls_goe = QuantumChaosClassifier.classify(H_goe)
    print(f"    Classification: {cls_goe['classification']}")

    # Semicircle law check
    s_vals = np.linspace(-R_goe * 1.1, R_goe * 1.1, 300)
    rho = GOEEnsemble.wigner_semicircle(s_vals, R_goe)
    print(f"    Semicircle peak (at λ=0): ρ(0) = {GOEEnsemble.wigner_semicircle(np.array([0.0]), R_goe)[0]:.6f}")
    print(f"    Expected ρ(0) = 2/(πR) = {2.0 / (np.pi * R_goe):.6f}")

    # ------------------------------------------------------------------
    # Case 2: Integrable-like (diagonal + tiny random coupling)
    # ------------------------------------------------------------------
    print("\n[2] Near-Poisson (integrable) Hamiltonian  N=200")
    N = 200
    # Poisson-like: uncorrelated energy levels (diagonal random matrix)
    # plus a very small perturbation (ε ≪ mean spacing)
    eps = 0.01
    diag_vals = np.sort(rng.uniform(-10, 10, N))
    H_int = np.diag(diag_vals)
    # Add tiny off-diagonal noise
    A = rng.normal(0, eps / np.sqrt(N), (N, N))
    H_int = H_int + eps * (A + A.T) / 2.0

    goe_tmp = GOEEnsemble(N=N, sigma=1.0, seed=1)
    goe_tmp._H = H_int
    goe_tmp._eigenvalues = None
    spacings_int = goe_tmp.level_spacings()
    brody_int = LevelStatistics.brody_parameter(spacings_int)
    ks_goe_int = LevelStatistics.kolmogorov_smirnov_test(spacings_int, "GOE")
    ks_poi_int = LevelStatistics.kolmogorov_smirnov_test(spacings_int, "Poisson")
    print(f"    Brody ω = {brody_int['omega']:.4f}  (1 = GOE, 0 = Poisson)")
    print(f"    KS vs GOE:     D = {ks_goe_int['statistic']:.4f},  p = {ks_goe_int['p_value']:.6f}")
    print(f"    KS vs Poisson: D = {ks_poi_int['statistic']:.4f},  p = {ks_poi_int['p_value']:.4f}")

    cls_int = QuantumChaosClassifier.classify(H_int)
    print(f"    Classification: {cls_int['classification']}")

    # ------------------------------------------------------------------
    # Case 3: GUE
    # ------------------------------------------------------------------
    print("\n[3] GUE ensemble  N=200, σ=1.0")
    gue = GUEEnsemble(N=200, sigma=1.0, seed=99)
    H_gue = gue.generate()
    ev_gue = gue.eigenvalues()
    spacings_gue = gue.level_spacings()
    brody_gue = LevelStatistics.brody_parameter(spacings_gue)
    cls_gue = QuantumChaosClassifier.classify(H_gue)
    print(f"    Brody ω = {brody_gue['omega']:.4f}")
    print(f"    Classification: {cls_gue['classification']}")
    print(f"    Is complex Hermitian: {cls_gue['is_complex']}")

    # ------------------------------------------------------------------
    # Spectral rigidity
    # ------------------------------------------------------------------
    print("\n[4] Spectral Rigidity Δ₃(L)")
    L_vals, d3_goe = QuantumChaosClassifier.spectral_rigidity(ev_goe, L_max=15, n_L=10)
    d3_poi_theory = QuantumChaosClassifier.delta3_poisson(L_vals)
    d3_goe_theory = QuantumChaosClassifier.delta3_goe(L_vals)
    print(f"    {'L':>6}  {'Δ₃(empirical GOE)':>20}  {'Δ₃(GOE theory)':>16}  {'Δ₃(Poisson)':>12}")
    for L, d3e, d3gt, d3pt in zip(L_vals, d3_goe, d3_goe_theory, d3_poi_theory):
        print(f"    {L:6.2f}  {d3e:20.6f}  {d3gt:16.6f}  {d3pt:12.6f}")

    print("\nDemo complete.")


if __name__ == "__main__":
    run_demo()

