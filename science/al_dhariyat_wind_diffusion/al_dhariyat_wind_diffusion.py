#!/usr/bin/env python3
"""AlDhariyatWindDiffusion: Turbulent diffusion inspired by Surah Al-Dhariyat.

Surah Al-Dhariyat (51:1-4) opens with a series of oaths: 'By the winds that
scatter (dhariyat), and those carrying [clouds], and those running with ease,
and those distributing [commands].' This module models wind-driven particle
dispersion as a Lagrangian random walk, capturing turbulent diffusion where
mean-squared displacement grows linearly in time: ⟨x²⟩ = 2D*t.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlDhariyatWindDiffusion:
    """Lagrangian turbulent diffusion via random walk particle tracking.

    Islamic source: Quran 51:1-4, 'By the winds that scatter, and those
    carrying clouds'.
    """

    model_id = "QSM-351"
    islamic_source = "Quran 51:1-4 ('By the winds that scatter, and those carrying clouds')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Dhariyat Wind Diffusion"
        self.framework = "Turbulent diffusion, Lagrangian particle tracking"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Random walk: x_{t+1} = x_t + N(0, √(2D·dt))",
            "Mean squared displacement: ⟨x²⟩ = 2D·t",
            "Diffusion coefficient: D measured from MSD",
            "Ensemble average: ⟨x⟩ → 0 by symmetry",
            "Dhariyat score: tanh(D_measured / (D_input + 1e-9))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "⟨x²⟩ = 2D*t",
            "x_{t+1} = x_t + sqrt(2*D*dt) * Z, Z ~ N(0,1)",
            "D_measured = ⟨x_final²⟩ / (2 * n_steps * dt)",
            "rms_displacement = sqrt(mean(x_final²))",
            "dhariyat_score = tanh(rms_displacement / sqrt(2*D*n_steps))",
        ]

    @staticmethod
    def _box_muller(rng: random.Random) -> float:
        """Box-Muller transform for N(0,1) sample."""
        u1 = rng.random() + 1e-15
        u2 = rng.random()
        return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate turbulent diffusion via Lagrangian random walk.

        Parameters
        ----------
        inputs:
            n_particles  : int   — number of independent particles.
            diffusivity  : float — diffusion coefficient D (m²/s).
            n_steps      : int   — number of time steps.
            seed         : int   — random seed.

        Returns
        -------
        dict with keys: mean_displacement, rms_displacement,
                        diffusion_coeff_measured, dhariyat_score.
        """
        n_particles: int = int(inputs.get("n_particles", 100))
        D: float = float(inputs.get("diffusivity", 1.0))
        n_steps: int = int(inputs.get("n_steps", 100))
        seed: int = int(inputs.get("seed", 42))

        n_particles = max(1, n_particles)
        D = max(0.0, D)
        n_steps = max(1, n_steps)
        dt = 1.0  # time step = 1 s

        rng = random.Random(seed)
        step_std = math.sqrt(2.0 * D * dt)

        final_positions = []
        for _ in range(n_particles):
            x = 0.0
            for _ in range(n_steps):
                x += step_std * self._box_muller(rng)
            final_positions.append(x)

        mean_disp = sum(final_positions) / n_particles
        mean_sq = sum(p ** 2 for p in final_positions) / n_particles
        rms_disp = math.sqrt(mean_sq)

        # Measured diffusion coefficient from MSD
        t_total = n_steps * dt
        D_measured = mean_sq / (2.0 * t_total + 1e-9)

        # Theoretical RMS
        rms_theory = math.sqrt(2.0 * D * t_total)
        dhariyat_score = math.tanh(rms_disp / (rms_theory + 1e-9))

        return {
            "mean_displacement": mean_disp,
            "rms_displacement": rms_disp,
            "diffusion_coeff_measured": D_measured,
            "dhariyat_score": dhariyat_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_particles": 500, "diffusivity": 1.0, "n_steps": 200, "seed": 0})
        checks.append({
            "name": "mean_near_zero",
            "passed": abs(r["mean_displacement"]) < 2.0,
            "detail": "Mean displacement is near zero (random walk symmetry)",
        })
        checks.append({
            "name": "rms_positive",
            "passed": r["rms_displacement"] > 0,
            "detail": "RMS displacement is positive",
        })
        checks.append({
            "name": "diffusion_coeff_positive",
            "passed": r["diffusion_coeff_measured"] > 0,
            "detail": "Measured diffusion coefficient is positive",
        })
        checks.append({
            "name": "dhariyat_score_range",
            "passed": 0.0 <= r["dhariyat_score"] <= 1.5,
            "detail": "Dhariyat score is bounded",
        })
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
