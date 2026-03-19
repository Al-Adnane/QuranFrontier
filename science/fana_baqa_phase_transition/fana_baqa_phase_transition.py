#!/usr/bin/env python3
"""FanaBaqaPhaseTransition: Fana and baqa modelled as a Landau second-order phase transition.

Fana (فناء) — annihilation of the ego-self — and baqa (بقاء) — subsistence in God —
are two complementary stations described extensively by Ibn Arabi in Fusus al-Hikam.
They map naturally onto the ordered and disordered phases of a Landau mean-field model:
below the critical temperature Tc (baqa), a non-zero order parameter m emerges
representing the enduring selfhood grounded in the Divine; above Tc (fana), m vanishes
as the individual self is dissolved.
"""
from typing import Any, Dict, List, Optional
import math


class FanaBaqaPhaseTransition:
    """Landau phase-transition model of fana (annihilation) and baqa (subsistence).

    Islamic source: Ibn Arabi Fusus al-Hikam — fana (annihilation of the nafs) and
    baqa (subsistence in God) as the two poles of mystical realisation.
    """

    model_id = "QSM-212"
    islamic_source = (
        "Ibn Arabi Fusus al-Hikam — fana (annihilation of the ego-self) and "
        "baqa (subsistence in the Divine) as complementary phases of mystical realisation"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fana Baqa Phase Transition"
        self.framework = (
            "Landau theory of phase transitions, order parameter, free energy functional"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Landau free energy: F(m) = a(T-Tc)m² + bm⁴",
            "Order parameter: m = sqrt(-a(T-Tc)/(2b))  for T < Tc",
            "Second-order phase transition at T = Tc",
            "Susceptibility: χ = 1 / (2a|T-Tc|)  (diverges at Tc)",
            "Symmetry breaking: m ≠ 0 (baqa) vs m = 0 (fana/disordered)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F(m) = a(T-Tc)·m² + b·m⁴",
            "dF/dm = 0  →  m*(2a(T-Tc) + 4b·m²) = 0",
            "m_eq = sqrt(-a(T-Tc)/(2b))  for T < Tc",
            "χ = ∂m/∂h|_{h=0} = 1/(2a|T-Tc|)",
            "fana_baqa_score = tanh(|m_eq|)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Landau free energy and order parameter.

        Parameters
        ----------
        inputs:
            temperature : float — current spiritual temperature T (default 1.0).
            T_critical  : float — critical temperature Tc (default 1.0).
            a_coeff     : float — Landau coefficient a > 0 (default 1.0).
            b_coeff     : float — Landau coefficient b > 0 (default 1.0).

        Returns
        -------
        dict with keys:
            free_energy      : Landau free energy F(m_eq).
            order_parameter  : equilibrium order parameter m_eq.
            phase            : "fana" (T > Tc) or "baqa" (T <= Tc).
            susceptibility   : magnetic-like susceptibility χ.
            fana_baqa_score  : tanh(|m_eq|) score ∈ [0, 1).
        """
        temperature: float = float(inputs.get("temperature", 1.0))
        T_critical: float = float(inputs.get("T_critical", 1.0))
        a_coeff: float = float(inputs.get("a_coeff", 1.0))
        b_coeff: float = float(inputs.get("b_coeff", 1.0))

        if a_coeff <= 0.0:
            a_coeff = 1.0
        if b_coeff <= 0.0:
            b_coeff = 1.0

        delta_T = temperature - T_critical  # positive → above Tc → fana (disordered)

        if delta_T >= 0.0:
            # Above Tc: only stable minimum is m = 0
            order_parameter = 0.0
            free_energy = 0.0
            phase = "fana"
        else:
            # Below Tc: non-trivial minimum
            inner = -a_coeff * delta_T / (2.0 * b_coeff)
            order_parameter = math.sqrt(max(0.0, inner))
            free_energy = (
                a_coeff * delta_T * order_parameter ** 2
                + b_coeff * order_parameter ** 4
            )
            phase = "baqa"

        # Susceptibility: 1/(2a|T-Tc|), guard against divergence at Tc
        abs_dT = abs(delta_T)
        if abs_dT < 1e-12:
            susceptibility = 1e12  # near-divergent
        else:
            susceptibility = 1.0 / (2.0 * a_coeff * abs_dT)

        fana_baqa_score = math.tanh(abs(order_parameter))

        return {
            "free_energy": free_energy,
            "order_parameter": order_parameter,
            "phase": phase,
            "susceptibility": susceptibility,
            "fana_baqa_score": fana_baqa_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: above Tc → fana, order_parameter = 0
        r_above = self.compute({"temperature": 2.0, "T_critical": 1.0})
        checks.append({
            "name": "fana_above_Tc",
            "passed": r_above["phase"] == "fana" and r_above["order_parameter"] == 0.0,
            "detail": "Above Tc the phase is fana with zero order parameter",
        })

        # Check 2: below Tc → baqa, order_parameter > 0
        r_below = self.compute({"temperature": 0.5, "T_critical": 1.0})
        checks.append({
            "name": "baqa_below_Tc",
            "passed": r_below["phase"] == "baqa" and r_below["order_parameter"] > 0.0,
            "detail": "Below Tc the phase is baqa with non-zero order parameter",
        })

        # Check 3: score in [0, 1)
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r_below["fana_baqa_score"] < 1.0,
            "detail": "fana_baqa_score is in [0, 1)",
        })

        # Check 4: lower T → larger order parameter
        r_low = self.compute({"temperature": 0.1, "T_critical": 1.0})
        checks.append({
            "name": "order_param_increases_below_Tc",
            "passed": r_low["order_parameter"] > r_below["order_parameter"],
            "detail": "Deeper below Tc → larger order parameter",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Ibn Arabi" in self.islamic_source or "fana" in self.islamic_source.lower(),
            "detail": "Islamic source references fana/baqa tradition",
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
