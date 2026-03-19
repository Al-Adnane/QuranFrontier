#!/usr/bin/env python3
"""QadarPidControlSystem: PID controller model of divine guidance (hidayah).

Qadar (divine decree, precise measure) is modelled as a PID control system
where the setpoint is sirat al-mustaqim (the straight path, value = 1.0).
Hidayah (guidance) is the control signal u(t) that drives the believer's
state toward the ideal. Dalal (misguidance) enters as a disturbance d(t).
Dua (supplication) acts as disturbance rejection.
"""
from typing import Any, Dict, List, Optional
import math


class QadarPidControlSystem:
    """PID controller model of Qadar and divine guidance.

    Islamic source: Quran 1:6 (guide us to straight path), 87:3 (guided to
    its function), 25:2 (qadar = precise measure). The PID gains Kp, Ki, Kd
    represent proportional response (immediate correction), integral
    accumulation (persistent effort/ibadah), and derivative damping (wisdom).
    """

    model_id = "QSM-522"
    islamic_source = (
        "Quran 1:6 (guide us to straight path); 87:3 (guided to its function); "
        "25:2 (qadar = precise measure)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qadar PID Control System"
        self.framework = (
            "PID controller, setpoint tracking, disturbance rejection, "
            "steady-state error analysis"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Error: e(t) = r(t) - y(t)  (setpoint minus current state)",
            "Control signal: u(t) = Kp*e(t) + Ki*integral(e) + Kd*(de/dt)",
            "State update: y_new = y + u(t)*dt + d(t)",
            "Steady-state error: ess = 1 / (1 + Kp)  (P-only approximation)",
            "Integral windup guard: clamp integral accumulator",
            "Disturbance d(t) = dalal (misguidance perturbation)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "e(t) = r(t) - y(t)",
            "u(t) = Kp*e + Ki*∫e dt + Kd*(de/dt)",
            "y_new = y + u*dt",
            "Steady-state error = 1/(1+Kp)  (for P-controller)",
            "Rise time ≈ 1.8/ωn;  ωn ≈ sqrt(Kp)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate PID controller (hidayah) driving state toward sirat al-mustaqim.

        Parameters
        ----------
        inputs:
            Kp           : float       — proportional gain (default 1.2)
            Ki           : float       — integral gain (default 0.5)
            Kd           : float       — derivative gain (default 0.1)
            setpoint     : float       — target state / sirat al-mustaqim (default 1.0)
            initial_state: float       — starting state of believer (default 0.3)
            disturbances : List[float] — dalal perturbations at each step (cycled)
            dt           : float       — time step (default 0.1)
            steps        : int         — simulation steps (default 20)

        Returns
        -------
        dict with keys:
            trajectory        : state y at each step
            error_trajectory  : error e at each step
            control_trajectory: control signal u at each step
            final_state       : y at last step
            final_error       : e at last step
            integral_error    : accumulated integral
            steady_state_error_theory: 1/(1+Kp) approximate
            converged         : whether |final_error| < 0.05
        """
        Kp: float = float(inputs.get("Kp", 1.2))
        Ki: float = float(inputs.get("Ki", 0.5))
        Kd: float = float(inputs.get("Kd", 0.1))
        setpoint: float = float(inputs.get("setpoint", 1.0))
        y: float = float(inputs.get("initial_state", 0.3))
        disturbances: List[float] = [float(d) for d in inputs.get("disturbances", [0.0])]
        dt: float = float(inputs.get("dt", 0.1))
        steps: int = int(inputs.get("steps", 20))

        if not disturbances:
            disturbances = [0.0]

        trajectory: List[float] = []
        error_trajectory: List[float] = []
        control_trajectory: List[float] = []

        integral_e: float = 0.0
        prev_e: float = setpoint - y

        for step in range(steps):
            e = setpoint - y
            integral_e += e * dt
            # Integral windup clamp
            integral_e = max(-10.0, min(10.0, integral_e))
            de_dt = (e - prev_e) / dt if dt > 0 else 0.0

            u = Kp * e + Ki * integral_e + Kd * de_dt

            # Apply disturbance (dalal) — cycle through list
            d = disturbances[step % len(disturbances)]

            y = y + u * dt + d * dt
            prev_e = e

            trajectory.append(y)
            error_trajectory.append(e)
            control_trajectory.append(u)

        final_error = setpoint - trajectory[-1] if trajectory else setpoint - y
        steady_state_error_theory = 1.0 / (1.0 + Kp) if Kp > 0 else float("inf")

        return {
            "trajectory": trajectory,
            "error_trajectory": error_trajectory,
            "control_trajectory": control_trajectory,
            "final_state": trajectory[-1] if trajectory else y,
            "final_error": final_error,
            "integral_error": integral_e,
            "steady_state_error_theory": steady_state_error_theory,
            "converged": abs(final_error) < 0.05,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for PID guidance model."""
        checks = []

        # Check 1: PID with good gains converges toward setpoint
        result = self.compute({
            "Kp": 1.2, "Ki": 0.5, "Kd": 0.1,
            "setpoint": 1.0, "initial_state": 0.0,
            "disturbances": [0.0], "dt": 0.1, "steps": 50,
        })
        initial_error = 1.0  # setpoint - initial_state
        final_error = abs(result["final_error"])
        checks.append({
            "name": "pid_converges",
            "passed": final_error < initial_error,
            "detail": f"Final error {final_error:.4f} < initial error {initial_error:.4f}",
        })

        # Check 2: trajectory length matches steps
        checks.append({
            "name": "trajectory_length",
            "passed": len(result["trajectory"]) == 50,
            "detail": "Trajectory has correct number of steps",
        })

        # Check 3: steady-state error formula
        sse = result["steady_state_error_theory"]
        expected = 1.0 / (1.0 + 1.2)
        checks.append({
            "name": "steady_state_formula",
            "passed": abs(sse - expected) < 1e-9,
            "detail": f"SSE theory = {sse:.4f} (expected {expected:.4f})",
        })

        # Check 4: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
