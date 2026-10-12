#!/usr/bin/env python3
"""Tartil Recitation Acoustic Module (QSM-082).

Models the Quranic recitation style of tartil (slow, measured, clear recitation)
as an acoustic signal processing problem. Quran 73:4 commands "wa rattil al-Quran
tartila" — recite the Quran with measured recitation. This module applies Fourier
analysis and prosodic feature extraction to quantify tartil compliance.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class TartilRecitationAcoustic:
    """Acoustic signal processing model of Quranic tartil recitation.

    Analyzes syllable duration sequences and pause structures using
    Discrete Fourier Transform, rhythm regularity indices, and spectral
    entropy to produce a quantitative tartil compliance score aligned
    with classical tajweed rules.
    """

    model_id = "QSM-082"
    islamic_source = (
        "Quran 73:4 (wa rattil al-Quran tartila — recite with measured recitation); "
        "Quran 25:32 (wa rattalnahu tartila — revealed in measured stages); "
        "Imam al-Jazari, Al-Muqaddimah al-Jazariyyah (tajweed rules on letter duration)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        # Minimum acceptable inter-pause interval (ms)
        self.min_pause_ms = self.config.get("min_pause_ms", 100.0)
        # Target syllable duration range for tartil (ms)
        self.tartil_syllable_range = self.config.get("tartil_syllable_range", (150.0, 600.0))

    # ------------------------------------------------------------------
    # Introspective helpers
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Discrete Fourier Transform (DFT) on duration sequence",
            "Prosodic regularity index (1 - CV)",
            "Spectral entropy H = -sum p_k log p_k",
            "Power spectral density from DFT magnitudes",
            "Tajweed score via duration-range compliance",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "DFT: X[k] = sum_{n=0}^{N-1} x[n] * exp(-2*pi*i*n*k/N)",
            "Rhythm regularity: R = 1 - std(durations) / mean(durations)",
            "Spectral entropy: H = -sum_k p_k * log2(p_k), p_k = |X[k]|^2 / sum|X|^2",
            "Tartil score: T = (R + tajweed_compliance + (1 - H_norm)) / 3",
            "Coefficient of variation: CV = sigma / mu",
        ]

    # ------------------------------------------------------------------
    # Signal processing
    # ------------------------------------------------------------------

    def _dft(self, x: List[float]) -> List[complex]:
        """Compute the Discrete Fourier Transform of a real sequence."""
        N = len(x)
        if N == 0:
            return []
        X = []
        for k in range(N):
            val = complex(0.0, 0.0)
            for n in range(N):
                angle = -2.0 * math.pi * n * k / N
                val += x[n] * complex(math.cos(angle), math.sin(angle))
            X.append(val)
        return X

    def _mean(self, data: List[float]) -> float:
        if not data:
            return 0.0
        return sum(data) / len(data)

    def _std(self, data: List[float]) -> float:
        if len(data) < 2:
            return 0.0
        mu = self._mean(data)
        variance = sum((x - mu) ** 2 for x in data) / len(data)
        return math.sqrt(variance)

    def _spectral_entropy(self, magnitudes: List[float]) -> float:
        """Compute normalized spectral entropy from DFT magnitudes."""
        power = [m ** 2 for m in magnitudes]
        total = sum(power)
        if total == 0:
            return 0.0
        probs = [p / total for p in power]
        # Shannon entropy
        entropy = 0.0
        for p in probs:
            if p > 0:
                entropy -= p * math.log2(p)
        # Normalize by log2(N)
        n = len(probs)
        max_entropy = math.log2(n) if n > 1 else 1.0
        return entropy / max_entropy if max_entropy > 0 else 0.0

    def _tajweed_score(self, durations: List[float]) -> float:
        """Fraction of syllables within the target tartil duration range."""
        if not durations:
            return 0.0
        lo, hi = self.tartil_syllable_range
        compliant = sum(1 for d in durations if lo <= d <= hi)
        return compliant / len(durations)

    def _rhythm_regularity(self, durations: List[float]) -> float:
        """Compute rhythm regularity index R = 1 - CV, clamped to [0,1]."""
        mu = self._mean(durations)
        if mu == 0:
            return 0.0
        cv = self._std(durations) / mu
        return max(0.0, min(1.0, 1.0 - cv))

    def compute(self, inputs: Dict) -> Dict:
        """Analyze recitation acoustic properties for tartil compliance.

        Parameters
        ----------
        inputs : dict
            'syllable_durations' : list of float
                Duration of each recited syllable in milliseconds.
            'pause_lengths' : list of float
                Duration of each breath/waqf pause in milliseconds.

        Returns
        -------
        dict
            'tartil_rhythm_index' : float in [0,1]
                Overall tartil compliance score.
            'prosodic_regularity' : float in [0,1]
                Regularity of syllable durations (1 = perfectly regular).
            'spectral_entropy' : float in [0,1]
                Normalized spectral entropy of duration sequence.
            'tajweed_score' : float in [0,1]
                Fraction of syllables in ideal tartil duration range.
        """
        syllable_durations = [float(d) for d in inputs.get("syllable_durations", [])]
        pause_lengths = [float(p) for p in inputs.get("pause_lengths", [])]

        # Handle empty input gracefully
        if not syllable_durations:
            syllable_durations = [300.0]  # default single syllable

        prosodic_regularity = self._rhythm_regularity(syllable_durations)
        tajweed = self._tajweed_score(syllable_durations)

        # DFT on syllable durations
        dft_result = self._dft(syllable_durations)
        magnitudes = [abs(c) for c in dft_result]
        spectral_ent = self._spectral_entropy(magnitudes)

        # Pause quality bonus: reward pauses >= min_pause_ms
        pause_quality = 1.0
        if pause_lengths:
            good_pauses = sum(1 for p in pause_lengths if p >= self.min_pause_ms)
            pause_quality = good_pauses / len(pause_lengths)

        # Tartil rhythm index: weighted combination
        tartil_rhythm_index = (
            0.35 * prosodic_regularity
            + 0.35 * tajweed
            + 0.15 * (1.0 - spectral_ent)   # lower entropy = more structured = better
            + 0.15 * pause_quality
        )
        tartil_rhythm_index = max(0.0, min(1.0, tartil_rhythm_index))

        return {
            "tartil_rhythm_index": tartil_rhythm_index,
            "prosodic_regularity": prosodic_regularity,
            "spectral_entropy": spectral_ent,
            "tajweed_score": tajweed,
        }

    def verify(self) -> Dict:
        """Verify internal consistency of the model."""
        checks = []

        # DFT of constant sequence should have energy only at k=0
        x = [1.0] * 4
        X = self._dft(x)
        checks.append(abs(abs(X[0]) - 4.0) < 1e-9)   # DC component = N
        checks.append(abs(X[1]) < 1e-9)               # zero at other frequencies

        # Rhythm regularity of constant sequence = 1
        checks.append(abs(self._rhythm_regularity([300.0, 300.0, 300.0]) - 1.0) < 1e-9)

        # Rhythm regularity of highly variable sequence < 1
        checks.append(self._rhythm_regularity([100.0, 500.0, 200.0, 800.0]) < 1.0)

        # Tajweed score: all in range => 1.0
        checks.append(abs(self._tajweed_score([200.0, 300.0, 400.0]) - 1.0) < 1e-9)

        # compute returns dict
        result = self.compute({"syllable_durations": [300.0, 300.0], "pause_lengths": [200.0]})
        checks.append(isinstance(result, dict))
        checks.append(0.0 <= result["tartil_rhythm_index"] <= 1.0)

        return {
            "valid": all(checks),
            "checks": [
                "dft_dc_component_equals_N",
                "dft_zero_at_nonzero_frequencies_constant_input",
                "rhythm_regularity_one_for_constant",
                "rhythm_regularity_less_than_one_variable",
                "tajweed_score_one_for_all_in_range",
                "compute_returns_dict",
                "tartil_index_in_unit_interval",
            ],
            "passed": sum(checks),
            "total": len(checks),
        }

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
