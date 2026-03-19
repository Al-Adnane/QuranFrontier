#!/usr/bin/env python3
"""FitrahInnateLearningTopology: Fitrah as evolutionary attractor in fitness landscape.

Fitrah (innate nature) from Quran 30:30 is modelled as a global fitness maximum
in evolutionary dynamics. All allele frequencies converge to the fitrah attractor
under the replicator dynamics dq_i/dt = q_i * (w_i - w_bar), where w_bar is
mean fitness. Fitrah is the topology of maximal well-being.
"""
from typing import Any, Dict, List, Optional
import math


class FitrahInnateLearningTopology:
    """Evolutionary fitness landscape model of fitrah (innate nature).

    Islamic source: Quran 30:30 (Ar-Rum:30).
    """

    model_id = "QSM-547"
    islamic_source = "Quran 30:30 (Ar-Rum:30) — 'fitrat-Allah allati fatara al-nas alayha'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fitrah Innate Learning Topology"
        self.framework = (
            "Fitrah (innate nature) as evolutionary attractor state - fitness "
            "landscape with global minimum; replicator dynamics"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Replicator dynamics: dq_i/dt = q_i * (w_i - w_bar)",
            "Mean fitness: w_bar = sum_i q_i * w_i",
            "Fitrah attractor: q_fitrah = argmax_q w_bar(q)",
            "Fisher's fundamental theorem: dw_bar/dt = Var(w) >= 0",
            "Convergence: q(t) -> q_fitrah as t -> inf",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dq_i/dt = q_i*(w_i - w_bar); convergence to fitrah",
            "W(fitrah) = max fitness; mean fitness increases monotonically",
            "Distance to fitrah: d(q, q*) = KL(q* || q)",
            "Fitness gradient: nabla_q w_bar points toward fitrah",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate one step of replicator dynamics toward fitrah.

        Parameters
        ----------
        inputs:
            frequencies : List[float] — allele/trait frequencies (default [0.3, 0.4, 0.3]).
            fitnesses   : List[float] — fitness values (default [0.5, 1.0, 0.7]).
            dt          : float       — time step (default 0.1).

        Returns
        -------
        dict with keys:
            q_next         : updated frequencies after one step.
            mean_fitness   : w_bar before step.
            mean_fitness_next: w_bar after step.
            fitrah_index   : index of trait with maximum fitness.
            converging     : bool — mean fitness increased.
        """
        q = list(inputs.get("frequencies", [0.3, 0.4, 0.3]))
        w = list(inputs.get("fitnesses", [0.5, 1.0, 0.7]))
        dt = float(inputs.get("dt", 0.1))

        # Ensure equal lengths
        n = min(len(q), len(w))
        q = [float(x) for x in q[:n]]
        w = [float(x) for x in w[:n]]

        if n == 0:
            return {"q_next": [], "mean_fitness": 0.0, "mean_fitness_next": 0.0,
                    "fitrah_index": 0, "converging": True}

        # Normalise frequencies
        total_q = sum(q)
        if total_q > 0:
            q = [x / total_q for x in q]

        w_bar = sum(qi * wi for qi, wi in zip(q, w))

        # Replicator dynamics: dq_i/dt = q_i * (w_i - w_bar)
        dqdt = [qi * (wi - w_bar) for qi, wi in zip(q, w)]
        q_new = [max(0.0, qi + dt * dqi) for qi, dqi in zip(q, dqdt)]

        # Renormalise
        total_new = sum(q_new)
        if total_new > 0:
            q_new = [x / total_new for x in q_new]

        w_bar_new = sum(qi * wi for qi, wi in zip(q_new, w))
        fitrah_index = w.index(max(w))
        converging = w_bar_new >= w_bar - 1e-9

        return {
            "q_next": q_new,
            "mean_fitness": w_bar,
            "mean_fitness_next": w_bar_new,
            "fitrah_index": fitrah_index,
            "converging": converging,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"frequencies": [0.3, 0.4, 0.3], "fitnesses": [0.5, 1.0, 0.7], "dt": 0.1})

        checks.append({
            "name": "mean_fitness_nondecreasing",
            "passed": r["converging"],
            "detail": "Fisher fundamental theorem: mean fitness non-decreasing",
        })
        checks.append({
            "name": "frequencies_sum_to_one",
            "passed": abs(sum(r["q_next"]) - 1.0) < 1e-9,
            "detail": "Updated frequencies sum to 1",
        })
        checks.append({
            "name": "fitrah_is_max_fitness",
            "passed": r["fitrah_index"] == 1,  # index 1 has fitness 1.0 = max
            "detail": "Fitrah index corresponds to maximum fitness",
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
