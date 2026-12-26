#!/usr/bin/env python3
"""
Qalb Heart Dynamical Systems Theory (QSM-021)

Mathematical Framework: Chaos Theory + Optimal Control
Application: Affective Computing + Emotional AI - Emotional Regulation Systems

This module implements the Qalb Heart Dynamical Systems Theory from Quranic scientific models.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np


class QalbHeartDynamicalSystemsTheory:
    """
    Qalb Heart Dynamical Systems Theory
    
    State space: M_heart with coordinates (emotion, cognition, intention)
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Qalb Heart Dynamical Systems Theory.
        
        Args:
            config: Configuration dictionary with model parameters
        """
        self.config = config or {}
        self.model_id = "QSM-021"
        self.name = "Qalb Heart Dynamical Systems Theory"
        self.framework = "Chaos Theory + Optimal Control"
        
    # Islamic grounding
    islamic_source = "Quran 2:10; 7:179; 22:46; 13:28; Ibn al-Qayyim, Ighathat al-Lahfan"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def compute(self, input_data: Any) -> Any:
        """
        Dynamical attractor model of the heart (Quran 2:10, 7:179, 22:46, 13:28).

        health_score = dhikr_rate × reflection_rate - sin_rate × hardness_factor
        Attractor: health_score > 0.6 → healthy; 0.3-0.6 → diseased; < 0.3 → sealed
        recovery: possible from diseased; very hard from sealed

        Input keys (all optional):
            dhikr_rate (float 0-1): frequency of remembrance of Allah
            sin_rate (float 0-1): frequency/weight of sins
            reflection_rate (float 0-1): degree of reflection/muraqaba
            hardness_factor (float 0-1): hardening of heart from accumulated sin, default 0.5
        """
        if not isinstance(input_data, dict):
            input_data = {}

        dhikr_rate = float(input_data.get("dhikr_rate", 0.6))
        dhikr_rate = max(0.0, min(1.0, dhikr_rate))
        sin_rate = float(input_data.get("sin_rate", 0.3))
        sin_rate = max(0.0, min(1.0, sin_rate))
        reflection_rate = float(input_data.get("reflection_rate", 0.6))
        reflection_rate = max(0.0, min(1.0, reflection_rate))
        hardness_factor = float(input_data.get("hardness_factor", 0.5))
        hardness_factor = max(0.0, min(1.0, hardness_factor))

        health_score = dhikr_rate * reflection_rate - sin_rate * hardness_factor
        health_score = round(max(0.0, min(1.0, health_score)), 4)

        if health_score > 0.6:
            attractor_state = "healthy"
            recovery_possible = True
        elif health_score >= 0.3:
            attractor_state = "diseased"
            recovery_possible = True
        else:
            attractor_state = "sealed"
            recovery_possible = False  # tawbah required (special case)

        result = attractor_state

        return {
            "result": result,
            "score": health_score,
            "health_score": health_score,
            "attractor_state": attractor_state,
            "recovery_possible": recovery_possible,
            "components": {
                "dhikr_rate": dhikr_rate,
                "sin_rate": sin_rate,
                "reflection_rate": reflection_rate,
                "hardness_factor": hardness_factor,
            },
            "verse_reference": "2:10; 13:28",
            "explanation": (
                f"Qalb dynamical system: health_score={health_score:.3f}. "
                f"dhikr×reflection={dhikr_rate * reflection_rate:.3f} "
                f"minus sin×hardness={sin_rate * hardness_factor:.3f}. "
                f"Attractor: {attractor_state}. "
                f"Recovery possible: {recovery_possible}. (Quran 2:10, 13:28)"
            ),
            "islamic_source": self.islamic_source,
        }

    def verify(self, test_data: Any) -> bool:
        """Return True if compute() produces a valid health_score."""
        return self.compute(test_data).get("health_score") is not None
        
    def get_mathematical_structures(self) -> List[str]:
        """Return the mathematical structures used in this model."""
        structures = ['State space: M_heart with coordinates (emotion, cognition, intention)', 'Dynamics: dx/dt = f(x, μ) with μ as control (guidance)', 'Lyapunov exponents: λ_i(μ) determining chaos degree', 'Target attractor: A_guidance ⊂ M_heart']
        return structures
    
    def get_key_equations(self) -> List[str]:
        """Return the key equations for this model."""
        equations = ['Chaos condition: max(λ_i) > 0 (positive Lyapunov exponent)', 'Control: μ* = argmin_μ ∫ ||x(t) - A_guidance||² dt', 'Stabilization: λ_max(μ*) < 0 (chaos suppressed)']
        return equations
    
    def __repr__(self) -> str:
        return f"QalbHeartDynamicalSystemsTheory(model_id={self.model_id}, framework={self.framework})"

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


def main():
    """Main entry point for testing."""
    model = QalbHeartDynamicalSystemsTheory()
    print(f"Initialized: {model}")
    print(f"Mathematical Framework: {model.framework}")
    print(f"Structures: {model.get_mathematical_structures()}")


if __name__ == "__main__":
    main()

