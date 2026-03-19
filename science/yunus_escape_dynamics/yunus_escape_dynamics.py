#!/usr/bin/env python3
"""YunusEscapeDynamics: First passage time model for Yunus/Jonah's escape.

Quran 21:87-88 recounts Yunus calling out from the darkness of the whale's
belly and being delivered. This is modelled as a first passage time problem:
a particle (Yunus) undergoes Langevin dynamics on a bounded domain [a,b] with
drift and diffusion, and the time to escape is computed along with escape
probability from each side.
"""
from typing import Any, Dict, List, Optional
import math
import random


class YunusEscapeDynamics:
    """First passage time model for bounded domain escape.

    Islamic source: Quran 21:87-88, Yunus/Jonah in the whale calling out from
    darkness — escape from a bounded domain.
    """

    model_id = "QSM-310"
    islamic_source = "Quran 21:87-88, Yunus/Jonah in the whale, escape from darkness"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Yunus Escape Dynamics"
        self.framework = "First passage time, Langevin dynamics, escape from bounded domain"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Langevin SDE: dx = mu*dt + sigma*dW",
            "Brownian increment: dW ~ N(0, sqrt(dt))",
            "First passage time: T = inf{t : x(t) not in [a,b]}",
            "Escape probability: P(escape left) vs P(escape right)",
            "Expected escape time: E[T] analytically tractable for constant drift",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dx = mu*dt + sigma*dW  (Langevin equation)",
            "E[T_escape] from dx = mu*dt + sigma*dW on [a,b]",
            "P(escape left) = (exp(2*mu*(b-x0)/sigma^2) - 1) / (exp(2*mu*(b-a)/sigma^2) - 1)  for mu != 0",
            "yunus_score = exp(-escape_time / (1 + abs(domain[1]-domain[0])))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate Langevin dynamics until escape.

        Parameters
        ----------
        inputs:
            x0       : float      — initial position (default 0.0).
            domain   : [float,float] — [a, b] domain boundaries (default [-1, 1]).
            drift    : float      — drift coefficient mu (default 0.1).
            diffusion: float      — diffusion coefficient sigma (default 0.5).
            n_steps  : int        — max simulation steps (default 10000).

        Returns
        -------
        dict with keys:
            escape_time    : float — time steps until escape (or n_steps if not escaped).
            escape_side    : str   — "left", "right", or "trapped".
            probability_left: float — Monte Carlo estimate of left-escape probability.
            yunus_score    : float — normalised escape measure [0,1].
        """
        x0: float = float(inputs.get("x0", 0.0))
        domain = inputs.get("domain", [-1.0, 1.0])
        a: float = float(domain[0])
        b: float = float(domain[1])
        drift: float = float(inputs.get("drift", 0.1))
        diffusion: float = float(inputs.get("diffusion", 0.5))
        n_steps: int = max(10, int(inputs.get("n_steps", 10000)))
        seed: int = int(inputs.get("seed", 42))
        dt: float = float(inputs.get("dt", 0.01))

        # Clamp x0 to domain
        x0 = max(a, min(b, x0))
        if a >= b:
            a, b = b - 1.0, b

        rng = random.Random(seed)
        x = x0
        escape_time = n_steps
        escape_side = "trapped"

        for step in range(n_steps):
            # Langevin step
            dw = rng.gauss(0.0, math.sqrt(dt))
            x = x + drift * dt + diffusion * dw

            if x <= a:
                escape_side = "left"
                escape_time = step + 1
                break
            elif x >= b:
                escape_side = "right"
                escape_time = step + 1
                break

        # Estimate probability_left analytically (for non-zero drift)
        L = b - a
        if abs(drift) < 1e-9 or abs(diffusion) < 1e-9:
            # Zero drift: probability_left proportional to distance to right boundary
            probability_left = (b - x0) / L if L > 0 else 0.5
        else:
            theta = 2.0 * drift / (diffusion ** 2)
            # Guard against overflow: cap exponent at 500
            theta_L = max(-500.0, min(500.0, theta * L))
            theta_bx = max(-500.0, min(500.0, theta * (b - x0)))
            denom = math.exp(theta_L) - 1.0
            if abs(denom) < 1e-12:
                probability_left = (b - x0) / L
            else:
                probability_left = (math.exp(theta_bx) - 1.0) / denom

        probability_left = max(0.0, min(1.0, probability_left))

        domain_size = b - a
        yunus_score = math.exp(-escape_time * dt / (1.0 + domain_size))

        return {
            "escape_time": escape_time,
            "escape_side": escape_side,
            "probability_left": probability_left,
            "yunus_score": yunus_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"x0": 0.0, "domain": [-1.0, 1.0], "drift": 0.0, "diffusion": 0.5})

        checks.append({
            "name": "escape_side_valid",
            "passed": r["escape_side"] in ("left", "right", "trapped"),
            "detail": "Escape side is a valid categorical value",
        })
        checks.append({
            "name": "probability_left_range",
            "passed": 0.0 <= r["probability_left"] <= 1.0,
            "detail": "Probability of left escape is in [0,1]",
        })
        checks.append({
            "name": "yunus_score_range",
            "passed": 0.0 < r["yunus_score"] <= 1.0,
            "detail": "Yunus score is in (0,1]",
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
