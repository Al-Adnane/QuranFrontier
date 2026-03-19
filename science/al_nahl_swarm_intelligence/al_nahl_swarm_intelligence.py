#!/usr/bin/env python3
"""AlNahlSwarmIntelligence: Particle Swarm Optimisation model of bee intelligence.

Quran 16:68-69 describes Allah inspiring bees to build structured hives and
produce honey through collective intelligence. This is modelled using Particle
Swarm Optimisation (PSO): a swarm of particles (bees) collectively searches
for the optimal position (the best flower/hive location) through cognitive
(personal best) and social (global best) attraction.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlNahlSwarmIntelligence:
    """Particle Swarm Optimisation for collective bee intelligence.

    Islamic source: Quran 16:68-69, Allah inspiring bees to build hives.
    """

    model_id = "QSM-316"
    islamic_source = "Quran 16:68-69, Allah inspiring bees to build hives"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Nahl Swarm Intelligence"
        self.framework = "Particle Swarm Optimisation (PSO), collective intelligence"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Particle state: (x_i, v_i) — position and velocity",
            "Personal best: p_i = argmin f(x_i^t) for t <= current",
            "Global best: g = argmin f(p_i) across all particles",
            "PSO velocity update: v_{i}^{t+1} = w*v_i^t + c1*r1*(p_i-x_i) + c2*r2*(g-x_i)",
            "Objective function: f(x) = (x-3)^2 (minimise at x=3)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v_{i}^{t+1} = w*v_i^t + c1*r1*(p_i - x_i) + c2*r2*(g - x_i)",
            "x_{i}^{t+1} = x_i^t + v_{i}^{t+1}",
            "f(x) = (x - 3)^2  (target: x=3)",
            "swarm_score = exp(-best_value)",
        ]

    def _objective(self, x: float) -> float:
        return (x - 3.0) ** 2

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run PSO optimisation.

        Parameters
        ----------
        inputs:
            n_particles  : int   — swarm size (default 20).
            n_iterations : int   — number of PSO iterations (default 50).
            bounds       : [float,float] — search space bounds (default [-10, 10]).
            seed         : int   — random seed (default 42).

        Returns
        -------
        dict with keys:
            best_position        : float — position of global best particle.
            best_value           : float — objective value at best position.
            convergence_iterations: int  — iteration when best < 1e-4 (or n_iterations).
            swarm_score          : float — normalised optimisation quality [0,1].
        """
        n_particles: int = max(2, int(inputs.get("n_particles", 20)))
        n_iterations: int = max(1, int(inputs.get("n_iterations", 50)))
        bounds = inputs.get("bounds", [-10.0, 10.0])
        lb: float = float(bounds[0])
        ub: float = float(bounds[1])
        seed: int = int(inputs.get("seed", 42))

        rng = random.Random(seed)

        # PSO hyperparameters
        w = 0.7   # inertia weight
        c1 = 1.5  # cognitive coefficient
        c2 = 1.5  # social coefficient

        # Initialise particles
        positions = [rng.uniform(lb, ub) for _ in range(n_particles)]
        velocities = [rng.uniform(-abs(ub - lb), abs(ub - lb)) for _ in range(n_particles)]
        personal_best = positions[:]
        personal_best_val = [self._objective(x) for x in personal_best]

        global_best = min(personal_best, key=self._objective)
        global_best_val = self._objective(global_best)

        convergence_iter = n_iterations

        for iteration in range(n_iterations):
            for i in range(n_particles):
                r1 = rng.random()
                r2 = rng.random()

                # Update velocity
                velocities[i] = (w * velocities[i]
                                 + c1 * r1 * (personal_best[i] - positions[i])
                                 + c2 * r2 * (global_best - positions[i]))

                # Update position
                positions[i] = positions[i] + velocities[i]

                # Clamp to bounds
                positions[i] = max(lb, min(ub, positions[i]))

                # Update personal best
                val = self._objective(positions[i])
                if val < personal_best_val[i]:
                    personal_best[i] = positions[i]
                    personal_best_val[i] = val

                # Update global best
                if val < global_best_val:
                    global_best = positions[i]
                    global_best_val = val

            if global_best_val < 1e-4 and convergence_iter == n_iterations:
                convergence_iter = iteration + 1

        swarm_score = math.exp(-global_best_val)

        return {
            "best_position": global_best,
            "best_value": global_best_val,
            "convergence_iterations": convergence_iter,
            "swarm_score": swarm_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"n_particles": 30, "n_iterations": 100, "bounds": [-10, 10], "seed": 0})

        checks.append({
            "name": "best_position_near_three",
            "passed": abs(r["best_position"] - 3.0) < 0.5,
            "detail": "PSO finds optimum near x=3 for f(x)=(x-3)^2",
        })
        checks.append({
            "name": "best_value_small",
            "passed": r["best_value"] < 1.0,
            "detail": "Best objective value is small after optimisation",
        })
        checks.append({
            "name": "swarm_score_range",
            "passed": 0.0 < r["swarm_score"] <= 1.0,
            "detail": "Swarm score is in (0,1]",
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
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
