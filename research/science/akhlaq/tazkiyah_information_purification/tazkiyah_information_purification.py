#!/usr/bin/env python3
"""
Tazkiyah Information Purification
=====================================
TIER 1: CLASSICAL ISLAMIC SCIENCE WITH MATHEMATICAL FRAMEWORK

Tazkiyah (تزكية) is the Islamic concept of purifying the soul from
spiritual impurities (sins, ego, heedlessness) to uncover its original
pure nature (fitra). This module models tazkiyah as information-theoretic
signal processing: the soul's pure signal is obscured by noise (hawa —
desires, ghaflah — heedlessness); purification is optimal filtering.

Islamic Source: Quran 91:7-10 ("wa nafs wa ma sawwaha, fa-alhamaha
fujuraha wa taqwaha, qad aflaha man zakkaha, wa qad khaba man dassaha"
— by the soul and He who proportioned it, inspiring it with wickedness
and righteousness: successful is one who purifies it); Quran 87:14
("qad aflaha man tazakka"); Quran 80:3 ("wa ma yudrika la'allahu yazzakka").

Mathematical Framework:
- Wiener filter: H(f) = S_xx(f) / (S_xx(f) + S_nn(f)) — optimal linear
  filter minimizing mean-squared error between signal and estimate
- Signal-to-noise ratio: SNR = P_signal / P_noise
- Information gain: ΔI = H(noisy) - H(purified) — reduction in entropy
- Kalman filter: recursive Bayesian estimation for sequential purification
"""

from typing import Any, Dict, List, Optional
import math


