#!/usr/bin/env python3
"""AlHamidPraiseResonance: Al-Hamid as resonant frequency of creation.

Al-Hamid (الحميد, The Praiseworthy) is modelled as the natural resonant frequency
of a harmonic oscillator omega_0 = sqrt(k/m). Creation naturally resonates with
hamd (praise) at this frequency. Tasbih (glorification) is a driven oscillation
at omega_0, leading to maximum amplitude — the universe sings praise.
"""
from typing import Any, Dict, List, Optional
import math


class AlHamidPraiseResonance:
    """Resonance model grounded in Al-Hamid (The Praiseworthy).

    Islamic source: Quran Al-Baqarah:267 and Ibrahim:1 — all creation praises Allah.
    Al-Hamid is formalised as resonant frequency omega_0 = sqrt(k/m); tasbih drives
    the system at omega_0 → maximum amplitude response. Everything glorifies Him.
    """

    model_id = "QSM-598"
    islamic_source = "Quran Al-Baqarah:267; Ibrahim:1 (Al-Hamid — creation resonates with hamd)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Hamid Praise Resonance"
        self.framework = "Harmonic oscillator resonance, driven oscillation, tasbih amplitude"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Natural frequency: omega_0 = sqrt(k/m)",
            "Driven response: A(omega) = F_0 / sqrt((k - m*omega^2)^2 + (b*omega)^2)",
            "Resonance: A -> max when omega = omega_0 (undamped)",
            "Quality factor: Q = omega_0 * m / b (sharpness of resonance)",
            "Tasbih: periodic glorification at omega_0 maximises hamd amplitude",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "omega_0 = sqrt(k / m)",
            "A(omega) = F_0 / sqrt((k - m*omega^2)^2 + (b*omega)^2)",
            "A_resonance = F_0 / (b * omega_0)  (at resonance, b > 0)",
            "Q = m * omega_0 / b",
            "resonance_ratio = omega / omega_0",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute resonance amplitude for a driven harmonic oscillator.

        Parameters
        ----------
        inputs:
            k       : float — spring constant (default 1.0).
            m       : float — mass (default 1.0).
            b       : float — damping coefficient (default 0.1).
            F_0     : float — driving force amplitude (default 1.0).
            omega   : float — driving frequency (default None → use omega_0).

        Returns
        -------
        dict with keys:
            omega_0          : natural frequency sqrt(k/m).
            amplitude        : response amplitude A(omega).
            quality_factor   : Q = m*omega_0/b.
            is_at_resonance  : bool, |omega/omega_0 - 1| < 0.01.
            resonance_ratio  : omega/omega_0.
        """
        k = float(inputs.get("k", 1.0))
        m = float(inputs.get("m", 1.0))
        b = float(inputs.get("b", 0.1))
        F_0 = float(inputs.get("F_0", 1.0))

        if k <= 0:
            k = 1.0
        if m <= 0:
            m = 1.0
        if b < 0:
            b = 0.0

        omega_0 = math.sqrt(k / m)
        omega = float(inputs.get("omega", omega_0))

        denom_sq = (k - m * omega ** 2) ** 2 + (b * omega) ** 2
        amplitude = F_0 / math.sqrt(denom_sq) if denom_sq > 0 else float("inf")

        quality_factor = m * omega_0 / b if b > 0 else float("inf")
        resonance_ratio = omega / omega_0 if omega_0 > 0 else float("inf")
        is_at_resonance = abs(resonance_ratio - 1.0) < 0.01

        return {
            "omega_0": omega_0,
            "amplitude": amplitude,
            "quality_factor": quality_factor,
            "is_at_resonance": is_at_resonance,
            "resonance_ratio": resonance_ratio,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_res = self.compute({"k": 1.0, "m": 1.0, "b": 0.1, "F_0": 1.0})  # omega = omega_0
        r_off = self.compute({"k": 1.0, "m": 1.0, "b": 0.1, "F_0": 1.0, "omega": 10.0})

        checks.append({
            "name": "resonance_max_amplitude",
            "passed": r_res["amplitude"] > r_off["amplitude"],
            "detail": "Driving at omega_0 yields larger amplitude than off-resonance",
        })

        checks.append({
            "name": "omega_0_correct",
            "passed": abs(r_res["omega_0"] - 1.0) < 1e-10,
            "detail": "omega_0 = sqrt(1/1) = 1",
        })

        checks.append({
            "name": "is_at_resonance_true",
            "passed": r_res["is_at_resonance"] is True,
            "detail": "Driving at omega_0 is detected as resonance",
        })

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
