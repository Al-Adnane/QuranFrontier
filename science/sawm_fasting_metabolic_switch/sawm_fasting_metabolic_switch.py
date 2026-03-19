#!/usr/bin/env python3
"""Sawm Fasting Metabolic Switch (QSM-101)

Islamic Source: Quran 2:183-187 ("kutiba alaykum al-siyam"); Hadith: "Suumu tasihhu" — fast and you will be healthy (Ibn Sunni)
Math Framework: Metabolic control theory, biochemical switching networks, circadian oscillators, Hopf bifurcation"""
from typing import Any, Dict, List, Optional
import math


class SawmFastingMetabolicSwitch:
    """Models Sawm (Islamic fasting) as a metabolic phase transition.

    The fed-to-fasted state is treated as a bifurcation in metabolic dynamics.
    After ~16-18 hours the system crosses a threshold and transitions to
    ketogenesis/autophagy — analogous to a Hopf bifurcation where the stable
    fixed point (glycolysis) loses stability and a limit cycle (ketone oscillation)
    emerges.
    """

    model_id = "QSM-101"
    islamic_source = "Quran 2:183-187; Hadith: Suumu tasihhu (Ibn Sunni); Sahih Bukhari: fasting as shield"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Biochemical constants
    GLUCOSE_THRESHOLD = 4.0      # mmol/L — hypoglycaemic switch point
    SIGMA = 0.8                  # softness of logistic switch
    KETONE_EFFICIENCY = 1.27     # ATP yield ratio: ketones / glucose (per carbon)
    AUTOPHAGY_ONSET_HOURS = 16.0 # canonical onset of autophagy
    CIRCADIAN_PERIOD = 24.0      # hours

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Sawm Fasting Metabolic Switch"
        self.framework = "Metabolic control theory; Hopf bifurcation; circadian oscillators"

    # ------------------------------------------------------------------
    # Interface methods
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Logistic phase-transition: P(switch) = 1 / (1 + exp((G - G_threshold) / sigma))  [inverted: low G → high P]",
            "Hopf bifurcation parameter: mu = fasting_hours - autophagy_onset",
            "Metabolic efficiency: eta = ketone_energy / glucose_energy = 1.27",
            "Circadian phase: phi(t) = 2*pi*t / T  (T = 24 h)",
            "Spiritual clarity index: S = tanh(mu) * cos(phi)  for mu >= 0",
            "Limit-cycle amplitude: A = sqrt(mu)  (supercritical Hopf)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(switch to ketones | G) = 1 / (1 + exp((G - 4.0) / 0.8))  [low G → high P]",
            "eta_metabolic = 1.27  (ketone/glucose ATP ratio)",
            "mu = fasting_hours - 16.0  (bifurcation parameter)",
            "A_autophagy = sqrt(max(0, mu))  (Hopf limit-cycle amplitude)",
            "phi_circadian = 2*pi*t / 24",
            "S_clarity = tanh(max(0, mu)) * |cos(phi_circadian)|",
            "energy_source = 'ketones' if P(switch) > 0.5 else 'glucose'",
        ]

    def compute(self, inputs: Dict) -> Dict:
        """Compute metabolic switching state from fasting parameters.

        Parameters
        ----------
        inputs : dict
            fasting_hours  : float  — hours since last meal (default 16.0)
            metabolic_state: str    — 'fed' or 'fasted' (overrides auto-detect)
            glucose_level  : float  — blood glucose mmol/L (default 4.5)

        Returns
        -------
        dict with keys:
            energy_source, switching_probability, metabolic_efficiency,
            spiritual_clarity_index, circadian_phase
        """
        fasting_hours = float(inputs.get("fasting_hours", 16.0))
        glucose_level = float(inputs.get("glucose_level", 4.5))
        metabolic_state_override = inputs.get("metabolic_state", None)

        # --- Phase transition probability (logistic / sigmoidal) ---
        # Low glucose → higher switch probability toward ketosis.
        # The switch is P(transition to ketones), so it is *high* when glucose is LOW
        # (glucose < threshold). We invert the sign: exponent = +(G - threshold)/sigma
        # gives P → 0 when G >> threshold (high glucose, stay on glucose metabolism)
        # and P → 1 when G << threshold (low glucose, switch to ketones).
        exponent = (glucose_level - self.GLUCOSE_THRESHOLD) / self.SIGMA
        # Clamp exponent for numerical safety
        exponent = max(-500.0, min(500.0, exponent))
        switching_probability = 1.0 / (1.0 + math.exp(exponent))

        # --- Determine energy source ---
        if metabolic_state_override == "fed":
            energy_source = "glucose"
            switching_probability = max(0.0, switching_probability - 0.3)
        elif metabolic_state_override == "fasted":
            energy_source = "ketones"
            switching_probability = min(1.0, switching_probability + 0.3)
        else:
            energy_source = "ketones" if switching_probability > 0.5 else "glucose"

        # --- Hopf bifurcation parameter (autophagy onset) ---
        mu = fasting_hours - self.AUTOPHAGY_ONSET_HOURS  # negative = pre-transition

        # --- Metabolic efficiency ---
        # Transitions smoothly from 1.0 (glucose) to 1.27 (ketones) via tanh
        if mu >= 0:
            transition_weight = math.tanh(mu / 4.0)
        else:
            transition_weight = 0.0
        metabolic_efficiency = 1.0 + (self.KETONE_EFFICIENCY - 1.0) * transition_weight

        # --- Circadian phase (radians) ---
        circadian_phase = (2.0 * math.pi * (fasting_hours % self.CIRCADIAN_PERIOD)) / self.CIRCADIAN_PERIOD

        # --- Spiritual clarity index ---
        # Increases with sustained fasting, modulated by circadian phase
        clarity_base = math.tanh(max(0.0, mu) / 8.0)
        circadian_modulation = abs(math.cos(circadian_phase))
        spiritual_clarity_index = clarity_base * (0.5 + 0.5 * circadian_modulation)

        return {
            "energy_source": energy_source,
            "switching_probability": round(switching_probability, 6),
            "metabolic_efficiency": round(metabolic_efficiency, 6),
            "spiritual_clarity_index": round(spiritual_clarity_index, 6),
            "circadian_phase": round(circadian_phase, 6),
            "bifurcation_parameter_mu": round(mu, 4),
            "autophagy_active": mu >= 0,
        }

    def verify(self) -> Dict:
        """Run internal consistency checks."""
        checks = []
        passed = True

        # Check 1: At glucose threshold, switching probability ~ 0.5
        result = self.compute({"glucose_level": self.GLUCOSE_THRESHOLD, "fasting_hours": 16.0})
        p = result["switching_probability"]
        c1 = abs(p - 0.5) < 0.01
        checks.append({"name": "P(switch) ≈ 0.5 at glucose threshold", "passed": c1, "value": p})
        if not c1:
            passed = False

        # Check 2: High glucose → P(switch) near 0
        result2 = self.compute({"glucose_level": 8.0, "fasting_hours": 16.0})
        c2 = result2["switching_probability"] < 0.1
        checks.append({"name": "High glucose → low switch probability", "passed": c2, "value": result2["switching_probability"]})
        if not c2:
            passed = False

        # Check 3: After 20h fasting → autophagy active, efficiency > 1
        result3 = self.compute({"fasting_hours": 20.0, "glucose_level": 3.5})
        c3 = result3["autophagy_active"] and result3["metabolic_efficiency"] > 1.0
        checks.append({"name": "20h fasting → autophagy active, efficiency > 1", "passed": c3, "value": result3["metabolic_efficiency"]})
        if not c3:
            passed = False

        # Check 4: Efficiency bounded [1.0, 1.27]
        c4 = 1.0 <= result3["metabolic_efficiency"] <= 1.27 + 0.001
        checks.append({"name": "Metabolic efficiency in [1.0, 1.27]", "passed": c4, "value": result3["metabolic_efficiency"]})
        if not c4:
            passed = False

        # Check 5: Circadian phase in [0, 2*pi]
        c5 = 0.0 <= result3["circadian_phase"] <= 2 * math.pi + 0.001
        checks.append({"name": "Circadian phase in [0, 2π]", "passed": c5, "value": result3["circadian_phase"]})
        if not c5:
            passed = False

        return {"valid": passed, "checks": checks, "model_id": self.model_id}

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
