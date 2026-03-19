#!/usr/bin/env python3
"""Ayah5533EscapeVelocitySultan: Escape velocity and gravitational binding.

Quran 55:33 states that jinn and mankind cannot escape the regions of
the heavens and earth except with 'sultan' (authority/power). This module
models the physics: escape velocity, binding energy, and the sultan
(energy) required to leave a gravitational well.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah5533EscapeVelocitySultan:
    """Escape velocity model: sultan as the energy to leave a gravitational well.

    Islamic source: Quran 55:33 — you cannot penetrate through the regions
    of the heavens and earth except with sultan (authority/energy).
    """

    model_id = "QSM-804"
    islamic_source = (
        "يَا مَعْشَرَ الْجِنِّ وَالْإِنسِ إِنِ اسْتَطَعْتُمْ أَن تَنفُذُوا مِنْ "
        "أَقْطَارِ السَّمَاوَاتِ وَالْأَرْضِ فَانفُذُوا لَا تَنفُذُونَ إِلَّا بِسُلْطَانٍ — الرحمن:٣٣"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 55:33 Escape Velocity Sultan"
        self.framework = "Escape velocity and gravitational binding: sultan (authority/energy) required to leave gravitational well"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Escape velocity: v_esc = sqrt(2GM/R)",
            "Binding energy: E_bind = GMm/(2R)",
            "Sultan required: E_sultan = 0.5 * m * v_esc^2",
            "Escape condition: available_energy >= sultan_required",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v_escape = sqrt(2*G*M/R)",
            "sultan_required = 0.5 * m * v_escape^2 = G*M*m/R",
            "can_escape = (available_energy >= sultan_required)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        G = 6.674e-11
        planet_mass_kg = float(inputs.get("planet_mass_kg", 5.972e24))  # Earth
        planet_radius_m = float(inputs.get("planet_radius_m", 6.371e6))  # Earth
        payload_mass_kg = float(inputs.get("payload_mass_kg", 1000.0))  # 1 ton
        available_energy = float(inputs.get("available_energy", 0.0))

        if planet_mass_kg <= 0 or planet_radius_m <= 0:
            return {
                "escape_velocity_m_s": 0.0,
                "binding_energy_J": 0.0,
                "sultan_required": 0.0,
                "can_escape": True,
            }

        escape_velocity_m_s = math.sqrt(2.0 * G * planet_mass_kg / planet_radius_m)
        binding_energy_J = G * planet_mass_kg * payload_mass_kg / planet_radius_m
        sultan_required = 0.5 * payload_mass_kg * escape_velocity_m_s ** 2
        can_escape = (available_energy >= sultan_required)

        return {
            "escape_velocity_m_s": escape_velocity_m_s,
            "binding_energy_J": binding_energy_J,
            "sultan_required": sultan_required,
            "can_escape": can_escape,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Earth escape velocity ~ 11186 m/s
        r = self.compute({"planet_mass_kg": 5.972e24, "planet_radius_m": 6.371e6})
        checks.append({
            "name": "earth_escape_velocity",
            "passed": abs(r["escape_velocity_m_s"] - 11186) < 100,
            "detail": "Earth escape velocity ≈ 11.2 km/s",
        })

        # Without sultan, cannot escape
        checks.append({
            "name": "no_sultan_no_escape",
            "passed": r["can_escape"] is False,
            "detail": "Without sufficient energy (sultan), escape is impossible",
        })

        # With enough sultan, can escape
        r2 = self.compute({"available_energy": 1e20})
        checks.append({
            "name": "with_sultan_can_escape",
            "passed": r2["can_escape"] is True,
            "detail": "With sufficient energy (sultan), escape is possible",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "بِسُلْطَانٍ" in self.islamic_source,
            "detail": "Quranic grounding for sultan is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                surah, ayah = int(m.group(1)), int(m.group(2))
                verse = cc.get_verse(surah, ayah)
                qiraat = cc.get_qiraat_variants(f"{surah}:{ayah}")
                asbab = cc.get_asbab(f"{surah}:{ayah}")
                return {'verse': verse, 'qiraat_variants': qiraat, 'asbab': asbab}
            return {}
        except Exception:
            return {}
