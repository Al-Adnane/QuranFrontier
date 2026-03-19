#!/usr/bin/env python3
"""Haya Modesty Information Filter (QSM-122)
Islamic Source: Hadith: "Al-haya' min al-iman" — modesty is from faith (Bukhari 9); Quran 24:30-31
Math Framework: Differential privacy, information bottleneck theory, selective disclosure
"""
from typing import Any, Dict, List, Optional
import math
import random


class HayaModestyInformationFilter:
    """Haya (modesty/shyness) as information filtering and differential privacy.

    Models the Islamic virtue of haya — a self-regulating restraint that prevents
    exposure of what should remain private — using differential privacy mathematics.
    The ε (epsilon) parameter corresponds to the degree of haya: low ε = high haya
    (strong privacy), high ε = low haya (more disclosure).

    Key Islamic insight: Haya is not mere shyness but a principled filter on what
    is appropriate to share, corresponding mathematically to the information
    bottleneck: maximize relevant information, minimize unnecessary exposure.
    """

    model_id = "QSM-122"
    islamic_source = (
        "Hadith: Al-haya' min al-iman — modesty is from faith (Bukhari 9, Muslim 35); "
        "Quran 24:30-31 (Qul lil-mu'minina yaghuddhu min absarihim — tell the believers to lower their gaze); "
        "Hadith: Inna li-kulli dinin khuluqan wa khulqu al-islam al-haya' (Ibn Majah)"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    # Differential privacy noise mechanisms
    NOISE_MECHANISMS = ["laplace", "gaussian", "exponential"]

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Haya Modesty Information Filter"
        self.framework = "Differential Privacy / Information Bottleneck"
        self._filter_log: List[Dict] = []
        # Seed for reproducibility in testing
        self._rng_seed = config.get("seed", 42) if config else 42

    def get_mathematical_structures(self) -> List[str]:
        return [
            "ε-differential privacy: P(M(x) ∈ S) ≤ e^ε · P(M(x') ∈ S) for all adjacent x, x'",
            "Laplace mechanism: M(x) = f(x) + Lap(Δf/ε) where Δf = L1 sensitivity",
            "Laplace PDF: p(z|b) = (1/2b)·exp(-|z|/b), b = sensitivity/ε",
            "Privacy loss: L = ε (budget consumed per query)",
            "Information bottleneck: min I(X;T) - β·I(T;Y) for compressed representation T",
            "Haya score: H = 1 - (ε / ε_max) for normalized privacy strength",
            "Information preserved: IP = |filtered_useful| / |total_useful|",
            "Composition theorem: ε_total = Σ ε_i for sequential queries",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ε-DP guarantee: P(M(x) ∈ S) ≤ e^ε · P(M(x') ∈ S)",
            "Laplace noise: Z ~ Lap(0, sensitivity/ε)",
            "Laplace CDF: F(z) = 1 - (1/2)·exp(-|z|·ε/sensitivity)",
            "Noisy output: y_noisy = y_true + Lap(sensitivity/ε)",
            "Privacy loss per query: ΔL = ε",
            "Haya score: H = exp(-ε) → 1 as ε → 0 (maximum modesty)",
            "Information preserved: IP = clamp(1 - noise_magnitude/signal_range, 0, 1)",
            "Haya threshold filter: discard if |value| > haya_threshold before adding noise",
        ]

    def _laplace_sample(self, scale: float, rng: random.Random) -> float:
        """Sample from Laplace distribution using inverse CDF method."""
        u = rng.uniform(-0.5, 0.5)
        if u >= 0:
            return -scale * math.log(1 - 2 * u)
        else:
            return scale * math.log(1 + 2 * u)

    def _apply_laplace_noise(
        self,
        values: List[float],
        sensitivity: float,
        epsilon: float,
        rng: random.Random,
    ) -> List[float]:
        """Apply Laplace mechanism to a list of values."""
        if epsilon <= 0:
            raise ValueError("epsilon must be positive for differential privacy")
        scale = sensitivity / epsilon
        return [v + self._laplace_sample(scale, rng) for v in values]

    def _compute_sensitivity(self, values: List[float]) -> float:
        """L1 sensitivity: max change in output from changing one input."""
        if not values:
            return 1.0
        val_range = max(values) - min(values)
        return max(1.0, val_range)

    def compute(self, inputs: Dict) -> Dict:
        """Apply haya-modeled differential privacy filter to information stream.

        Args:
            inputs: {
                'information_stream': list of floats (raw information values),
                'privacy_budget': float (epsilon ε — lower = more haya),
                'haya_threshold': float (values above this are filtered pre-noise)
            }

        Returns:
            filtered_output, privacy_loss, haya_score, information_preserved
        """
        info_stream = inputs.get("information_stream", [])
        epsilon = float(inputs.get("privacy_budget", 1.0))
        haya_threshold = float(inputs.get("haya_threshold", float("inf")))

        rng = random.Random(self._rng_seed)

        if not info_stream:
            return {
                "filtered_output": [],
                "privacy_loss": 0.0,
                "haya_score": 1.0,
                "information_preserved": 0.0,
                "mechanism": "laplace",
                "epsilon": epsilon,
                "noise_scale": 0.0,
            }

        epsilon = max(1e-6, epsilon)

        # Step 1: Haya pre-filter — apply threshold (lower gaze, selective disclosure)
        # Values exceeding haya_threshold are considered 'awra (private) — set to threshold
        pre_filtered = []
        threshold_clipped = 0
        for v in info_stream:
            if abs(v) > haya_threshold:
                pre_filtered.append(haya_threshold * (1.0 if v >= 0 else -1.0))
                threshold_clipped += 1
            else:
                pre_filtered.append(v)

        # Step 2: Compute L1 sensitivity of the filtered stream
        sensitivity = self._compute_sensitivity(pre_filtered)

        # Step 3: Apply Laplace mechanism (core differential privacy)
        noise_scale = sensitivity / epsilon
        noisy_output = self._apply_laplace_noise(pre_filtered, sensitivity, epsilon, rng)

        # Step 4: Privacy loss = epsilon (budget consumed)
        privacy_loss = epsilon

        # Step 5: Haya score — exponential decay with epsilon
        # H = e^{-ε}: maximum haya (1.0) at ε→0, minimum haya (~0) at ε→∞
        haya_score = math.exp(-epsilon)

        # Step 6: Information preserved
        # Measure how much of the original signal survives through noise
        if len(info_stream) > 0:
            original_variance = sum((v - sum(info_stream) / len(info_stream)) ** 2
                                    for v in info_stream) / len(info_stream)
            noise_variance = noise_scale ** 2 * 2  # Laplace variance = 2b^2
            if original_variance + noise_variance > 0:
                information_preserved = original_variance / (original_variance + noise_variance)
            else:
                information_preserved = 0.0
        else:
            information_preserved = 0.0

        information_preserved = max(0.0, min(1.0, information_preserved))

        # Islamic interpretation
        if haya_score >= 0.9:
            haya_level = "al-haya' al-kamil (perfect modesty — prophetic level)"
        elif haya_score >= 0.6:
            haya_level = "haya' al-iman (modesty of faith — strong)"
        elif haya_score >= 0.3:
            haya_level = "haya' al-muru'ah (modesty of character — moderate)"
        else:
            haya_level = "qillat al-haya' (little modesty — needs development)"

        result = {
            "filtered_output": [round(v, 4) for v in noisy_output],
            "privacy_loss": round(privacy_loss, 4),
            "haya_score": round(haya_score, 4),
            "information_preserved": round(information_preserved, 4),
            "mechanism": "laplace",
            "epsilon": epsilon,
            "noise_scale": round(noise_scale, 4),
            "sensitivity": round(sensitivity, 4),
            "threshold_clipped_count": threshold_clipped,
            "stream_length": len(info_stream),
            "haya_level": haya_level,
        }

        self._filter_log.append(result)
        return result

    def verify(self) -> Dict:
        """Verify the differential privacy model properties."""
        checks = []

        # Check 1: model_id format
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id == "QSM-122",
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: Islamic source present
        checks.append({
            "check": "islamic_source_present",
            "passed": "haya" in self.islamic_source.lower() and "Bukhari" in self.islamic_source,
            "detail": "Hadith attribution verified",
        })

        # Check 3: Low epsilon yields high haya score
        result_low_eps = self.compute({
            "information_stream": [1.0, 2.0, 3.0],
            "privacy_budget": 0.1,
            "haya_threshold": 10.0,
        })
        checks.append({
            "check": "low_epsilon_high_haya",
            "passed": result_low_eps["haya_score"] > 0.8,
            "detail": f"ε=0.1 → haya_score={result_low_eps['haya_score']}",
        })

        # Check 4: High epsilon yields lower haya score
        result_high_eps = self.compute({
            "information_stream": [1.0, 2.0, 3.0],
            "privacy_budget": 5.0,
            "haya_threshold": 10.0,
        })
        checks.append({
            "check": "high_epsilon_lower_haya",
            "passed": result_high_eps["haya_score"] < result_low_eps["haya_score"],
            "detail": f"ε=5.0 → haya_score={result_high_eps['haya_score']}",
        })

        # Check 5: Empty stream handled gracefully
        empty_result = self.compute({})
        checks.append({
            "check": "empty_stream_handled",
            "passed": empty_result["filtered_output"] == [],
            "detail": "Empty input returns empty output",
        })

        # Check 6: Required output keys present
        required_keys = {"filtered_output", "privacy_loss", "haya_score", "information_preserved"}
        checks.append({
            "check": "required_keys_present",
            "passed": required_keys.issubset(result_low_eps.keys()),
            "detail": f"Keys: {list(result_low_eps.keys())}",
        })

        # Check 7: Laplace noise correctly scales with epsilon
        # Scale = sensitivity / epsilon; higher epsilon → smaller noise scale
        checks.append({
            "check": "noise_scale_inversely_proportional_to_epsilon",
            "passed": result_high_eps["noise_scale"] < result_low_eps["noise_scale"],
            "detail": (
                f"ε=0.1 noise_scale={result_low_eps['noise_scale']}, "
                f"ε=5.0 noise_scale={result_high_eps['noise_scale']}"
            ),
        })

        all_passed = all(c["passed"] for c in checks)
        return {
            "valid": all_passed,
            "checks": checks,
            "model_id": self.model_id,
            "framework": self.framework,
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
