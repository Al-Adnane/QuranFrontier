#!/usr/bin/env python3
"""JidalDisputationGameDynamics: Quranic disputation as evolutionary game with truth/sophistry.

Jidal (disputation/argumentation) is modelled via replicator dynamics in
evolutionary game theory. Two strategies compete: truth-seeking (haqq) and
sophistry (batil). The evolutionarily stable strategy (ESS) is determined
by relative fitness; truth-seeking dominates when its payoff exceeds the mean.
"""
from typing import Any, Dict, List, Optional
import math


class JidalDisputationGameDynamics:
    """Evolutionary game dynamics model of jidal (disputation).

    Islamic sources: Quran 2:197 (Al-Baqarah:197); 18:54 (Al-Kahf:54).
    """

    model_id = "QSM-542"
    islamic_source = "Quran 2:197 (Al-Baqarah:197); 18:54 (Al-Kahf:54)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Jidal Disputation Game Dynamics"
        self.framework = (
            "Quranic disputation as evolutionary game with truth-seeking vs "
            "sophistry strategies; replicator dynamics"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Replicator equation: dx/dt = x*(f_truth - f_avg)",
            "Mean fitness: f_avg = x*f_truth + (1-x)*f_sophistry",
            "ESS condition: x* where f_truth(x*) = f_sophistry(x*)",
            "Payoff matrix: A = [[a,b],[c,d]] for truth/sophistry interaction",
            "Nash equilibrium: x* = (d-c)/((a-b)+(d-c)) for mixed ESS",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dx/dt = x*(f_truth - f_avg); ESS at x* where f_truth = f_sophistry",
            "f_truth = a*x + b*(1-x); f_sophistry = c*x + d*(1-x)",
            "f_avg = x*f_truth + (1-x)*f_sophistry",
            "Stability: d(dx/dt)/dx < 0 at ESS",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute one replicator dynamics step.

        Parameters
        ----------
        inputs:
            x          : float — fraction using truth-seeking strategy (default 0.5).
            a          : float — truth vs truth payoff (default 3.0).
            b          : float — truth vs sophistry payoff (default 1.0).
            c          : float — sophistry vs truth payoff (default 2.0).
            d          : float — sophistry vs sophistry payoff (default 0.0).
            dt         : float — time step (default 0.1).

        Returns
        -------
        dict with keys:
            x_next         : updated fraction of truth-seekers.
            f_truth        : fitness of truth-seeking strategy.
            f_sophistry    : fitness of sophistry strategy.
            f_avg          : mean population fitness.
            dxdt           : rate of change of truth-seeking fraction.
            truth_dominates: bool — f_truth > f_avg.
        """
        x = float(inputs.get("x", 0.5))
        a = float(inputs.get("a", 3.0))
        b = float(inputs.get("b", 1.0))
        c = float(inputs.get("c", 2.0))
        d = float(inputs.get("d", 0.0))
        dt = float(inputs.get("dt", 0.1))

        x = max(0.0, min(1.0, x))

        f_truth = a * x + b * (1.0 - x)
        f_sophistry = c * x + d * (1.0 - x)
        f_avg = x * f_truth + (1.0 - x) * f_sophistry

        dxdt = x * (f_truth - f_avg)
        x_next = max(0.0, min(1.0, x + dt * dxdt))

        return {
            "x_next": x_next,
            "f_truth": f_truth,
            "f_sophistry": f_sophistry,
            "f_avg": f_avg,
            "dxdt": dxdt,
            "truth_dominates": f_truth > f_avg,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # With dominant truth payoffs, truth-seeking should increase
        r_truth = self.compute({"x": 0.5, "a": 4.0, "b": 2.0, "c": 1.0, "d": 0.0})
        # At x=0: pure sophistry, no replication
        r_zero = self.compute({"x": 0.0})
        # At x=1: pure truth
        r_one = self.compute({"x": 1.0})

        checks.append({
            "name": "truth_dominant_increases",
            "passed": r_truth["truth_dominates"],
            "detail": "Truth-seeking strategy grows when fitness > average",
        })
        checks.append({
            "name": "boundary_stable_zero",
            "passed": abs(r_zero["dxdt"]) < 1e-9,
            "detail": "x=0: no truth-seekers, no replication",
        })
        checks.append({
            "name": "x_next_in_range",
            "passed": 0.0 <= r_truth["x_next"] <= 1.0,
            "detail": "Population fraction stays in [0,1]",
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
