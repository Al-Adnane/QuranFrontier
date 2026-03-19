#!/usr/bin/env python3
"""Muhasaba Self-Accountability Control (QSM-123)
Islamic Source: Hadith: "Hasibu anfusakum qabla an tuhasabu" — account yourselves before you are accounted (al-Tirmidhi)
Math Framework: Feedback control theory, PID controller, Lyapunov stability
"""
from typing import Any, Dict, List, Optional
import math


class MuhasabaSelfAccountabilityControl:
    """Muhasaba (self-reckoning) as closed-loop control theory for moral behavior.

    In Islamic spirituality, muhasaba is the practice of regular self-examination:
    comparing one's actual behavior against one's intended or ideal behavior, then
    making corrective adjustments. This is structurally identical to a PID (Proportional-
    Integral-Derivative) controller in control theory.

    - Error e(t) = target_behavior - actual_behavior (gap between ideal and real)
    - Proportional term: immediate response to current error (al-tawbah al-fawriyyah)
    - Integral term: cumulative correction for persistent patterns (al-israr ala al-dhunub)
    - Derivative term: anticipatory correction to prevent future errors (al-hazar)
    - Lyapunov stability: the soul's trajectory converges to moral equilibrium
    """

    model_id = "QSM-123"
    islamic_source = (
        "Hadith: Hasibu anfusakum qabla an tuhasabu — account yourselves before you are accounted (al-Tirmidhi 2459); "
        "Quran 59:18 (ya ayyuha alladhina amanu ittaqu Allah wal-tanzur nafsun ma qaddamat li-ghad); "
        "Al-Harith al-Muhasibi: Risalat al-Mustarshidin (systematic muhasaba methodology)"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Muhasaba Self-Accountability Control"
        self.framework = "PID Control Theory / Lyapunov Stability Analysis"
        self._session_history: List[Dict] = []

    def get_mathematical_structures(self) -> List[str]:
        return [
            "PID controller: u(t) = Kp·e(t) + Ki·∫₀ᵗ e(τ)dτ + Kd·de/dt",
            "Error signal: e(t) = target_behavior(t) - actual_behavior(t)",
            "Proportional term: P = Kp · e(t) (immediate response)",
            "Integral term: I = Ki · Σe(t)·Δt (accumulated deficit correction)",
            "Derivative term: D = Kd · Δe/Δt (rate of change anticipation)",
            "Lyapunov function: V(e) = e²/2 > 0 for e ≠ 0",
            "Stability condition: dV/dt = e·ė < 0 (error converges to zero)",
            "Closed-loop stability: Re(eigenvalues) < 0 for stable moral trajectory",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "PID output: u(t) = Kp·e(t) + Ki·∫e dt + Kd·de/dt",
            "Error: e(t) = target - actual(t)",
            "Integral approximation: I ≈ Σ e_i · Δt (trapezoidal)",
            "Derivative approximation: D ≈ (e(t) - e(t-1)) / Δt",
            "Lyapunov: V = e²/2, dV/dt = e·(de/dt) = e·(-Kp·e - ...) < 0 if Kp > 0",
            "Moral stability index: MSI = 1 - (|final_error| / initial_error) if initial_error > 0",
            "Muhasaba effectiveness: ME = clamp(1 - RMS_error, 0, 1)",
            "Control saturation: u_sat = clamp(u, -1, 1)",
        ]

    def _pid_simulate(
        self,
        target: float,
        actual_series: List[float],
        kp: float,
        ki: float,
        kd: float,
        dt: float = 1.0,
    ) -> Dict:
        """Simulate PID controller over the given behavior time series."""
        n = len(actual_series)
        if n == 0:
            return {
                "control_outputs": [],
                "errors": [],
                "integral": 0.0,
                "rms_error": 0.0,
            }

        errors = [target - v for v in actual_series]
        integral = 0.0
        control_outputs = []
        integral_values = []

        prev_error = errors[0]

        for i, e in enumerate(errors):
            # Integral (trapezoidal approximation)
            integral += e * dt

            # Derivative
            if i == 0:
                derivative = 0.0
            else:
                derivative = (e - prev_error) / dt

            # PID output
            u = kp * e + ki * integral + kd * derivative

            # Saturate control output to [-2, 2] (physical limits)
            u = max(-2.0, min(2.0, u))
            control_outputs.append(round(u, 4))
            integral_values.append(round(integral, 4))
            prev_error = e

        # RMS error
        rms_error = math.sqrt(sum(e ** 2 for e in errors) / n)

        return {
            "control_outputs": control_outputs,
            "errors": [round(e, 4) for e in errors],
            "integral": round(integral, 4),
            "integral_values": integral_values,
            "rms_error": round(rms_error, 4),
        }

    def _lyapunov_stability(self, errors: List[float]) -> Dict:
        """Assess Lyapunov stability: does the error converge to zero?"""
        if len(errors) < 2:
            return {"stable": True, "lyapunov_V_final": 0.0, "convergence_rate": 0.0}

        # V(e) = e²/2 — Lyapunov function values
        V_values = [e ** 2 / 2.0 for e in errors]

        # Check if V is decreasing (stable) on average
        decreasing_steps = sum(
            1 for i in range(1, len(V_values)) if V_values[i] < V_values[i - 1]
        )
        stability_fraction = decreasing_steps / (len(V_values) - 1)

        # Convergence rate: how fast does |e| decrease?
        abs_errors = [abs(e) for e in errors]
        first_half_avg = sum(abs_errors[: len(abs_errors) // 2]) / max(1, len(abs_errors) // 2)
        second_half_avg = sum(abs_errors[len(abs_errors) // 2 :]) / max(1, len(abs_errors) - len(abs_errors) // 2)

        convergence_rate = (first_half_avg - second_half_avg) / max(1e-6, first_half_avg)

        return {
            "stable": stability_fraction >= 0.5,
            "lyapunov_V_final": round(V_values[-1], 4),
            "lyapunov_V_initial": round(V_values[0], 4),
            "stability_fraction": round(stability_fraction, 4),
            "convergence_rate": round(convergence_rate, 4),
        }

    def compute(self, inputs: Dict) -> Dict:
        """Simulate muhasaba as PID control over moral behavior trajectory.

        Args:
            inputs: {
                'target_behavior': float (0-1, ideal moral standard),
                'actual_behavior': list of floats (measured behavior over time),
                'kp': float (proportional gain — immediate correction sensitivity),
                'ki': float (integral gain — cumulative deficit correction),
                'kd': float (derivative gain — anticipatory correction)
            }

        Returns:
            control_output, error_integral, moral_stability, muhasaba_effectiveness
        """
        target = float(inputs.get("target_behavior", 1.0))
        actual_series = inputs.get("actual_behavior", [])
        kp = float(inputs.get("kp", 1.0))
        ki = float(inputs.get("ki", 0.1))
        kd = float(inputs.get("kd", 0.05))

        if not actual_series:
            # Default behavior series if none provided
            actual_series = [0.5]

        # Clamp target to [0, 1]
        target = max(0.0, min(1.0, target))

        # Run PID simulation
        pid_result = self._pid_simulate(target, actual_series, kp, ki, kd)

        # Lyapunov stability analysis
        lyapunov = self._lyapunov_stability(pid_result["errors"])

        # Moral stability index
        initial_error = abs(target - actual_series[0]) if actual_series else 0.0
        final_error = abs(target - actual_series[-1]) if actual_series else 0.0
        if initial_error > 1e-6:
            moral_stability = max(0.0, min(1.0, 1.0 - final_error / initial_error))
        else:
            moral_stability = 1.0

        # Muhasaba effectiveness: 1 - normalized RMS error
        muhasaba_effectiveness = max(0.0, min(1.0, 1.0 - pid_result["rms_error"]))

        # Final control output (last value)
        control_output = pid_result["control_outputs"][-1] if pid_result["control_outputs"] else 0.0

        # Islamic interpretation
        if moral_stability >= 0.9:
            muhasaba_grade = "ihsan (excellence — near-perfect self-correction)"
        elif moral_stability >= 0.7:
            muhasaba_grade = "tawbah nasuha (sincere repentance — effective correction)"
        elif moral_stability >= 0.4:
            muhasaba_grade = "muhasaba naqisah (partial accountability — improving)"
        else:
            muhasaba_grade = "ghafla (heedlessness — error accumulating)"

        result = {
            "control_output": round(control_output, 4),
            "error_integral": pid_result["integral"],
            "moral_stability": round(moral_stability, 4),
            "muhasaba_effectiveness": round(muhasaba_effectiveness, 4),
            "rms_error": pid_result["rms_error"],
            "final_error": round(final_error, 4),
            "initial_error": round(initial_error, 4),
            "pid_gains": {"kp": kp, "ki": ki, "kd": kd},
            "control_history": pid_result["control_outputs"],
            "error_history": pid_result["errors"],
            "lyapunov_analysis": lyapunov,
            "muhasaba_grade": muhasaba_grade,
            "steps_simulated": len(actual_series),
        }

        self._session_history.append(result)
        return result

    def verify(self) -> Dict:
        """Verify PID control model consistency."""
        checks = []

        # Check 1: model_id
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id == "QSM-123",
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: Islamic source
        checks.append({
            "check": "islamic_source_present",
            "passed": "Hasibu" in self.islamic_source or "hasibu" in self.islamic_source.lower(),
            "detail": "Core hadith attribution verified",
        })

        # Check 3: Perfect behavior yields zero error
        perfect_result = self.compute({
            "target_behavior": 0.8,
            "actual_behavior": [0.8, 0.8, 0.8, 0.8],
            "kp": 1.0, "ki": 0.1, "kd": 0.05,
        })
        checks.append({
            "check": "perfect_behavior_zero_error",
            "passed": perfect_result["rms_error"] < 1e-6,
            "detail": f"Perfect behavior RMS error={perfect_result['rms_error']}",
        })

        # Check 4: Converging behavior yields high moral stability
        converging = self.compute({
            "target_behavior": 1.0,
            "actual_behavior": [0.4, 0.6, 0.75, 0.85, 0.92, 0.96],
            "kp": 1.0, "ki": 0.1, "kd": 0.05,
        })
        checks.append({
            "check": "converging_behavior_high_stability",
            "passed": converging["moral_stability"] > 0.5,
            "detail": f"Converging series → moral_stability={converging['moral_stability']}",
        })

        # Check 5: Required output keys
        required_keys = {"control_output", "error_integral", "moral_stability", "muhasaba_effectiveness"}
        checks.append({
            "check": "required_output_keys",
            "passed": required_keys.issubset(perfect_result.keys()),
            "detail": f"Keys: {list(perfect_result.keys())}",
        })

        # Check 6: Lyapunov analysis returns stability flag
        checks.append({
            "check": "lyapunov_analysis_present",
            "passed": "stable" in perfect_result.get("lyapunov_analysis", {}),
            "detail": f"Lyapunov: {perfect_result.get('lyapunov_analysis', {})}",
        })

        all_passed = all(c["passed"] for c in checks)
        return {
            "valid": all_passed,
            "checks": checks,
            "model_id": self.model_id,
            "framework": self.framework,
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
