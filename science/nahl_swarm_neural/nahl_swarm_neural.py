#!/usr/bin/env python3
"""NahlSwarmNeural: Nahl (bee) swarm intelligence as neural network analog.

An-Nahl 68-69 describes divine instruction to bees for building precise
hexagonal cells and producing honey. Bee swarm decision-making (nest site
selection) is modelled as a collective neural computation: each scout bee
votes for a site; quorum sensing (threshold theta = 0.5*N) triggers
commitment. Error rate scales as exp(-N*d^2/2) for discrimination distance d.
"""
import math
from typing import Any, Dict, List, Optional


class NahlSwarmNeural:
    """Swarm-neural model of Quranic bee collective intelligence.

    Islamic source: Quran An-Nahl:68-69 (divine instruction to bees as
    swarm intelligence with quorum decision threshold).
    """

    model_id = "QSM-680"
    islamic_source = "Quran An-Nahl:68-69 (nahl swarm intelligence via quorum sensing)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nahl Swarm Neural"
        self.framework = "Swarm intelligence, quorum sensing, collective decision, neural network analogy"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Quorum threshold: theta = 0.5 * N",
            "Collective decision: D = sign(sum_i vote_i - theta)",
            "Error rate: P_e = exp(-N * d^2 / 2)",
            "Signal-to-noise: SNR_swarm = N * d^2",
            "Quorum sensitivity: Q = (votes_for - theta) / theta",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "theta = 0.5 * N  (quorum threshold)",
            "D = sign(sum_votes - theta)",
            "P_e = exp(-N*d^2/2)",
            "quorum_margin = (votes_for - theta) / N",
            "swarm_confidence = 1 - P_e",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute swarm decision metrics.

        Parameters
        ----------
        inputs:
            n_bees         : int   — swarm size N.
            votes_for      : int   — number of bees voting for option A.
            discrimination : float — signal discrimination distance d.

        Returns
        -------
        dict with keys:
            quorum_threshold : theta = 0.5*N.
            decision         : 1 (A wins), -1 (B wins), 0 (tie).
            error_rate       : P_e = exp(-N*d^2/2).
            swarm_confidence : 1 - P_e.
            quorum_margin    : fractional margin above/below threshold.
        """
        N: int = max(int(inputs.get("n_bees", 100)), 2)
        votes: int = int(inputs.get("votes_for", 60))
        d: float = float(inputs.get("discrimination", 0.3))

        votes = max(0, min(votes, N))
        d = max(0.0, d)

        theta = 0.5 * N
        total = votes - (N - votes)
        decision = 1 if total > 0 else (-1 if total < 0 else 0)
        error_rate = math.exp(-N * d ** 2 / 2.0)
        swarm_confidence = 1.0 - error_rate
        quorum_margin = (votes - theta) / N

        return {
            "quorum_threshold": theta,
            "decision": decision,
            "error_rate": error_rate,
            "swarm_confidence": swarm_confidence,
            "quorum_margin": quorum_margin,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: majority -> decision = 1
        r = self.compute({"n_bees": 100, "votes_for": 70, "discrimination": 0.3})
        checks.append({
            "name": "majority_wins",
            "passed": r["decision"] == 1,
            "detail": "Majority vote yields positive decision",
        })

        # Check 2: larger N -> lower error rate
        r_small = self.compute({"n_bees": 10, "discrimination": 0.3})
        r_large = self.compute({"n_bees": 1000, "discrimination": 0.3})
        checks.append({
            "name": "larger_swarm_lower_error",
            "passed": r_large["error_rate"] < r_small["error_rate"],
            "detail": "Larger swarm reduces collective error rate",
        })

        # Check 3: confidence in [0,1]
        checks.append({
            "name": "confidence_range",
            "passed": 0.0 <= r["swarm_confidence"] <= 1.0,
            "detail": "Swarm confidence in [0,1]",
        })

        # Check 4: islamic source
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
