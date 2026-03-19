#!/usr/bin/env python3
"""Ayah2130BigBangRatqFatq: FLRW cosmological expansion from singularity.

The Quran (21:30) describes the heavens and earth as having been a single
joined entity (ratq) that was then split apart (fatq). This module models
the Big Bang via FLRW cosmology: scale factor evolution, density, and
temperature as the universe transitions from the ratq singularity state
to the expanding fatq state.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah2130BigBangRatqFatq:
    """FLRW cosmological model for the ratq→fatq transition.

    Islamic source: Quran 21:30 — the heavens and earth were a joined
    entity (ratq) then split apart (fatq), mapped to singularity expansion.
    """

    model_id = "QSM-800"
    islamic_source = (
        "أَوَلَمْ يَرَ الَّذِينَ كَفَرُوا أَنَّ السَّمَاوَاتِ وَالْأَرْضَ "
        "كَانَتَا رَتْقًا فَفَتَقْنَاهُمَا — الأنبياء:٣٠"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 21:30 Big Bang Ratq-Fatq"
        self.framework = "FLRW cosmological expansion from singularity; scale factor a(t) evolution"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Friedmann equation: (a'/a)^2 = (8piG/3)*rho",
            "Scale factor (matter era): a(t) = (t/t0)^(2/3)",
            "Temperature-scale relation: T = T_CMB / a(t)",
            "Density evolution: rho = rho_0 / a(t)^3",
            "Ratq state: singularity at a(t)→0, t→0",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a(t) = (t / t0)^(2/3)",
            "T(t) = 2.725 / a(t)",
            "rho(t) = 3 H0^2 omega_m / (8 pi G a^3)",
            "fatq_age = t when a(t) first > 0",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        t_seconds = float(inputs.get("t_seconds", 1.0))
        H0_km_s_Mpc = float(inputs.get("H0_km_s_Mpc", 67.4))
        omega_m = float(inputs.get("omega_m", 0.315))
        omega_lambda = float(inputs.get("omega_lambda", 0.685))

        # Hubble constant in SI: km/s/Mpc → 1/s
        H0_si = H0_km_s_Mpc * 1e3 / (3.0857e22)

        # Age of universe approximation (matter dominated)
        t0 = 2.0 / (3.0 * H0_si) if H0_si > 0 else 1e18

        # Ratq state at t=0 (singularity)
        if t_seconds <= 0:
            return {
                "scale_factor": 0.0,
                "density": float("inf"),
                "temperature_K": float("inf"),
                "ratq_state": True,
                "fatq_age_seconds": 0.0,
            }

        # Scale factor in matter-dominated era
        scale_factor = (t_seconds / t0) ** (2.0 / 3.0)
        if scale_factor <= 0:
            scale_factor = 1e-30

        temperature_K = 2.725 / scale_factor

        # Critical density
        G = 6.674e-11
        rho_crit = 3.0 * H0_si ** 2 / (8.0 * math.pi * G) if H0_si > 0 else 1.0
        density = rho_crit * omega_m / (scale_factor ** 3)

        ratq_state = (t_seconds <= 0)
        # fatq_age: the moment ratq transitions to fatq (any t > 0)
        fatq_age_seconds = 1e-43  # Planck time as earliest physical moment

        return {
            "scale_factor": scale_factor,
            "density": density,
            "temperature_K": temperature_K,
            "ratq_state": ratq_state,
            "fatq_age_seconds": fatq_age_seconds,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Check 1: t=0 gives ratq state
        r0 = self.compute({"t_seconds": 0.0})
        checks.append({
            "name": "ratq_at_singularity",
            "passed": r0["ratq_state"] is True,
            "detail": "At t=0 the universe is in ratq (joined) state",
        })

        # Check 2: t>0 gives fatq state
        r1 = self.compute({"t_seconds": 1e10})
        checks.append({
            "name": "fatq_after_expansion",
            "passed": r1["ratq_state"] is False,
            "detail": "After expansion the universe is in fatq (split) state",
        })

        # Check 3: scale factor increases with time
        r2 = self.compute({"t_seconds": 1e15})
        checks.append({
            "name": "scale_factor_grows",
            "passed": r2["scale_factor"] > r1["scale_factor"],
            "detail": "Scale factor increases with time",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "رَتْقًا" in self.islamic_source,
            "detail": "Quranic grounding for ratq-fatq is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    # ------------------------------------------------------------------
    # Corpus-connected data retrieval
    # ------------------------------------------------------------------

    def get_corpus_data(self) -> Dict[str, Any]:
        """Retrieve real corpus data for ayah 21:30 via CorpusConnector.

        Returns
        -------
        dict with keys:
            verse          : dict       — full verse record for 21:30.
            text_ar        : str        — Arabic text.
            text_en        : str        — English translation.
            surah_verses   : int        — total verse count in surah 21.
            keyword_hits   : list[dict] — verses containing 'رَتْقًا' or 'فَفَتَقْنَا'.
        """
        from science.corpus_connector import CorpusConnector
        cc = CorpusConnector()
        verse = cc.get_verse(21, 30)
        surah_verses = cc.get_verses_by_surah(21)

        # Search for key theological terms from this ayah
        keyword_hits: list = []
        for kw in ["رَتْقًا", "فَفَتَقْنَا"]:
            hits = cc.search_arabic(kw)
            keyword_hits.extend(hits)

        return {
            "verse": verse,
            "text_ar": verse.get("text_ar", ""),
            "text_en": verse.get("text_en", ""),
            "surah_verses": len(surah_verses),
            "keyword_hits": keyword_hits,
        }
