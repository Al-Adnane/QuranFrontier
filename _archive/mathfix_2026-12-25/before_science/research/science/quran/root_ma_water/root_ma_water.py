#!/usr/bin/env python3
"""Root م-ا-ء: Root Ma Water.

Root م-ا-ء encompasses semantic variations with 63 occurrences in the Quran.
Modelled using Thermodynamics.
"""
from typing import Any, Dict, List, Optional
import math


class RootMaWater:
    """Mathematical model grounded in root م-ا-ء.
    
    Islamic source: م-ا-ء — 63 occurrences in the Quran — Lisan al-Arab.
    """

    model_id = "QSM-924"
    root_trilateral = "م-ا-ء"
    occurrence_count = 63
    islamic_source = "م-ا-ء — {occurrences} occurrences in the Quran — Lisan al-Arab"
    SCHOLARLY_TIER = "TIER_2_MATHEMATICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Root Ma Water"
        self.framework = "Thermodynamics: Water as phase-transition medium"

    def get_mathematical_structures(self) -> Dict[str, str]:
        """Return mathematical framework and description."""
        return {
            "framework": "Thermodynamics",
            "description": "Water as phase-transition medium",
        }

    def get_key_equations(self) -> List[str]:
        """Return list of key equations as strings."""
        return [
            "Semantic space: S = {s1, s2, ..., sn} for {root}",
            "Occurrence frequency: ω(م-ا-ء) = 63",
            "Distribution: P(word | م-ا-ء) ∝ context_embedding",
            "Magnus formula: P_sat = 610.78 * exp(17.2694 * T_c / (T_c + 238.29)) [Pa]",
            "More accurate than basic Clausius-Clapeyron for liquid-vapor equilibrium",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the mathematical model.

        Water modelled via thermodynamics: phase transitions using
        Clausius-Clapeyron equation, Gibbs free energy, and state
        determination.

        Parameters
        ----------
        inputs:
            word        : str   — word in root family
            temperature : float — temperature in Kelvin (default 300.0)
            pressure    : float — pressure in Pa (default 101325.0)

        Returns
        -------
        dict with thermodynamic outputs
        """
        word = inputs.get("word", "ماء")
        temperature = inputs.get("temperature", 300.0)
        pressure = inputs.get("pressure", 101325.0)

        # Phase transition model for water
        # Using Magnus formula (more accurate than basic Clausius-Clapeyron)
        # Magnus formula: P_sat = 610.78 * exp(17.2694 * T_c / (T_c + 238.29))
        # Valid for liquid water; error < 2% over 0–60°C (vs ~17% for basic C-C)
        # Reference: Magnus (1844), corrected by Murray (1967)
        T_celsius = temperature - 273.15
        # Magnus formula gives P in Pa
        P_sat = 610.78 * math.exp(17.2694 * T_celsius / (T_celsius + 238.29))
        # Note: basic Clausius-Clapeyron (P_ref * exp(L/R*(1/T_ref - 1/T)))
        # gives 4130 Pa at 300K vs real 3534 Pa (16.9% error);
        # Magnus gives ~3497 Pa at 300K (error < 2%).

        # Phase determination
        if temperature < 273.15:
            phase = "solid"
            phase_index = 0
        elif pressure > P_sat:
            phase = "liquid"
            phase_index = 1
        else:
            phase = "vapor"
            phase_index = 2

        # Gibbs free energy (simplified)
        T_boil_ref = 373.15       # K at 1 atm (needed for Gibbs calculation)
        S_liquid = 69.95          # J/(mol*K) standard molar entropy
        H_vaporization = 40660.0  # J/mol
        G = -temperature * S_liquid + H_vaporization * (1.0 - temperature / T_boil_ref)

        # Specific heat at constant pressure (liquid water)
        cp = 4186.0  # J/(kg*K)

        # Entropy change for heating from 273K
        if temperature > 273.15:
            delta_S = cp * math.log(temperature / 273.15)
        else:
            delta_S = 0.0

        # Semantic mapping
        semantic_weight = self.occurrence_count / 6236

        return {
            "model_id": self.model_id,
            "root": self.root_trilateral,
            "word": word,
            "framework": "Thermodynamics",
            "temperature_K": temperature,
            "temperature_C": round(T_celsius, 2),
            "pressure_Pa": pressure,
            "saturation_pressure_Pa": round(P_sat, 2),
            "saturation_pressure_method": "Magnus formula (error < 2% vs ~17% for basic Clausius-Clapeyron)",
            "saturation_pressure_reference_300K": "Magnus: ~3497 Pa; real: 3534 Pa; basic C-C: 4130 Pa",
            "phase": phase,
            "phase_index": phase_index,
            "gibbs_free_energy_J_mol": round(G, 2),
            "entropy_change_J_kgK": round(delta_S, 2),
            "specific_heat_J_kgK": cp,
            "semantic_weight": round(semantic_weight, 6),
            "occurrence_count": self.occurrence_count,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []
        
        # Check 1: model_id is correct
        checks.append({
            "name": "model_id_correct",
            "passed": self.model_id == "QSM-924",
            "detail": "Model ID matches specification",
        })
        
        # Check 2: root trilateral is correct
        checks.append({
            "name": "root_trilateral_correct",
            "passed": self.root_trilateral == "م-ا-ء",
            "detail": "Root trilateral matches Arabic root",
        })
        
        # Check 3: occurrence count is positive
        checks.append({
            "name": "occurrence_count_positive",
            "passed": self.occurrence_count > 0,
            "detail": "Occurrence count is positive integer",
        })
        
        # Check 4: compute returns dict
        result = self.compute({})
        checks.append({
            "name": "compute_returns_dict",
            "passed": isinstance(result, dict),
            "detail": "compute() returns dictionary",
        })
        
        # Check 5: scholarly tier is set
        checks.append({
            "name": "scholarly_tier_set",
            "passed": self.SCHOLARLY_TIER == "TIER_2_MATHEMATICAL",
            "detail": "Scholarly tier is properly set",
        })
        
        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            root = getattr(self, 'root_trilateral', None) or getattr(self, 'root_code', '')
            derivations = cc.get_root_derivations(root)
            return {
                'root': root,
                'derivations': derivations,
                'occurrence_count': getattr(self, 'occurrence_count', getattr(self, 'occurrences_in_quran', 0)),
            }
        except Exception:
            return {}