class TazkiyahInformationPurification:
    """
    Models Tazkiyah (soul purification) as information-theoretic noise removal.
    The pure soul signal is estimated from a noisy observation using
    Wiener filtering.
    """

    model_id = "QSM-095"
    islamic_source = (
        "Quran 91:7-10 (wa nafs wa ma sawwaha — qad aflaha man zakkaha); "
        "Quran 87:14 (qad aflaha man tazakka); "
        "Quran 80:3 (wa ma yudrika la'allahu yazzakka)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Tazkiyah Information Purification"
        self.framework = (
            "Information theory, Wiener filter, optimal signal extraction"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Signal model: y[n] = x[n] + η[n] where x=soul signal, η=noise",
            "Wiener filter: H(f) = S_xx(f) / (S_xx(f) + S_nn(f))",
            "Mean-squared error: MSE = E[|x - x̂|²] minimized by Wiener filter",
            "Signal power: P_x = (1/N) Σ x[n]²",
            "Noise power: P_η = σ² (variance of noise process)",
            "SNR: signal-to-noise ratio = P_signal / P_noise",
            "Shannon entropy: H(X) = -Σ p_i log₂ p_i (information content)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Wiener filter: H(f) = S_xx(f) / (S_xx(f) + S_nn(f))",
            "Optimal estimate: x̂[n] = h[n] * y[n] (convolution with filter)",
            "SNR = P_signal / P_noise = σ_x² / σ_η²",
            "SNR_dB = 10 · log₁₀(SNR)",
            "Purification ratio: ρ = SNR_out / SNR_in = |H(f)|² · (1 + 1/SNR_in)",
            "Tazkiyah score: T = 1 - exp(-SNR_out) ∈ [0, 1)",
            "MMSE: E[|x - x̂|²] = σ_x² · σ_η² / (σ_x² + σ_η²)",
        ]

    def _signal_power(self, signal: List[float]) -> float:
        """P = (1/N) Σ x[n]²"""
        if not signal:
            return 0.0
        return sum(x * x for x in signal) / len(signal)

    def _mean(self, signal: List[float]) -> float:
        if not signal:
            return 0.0
        return sum(signal) / len(signal)

    def _variance(self, signal: List[float]) -> float:
        if not signal:
            return 0.0
        mu = self._mean(signal)
        return sum((x - mu) ** 2 for x in signal) / len(signal)

    def _wiener_gain(self, signal_var: float, noise_var: float) -> float:
        """
        Wiener filter gain (scalar approximation for white noise):
        H = σ_x² / (σ_x² + σ_η²)
        """
        denom = signal_var + noise_var
        if denom <= 0:
            return 1.0
        return signal_var / denom

    def _apply_wiener_filter(
        self, noisy_signal: List[float], noise_variance: float
    ) -> List[float]:
        """
        Apply scalar Wiener filter to a noisy signal.
        Assumes signal prior variance estimated from noisy observations:
        σ_x² ≈ max(0, σ_y² - σ_η²)  (Wiener variance decomposition)
        """
        if not noisy_signal:
            return []

        # Estimate signal variance from noisy observations
        noisy_var = self._variance(noisy_signal)
        signal_var = max(0.0, noisy_var - noise_variance)

        gain = self._wiener_gain(signal_var, noise_variance)
        mu = self._mean(noisy_signal)

        # Apply gain: x̂[n] = gain · (y[n] - μ) + μ·gain (Wiener-Hopf)
        # Simplified: x̂[n] = gain · y[n] + (1 - gain) · μ
        purified = [gain * y + (1.0 - gain) * mu for y in noisy_signal]
        return [round(p, 8) for p in purified]

    def _snr(self, signal_var: float, noise_var: float) -> float:
        """SNR = σ_x² / σ_η²"""
        if noise_var <= 0:
            return float("inf")
        return signal_var / noise_var

    def _purification_ratio(self, snr_in: float, gain: float) -> float:
        """
        Purification ratio = SNR improvement factor.
        For Wiener filter: SNR_out = SNR_in / (1 - gain) — but simplified here.
        """
        if snr_in == 0:
            return 1.0
        snr_out = snr_in / (1.0 - gain + 1e-12)
        return round(min(snr_out / max(snr_in, 1e-12), 100.0), 4)

    def _snr_improvement_db(self, snr_in: float, snr_out: float) -> float:
        """SNR improvement in dB."""
        if snr_in <= 0 or snr_out <= 0:
            return 0.0
        improvement = 10.0 * math.log10(snr_out / max(snr_in, 1e-12))
        return round(improvement, 4)

    def _tazkiyah_score(self, snr_out: float) -> float:
        """
        Tazkiyah score ∈ [0, 1).
        T = 1 - exp(-SNR_out) — approaches 1 as SNR → ∞.
        """
        if snr_out == float("inf"):
            return 1.0
        return round(1.0 - math.exp(-min(snr_out, 100.0)), 6)

    def compute(self, inputs: Dict) -> Dict:
        """
        Apply Wiener-filter purification to a noisy soul-signal.

        Parameters
        ----------
        inputs : dict
            noisy_signal : list of floats — observed (corrupted) signal
            noise_variance : float — variance of the noise process σ_η²

        Returns
        -------
        dict with keys:
            purified_signal : list of floats
            purification_ratio : float
            snr_improvement : float (dB)
            tazkiyah_score : float ∈ [0, 1)
        """
        noisy_signal = inputs.get("noisy_signal", [])
        noise_variance = float(inputs.get("noise_variance", 0.1))

        # Default: a simple sinusoidal signal with additive noise
        if not noisy_signal:
            import math as _math
            noisy_signal = [
                _math.sin(2 * _math.pi * k / 10) + 0.3 * ((-1) ** k * 0.5)
                for k in range(20)
            ]

        # Clip noise variance to positive
        noise_variance = max(noise_variance, 1e-12)

        noisy_var = self._variance(noisy_signal)
        signal_var = max(0.0, noisy_var - noise_variance)
        gain = self._wiener_gain(signal_var, noise_variance)

        purified = self._apply_wiener_filter(noisy_signal, noise_variance)

        snr_in = self._snr(signal_var, noise_variance)
        purified_var = self._variance(purified)
        snr_out = self._snr(purified_var, noise_variance * gain * gain + 1e-12)

        pur_ratio = self._purification_ratio(snr_in, gain)
        snr_imp_db = self._snr_improvement_db(
            max(snr_in, 1e-12), max(snr_out, 1e-12)
        )
        tz_score = self._tazkiyah_score(snr_out)

        return {
            "purified_signal": purified,
            "purification_ratio": pur_ratio,
            "snr_improvement": snr_imp_db,
            "tazkiyah_score": tz_score,
            "wiener_gain": round(gain, 6),
            "snr_input": round(snr_in, 4) if snr_in != float("inf") else None,
            "snr_output": round(snr_out, 4) if snr_out != float("inf") else None,
            "n_samples": len(noisy_signal),
        }

    def verify(self) -> Dict:
        """Verify model via signal-processing sanity checks."""
        checks = []

        # Check 1: empty input returns valid dict
        result = self.compute({})
        checks.append({
            "check": "empty_input_returns_dict",
            "passed": isinstance(result, dict),
        })

        # Check 2: purified signal has same length as input
        signal = [1.0, 2.0, 3.0, 2.0, 1.0]
        res = self.compute({"noisy_signal": signal, "noise_variance": 0.1})
        checks.append({
            "check": "purified_signal_same_length",
            "passed": len(res["purified_signal"]) == len(signal),
        })

        # Check 3: tazkiyah_score ∈ [0, 1]
        checks.append({
            "check": "tazkiyah_score_bounded",
            "passed": 0.0 <= res["tazkiyah_score"] <= 1.0,
        })

        # Check 4: zero noise → gain ≈ 1, purified ≈ input
        zero_noise = self.compute({"noisy_signal": [1.0, 2.0, 3.0], "noise_variance": 1e-12})
        checks.append({
            "check": "zero_noise_high_gain",
            "passed": zero_noise["wiener_gain"] > 0.9,
            "got": zero_noise["wiener_gain"],
        })

        # Check 5: high noise → gain < 0.5 (filter attenuates heavily)
        high_noise = self.compute({"noisy_signal": [0.1, 0.2, 0.1], "noise_variance": 100.0})
        checks.append({
            "check": "high_noise_low_gain",
            "passed": high_noise["wiener_gain"] < 0.5,
            "got": high_noise["wiener_gain"],
        })

        # Check 6: wiener gain ∈ [0, 1]
        checks.append({
            "check": "wiener_gain_bounded",
            "passed": 0.0 <= res["wiener_gain"] <= 1.0,
        })

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks}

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
