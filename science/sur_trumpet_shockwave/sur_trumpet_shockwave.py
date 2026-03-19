#!/usr/bin/env python3
"""SurTrumpetShockwave: Burgers equation nonlinear wave propagation.

The Arabic word sur (صور) refers to a trumpet or horn. Quran 39:68 describes
the blowing of the trumpet (nafkh fi al-sur) that will cause all in the
heavens and earth to fall. This module models the physics of a powerful
shockwave using Burgers' equation — the canonical nonlinear partial
differential equation describing wave steepening, shock formation, and
viscous dissipation. As a wave grows in amplitude it steepens into a shock,
analogous to the overwhelming, instantaneous nature of the trumpet's blow.
"""
from typing import Any, Dict, List, Optional
import math


class SurTrumpetShockwave:
    """Nonlinear shockwave model grounded in Quranic eschatological revelation.

    Islamic source: Quran 39:68 — "And the trumpet will be blown, and whoever
    is in the heavens and whoever is on the earth will fall dead."
    Models shock formation via Burgers' equation with finite-difference
    approximation and viscous dissipation.
    """

    model_id = "QSM-234"
    islamic_source = (
        "Quran 39:68 — 'And the trumpet will be blown, and whoever is in the "
        "heavens and whoever is on the earth will fall dead'"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sur Trumpet Shockwave"
        self.framework = (
            "Burgers equation, nonlinear wave propagation, "
            "shock formation, viscous dissipation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Burgers equation: ∂u/∂t + u·∂u/∂x = ν·∂²u/∂x²",
            "Shock formation time: t_shock = 1 / max|∂u/∂x|",
            "Method of characteristics: x = x₀ + u(x₀)·t",
            "Rankine-Hugoniot condition: shock speed = (u₁ + u₂)/2",
            "Energy dissipation: E_diss = ν·∫(∂u/∂x)² dx",
            "Sur score: tanh(shock_strength)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "∂u/∂t + u·∂u/∂x = ν·∂²u/∂x²",
            "t_shock = 1 / max|du/dx| (initial gradient)",
            "shock_position = x[argmax(|u|)]",
            "shock_strength = max(u) - min(u)",
            "energy_dissipated = ν · Σ(∂u/∂x)² · Δx",
            "sur_score = tanh(shock_strength)",
        ]

    def _initial_wave(self, x_values: List[float], amplitude: float) -> List[float]:
        """Generate a sinusoidal initial condition u(x, 0) = A·sin(x)."""
        return [amplitude * math.sin(x) for x in x_values]

    def _finite_diff_step(
        self,
        u: List[float],
        dx: float,
        dt: float,
        nu: float,
    ) -> List[float]:
        """Advance one time step using upwind + central-difference scheme.

        Uses upwind differencing for advection (∂u/∂x) and central
        differences for diffusion (∂²u/∂x²). Periodic boundary conditions.
        """
        n = len(u)
        u_new = [0.0] * n

        for i in range(n):
            im1 = (i - 1) % n
            ip1 = (i + 1) % n

            # Upwind advection: if u[i] >= 0, use backward difference
            if u[i] >= 0:
                advection = u[i] * (u[i] - u[im1]) / dx
            else:
                advection = u[i] * (u[ip1] - u[i]) / dx

            # Central difference for diffusion
            diffusion = nu * (u[ip1] - 2.0 * u[i] + u[im1]) / (dx ** 2)

            u_new[i] = u[i] + dt * (-advection + diffusion)

        return u_new

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Burgers equation wave evolution and shock properties.

        Parameters
        ----------
        inputs:
            initial_amplitude: float — wave amplitude (default 1.0)
            viscosity        : float — kinematic viscosity ν (default 0.01)
            x_values         : list  — spatial grid points (default 64-point grid [0, 2π])
            time             : float — simulation time (default 1.0)

        Returns
        -------
        dict with keys:
            wave_profile     : list of u values at final time
            shock_position   : x-coordinate of maximum |u|
            shock_strength   : max(u) - min(u)
            energy_dissipated: ν · Σ(∂u/∂x)² · Δx
            sur_score        : tanh(shock_strength)
        """
        amplitude: float = float(inputs.get("initial_amplitude", 1.0))
        nu: float = float(inputs.get("viscosity", 0.01))
        x_values: list = inputs.get("x_values", None)
        t_end: float = float(inputs.get("time", 1.0))

        if nu < 0:
            nu = 0.01
        if t_end < 0:
            t_end = 0.0

        # Default: 64-point grid over [0, 2π]
        if x_values is None or len(x_values) == 0:
            n_points = 64
            x_values = [2.0 * math.pi * i / n_points for i in range(n_points)]

        x = list(x_values)
        n = len(x)

        if n < 2:
            # Degenerate case
            return {
                "wave_profile": [0.0],
                "shock_position": x[0] if x else 0.0,
                "shock_strength": 0.0,
                "energy_dissipated": 0.0,
                "sur_score": 0.0,
            }

        dx = (x[-1] - x[0]) / (n - 1) if n > 1 else 1.0
        if dx <= 0:
            dx = 1.0

        # CFL-stable time step
        max_u_init = max(abs(amplitude), 1e-10)
        dt_cfl = 0.4 * dx / max_u_init
        dt_diff = 0.4 * (dx ** 2) / (2.0 * nu + 1e-30)
        dt = min(dt_cfl, dt_diff, t_end / max(1, int(t_end / (dt_cfl + 1e-30)) + 1))
        dt = max(dt, 1e-10)

        # Initial condition
        u = self._initial_wave(x, amplitude)

        # Time integration
        current_time = 0.0
        n_steps = 0
        max_steps = 100000
        while current_time < t_end and n_steps < max_steps:
            remaining = t_end - current_time
            step = min(dt, remaining)
            u = self._finite_diff_step(u, dx, step, nu)
            current_time += step
            n_steps += 1

        # Compute shock diagnostics
        max_u = max(u)
        min_u = min(u)
        shock_strength = max_u - min_u

        abs_u = [abs(ui) for ui in u]
        max_abs_idx = abs_u.index(max(abs_u))
        shock_position = x[max_abs_idx]

        # Energy dissipation: ν · Σ(∂u/∂x)² · Δx
        energy_dissipated = 0.0
        for i in range(n):
            ip1 = (i + 1) % n
            dudx = (u[ip1] - u[i]) / dx
            energy_dissipated += nu * (dudx ** 2) * dx

        sur_score = math.tanh(shock_strength)

        return {
            "wave_profile": u,
            "shock_position": shock_position,
            "shock_strength": shock_strength,
            "energy_dissipated": energy_dissipated,
            "sur_score": sur_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for the shockwave model."""
        checks = []

        # Check 1: default compute returns dict with expected keys
        r = self.compute({})
        expected_keys = {"wave_profile", "shock_position", "shock_strength",
                         "energy_dissipated", "sur_score"}
        checks.append({
            "name": "output_keys_present",
            "passed": expected_keys.issubset(set(r.keys())),
            "detail": "All required output keys are present",
        })

        # Check 2: wave_profile is a list
        checks.append({
            "name": "wave_profile_is_list",
            "passed": isinstance(r["wave_profile"], list),
            "detail": "Wave profile is a list of floats",
        })

        # Check 3: shock_strength >= 0
        checks.append({
            "name": "shock_strength_nonneg",
            "passed": r["shock_strength"] >= 0.0,
            "detail": "Shock strength is non-negative",
        })

        # Check 4: larger amplitude → larger shock_strength
        r_small = self.compute({"initial_amplitude": 0.5, "time": 0.5})
        r_large = self.compute({"initial_amplitude": 2.0, "time": 0.5})
        checks.append({
            "name": "amplitude_affects_shock",
            "passed": r_large["shock_strength"] >= r_small["shock_strength"],
            "detail": "Larger initial amplitude produces stronger shock",
        })

        # Check 5: sur_score in [0, 1)
        checks.append({
            "name": "sur_score_range",
            "passed": 0.0 <= r["sur_score"] < 1.0,
            "detail": "Sur score is in valid range [0, 1)",
        })

        # Check 6: energy_dissipated >= 0
        checks.append({
            "name": "energy_dissipated_nonneg",
            "passed": r["energy_dissipated"] >= 0.0,
            "detail": "Energy dissipated is non-negative",
        })

        # Check 7: Islamic source present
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
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
