#!/usr/bin/env python3
"""SukunDynamicalEquilibrium: Sukun (tranquility) as Lyapunov stable equilibrium.

Sukun (سكون — stillness, tranquility) between spouses is modelled as a
Lyapunov stable equilibrium x* in relationship dynamics. The Lyapunov
function V(x) > 0 with dV/dt <= 0 ensures that perturbations are damped
and the relationship returns to harmony. Mawaddah (love) and rahmah (mercy)
are the stabilising forces.
"""
from typing import Any, Dict, List, Optional
import math


class SukunDynamicalEquilibrium:
    """Lyapunov-stability model of marital sukun.

    Islamic source: Quran Ar-Rum:21 (wa ja'ala baynakum mawaddatan
    wa-rahmah); Al-Baqarah:187 (hunna libasun lakum wa antum libasun
    lahunna).
    """

    model_id = "QSM-565"
    islamic_source = "Quran Ar-Rum:21; Al-Baqarah:187"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sukun Dynamical Equilibrium"
        self.framework = (
            "Lyapunov stability; quadratic Lyapunov function; "
            "damped oscillator; mawaddah-rahmah stabilisation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "System: d^2x/dt^2 + 2*zeta*omega*dx/dt + omega^2*x = 0",
            "Lyapunov: V(x,v) = (1/2)*omega^2*x^2 + (1/2)*v^2 > 0",
            "dV/dt = -2*zeta*omega*v^2 <= 0 (damped)",
            "Stability: zeta > 0 ensures return to equilibrium",
            "Sukun score: 1 - exp(-zeta*omega*t) convergence measure",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V(x) > 0; dV/dt <= 0 => Lyapunov stable",
            "d^2x/dt^2 + 2*zeta*omega*dx/dt + omega^2*(x-x*) = 0",
            "mawaddah = omega (natural frequency of harmony)",
            "rahmah = zeta (damping ratio > 0)",
            "sukun_score = 1 - |x(t) - x_star| / |x0 - x_star|",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate damped oscillator returning to sukun equilibrium.

        Parameters
        ----------
        inputs:
            x0      : float — initial displacement from sukun (default 1.0).
            v0      : float — initial velocity (default 0.0).
            omega   : float — natural frequency / mawaddah (default 1.0).
            zeta    : float — damping ratio / rahmah (default 0.5).
            t       : float — time elapsed (default 3.0).

        Returns
        -------
        dict with keys:
            x_t           : position at time t.
            v_t           : velocity at time t.
            lyapunov_V    : V(x(t), v(t)).
            is_stable     : bool — zeta > 0.
            sukun_score   : fractional return to equilibrium.
        """
        x0: float = float(inputs.get("x0", 1.0))
        v0: float = float(inputs.get("v0", 0.0))
        omega: float = float(inputs.get("omega", 1.0))
        zeta: float = float(inputs.get("zeta", 0.5))
        t: float = float(inputs.get("t", 3.0))

        if omega <= 0:
            omega = 1.0

        is_stable = zeta > 0

        if abs(zeta) < 1e-9:
            # Undamped: oscillates
            x_t = x0 * math.cos(omega * t) + (v0 / omega) * math.sin(omega * t)
            v_t = -x0 * omega * math.sin(omega * t) + v0 * math.cos(omega * t)
        elif abs(zeta - 1.0) < 1e-9:
            # Critically damped
            exp_term = math.exp(-omega * t)
            x_t = (x0 + (v0 + omega * x0) * t) * exp_term
            v_t = ((v0 + omega * x0) - omega * (x0 + (v0 + omega * x0) * t)) * exp_term
        elif zeta < 1.0:
            # Underdamped
            wd = omega * math.sqrt(max(0.0, 1.0 - zeta ** 2))
            exp_d = math.exp(-zeta * omega * t)
            x_t = exp_d * (x0 * math.cos(wd * t) +
                           (v0 + zeta * omega * x0) / max(wd, 1e-12) * math.sin(wd * t))
            v_t = -zeta * omega * x_t + exp_d * (
                -x0 * wd * math.sin(wd * t) +
                (v0 + zeta * omega * x0) * math.cos(wd * t)
            )
        else:
            # Overdamped
            r1 = -omega * (zeta - math.sqrt(zeta ** 2 - 1.0))
            r2 = -omega * (zeta + math.sqrt(zeta ** 2 - 1.0))
            if abs(r1 - r2) < 1e-12:
                r2 = r1 - 1e-6
            c1 = (v0 - r2 * x0) / (r1 - r2)
            c2 = x0 - c1
            x_t = c1 * math.exp(r1 * t) + c2 * math.exp(r2 * t)
            v_t = c1 * r1 * math.exp(r1 * t) + c2 * r2 * math.exp(r2 * t)

        lyapunov_V = 0.5 * omega ** 2 * x_t ** 2 + 0.5 * v_t ** 2
        if abs(x0) < 1e-12:
            sukun_score = 1.0
        else:
            sukun_score = max(0.0, 1.0 - abs(x_t) / abs(x0))

        return {
            "x_t": x_t,
            "v_t": v_t,
            "lyapunov_V": lyapunov_V,
            "is_stable": is_stable,
            "sukun_score": sukun_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"x0": 1.0, "omega": 1.0, "zeta": 1.0, "t": 5.0})
        checks.append({
            "name": "stable_system_returns",
            "passed": abs(r["x_t"]) < 0.1,
            "detail": "Critically damped system returns near zero",
        })
        checks.append({
            "name": "is_stable_flag",
            "passed": r["is_stable"] is True,
            "detail": "Positive damping yields stable system",
        })
        checks.append({
            "name": "sukun_score_range",
            "passed": 0.0 <= r["sukun_score"] <= 1.0,
            "detail": "Sukun score in [0, 1]",
        })
        checks.append({
            "name": "lyapunov_v_non_negative",
            "passed": r["lyapunov_V"] >= 0,
            "detail": "Lyapunov function is non-negative",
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
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
