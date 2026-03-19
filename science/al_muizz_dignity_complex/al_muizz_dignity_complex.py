#!/usr/bin/env python3
"""AlMuizzDignityComplex: Al-Muizz as complex amplitude bestowing dignity.

Al-Muizz (المعز, The Honorer/Bestower of Dignity) is modelled as a complex
quantum amplitude psi_izzah = A*exp(i*phi_izzah). The magnitude squared |psi|^2
gives the dignity level (probability density), while the phase phi encodes the
manner of divine grant. Only Allah bestows true izzah (dignity/honor).
"""
from typing import Any, Dict, List, Optional
import math


class AlMuizzDignityComplex:
    """Complex amplitude model grounded in Al-Muizz (The Honorer).

    Islamic source: Quran Al-Imran:26 — say: O Allah, Owner of Sovereignty,
    You give honor to whom You will and abase whom You will. Al-Muizz is
    formalised as a complex amplitude: psi = A*exp(i*phi); dignity = |psi|^2 = A^2.
    """

    model_id = "QSM-593"
    islamic_source = "Quran Al-Imran:26 (Al-Muizz bestows honor — tu'izzu man tasha')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Muizz Dignity Complex"
        self.framework = "Complex amplitude, phase-encoded dignity, quantum probability density"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Complex amplitude: psi_izzah = A * exp(i * phi_izzah)",
            "Dignity level: |psi|^2 = A^2",
            "Phase encodes divine grant type: phi in [0, 2*pi)",
            "Normalisation: integral |psi|^2 dr = 1 (total dignity conserved)",
            "Superposition: total dignity = sum_k A_k * exp(i*phi_k)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "psi_izzah = A * exp(i * phi_izzah)",
            "dignity = |psi_izzah|^2 = A^2",
            "real_part = A * cos(phi_izzah)",
            "imag_part = A * sin(phi_izzah)",
            "phase_angle = phi_izzah = atan2(imag_part, real_part)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute dignity complex amplitude and derived quantities.

        Parameters
        ----------
        inputs:
            amplitude  : float — A, magnitude of dignity (default 1.0).
            phase      : float — phi_izzah in radians (default pi/4).

        Returns
        -------
        dict with keys:
            dignity        : |psi|^2 = A^2.
            amplitude      : A.
            phase          : phi in radians.
            real_part      : A * cos(phi).
            imag_part      : A * sin(phi).
            phase_degrees  : phi in degrees.
        """
        A = float(inputs.get("amplitude", 1.0))
        phi = float(inputs.get("phase", math.pi / 4))

        if A < 0:
            A = abs(A)

        dignity = A ** 2
        real_part = A * math.cos(phi)
        imag_part = A * math.sin(phi)
        phase_degrees = math.degrees(phi)

        return {
            "dignity": dignity,
            "amplitude": A,
            "phase": phi,
            "real_part": real_part,
            "imag_part": imag_part,
            "phase_degrees": phase_degrees,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"amplitude": 2.0, "phase": math.pi / 3})
        checks.append({
            "name": "dignity_equals_amplitude_squared",
            "passed": abs(r["dignity"] - r["amplitude"] ** 2) < 1e-10,
            "detail": "Dignity = |psi|^2 = A^2",
        })

        checks.append({
            "name": "pythagorean_identity",
            "passed": abs(r["real_part"] ** 2 + r["imag_part"] ** 2 - r["dignity"]) < 1e-10,
            "detail": "Real^2 + Imag^2 = A^2",
        })

        checks.append({
            "name": "dignity_non_negative",
            "passed": r["dignity"] >= 0,
            "detail": "Dignity (probability density) is non-negative",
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
