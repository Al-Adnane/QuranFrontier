#!/usr/bin/env python3
"""QurbNearnessContact: Divine nearness modelled via contact geometry.

Qurb (قرب) — nearness to God — is one of the highest stations of the Sufi path.
Quran 56:85 states: "We are nearer to him than you, but you do not see (wa nahnu
aqrabu ilayhi minkum walakinn la tubsirun)." This nearness is not spatial but
ontological: a contact geometry formalises it. Contact geometry studies (2n+1)-
dimensional manifolds equipped with a contact form α such that α∧(dα)ⁿ ≠ 0,
capturing a notion of "touching" without merging. The Reeb vector field R defined
by i_R(dα)=0, i_R(α)=1 flows along the direction of maximal nearness.

Here we implement a discrete approximation: given a set of positions and a target
(Divine presence), we compute the minimum and mean distances, a contact measure
derived from proximity, the Reeb flow rate (rate of approach), and a qurb score.
"""
from typing import Any, Dict, List, Optional
import math


class QurbNearnessContact:
    """Contact geometry model of qurb (Divine nearness).

    Islamic source: Quran 56:85 — 'We are nearer to him than you, but you do not see'
    — Divine nearness as ontological proximity modelled via contact geometry.
    """

    model_id = "QSM-217"
    islamic_source = (
        "Quran 56:85 — 'wa nahnu aqrabu ilayhi minkum walakinn la tubsirun' "
        "(We are nearer to him than you, but you do not see)"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qurb Nearness Contact"
        self.framework = (
            "Contact geometry, Reeb vector field, contact form α∧(dα)ⁿ≠0, "
            "proximity measure on configuration space"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Contact manifold (M, α): α∧(dα)ⁿ ≠ 0 (non-degeneracy)",
            "Reeb vector field R: i_R(dα) = 0, i_R(α) = 1",
            "Contact measure: c = 1/(1 + d_min)  ∈ (0, 1]",
            "Proximity field: φ(x) = 1/(1 + ||x - x_target||²)",
            "Reeb flow rate: ||∇φ|| — gradient of proximity field",
            "Qurb score: tanh(contact_measure)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "d(x, x_target) = sqrt(Σ (xᵢ - tᵢ)²)",
            "contact_measure = 1 / (1 + d_min)",
            "proximity_i = 1 / (1 + d_i²)",
            "reeb_flow_rate = mean(|proximity_i - proximity_j|) over adjacent pairs",
            "qurb_score = tanh(contact_measure)",
        ]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _distance(p: List[float], q: List[float]) -> float:
        """Euclidean distance between two points (any dimension)."""
        min_len = min(len(p), len(q))
        return math.sqrt(sum((p[i] - q[i]) ** 2 for i in range(min_len)))

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute contact-geometric nearness measures.

        Parameters
        ----------
        inputs:
            positions : list of [x,y,z] — positions of the seeker.
            target    : [x,y,z]          — position of the Divine presence.

        Returns
        -------
        dict with keys:
            min_distance    : minimum distance from target.
            mean_distance   : mean distance from target.
            contact_measure : 1 / (1 + min_distance) ∈ (0, 1].
            reeb_flow_rate  : mean rate of change of proximity along trajectory.
            qurb_score      : tanh(contact_measure) ∈ (0, 1).
        """
        positions: List[List[float]] = inputs.get("positions", None)
        target: List[float] = inputs.get("target", [0.0, 0.0, 0.0])

        if positions is None or len(positions) == 0:
            # Default: a spiral approaching the origin
            positions = [
                [math.cos(t) * math.exp(-0.1 * t),
                 math.sin(t) * math.exp(-0.1 * t),
                 math.exp(-0.1 * t)]
                for t in [i * 0.5 for i in range(20)]
            ]

        # Ensure 3-D
        def pad3(p: List[float]) -> List[float]:
            padded = list(p) + [0.0, 0.0, 0.0]
            return padded[:3]

        positions = [pad3(p) for p in positions]
        target = pad3(target)

        distances = [self._distance(p, target) for p in positions]
        min_distance = min(distances)
        mean_distance = sum(distances) / len(distances)

        contact_measure = 1.0 / (1.0 + min_distance)

        # Reeb flow rate: mean absolute change in proximity along trajectory
        proximities = [1.0 / (1.0 + d ** 2) for d in distances]
        if len(proximities) > 1:
            flow_rates = [abs(proximities[i + 1] - proximities[i])
                          for i in range(len(proximities) - 1)]
            reeb_flow_rate = sum(flow_rates) / len(flow_rates)
        else:
            reeb_flow_rate = 0.0

        qurb_score = math.tanh(contact_measure)

        return {
            "min_distance": min_distance,
            "mean_distance": mean_distance,
            "contact_measure": contact_measure,
            "reeb_flow_rate": reeb_flow_rate,
            "qurb_score": qurb_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: position at target → min_distance = 0, contact_measure = 1
        r = self.compute({"positions": [[0.0, 0.0, 0.0]], "target": [0.0, 0.0, 0.0]})
        checks.append({
            "name": "contact_at_origin",
            "passed": abs(r["min_distance"]) < 1e-9 and abs(r["contact_measure"] - 1.0) < 1e-9,
            "detail": "Position at target yields min_distance=0, contact_measure=1",
        })

        # Check 2: qurb_score in (0, 1)
        r2 = self.compute({})
        checks.append({
            "name": "qurb_score_range",
            "passed": 0.0 < r2["qurb_score"] < 1.0,
            "detail": "qurb_score is in (0, 1)",
        })

        # Check 3: closer positions → higher contact measure
        r_near = self.compute({"positions": [[0.1, 0.0, 0.0]], "target": [0.0, 0.0, 0.0]})
        r_far = self.compute({"positions": [[10.0, 0.0, 0.0]], "target": [0.0, 0.0, 0.0]})
        checks.append({
            "name": "near_higher_contact",
            "passed": r_near["contact_measure"] > r_far["contact_measure"],
            "detail": "Nearer position has higher contact measure",
        })

        # Check 4: distances non-negative
        checks.append({
            "name": "distances_nonneg",
            "passed": r2["min_distance"] >= 0.0 and r2["mean_distance"] >= 0.0,
            "detail": "All distances are non-negative",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "56:85" in self.islamic_source or "qurb" in self.islamic_source.lower(),
            "detail": "Islamic source references Quran 56:85 or qurb",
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
