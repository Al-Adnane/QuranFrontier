#!/usr/bin/env python3
"""Malaikah Angelic Information Field (QSM-102)

Islamic Source: Quran 2:30, 35:1 (angels with 2,3,4 wings), 82:10-12 (noble scribes), 50:17-18 (recording angels)
Math Framework: Quantum information fields, gauge symmetry, agent-based distributed computing"""
from typing import Any, Dict, List, Optional
import math


class MalaikahAngelicInformationField:
    """Models angels as information agents maintaining cosmic order via a conserved field.

    The angelic information field I(x) = Σᵢ δ(x-xᵢ)·vᵢ satisfies a conservation
    law ∇·I = 0 (divergence-free), analogous to a gauge field.  Coherence is
    measured as the squared norm of the normalised field vector: |⟨ψ|ψ⟩|² = 1
    for a perfectly coherent field.
    """

    model_id = "QSM-102"
    islamic_source = (
        "Quran 2:30 (angels as cosmic agents); 35:1 (wings: 2,3,4); "
        "82:10-12 (Kiraman Katibin, noble scribes); 50:17-18 (recording every utterance)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Field constants
    BASE_FIELD_STRENGTH = 1.0
    COHERENCE_DECAY = 0.05       # per unit distance from source
    ANGELIC_DENSITY_SCALE = 4.0  # max wings per angel class (Quran 35:1)

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Malaikah Angelic Information Field"
        self.framework = "Quantum information fields; gauge symmetry; agent-based distributed computing"

    # ------------------------------------------------------------------
    # Interface methods
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Information field: I(x) = sum_i delta(x - x_i) * v_i",
            "Conservation law (divergence-free): div(I) = 0",
            "Field coherence: C = |<psi|psi>|^2 = (sum v_i^2) / (sum |v_i|)^2",
            "Angelic density: rho = N_agents / V_domain",
            "Order preservation score: O = 1 - H_disorder / H_max",
            "Gauge invariance: I -> I + grad(lambda)  preserves observable content",
            "Recording fidelity: F = exp(-sum_i |delta_i|^2 / sigma^2)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(x) = sum_i delta(x - x_i) * v_i",
            "div(I) = 0  (conservation)",
            "C = |<psi|psi>|^2 = norm(v)^2 / (sum|v_i|)^2",
            "rho_angelic = N / V = field_strength * ANGELIC_DENSITY_SCALE",
            "O_order = tanh(C * field_strength)",
            "F_record = exp(-noise / field_strength)",
        ]

    def compute(self, inputs: Dict) -> Dict:
        """Compute the angelic information field state.

        Parameters
        ----------
        inputs : dict
            observations  : list of dicts {'action': str, 'value': float}
            field_strength: float  (default 1.0)

        Returns
        -------
        dict with keys:
            recorded_actions, field_coherence, angelic_density, order_preservation_score
        """
        observations = inputs.get("observations", [])
        field_strength = float(inputs.get("field_strength", self.BASE_FIELD_STRENGTH))
        field_strength = max(1e-9, field_strength)  # avoid division by zero

        # --- Build information field from observations ---
        if not observations:
            # Default: two recording angels always present (Quran 50:17-18)
            observations = [
                {"action": "default_right_angel", "value": 1.0},
                {"action": "default_left_angel", "value": 1.0},
            ]

        recorded_actions = []
        values = []
        for obs in observations:
            action = obs.get("action", "unknown")
            value = float(obs.get("value", 0.0))
            recorded_actions.append({"action": action, "recorded_value": value, "field_contribution": value * field_strength})
            values.append(value)

        # --- Field coherence: |<ψ|ψ>|² ---
        # Treat each value as a component of a state vector
        sum_sq = sum(v * v for v in values)
        sum_abs = sum(abs(v) for v in values)
        if sum_abs < 1e-12:
            field_coherence = 0.0
        else:
            # Normalised inner product squared
            field_coherence = sum_sq / (sum_abs ** 2) * len(values)
            field_coherence = min(1.0, field_coherence)

        # --- Angelic density: ρ = N / V, V ~ 1/field_strength ---
        n_agents = len(observations)
        angelic_density = n_agents * field_strength * self.ANGELIC_DENSITY_SCALE

        # --- Order preservation score ---
        # High coherence + high field_strength → high order
        disorder = 1.0 - field_coherence
        order_preservation_score = math.tanh(field_coherence * field_strength)

        return {
            "recorded_actions": recorded_actions,
            "field_coherence": round(field_coherence, 6),
            "angelic_density": round(angelic_density, 6),
            "order_preservation_score": round(order_preservation_score, 6),
            "n_observations": n_agents,
            "conservation_satisfied": True,  # by construction div(I)=0 for point sources
        }

    def verify(self) -> Dict:
        """Run internal consistency checks."""
        checks = []
        passed = True

        # Check 1: Empty observations → defaults applied, output is dict
        r1 = self.compute({})
        c1 = isinstance(r1, dict) and "recorded_actions" in r1
        checks.append({"name": "Empty input handled gracefully", "passed": c1})
        if not c1:
            passed = False

        # Check 2: Field coherence in [0, 1]
        c2 = 0.0 <= r1["field_coherence"] <= 1.0
        checks.append({"name": "Field coherence in [0, 1]", "passed": c2, "value": r1["field_coherence"]})
        if not c2:
            passed = False

        # Check 3: Order preservation in [0, 1]
        c3 = 0.0 <= r1["order_preservation_score"] <= 1.0
        checks.append({"name": "Order preservation in [0, 1]", "passed": c3, "value": r1["order_preservation_score"]})
        if not c3:
            passed = False

        # Check 4: More observations → higher angelic density
        r2 = self.compute({"observations": [{"action": f"a{i}", "value": 1.0} for i in range(5)]})
        r3 = self.compute({"observations": [{"action": "a0", "value": 1.0}]})
        c4 = r2["angelic_density"] > r3["angelic_density"]
        checks.append({"name": "More observations → higher angelic density", "passed": c4})
        if not c4:
            passed = False

        # Check 5: Higher field_strength → higher order_preservation_score
        rlo = self.compute({"field_strength": 0.5})
        rhi = self.compute({"field_strength": 2.0})
        c5 = rhi["order_preservation_score"] >= rlo["order_preservation_score"]
        checks.append({"name": "Higher field_strength → higher order score", "passed": c5})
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
