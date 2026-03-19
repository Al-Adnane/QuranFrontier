#!/usr/bin/env python3
"""SamawatExpandingUniverse: Friedmann cosmology and Hubble expansion.

The Arabic root samawat (سماوات) refers to the heavens. Quran 51:47 states
"wa al-samaa banaynaha bi-aydin wa inna la-musi'un" — "And the heaven We
constructed with strength, and indeed, We are [its] expander." This verse's
word musi'un (موسعون) — meaning 'expander' — aligns remarkably with modern
cosmological observations of an expanding universe governed by Friedmann
dynamics and the Hubble–Lemaître law.
"""
from typing import Any, Dict, List, Optional
import math


class SamawatExpandingUniverse:
    """Friedmann cosmology model grounded in Quranic expansion cosmology.

    Islamic source: Quran 51:47 — "And the heaven We constructed with
    strength, and indeed, We are [its] expander" (wa inna la-musi'un).
    The model computes Hubble expansion rates, scale factors, and universe
    age estimates using the ΛCDM (Lambda Cold Dark Matter) framework.
    """

    model_id = "QSM-231"
    islamic_source = (
        "Quran 51:47 — 'And the heaven We constructed with strength, "
        "and indeed, We are [its] expander'"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Samawat Expanding Universe"
        self.framework = "Friedmann cosmology, Hubble expansion, ΛCDM model"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Friedmann equation: H² = H₀²(Ω_m·a⁻³ + Ω_Λ)",
            "Scale factor: a = 1/(1+z) where z is cosmological redshift",
            "Hubble law: v = H₀·d (recession velocity proportional to distance)",
            "Hubble time: t_H = 1/H₀ (approximate age of the universe)",
            "Critical density: ρ_c = 3H²/(8πG)",
            "Samawat score: tanh(a) — saturation measure of expansion",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H² = H₀²(Ω_m·a⁻³ + Ω_Λ)",
            "a = 1/(1+z)",
            "t_H = 1/H₀ [in units where H₀ is in s⁻¹]",
            "age_gyr ≈ (977.8/H₀) × integral_correction",
            "expansion_rate = H(z) = H₀·sqrt(Ω_m·(1+z)³ + Ω_Λ)",
            "samawat_score = tanh(scale_factor)",
        ]

    def _hubble_to_per_second(self, H0_km_s_Mpc: float) -> float:
        """Convert H0 from km/s/Mpc to s⁻¹."""
        # 1 Mpc = 3.085677581e22 m; 1 km = 1000 m
        mpc_in_m = 3.085677581e22
        return (H0_km_s_Mpc * 1000.0) / mpc_in_m

    def _age_universe_gyr(self, H0: float, omega_m: float, omega_lambda: float) -> float:
        """Estimate universe age in Gyr using numerical integration of 1/(H0*E(a)).

        Integrates dt = da/(a*H(a)) from 0 to 1 using Simpson's rule with 1000 steps.
        E(a) = sqrt(omega_m/a^3 + omega_lambda).
        """
        n_steps = 1000
        a_min = 1e-4
        a_max = 1.0
        da = (a_max - a_min) / n_steps

        def integrand(a: float) -> float:
            e_sq = omega_m / (a ** 3) + omega_lambda
            if e_sq <= 0:
                return 0.0
            return 1.0 / (a * math.sqrt(e_sq))

        # Simpson's rule
        total = integrand(a_min) + integrand(a_max)
        for i in range(1, n_steps):
            a_i = a_min + i * da
            coeff = 4.0 if i % 2 != 0 else 2.0
            total += coeff * integrand(a_i)
        integral = total * da / 3.0

        # Convert: 1/H0 in seconds * integral → age in seconds → Gyr
        H0_per_s = self._hubble_to_per_second(H0)
        age_seconds = integral / H0_per_s
        seconds_per_gyr = 3.1557e16  # 1 Gyr in seconds
        return age_seconds / seconds_per_gyr

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Hubble expansion parameters.

        Parameters
        ----------
        inputs:
            H0           : float — Hubble constant in km/s/Mpc (default 67.4)
            omega_matter : float — matter density parameter (default 0.315)
            omega_lambda : float — dark energy density parameter (default 0.685)
            z_redshift   : float — cosmological redshift (default 1.0)

        Returns
        -------
        dict with keys:
            hubble_rate      : H(z) in km/s/Mpc at given redshift
            scale_factor     : a = 1/(1+z)
            age_universe_gyr : estimated age of universe in Gyr
            expansion_rate   : dimensionless E(z) = H(z)/H0
            samawat_score    : tanh(scale_factor)
        """
        H0: float = float(inputs.get("H0", 67.4))
        omega_m: float = float(inputs.get("omega_matter", 0.315))
        omega_lambda: float = float(inputs.get("omega_lambda", 0.685))
        z: float = float(inputs.get("z_redshift", 1.0))

        if H0 <= 0:
            H0 = 67.4
        if z < 0:
            z = 0.0

        # Scale factor
        scale_factor = 1.0 / (1.0 + z)

        # E(z) = H(z)/H0 from Friedmann: E²(z) = Ω_m(1+z)³ + Ω_Λ
        e_sq = omega_m * (1.0 + z) ** 3 + omega_lambda
        if e_sq < 0:
            e_sq = 0.0
        expansion_rate = math.sqrt(e_sq)

        # Hubble rate at redshift z
        hubble_rate = H0 * expansion_rate

        # Age of the universe
        age_gyr = self._age_universe_gyr(H0, omega_m, omega_lambda)

        # Samawat score
        samawat_score = math.tanh(scale_factor)

        return {
            "hubble_rate": hubble_rate,
            "scale_factor": scale_factor,
            "age_universe_gyr": age_gyr,
            "expansion_rate": expansion_rate,
            "samawat_score": samawat_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for the cosmological model."""
        checks = []

        # Check 1: z=0 gives scale_factor=1 (present epoch)
        r0 = self.compute({"z_redshift": 0.0})
        checks.append({
            "name": "present_scale_factor",
            "passed": abs(r0["scale_factor"] - 1.0) < 1e-10,
            "detail": "At z=0, scale factor must equal 1 (present epoch)",
        })

        # Check 2: higher z → smaller scale factor
        r1 = self.compute({"z_redshift": 1.0})
        r2 = self.compute({"z_redshift": 2.0})
        checks.append({
            "name": "scale_factor_decreases_with_z",
            "passed": r2["scale_factor"] < r1["scale_factor"] < r0["scale_factor"],
            "detail": "Scale factor decreases monotonically with redshift",
        })

        # Check 3: age of universe in reasonable range (10-20 Gyr)
        checks.append({
            "name": "age_universe_reasonable",
            "passed": 10.0 < r0["age_universe_gyr"] < 20.0,
            "detail": "Universe age should be between 10 and 20 Gyr",
        })

        # Check 4: samawat_score in (0, 1)
        checks.append({
            "name": "samawat_score_range",
            "passed": 0.0 < r0["samawat_score"] < 1.0,
            "detail": "Samawat score is in valid range (0, 1)",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
