#!/usr/bin/env python3
"""WaswasStochasticNoise: Waswas as additive Gaussian noise in decision process.

Waswas (وسواس) — the insinuating whisper / temptation — is modelled as additive
stochastic noise corrupting a decision signal: y = f(x) + epsilon, where
epsilon ~ N(0, sigma^2). The signal-to-noise ratio (SNR) decreases with waswas
intensity and increases with iman (faith resilience).
"""
from typing import Any, Dict, List, Optional
import math


class WaswasStochasticNoise:
    """Stochastic noise / SNR model grounded in Waswas.

    Islamic source: An-Nas 114:4-5; Qaf 50:16
    ('The whisperer who withdraws — who whispers in the breasts of mankind.')
    """

    model_id = "QSM-615"
    islamic_source = "Quran 114:4-5 (An-Nas); 50:16 (Qaf)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Waswas Stochastic Noise"
        self.framework = (
            "Additive Gaussian noise y = f(x) + epsilon; "
            "SNR = P_signal / P_noise; iman increases SNR"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Signal model: y = f(x) + epsilon",
            "Noise distribution: epsilon ~ N(0, sigma_waswas^2)",
            "SNR (linear): SNR = P_signal / P_waswas",
            "SNR (dB): SNR_dB = 10 * log10(SNR)",
            "Iman effect: sigma_effective = sigma_waswas / (1 + iman_level)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "y_i = signal_i + epsilon_i,  epsilon_i ~ N(0, sigma^2)",
            "P_signal = (1/n) * sum(signal_i^2)",
            "P_noise = sigma_waswas^2",
            "SNR = P_signal / P_noise",
            "SNR_dB = 10 * log10(SNR)",
        ]

    @staticmethod
    def _gaussian_pdf(x: float, mu: float, sigma: float) -> float:
        if sigma <= 0:
            return 0.0
        return math.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute SNR and noise-corrupted decision quality.

        Parameters
        ----------
        inputs:
            signal        : List[float] — clean decision signal values.
            sigma_waswas  : float       — noise standard deviation.
            iman_level    : float       — faith resilience in [0, ∞), reduces noise.

        Returns
        -------
        dict with keys:
            P_signal        : signal power.
            P_noise         : effective noise power.
            SNR             : linear signal-to-noise ratio.
            SNR_dB          : SNR in decibels.
            sigma_effective : noise sigma after iman reduction.
            decision_quality: tanh(SNR / 10) — bounded quality measure.
        """
        signal: List[float] = inputs.get("signal", [1.0, -1.0, 1.0, -1.0, 1.0])
        sigma_waswas: float = float(inputs.get("sigma_waswas", 0.5))
        iman_level: float = float(inputs.get("iman_level", 0.0))

        if sigma_waswas <= 0:
            sigma_waswas = 1e-9
        if iman_level < 0:
            iman_level = 0.0

        sigma_effective = sigma_waswas / (1.0 + iman_level)
        if sigma_effective <= 0:
            sigma_effective = 1e-9

        n = len(signal) or 1
        P_signal = sum(s ** 2 for s in signal) / n
        P_noise = sigma_effective ** 2

        SNR = P_signal / P_noise if P_noise > 0 else float("inf")
        SNR_dB = 10.0 * math.log10(SNR) if SNR > 0 else -float("inf")

        decision_quality = math.tanh(SNR / 10.0)

        return {
            "P_signal": P_signal,
            "P_noise": P_noise,
            "SNR": SNR,
            "SNR_dB": SNR_dB,
            "sigma_effective": sigma_effective,
            "decision_quality": decision_quality,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_low = self.compute({"signal": [1.0] * 5, "sigma_waswas": 0.1, "iman_level": 0.0})
        r_high = self.compute({"signal": [1.0] * 5, "sigma_waswas": 1.0, "iman_level": 0.0})
        checks.append({
            "name": "more_noise_lower_snr",
            "passed": r_low["SNR"] > r_high["SNR"],
            "detail": "Higher sigma_waswas reduces SNR",
        })

        r_iman = self.compute({"signal": [1.0] * 5, "sigma_waswas": 1.0, "iman_level": 1.0})
        checks.append({
            "name": "iman_increases_snr",
            "passed": r_iman["SNR"] > r_high["SNR"],
            "detail": "Iman reduces effective noise, increasing SNR",
        })

        checks.append({
            "name": "decision_quality_range",
            "passed": 0.0 <= r_low["decision_quality"] <= 1.0,
            "detail": "Decision quality is bounded",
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
