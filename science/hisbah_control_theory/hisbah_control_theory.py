#!/usr/bin/env python3
"""HisbahControlTheory: Islamic institutional oversight via PID feedback control.

Hisbah (حسبة) is the Islamic institution responsible for enjoining good and
forbidding evil in the marketplace and public sphere. This module models hisbah
as a PID (Proportional-Integral-Derivative) controller: the controller observes
deviations from the normative standard (setpoint) and applies corrective action
to minimise error — just as the muhtasib corrects societal deviation.
"""
from typing import Any, Dict, List, Optional


class HisbahControlTheory:
    """PID feedback control model of Islamic institutional oversight.

    Islamic source: Quran 3:104 — "And let there be among you a group of people
    who invite to good, enjoining what is right and forbidding what is wrong
    (hisbah). Those are the successful ones."
    """

    model_id = "QSM-244"
    islamic_source = (
        "Quran 3:104 — 'enjoining what is right and forbidding what is wrong' "
        "(hisbah institution)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hisbah Control Theory"
        self.framework = (
            "PID controller, feedback control system, "
            "proportional-integral-derivative regulation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "PID control law: u(t) = Kp·e(t) + Ki·∫e dt + Kd·de/dt",
            "Error signal: e(t) = setpoint - measurement(t)",
            "Integral of error: ∫e dt ≈ Σ e(t)·Δt  (Euler, Δt=1)",
            "Derivative of error: de/dt ≈ (e(t) - e(t-1)) / Δt",
            "Hisbah score: 1 / (1 + |steady_state_error|)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "u(t) = Kp·e(t) + Ki·integral_error + Kd·(e(t) - e(t-1))",
            "e(t) = setpoint - measurement(t)",
            "steady_state_error = e(T)  [final error]",
            "integral_error = Σ_{t} e(t)",
            "hisbah_score = 1 / (1 + abs(steady_state_error))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run PID controller over a sequence of measurements.

        Parameters
        ----------
        inputs:
            setpoint     : float       — desired normative value.
            measurements : List[float] — observed values over time.
            Kp           : float       — proportional gain.
            Ki           : float       — integral gain.
            Kd           : float       — derivative gain.

        Returns
        -------
        dict with keys:
            errors          : list of errors at each step.
            control_outputs : list of PID control outputs at each step.
            final_error     : error at last time step.
            integral_error  : cumulative sum of errors.
            steady_state_error : final_error (alias, signed).
            hisbah_score    : 1 / (1 + |steady_state_error|).
        """
        setpoint: float = float(inputs.get("setpoint", 1.0))
        measurements: List[float] = [float(x) for x in inputs.get("measurements", [0.5, 0.6, 0.7, 0.8, 0.9])]
        Kp: float = float(inputs.get("Kp", 1.0))
        Ki: float = float(inputs.get("Ki", 0.1))
        Kd: float = float(inputs.get("Kd", 0.05))

        if not measurements:
            measurements = [0.0]

        errors: List[float] = []
        control_outputs: List[float] = []
        integral_error = 0.0
        prev_error = 0.0

        for i, measurement in enumerate(measurements):
            e = setpoint - measurement
            integral_error += e
            derivative = e - prev_error  # Δt = 1

            u = Kp * e + Ki * integral_error + Kd * derivative
            errors.append(e)
            control_outputs.append(u)
            prev_error = e

        final_error = errors[-1] if errors else 0.0
        steady_state_error = final_error

        hisbah_score = 1.0 / (1.0 + abs(steady_state_error))

        return {
            "errors": errors,
            "control_outputs": control_outputs,
            "final_error": final_error,
            "integral_error": integral_error,
            "steady_state_error": steady_state_error,
            "hisbah_score": hisbah_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: zero error when measurement == setpoint throughout
        r1 = self.compute({"setpoint": 1.0, "measurements": [1.0, 1.0, 1.0], "Kp": 1.0, "Ki": 0.1, "Kd": 0.05})
        checks.append({
            "name": "zero_error_at_setpoint",
            "passed": abs(r1["final_error"]) < 1e-9,
            "detail": "Zero error when measurement equals setpoint",
        })

        # Check 2: hisbah_score == 1.0 when steady_state_error == 0
        checks.append({
            "name": "perfect_score_zero_error",
            "passed": abs(r1["hisbah_score"] - 1.0) < 1e-9,
            "detail": "hisbah_score = 1.0 when error is zero",
        })

        # Check 3: hisbah_score in (0, 1]
        r2 = self.compute({"setpoint": 10.0, "measurements": [1.0, 2.0, 3.0], "Kp": 0.5, "Ki": 0.0, "Kd": 0.0})
        checks.append({
            "name": "hisbah_score_range",
            "passed": 0.0 < r2["hisbah_score"] <= 1.0,
            "detail": "hisbah_score is in (0, 1]",
        })

        # Check 4: errors list length == measurements length
        r3 = self.compute({"setpoint": 5.0, "measurements": [1.0, 2.0, 3.0, 4.0], "Kp": 1.0, "Ki": 0.1, "Kd": 0.05})
        checks.append({
            "name": "errors_length_matches",
            "passed": len(r3["errors"]) == 4,
            "detail": "Number of errors matches number of measurements",
        })

        # Check 5: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran 3:104" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
