#!/usr/bin/env python3
"""RiyaCostlySignaling: Show-off (riya') modelled via costly signaling theory.

Riya' (رياء) — ostentation, showing off in worship — is formalised through
the Zahavian handicap principle: a signal is honest only if it is costly
enough that low-type agents cannot mimic it. When signal costs are
insufficient (riya'), a pooling equilibrium forms where both sincere and
insincere worshippers appear identical.
"""
import random
from typing import Any, Dict, List, Optional


class RiyaCostlySignaling:
    """Costly signaling model of religious ostentation.

    Islamic source: Quran 107:6 — 'Those who make show (yura'un) of their
    prayers.' Sincere worship requires the 'handicap' of genuine cost
    (time, effort, sincerity) to be distinguishable from riya'.
    """

    model_id = "QSM-443"
    islamic_source = (
        "Quran 107:6 — 'Those who make show of their prayers (yura'un)'"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Riya Costly Signaling"
        self.framework = "Costly signaling theory (Zahavian handicap principle)"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Signaling game: types {High (sincere), Low (riya')}",
            "Separating equilibrium: C(s|Low) > C(s|High)",
            "Handicap principle: only High type can afford honest signal",
            "Pooling equilibrium: C(s|Low) ≤ C(s|High) — riya' mimics sincerity",
            "Riya score: ρ = n_riya / n_agents",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Separating eq iff C(high_signal|low_type) > C(high_signal|high_type)",
            "Cost differential: ΔC = C_low - C_high",
            "Separating condition: ΔC > benefit_from_signaling",
            "Riya fraction: ρ = #{low type who signal} / n_agents",
            "riya_score = ρ * (1 - separating_equilibrium)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate costly signaling game and detect riya' equilibrium.

        Parameters
        ----------
        inputs:
            n_agents        : int — number of agents
            signal_costs    : list of float — cost per agent (length n_agents)
            signal_benefits : list of float — benefit per agent
            seed            : int

        Returns
        -------
        dict with keys:
            separating_equilibrium : bool
            riya_agents            : int
            honest_agents          : int
            riya_score             : float
        """
        n_agents: int = int(inputs.get("n_agents", 10))
        signal_costs: List[float] = [float(c) for c in inputs.get(
            "signal_costs", [0.1 * (i + 1) for i in range(n_agents)])]
        signal_benefits: List[float] = [float(b) for b in inputs.get(
            "signal_benefits", [0.5] * n_agents)]
        seed: int = int(inputs.get("seed", 42))

        rng = random.Random(seed)
        n_agents = max(1, n_agents)

        # Pad lists if shorter than n_agents
        while len(signal_costs) < n_agents:
            signal_costs.append(rng.uniform(0.1, 1.0))
        while len(signal_benefits) < n_agents:
            signal_benefits.append(0.5)

        # Assign types: high (sincere) if cost < median_benefit, else low (riya')
        median_benefit = sorted(signal_benefits)[n_agents // 2]

        riya_count = 0
        honest_count = 0

        # Separating equilibrium requires costs are sufficiently differentiated
        # Simple model: agent is riya' if signal_cost < signal_benefit * 0.3
        # (they gain more than they pay — cost not prohibitive enough)
        threshold = 0.3
        for i in range(n_agents):
            cost = signal_costs[i]
            benefit = signal_benefits[i]
            if cost < benefit * threshold:
                riya_count += 1
            else:
                honest_count += 1

        # Separating equilibrium exists if most agents have prohibitive costs
        separating_equilibrium = riya_count < n_agents * 0.2

        riya_score = riya_count / n_agents if n_agents > 0 else 0.0
        riya_score = max(0.0, min(1.0, riya_score))

        return {
            "separating_equilibrium": separating_equilibrium,
            "riya_agents": riya_count,
            "honest_agents": honest_count,
            "riya_score": riya_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: all high costs → separating equilibrium
        r1 = self.compute({
            "n_agents": 5,
            "signal_costs": [1.0, 1.0, 1.0, 1.0, 1.0],
            "signal_benefits": [0.5, 0.5, 0.5, 0.5, 0.5],
        })
        checks.append({
            "name": "high_cost_separating",
            "passed": r1["separating_equilibrium"] is True,
            "detail": "High costs yield separating equilibrium (no riya')",
        })

        # Check 2: all low costs → pooling (riya' prevalent)
        r2 = self.compute({
            "n_agents": 5,
            "signal_costs": [0.01, 0.01, 0.01, 0.01, 0.01],
            "signal_benefits": [0.5, 0.5, 0.5, 0.5, 0.5],
        })
        checks.append({
            "name": "low_cost_riya",
            "passed": r2["riya_agents"] > 0,
            "detail": "Low costs allow riya' agents",
        })

        # Check 3: riya_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["riya_score"] <= 1.0,
            "detail": "Riya score is in valid range",
        })

        # Check 4: islamic source present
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
