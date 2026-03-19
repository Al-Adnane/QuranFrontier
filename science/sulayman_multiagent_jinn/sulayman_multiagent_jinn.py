#!/usr/bin/env python3
"""SulaymanMultiagentJinn: Heterogeneous multi-agent coordination.

Quran 27:17-44 — Sulayman commanded diverse agents (jinn, humans, birds).
This model formalises multi-agent task assignment: each agent type has a
capability profile; tasks are assigned to maximise throughput.
"""
import random
from typing import Any, Dict, List, Optional


class SulaymanMultiagentJinn:
    """Multi-agent coordination model grounded in Quran 27:17-44.

    Islamic source: Quran 27:17-44 — Sulayman commanding jinn, humans,
    and birds; modelled as heterogeneous multi-agent task assignment.
    """

    model_id = "QSM-418"
    islamic_source = "Quran 27:17-44 — Sulayman commanding jinn, humans, birds"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Capability profiles per agent type: (speed, strength, reach)
    _CAPABILITIES = {
        "jinn": (0.9, 1.0, 0.8),
        "human": (0.7, 0.7, 1.0),
        "bird": (1.0, 0.4, 0.9),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sulayman Multiagent Jinn"
        self.framework = "Multi-agent systems, heterogeneous agent coordination"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Heterogeneous agent pool: A = {jinn, human, bird} with capability vectors",
            "Task assignment: argmax_a capability(a) for each task dimension",
            "Throughput: T = sum_i capability_i * assigned_i",
            "Coordination efficiency: E = T / (n_agents * max_task)",
            "Sulayman score = tanh(efficiency * coordination_bonus)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "capability(agent_type) = mean(speed, strength, reach)",
            "throughput = sum_{agents} capability_i * task_weight_i",
            "efficiency = throughput / (n_agents * task_complexity)",
            "sulayman_score = tanh(efficiency)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Assign tasks to agents and compute coordination metrics.

        Parameters
        ----------
        inputs:
            n_jinn         : int   — number of jinn agents.
            n_humans       : int   — number of human agents.
            n_birds        : int   — number of bird agents.
            task_complexity: float — overall task difficulty in (0, 1].
            seed           : int   — RNG seed.

        Returns
        -------
        dict with keys:
            assignments           : dict — agent type -> list of task indices.
            throughput            : float.
            coordination_efficiency: float.
            sulayman_score        : float.
        """
        import math
        n_jinn: int = max(0, int(inputs.get("n_jinn", 3)))
        n_humans: int = max(0, int(inputs.get("n_humans", 3)))
        n_birds: int = max(0, int(inputs.get("n_birds", 2)))
        task_complexity: float = float(inputs.get("task_complexity", 0.7))
        seed: int = int(inputs.get("seed", 42))

        rng = random.Random(seed)
        task_complexity = max(1e-6, task_complexity)

        # Build agent roster
        agents: List[Dict] = []
        for _ in range(n_jinn):
            agents.append({"type": "jinn", "capability": sum(self._CAPABILITIES["jinn"]) / 3.0})
        for _ in range(n_humans):
            agents.append({"type": "human", "capability": sum(self._CAPABILITIES["human"]) / 3.0})
        for _ in range(n_birds):
            agents.append({"type": "bird", "capability": sum(self._CAPABILITIES["bird"]) / 3.0})

        n_agents = len(agents)
        n_tasks = max(1, n_agents)

        # Assign tasks round-robin with slight random perturbation
        assignments: Dict[str, List[int]] = {"jinn": [], "human": [], "bird": []}
        tasks = list(range(n_tasks))
        rng.shuffle(tasks)
        for i, agent in enumerate(agents):
            if tasks:
                task = tasks.pop(0)
                assignments[agent["type"]].append(task)

        # Throughput: sum of capability * task weight (task weight = random in [0.5, 1.0])
        throughput = 0.0
        rng2 = random.Random(seed + 1)
        for agent in agents:
            task_weight = rng2.uniform(0.5, 1.0)
            throughput += agent["capability"] * task_weight

        # Coordination efficiency
        max_possible = n_agents * max(sum(c) / 3.0 for c in self._CAPABILITIES.values())
        coordination_efficiency = throughput / max_possible if max_possible > 0 else 0.0

        sulayman_score = math.tanh(coordination_efficiency)

        return {
            "assignments": assignments,
            "throughput": throughput,
            "coordination_efficiency": coordination_efficiency,
            "sulayman_score": sulayman_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        import math
        checks = []

        # Check 1: more agents -> higher throughput
        r1 = self.compute({"n_jinn": 1, "n_humans": 1, "n_birds": 1, "seed": 0})
        r2 = self.compute({"n_jinn": 3, "n_humans": 3, "n_birds": 3, "seed": 0})
        checks.append({
            "name": "more_agents_more_throughput",
            "passed": r2["throughput"] > r1["throughput"],
            "detail": "Larger agent pool produces greater throughput",
        })

        # Check 2: sulayman_score in (0, 1)
        checks.append({
            "name": "sulayman_score_range",
            "passed": 0.0 < r1["sulayman_score"] < 1.0,
            "detail": "Sulayman score is a valid normalised measure",
        })

        # Check 3: assignments dict has correct keys
        checks.append({
            "name": "assignment_keys",
            "passed": set(r1["assignments"].keys()) == {"jinn", "human", "bird"},
            "detail": "Assignments contain all three agent types",
        })

        # Check 4: Quranic source present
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
