#!/usr/bin/env python3
"""Malakut Unseen Dual Space (QSM-117)
Islamic Source: Quran 6:75 (Ibrahim shown the malakut of heavens and earth); 36:83 (dominion in His hand)
Math Framework: Functional analysis, dual spaces, Discrete Fourier Transform, Parseval identity
"""
from typing import Any, Dict, List, Optional
import math


class MalakutUnseenDualSpace:
    model_id = "QSM-117"
    islamic_source = (
        "Quran 6:75 (Ibrahim shown the malakut of heavens and earth); "
        "36:83 (glory to He in whose hand is the dominion of all things)"
    )
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Malakut Unseen Dual Space"
        self.framework = "Functional analysis, dual spaces, Fourier transform between domains"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Discrete Fourier Transform: F̂_k = Σ_{n=0}^{N-1} f_n · exp(-2πi·k·n/N)",
            "Parseval identity: Σ|f_n|² = (1/N)·Σ|F̂_k|²  [energy conservation]",
            "Dual space pairing: ⟨f, g⟩_{L²} = ⟨F̂, Ĝ⟩_{L²}  [Plancherel theorem]",
            "Laplace transform: F(s) = ∫_0^∞ f(t) exp(-st) dt",
            "Duality gap: Δ = |E_mulk - E_malakut| / E_mulk  [energy discrepancy]",
            "Spectral content: power spectrum P_k = |F̂_k|² / Σ|F̂_j|²",
            "Unseen energy: E_malakut = Σ|F̂_k|² / N  [energy in spectral domain]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F̂_k = Σ_{n=0}^{N-1} f_n · exp(-2πi·k·n/N)  [DFT]",
            "Parseval: Σ_{n}|f_n|² = (1/N)·Σ_{k}|F̂_k|²  [energy conservation]",
            "Malakut = F(Mulk)  [transform maps visible to unseen]",
            "Duality gap Δ = |E_mulk - E_malakut| / (E_mulk + ε)",
            "Correspondence score = exp(-Δ)  [how well duality holds]",
            "Spectral entropy H = -Σ P_k · log(P_k + ε)  [spectral complexity]",
        ]

    def _dft(self, f: List[float]) -> List[complex]:
        """Compute Discrete Fourier Transform (naive O(N^2), stdlib only)."""
        n = len(f)
        if n == 0:
            return []
        F = []
        for k in range(n):
            val = complex(0, 0)
            for j in range(n):
                angle = -2 * math.pi * k * j / n
                val += f[j] * complex(math.cos(angle), math.sin(angle))
            F.append(val)
        return F

    def _laplace_approx(self, f: List[float], s: float = 1.0) -> List[float]:
        """
        Discrete Laplace transform approximation: F_k = Σ_n f_n · exp(-s·n/N).
        Returns real-valued spectral representation for each frequency bin.
        """
        n = len(f)
        if n == 0:
            return []
        result = []
        for k in range(n):
            val = sum(f[j] * math.exp(-s * j * k / max(n, 1)) for j in range(n))
            result.append(val)
        return result

    def _spectral_power(self, F: List[complex]) -> List[float]:
        """Power spectrum |F̂_k|²."""
        return [abs(c) ** 2 for c in F]

    def _parseval_check(self, f: List[float], F: List[complex]) -> float:
        """Parseval identity ratio: (1/N)·Σ|F̂_k|² / Σ|f_n|²  (should be ≈1)."""
        n = len(f)
        e_mulk = sum(x ** 2 for x in f)
        e_malakut = sum(abs(c) ** 2 for c in F) / n
        eps = 1e-9
        return e_malakut / max(e_mulk, eps)

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute malakut/mulk dual space transformation.

        inputs:
            mulk_observations: list of floats (visible phenomena)
            transform_basis: str ('fourier' or 'laplace')

        returns:
            malakut_representation, spectral_content, duality_gap, unseen_energy, correspondence_score
        """
        mulk_obs = inputs.get("mulk_observations", [1.0, 2.0, 1.5, 0.8, 1.2, 0.5, 1.8, 0.9])
        transform_basis = str(inputs.get("transform_basis", "fourier")).lower()

        f = [float(x) for x in mulk_obs]
        n = len(f) if f else 1

        if transform_basis == "laplace":
            laplace_vals = self._laplace_approx(f, s=1.0)
            malakut_repr = [round(v, 6) for v in laplace_vals]
            # Treat as real-valued spectrum
            F_complex = [complex(v, 0) for v in laplace_vals]
        else:
            # Default: Fourier
            F_complex = self._dft(f)
            malakut_repr = [round(abs(c), 6) for c in F_complex]  # magnitudes

        power = self._spectral_power(F_complex)
        total_power = sum(power) + 1e-9
        spectral_content = [round(p / total_power, 6) for p in power]

        e_mulk = sum(x ** 2 for x in f)
        e_malakut = sum(power) / n
        eps = 1e-9
        duality_gap = abs(e_mulk - e_malakut) / max(e_mulk, eps)
        correspondence_score = math.exp(-duality_gap)
        unseen_energy = e_malakut

        # Spectral entropy
        spectral_entropy = -sum(p * math.log(p + eps) for p in spectral_content)

        return {
            "malakut_representation": malakut_repr,
            "spectral_content": spectral_content,
            "duality_gap": round(duality_gap, 6),
            "unseen_energy": round(unseen_energy, 6),
            "correspondence_score": round(correspondence_score, 6),
            "e_mulk": round(e_mulk, 6),
            "e_malakut": round(e_malakut, 6),
            "spectral_entropy": round(spectral_entropy, 6),
            "transform_basis": transform_basis,
            "n": n,
        }

    def verify(self) -> Dict:
        """Verify Fourier duality and Parseval identity."""
        checks = []

        # Parseval: energy should be conserved (ratio ≈ 1)
        f = [1.0, 2.0, 3.0, 4.0]
        F = self._dft(f)
        parseval_ratio = self._parseval_check(f, F)
        checks.append(f"Parseval identity ratio ≈ 1.0: {parseval_ratio:.6f} → {abs(parseval_ratio - 1.0) < 1e-6}")

        # DFT of constant signal → all energy in DC component (k=0)
        f_const = [1.0, 1.0, 1.0, 1.0]
        F_const = self._dft(f_const)
        dc_dominant = abs(F_const[0]) > abs(F_const[1]) + abs(F_const[2])
        checks.append(f"Constant signal → DC dominant: |F[0]|={abs(F_const[0]):.2f} > others → {dc_dominant}")

        # DFT length = input length
        f_test = [1.0, 2.0, 3.0, 4.0, 5.0]
        F_test = self._dft(f_test)
        checks.append(f"DFT length equals input: {len(F_test)} = {len(f_test)} → {len(F_test) == len(f_test)}")

        # Duality gap in [0, ∞)
        result = self.compute({})
        dg = result["duality_gap"]
        checks.append(f"Duality gap >= 0: {dg:.4f} → {dg >= 0.0}")

        # Correspondence score in (0, 1]
        cs = result["correspondence_score"]
        checks.append(f"Correspondence score ∈ (0,1]: {cs:.4f} → {0.0 < cs <= 1.0}")

        # Spectral content sums to 1
        sc_sum = sum(result["spectral_content"])
        checks.append(f"Spectral content sums to 1.0: {sc_sum:.6f} → {abs(sc_sum - 1.0) < 1e-5}")

        # Required output keys
        required = ["malakut_representation", "spectral_content", "duality_gap",
                    "unseen_energy", "correspondence_score"]
        all_keys = all(k in result for k in required)
        checks.append(f"All output keys present → {all_keys}")

        valid = (
            abs(parseval_ratio - 1.0) < 1e-6
            and dc_dominant
            and len(F_test) == len(f_test)
            and dg >= 0.0
            and 0.0 < cs <= 1.0
            and abs(sc_sum - 1.0) < 1e-5
            and all_keys
        )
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
