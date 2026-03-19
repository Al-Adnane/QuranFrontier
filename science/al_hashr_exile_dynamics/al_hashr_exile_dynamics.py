#!/usr/bin/env python3
"""AlHashrExileDynamics: Evacuation dynamics from Surah Al-Hashr.

Quran 59:2 describes the exile of Banu Nadir from Medina — a forced mass
evacuation. This module models agent-based evacuation flow on a simple grid,
computing evacuation time, throughput, and congestion factor.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlHashrExileDynamics:
    """Evacuation dynamics model grounded in Surah Al-Hashr.

    Islamic source: Quran 59:2 — exile of Banu Nadir from Medina.
    """

    model_id = "QSM-359"
    islamic_source = "Quran 59:2 — exile of Banu Nadir, forced evacuation from Medina"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Hashr Exile Dynamics"
        self.framework = "Evacuation dynamics, agent-based exit flow"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Grid of agents: positions (x, y) on [0, sqrt(area)] x [0, sqrt(area)]",
            "Exit positions: distributed evenly on boundary",
            "Agent movement: each step move to adjacent cell closer to nearest exit",
            "Flow rate per exit: base_flow = 1 agent/step without congestion",
            "Congestion factor: C = N_near_exit / capacity",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "T_evac = N / (exits * flow_rate_per_exit)",
            "throughput = N_evacuated / T_evac",
            "congestion_factor = max_occupancy_near_exit / (exits * 2)",
            "hashr_score = tanh(throughput / (N / exits))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate evacuation dynamics.

        Parameters
        ----------
        inputs:
            n_agents: int — number of agents (default 50).
            exits: int — number of exits (default 2).
            area_m2: float — area in m^2 (default 100.0).
            n_steps: int — max simulation steps (default 100).
            seed: int — random seed (default 42).

        Returns
        -------
        dict with keys: evacuation_time, throughput, congestion_factor, hashr_score
        """
        n_agents: int = int(inputs.get("n_agents", 50))
        n_exits: int = max(1, int(inputs.get("exits", 2)))
        area_m2: float = float(inputs.get("area_m2", 100.0))
        n_steps: int = int(inputs.get("n_steps", 100))
        seed: int = int(inputs.get("seed", 42))

        rng = random.Random(seed)
        side = math.sqrt(area_m2)

        # Place exits evenly on the boundary (bottom edge)
        exit_positions = [(side * (i + 1) / (n_exits + 1), 0.0) for i in range(n_exits)]

        # Place agents randomly in the area
        agent_positions = [(rng.uniform(0, side), rng.uniform(0, side)) for _ in range(n_agents)]

        evacuated = 0
        max_near_exit = 0
        evacuation_time = n_steps

        for step in range(n_steps):
            if not agent_positions:
                evacuation_time = step
                break

            new_positions = []
            near_exit_count = 0
            for pos in agent_positions:
                # Find nearest exit
                nearest_exit = min(exit_positions, key=lambda e: (e[0] - pos[0])**2 + (e[1] - pos[1])**2)
                dist = math.sqrt((nearest_exit[0] - pos[0])**2 + (nearest_exit[1] - pos[1])**2)

                if dist < 1.0:
                    evacuated += 1
                    near_exit_count += 1
                else:
                    # Move toward nearest exit by 1 unit
                    dx = nearest_exit[0] - pos[0]
                    dy = nearest_exit[1] - pos[1]
                    scale = 1.0 / dist
                    new_pos = (pos[0] + dx * scale, pos[1] + dy * scale)
                    new_positions.append(new_pos)
                    if dist < 3.0:
                        near_exit_count += 1

            max_near_exit = max(max_near_exit, near_exit_count)
            agent_positions = new_positions

        if not agent_positions:
            evacuation_time = evacuation_time if evacuation_time < n_steps else n_steps

        throughput = evacuated / max(evacuation_time, 1)
        congestion_factor = max_near_exit / (n_exits * 2 + 1e-9)
        hashr_score = math.tanh(throughput / (n_agents / n_exits + 1e-9))

        return {
            "evacuation_time": evacuation_time,
            "throughput": throughput,
            "congestion_factor": congestion_factor,
            "hashr_score": hashr_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        result = self.compute({"n_agents": 20, "exits": 2, "area_m2": 100.0, "n_steps": 200, "seed": 0})
        checks.append({
            "name": "evacuation_time_positive",
            "passed": result["evacuation_time"] > 0,
            "detail": "Evacuation time must be positive",
        })
        checks.append({
            "name": "throughput_positive",
            "passed": result["throughput"] >= 0,
            "detail": "Throughput must be non-negative",
        })
        checks.append({
            "name": "hashr_score_range",
            "passed": 0.0 <= result["hashr_score"] <= 1.0,
            "detail": "Hashr score is in valid range",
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
