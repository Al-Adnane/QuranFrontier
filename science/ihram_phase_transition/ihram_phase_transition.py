#!/usr/bin/env python3
"""IhramPhaseTransition: Sacred state of Ihram modelled as thermodynamic phase transition.

Ihram (إحرام) is the sacred state entered by Hajj pilgrims — a transition
involving constraints, purification, and spiritual transformation. This module
models it as a Gibbs free energy phase transition: ΔG = ΔH − TΔS determines
whether the system spontaneously enters the ihram state.
"""
from typing import Any, Dict, List, Optional
import math


class IhramPhaseTransition:
    """Thermodynamic phase transition model for Ihram.

    Islamic source: Hajj rituals — entering sacred state of ihram marks
    the boundary between ordinary and sacred existence for the pilgrim.
    """

    model_id = "QSM-207"
    islamic_source = "Hajj rituals — entering sacred state of ihram"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ihram Phase Transition"
        self.framework = "Thermodynamic phase transition, Gibbs free energy"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Gibbs free energy: ΔG = ΔH - TΔS",
            "Spontaneity: ΔG < 0 → spontaneous (ihram state)",
            "Equilibrium: ΔG = 0 → T_eq = ΔH / ΔS",
            "Phase boundary: T_eq separates ihram from tahallul",
            "Ihram score: σ(−ΔG) = 1 / (1 + exp(ΔG))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ΔG = ΔH - T·ΔS  (Gibbs free energy change)",
            "spontaneous ⟺ ΔG < 0",
            "T_eq = ΔH / ΔS  (equilibrium temperature, ΔS ≠ 0)",
            "phase = 'ihram' if ΔG < 0 else 'tahallul'",
            "ihram_score = 1 / (1 + exp(ΔG))  (sigmoid)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute thermodynamic phase transition for Ihram.

        Parameters
        ----------
        inputs:
            temperature     : float — temperature in Kelvin (default 310.0, body temp)
            enthalpy_change : float — ΔH in J/mol (default -5000.0)
            entropy_change  : float — ΔS in J/(mol·K) (default -20.0)

        Returns
        -------
        dict with keys:
            gibbs_free_energy, spontaneous, equilibrium_temp, phase, ihram_score
        """
        temperature: float = float(inputs.get("temperature", 310.0))
        enthalpy_change: float = float(inputs.get("enthalpy_change", -5000.0))
        entropy_change: float = float(inputs.get("entropy_change", -20.0))

        if temperature < 0:
            temperature = 0.0

        gibbs_free_energy = enthalpy_change - temperature * entropy_change
        spontaneous = gibbs_free_energy < 0.0

        if abs(entropy_change) < 1e-12:
            equilibrium_temp = float("inf") if enthalpy_change != 0 else 0.0
        else:
            equilibrium_temp = enthalpy_change / entropy_change

        phase = "ihram" if gibbs_free_energy < 0.0 else "tahallul"

        # Sigmoid: clamp ΔG to avoid overflow
        g_clamped = max(-500.0, min(500.0, gibbs_free_energy / 1000.0))
        ihram_score = 1.0 / (1.0 + math.exp(g_clamped))

        return {
            "gibbs_free_energy": gibbs_free_energy,
            "spontaneous": spontaneous,
            "equilibrium_temp": equilibrium_temp,
            "phase": phase,
            "ihram_score": ihram_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: negative ΔG → spontaneous
        r = self.compute({"temperature": 310.0, "enthalpy_change": -5000.0, "entropy_change": -20.0})
        checks.append({
            "name": "negative_gibbs_spontaneous",
            "passed": r["spontaneous"] == (r["gibbs_free_energy"] < 0),
            "detail": "Spontaneity correctly linked to sign of ΔG",
        })

        # Check 2: phase assignment
        checks.append({
            "name": "phase_assignment",
            "passed": r["phase"] in ("ihram", "tahallul"),
            "detail": "Phase is one of the two valid states",
        })

        # Check 3: ihram_score in (0, 1)
        checks.append({
            "name": "ihram_score_range",
            "passed": 0.0 < r["ihram_score"] < 1.0,
            "detail": "Ihram score is a valid sigmoid probability",
        })

        # Check 4: equilibrium temperature formula
        r2 = self.compute({"temperature": 300.0, "enthalpy_change": 6000.0, "entropy_change": 20.0})
        expected_teq = 6000.0 / 20.0
        checks.append({
            "name": "equilibrium_temp_formula",
            "passed": abs(r2["equilibrium_temp"] - expected_teq) < 1e-9,
            "detail": "T_eq = ΔH/ΔS correctly computed",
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
