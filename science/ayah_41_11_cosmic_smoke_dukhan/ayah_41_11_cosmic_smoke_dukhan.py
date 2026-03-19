#!/usr/bin/env python3
"""Ayah4111CosmicSmokeDukhan: Plasma-to-gas transition at recombination.

Quran 41:11 describes the early heaven as 'dukhan' (smoke). This module
models the ionization state of the primordial plasma using the Saha
equation. When the ionization fraction exceeds 0.5, the universe is in
the opaque 'smoke' state; below that threshold, recombination has occurred.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah4111CosmicSmokeDukhan:
    """Saha-equation ionization model for the cosmic dukhan (smoke) state.

    Islamic source: Quran 41:11 — the heaven was smoke (dukhan) before
    differentiation, mapped to the pre-recombination plasma epoch.
    """

    model_id = "QSM-802"
    islamic_source = (
        "ثُمَّ اسْتَوَىٰ إِلَى السَّمَاءِ وَهِيَ دُخَانٌ — فصلت:١١"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 41:11 Cosmic Smoke Dukhan"
        self.framework = "Plasma-to-gas transition at recombination; Saha equation for ionization fraction"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Saha equation: x^2/(1-x) = (2*pi*m_e*kT)^(3/2) / (n_H * h^3) * exp(-E_ion/kT)",
            "Ionization fraction x ∈ [0, 1]",
            "Opacity ∝ ionization fraction (Thomson scattering)",
            "Recombination temperature ≈ 3000 K",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x^2/(1-x) = S(T)",
            "S(T) = (2*pi*m_e*k*T)^(3/2) / (n_H * h^3) * exp(-E_ion/(k*T))",
            "is_smoke = (x > 0.5)",
            "opacity = x * sigma_T * n_H * L",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        temperature_K = float(inputs.get("temperature_K", 4000.0))
        density_cm3 = float(inputs.get("density_cm3", 1000.0))
        ionization_energy_eV = float(inputs.get("ionization_energy_eV", 13.6))

        # Physical constants
        m_e = 9.10938e-31       # electron mass kg
        k_B = 1.380649e-23      # Boltzmann J/K
        h = 6.62607e-34         # Planck J*s
        eV_to_J = 1.602176634e-19

        E_ion_J = ionization_energy_eV * eV_to_J
        n_H = density_cm3 * 1e6  # cm^-3 → m^-3

        if temperature_K <= 0 or n_H <= 0:
            return {
                "ionization_fraction": 0.0,
                "is_smoke_state": False,
                "opacity": 0.0,
                "recombination_temp_K": 3000.0,
            }

        # Saha RHS
        thermal_factor = (2.0 * math.pi * m_e * k_B * temperature_K) ** 1.5
        saha_rhs = (thermal_factor / (n_H * h ** 3)) * math.exp(-E_ion_J / (k_B * temperature_K))

        # Solve x^2/(1-x) = S for x using quadratic: x^2 + S*x - S = 0
        # x = (-S + sqrt(S^2 + 4S)) / 2
        discriminant = saha_rhs ** 2 + 4.0 * saha_rhs
        x = (-saha_rhs + math.sqrt(discriminant)) / 2.0
        x = max(0.0, min(1.0, x))

        is_smoke_state = (x > 0.5)

        # Opacity (Thomson scattering optical depth proxy)
        sigma_T = 6.6524e-29  # Thomson cross section m^2
        L = 1e22  # characteristic path length m (cosmological)
        opacity = x * sigma_T * n_H * L

        return {
            "ionization_fraction": x,
            "is_smoke_state": is_smoke_state,
            "opacity": opacity,
            "recombination_temp_K": 3000.0,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # High T → smoke state
        r_hot = self.compute({"temperature_K": 10000.0, "density_cm3": 100.0})
        checks.append({
            "name": "hot_is_smoke",
            "passed": r_hot["is_smoke_state"] is True,
            "detail": "At 10000K plasma is ionized (smoke/dukhan)",
        })

        # Low T → no smoke
        r_cool = self.compute({"temperature_K": 1000.0, "density_cm3": 1e6})
        checks.append({
            "name": "cool_is_clear",
            "passed": r_cool["is_smoke_state"] is False,
            "detail": "At 1000K gas has recombined (no smoke)",
        })

        # Ionization fraction in [0, 1]
        checks.append({
            "name": "ionization_bounded",
            "passed": 0.0 <= r_hot["ionization_fraction"] <= 1.0,
            "detail": "Ionization fraction is bounded",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "دُخَانٌ" in self.islamic_source,
            "detail": "Quranic grounding for dukhan is declared",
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
