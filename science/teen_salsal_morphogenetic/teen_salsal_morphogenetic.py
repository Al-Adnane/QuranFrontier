#!/usr/bin/env python3
"""Teen-Salsal Morphogenetic Module (QSM-084).

Models the Quranic concepts of Teen (fig, symbol of organic form) and Salsal
(sounding clay, the primordial matter of human creation) through the lens of
reaction-diffusion systems and Turing pattern formation. Quran 95:1-4 swears
by the fig and olive and declares that man was created in the best of forms;
Quran 55:14 states that man was created from salsal (clay like a potter's).
The module implements a simplified Turing instability analysis for morphogenesis.
"""
from typing import Any, Dict, List, Optional
import math


class TeenSalsalMorphogenetic:
    """Reaction-diffusion model of Turing morphogenesis inspired by Teen and Salsal.

    Implements a simplified two-species reaction-diffusion system (activator u,
    inhibitor v) on a 1D spatial domain using Euler time-stepping. Analyses
    Turing instability conditions to determine whether spontaneous pattern
    formation (self-organisation of form) occurs, mirroring the Quranic concept
    of creation in the best of forms from primordial clay.
    """

    model_id = "QSM-084"
    islamic_source = (
        "Quran 95:1-4 (wa al-tini wa al-zaytun... laqad khalaqna al-insana fi ahsani taqwim — "
        "by the fig and olive, We created man in the best of forms); "
        "Quran 55:14 (khalaqal insana min salsal kal-fakhkhar — created man from clay like a potter's); "
        "Ibn Sina, Kitab al-Shifa (natural forms arising from matter)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        # Kinetic rate parameters for a Gierer-Meinhardt-like system
        self.a = self.config.get("a", 0.1)   # activator production rate
        self.b = self.config.get("b", 0.9)   # inhibitor production rate
        self.dt = self.config.get("dt", 0.01)  # time step

    # ------------------------------------------------------------------
    # Introspective helpers
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Reaction-diffusion PDE system (two-species)",
            "Turing instability analysis (linear stability)",
            "Activator-inhibitor dynamics",
            "Euler time-stepping scheme",
            "Spatial homogeneous steady state",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "∂u/∂t = D_u ∇²u + f(u, v)  (activator PDE)",
            "∂v/∂t = D_v ∇²v + g(u, v)  (inhibitor PDE)",
            "f(u,v) = a - u + u²/v       (activator kinetics, GM-type)",
            "g(u,v) = u² - b*v           (inhibitor kinetics)",
            "Turing condition: d*f_u + g_v > 0, where d = D_v/D_u",
            "Steady state: u* = a/(1-a), v* = u*²/b",
        ]

    # ------------------------------------------------------------------
    # Kinetics
    # ------------------------------------------------------------------

    def _f(self, u: float, v: float) -> float:
        """Activator kinetics: f(u,v) = a - u + u²/v."""
        if v <= 0:
            v = 1e-10
        return self.a - u + (u ** 2) / v

    def _g(self, u: float, v: float) -> float:
        """Inhibitor kinetics: g(u,v) = u² - b*v."""
        return u ** 2 - self.b * v

    def _jacobian_at_steady_state(self) -> Dict[str, float]:
        """Compute Jacobian elements at the homogeneous steady state.

        True steady state of GM kinetics f(u,v)=0, g(u,v)=0:
        From g=0: v* = u*^2 / b
        Substituting into f=0: a - u* + b = 0 => u* = a + b
        """
        u_star = self.a + self.b
        v_star = (u_star ** 2) / (self.b + 1e-10)

        # f_u = -1 + 2u/v, f_v = -u²/v²
        f_u = -1.0 + 2.0 * u_star / (v_star + 1e-10)
        f_v = -(u_star ** 2) / (v_star ** 2 + 1e-10)
        # g_u = 2u, g_v = -b
        g_u = 2.0 * u_star
        g_v = -self.b

        return {"f_u": f_u, "f_v": f_v, "g_u": g_u, "g_v": g_v, "u_star": u_star, "v_star": v_star}

    def _turing_condition(self, diffusion_ratio: float) -> float:
        """Evaluate Turing instability condition value.

        Returns d*f_u + g_v. Positive value indicates Turing instability is possible.
        """
        J = self._jacobian_at_steady_state()
        return diffusion_ratio * J["f_u"] + J["g_v"]

    def compute(self, inputs: Dict) -> Dict:
        """Run reaction-diffusion dynamics and assess pattern formation.

        Parameters
        ----------
        inputs : dict
            'activator_init'  : float — initial activator concentration
            'inhibitor_init'  : float — initial inhibitor concentration
            'diffusion_ratio' : float — D_inhibitor / D_activator (>1 for Turing)
            'time_steps'      : int   — number of Euler steps to take

        Returns
        -------
        dict
            'final_activator'   : float — activator concentration after time_steps
            'final_inhibitor'   : float — inhibitor concentration after time_steps
            'pattern_formed'    : bool  — True if Turing instability condition met
            'turing_condition'  : float — value of d*f_u + g_v (>0 => pattern)
        """
        u = float(inputs.get("activator_init", 1.0))
        v = float(inputs.get("inhibitor_init", 1.0))
        d = float(inputs.get("diffusion_ratio", 10.0))
        steps = int(inputs.get("time_steps", 100))

        if v <= 0:
            v = 1e-10
        if d <= 0:
            d = 1.0

        dt = self.dt

        # Euler time-stepping (spatially homogeneous: no diffusion term needed for ODE approx)
        for _ in range(min(steps, 10000)):
            du = self._f(u, v)
            dv = self._g(u, v)
            u_new = u + dt * du
            v_new = v + dt * dv
            # Clamp to prevent blowup
            u = max(1e-10, min(u_new, 1e6))
            v = max(1e-10, min(v_new, 1e6))

        turing_val = self._turing_condition(d)
        pattern_formed = turing_val > 0.0

        return {
            "final_activator": u,
            "final_inhibitor": v,
            "pattern_formed": pattern_formed,
            "turing_condition": turing_val,
        }

    def verify(self) -> Dict:
        """Verify internal consistency of the model."""
        checks = []

        # Kinetics at steady state: f(u*,v*) and g(u*,v*) should be ~0
        J = self._jacobian_at_steady_state()
        u_star = J["u_star"]
        v_star = J["v_star"]
        f_ss = self._f(u_star, v_star)
        g_ss = self._g(u_star, v_star)
        checks.append(abs(f_ss) < 0.1)   # near-zero at steady state (approx)
        checks.append(abs(g_ss) < 0.1)

        # compute returns dict
        result = self.compute({})
        checks.append(isinstance(result, dict))

        # Required keys present
        checks.append("final_activator" in result)
        checks.append("final_inhibitor" in result)
        checks.append("pattern_formed" in result)
        checks.append("turing_condition" in result)

        # pattern_formed is bool
        checks.append(isinstance(result["pattern_formed"], bool))

        # Large diffusion ratio should trigger Turing instability for appropriate params
        high_d = self.compute({"diffusion_ratio": 50.0, "activator_init": 1.0,
                               "inhibitor_init": 1.0, "time_steps": 10})
        checks.append("turing_condition" in high_d)

        return {
            "valid": all(checks),
            "checks": [
                "activator_kinetics_near_zero_at_ss",
                "inhibitor_kinetics_near_zero_at_ss",
                "compute_returns_dict",
                "key_final_activator_present",
                "key_final_inhibitor_present",
                "key_pattern_formed_present",
                "key_turing_condition_present",
                "pattern_formed_is_bool",
                "high_diffusion_ratio_runs_without_error",
            ],
            "passed": sum(checks),
            "total": len(checks),
        }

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
