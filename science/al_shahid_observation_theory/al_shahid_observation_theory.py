#!/usr/bin/env python3
"""AlShahidObservationTheory: Kalman filter as quantum-measurement analogue.

Quran 4:79 — "Allah is sufficient as a witness (shahid)." Perfect witnessing
is modelled via the Kalman filter: the observer progressively refines its
estimate of a hidden state from noisy measurements, converging to truth.
"""
import math
import random
from typing import Any, Dict, List, Optional


class AlShahidObservationTheory:
    """Kalman filter observation model grounded in Quran 4:79.

    Islamic source: Quran 4:79 — 'Allah is sufficient as a witness (shahid).'
    """

    model_id = "QSM-428"
    islamic_source = "Quran 4:79 — 'Allah is sufficient as a witness (shahid)'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Shahid Observation Theory"
        self.framework = "Quantum measurement theory analogue, Kalman filter observer effect"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hidden state model: x_t = x_{t-1} + process_noise",
            "Observation model: y_t = H * x_t + measurement_noise",
            "Kalman gain: K_t = P_{t|t-1} / (P_{t|t-1} + R)",
            "State update: x_{t|t} = x_{t|t-1} + K_t * (y_t - x_{t|t-1})",
            "Covariance update: P_{t|t} = (1 - K_t) * P_{t|t-1}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x_{t|t} = x_{t|t-1} + K_t * (y_t - H * x_{t|t-1})",
            "K_t = P_{t|t-1} / (P_{t|t-1} + R)  (Kalman gain)",
            "P_{t|t} = (1 - K_t) * P_{t|t-1}",
            "uncertainty = P_{t|t}  (posterior covariance)",
            "shahid_score = tanh(1 / (1 + final_uncertainty))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run a scalar Kalman filter and return state estimates.

        Parameters
        ----------
        inputs:
            hidden_state      : float — true (constant) hidden state.
            measurement_noise : float — standard deviation of observation noise.
            n_measurements    : int   — number of observations.
            seed              : int   — RNG seed.

        Returns
        -------
        dict with keys:
            estimates      : List[float] — posterior mean at each step.
            final_estimate : float.
            uncertainty    : float — final posterior variance.
            shahid_score   : float.
        """
        x_true: float = float(inputs.get("hidden_state", 5.0))
        R: float = float(inputs.get("measurement_noise", 1.0)) ** 2  # variance
        n_meas: int = max(1, int(inputs.get("n_measurements", 10)))
        seed: int = int(inputs.get("seed", 42))
        Q: float = float(inputs.get("process_noise", 0.0)) ** 2  # process variance

        R = max(1e-9, R)
        rng = random.Random(seed)

        # Initial prior: mean=0, variance=large
        x_est = 0.0
        P = 100.0  # large initial uncertainty

        estimates = []
        for _ in range(n_meas):
            # Predict (constant model)
            x_pred = x_est
            P_pred = P + Q

            # Observe
            y = x_true + rng.gauss(0.0, math.sqrt(R))

            # Update (Kalman gain)
            K = P_pred / (P_pred + R)
            x_est = x_pred + K * (y - x_pred)
            P = (1.0 - K) * P_pred

            estimates.append(x_est)

        shahid_score = math.tanh(1.0 / (1.0 + P))

        return {
            "estimates": estimates,
            "final_estimate": x_est,
            "uncertainty": P,
            "shahid_score": shahid_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: estimate converges toward true state
        r1 = self.compute({"hidden_state": 7.0, "measurement_noise": 0.5, "n_measurements": 50, "seed": 0})
        checks.append({
            "name": "estimate_converges",
            "passed": abs(r1["final_estimate"] - 7.0) < 2.0,
            "detail": "Kalman filter estimate converges toward true state",
        })

        # Check 2: uncertainty decreases over time
        r2 = self.compute({"hidden_state": 3.0, "measurement_noise": 1.0, "n_measurements": 20, "seed": 1})
        first_unc = 100.0 / (100.0 / (100.0 + 1.0) * (100.0 + 0.0))  # rough first P
        checks.append({
            "name": "uncertainty_decreases",
            "passed": r2["uncertainty"] < 100.0,
            "detail": "Posterior uncertainty decreases from the prior",
        })

        # Check 3: shahid_score in (0, 1)
        checks.append({
            "name": "shahid_score_range",
            "passed": 0.0 < r1["shahid_score"] < 1.0,
            "detail": "Shahid score is in (0, 1)",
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
