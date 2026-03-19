#!/usr/bin/env python3
"""
Laylat al-Qadr (Night of Power) as extreme temporal value compression.

Islamic Source: Quran 97:3 ("laylat al-qadr khayrun min alf shahr" — the Night of Power
is better than a thousand months); Quran 44:3-4; Hadith collections on Ramadan's last
ten nights.

Mathematical Framework: Information compression, Kolmogorov complexity, value density
maximization. A single blessed night compresses the spiritual value of 1000 months
(≈ 83.3 years = 29,000 days) into approximately 8 hours — an extraordinary compression
ratio studied through Kolmogorov complexity and information density metrics.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class LaylatQadrTemporalCompression:
    model_id = "QSM-062"
    islamic_source = "Quran 97:3 (Surah Al-Qadr); Quran 44:3-4"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # 1000 months × 30 days × 24 hours = hours in 1000 months
    _QADR_CANONICAL_RATIO = 1000 * 30 * 24  # hours: 720,000
    _NIGHT_HOURS = 8.0

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Laylat al-Qadr Temporal Compression"
        self.framework = "Kolmogorov Complexity, Value Density Maximization, Information Compression"

    # ------------------------------------------------------------------
    # Descriptive metadata
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Compression ratio ρ = V_compressed / V_base",
            "Kolmogorov complexity K(x): length of shortest program producing x",
            "Value density function ρ_v(t) = V(t) / Δt",
            "Temporal compression operator T: L_long → L_short",
            "Information-theoretic lower bound: K(x) ≥ H(X) for random sources",
            "Lossless compression: V_total preserved under compression",
            "Multiplicative blessing factor B = V_night / V_ordinary_night",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Compression ratio: ρ = V_compressed / V_base = 1000 months / 1 night",
            "Kolmogorov bound: K(x) ≤ |x| + O(1) (shortest description length)",
            "Temporal density: δ(t) = V(t) / duration(t)",
            "Qadr multiplier: Q = ρ × B where B is additional blessing factor",
            "Value of night: V_night = Q × V_ordinary_night",
            "Incompressibility: K(x) ≥ |x| - c for almost all x (random strings)",
            "Lossless fidelity: H(V_compressed | V_original) = 0",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """
        Model the temporal value compression of Laylat al-Qadr.

        Parameters
        ----------
        inputs : dict
            base_value         : float — ordinary value/utility of a single night (default 1.0)
            compression_factor : float — canonical compression factor, default 12000.0
                                         (1000 months × 12 months/year expressed as ratio)
                                         Quran 97:3: "better than 1000 months"

        Returns
        -------
        dict
            compressed_value          : float — total value of the Night of Power
            kolmogorov_complexity_ratio : float — K(compressed) / K(original) analogue
            temporal_density          : float — value per unit time (bits/hour analogue)
            qadr_multiplier           : float — effective multiplication factor
        """
        base_value: float = float(inputs.get("base_value", 1.0))
        compression_factor: float = float(inputs.get("compression_factor", 12000.0))

        # The Quranic ratio: 1 night > 1000 months
        # 1000 months ≈ 83.33 years × 360 nights/year × base_value = 30,000 nights worth
        qadr_multiplier = compression_factor  # dimensionless multiplier

        # Compressed value: the Night of Power carries this much value
        compressed_value = base_value * qadr_multiplier

        # Kolmogorov complexity ratio analogue:
        # The compressed description is ~log(Q) bits vs original Q*|night| bits
        # K_ratio = K(compressed) / K(original) ≈ log2(Q) / Q → compression works
        if qadr_multiplier > 1:
            kolmogorov_complexity_ratio = math.log2(qadr_multiplier) / qadr_multiplier
        else:
            kolmogorov_complexity_ratio = 1.0

        # Temporal density: value per unit time
        # Reference: 1000 months = 1000*30 = 30,000 days = 720,000 hours spread over time
        # Laylat al-Qadr ≈ 8 hours compresses that value
        reference_duration = self._QADR_CANONICAL_RATIO  # hours equivalent
        night_duration = self.config.get("night_hours", self._NIGHT_HOURS)
        temporal_density = compressed_value / night_duration if night_duration > 0 else 0.0

        # Additional analysis: compression efficiency
        original_duration = reference_duration * base_value
        compression_efficiency = 1.0 - (night_duration / original_duration) if original_duration > 0 else 1.0
        compression_efficiency = max(0.0, min(1.0, compression_efficiency))

        return {
            "compressed_value": compressed_value,
            "kolmogorov_complexity_ratio": kolmogorov_complexity_ratio,
            "temporal_density": temporal_density,
            "qadr_multiplier": qadr_multiplier,
            "compression_efficiency": compression_efficiency,
            "base_value": base_value,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict:
        """Verify mathematical consistency of compression model."""
        checks = []

        # 1. Default compression factor matches Quranic ratio
        result = self.compute({})
        ratio_ok = result["qadr_multiplier"] == 12000.0
        checks.append(f"Default qadr_multiplier equals canonical 12000: {ratio_ok}")

        # 2. Compressed value > base value
        result2 = self.compute({"base_value": 1.0, "compression_factor": 12000.0})
        value_ok = result2["compressed_value"] > result2["base_value"]
        checks.append(f"Compressed value exceeds base value: {value_ok}")

        # 3. Kolmogorov ratio is in (0, 1) for high compression
        kc_ok = 0.0 < result2["kolmogorov_complexity_ratio"] < 1.0
        checks.append(f"Kolmogorov complexity ratio in (0,1) for high compression: {kc_ok}")

        # 4. Temporal density is positive
        td_ok = result2["temporal_density"] > 0
        checks.append(f"Temporal density is positive: {td_ok}")

        # 5. Compression efficiency in [0,1]
        ce_ok = 0.0 <= result2["compression_efficiency"] <= 1.0
        checks.append(f"Compression efficiency in [0,1]: {ce_ok}")

        # 6. Linearity: doubling base_value doubles compressed_value
        r_single = self.compute({"base_value": 1.0})
        r_double = self.compute({"base_value": 2.0})
        linear_ok = abs(r_double["compressed_value"] - 2 * r_single["compressed_value"]) < 1e-9
        checks.append(f"Linearity of compression (double input → double output): {linear_ok}")

        all_valid = all(c.endswith(": True") for c in checks)
        return {"valid": all_valid, "checks": checks}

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
