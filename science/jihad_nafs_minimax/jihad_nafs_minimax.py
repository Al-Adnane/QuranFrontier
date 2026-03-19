#!/usr/bin/env python3
"""JihadNafsMinimax: Inner struggle modelled as an adversarial minimax game.

Jihad al-nafs (جهاد النفس) — the greater jihad — is the internal struggle
of the soul (nafs) against its lower impulses. This module formalises that
struggle as a zero-sum game between the virtuous self (Virtue) and the
ego (Nafs/Ego). Minimax optimisation characterises the soul's rational
strategy for maximising spiritual gain against an adversarial ego.
"""
from typing import Any, Dict, List, Optional


class JihadNafsMinimax:
    """Minimax adversarial game model of the inner jihad.

    Islamic source: Hadith — 'The greatest jihad is the jihad against one's own
    nafs' (Al-Bayhaqi); Quran 29:69 — 'Those who strive in Our cause, We will
    guide them to Our ways.'
    """

    model_id = "QSM-260"
    islamic_source = "Hadith — 'The greatest jihad is the jihad against one's own nafs' (Al-Bayhaqi); Quran 29:69"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Jihad Nafs Minimax"
        self.framework = "Minimax theorem, zero-sum adversarial game, Nash equilibrium, saddle point"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Zero-sum game G = (Virtue, Ego, V) with payoff matrix V[i][j]",
            "Payoff matrix V[i][j]: virtue row i vs ego column j",
            "Minimax: max_v min_e V(v,e) — virtue's best guaranteed payoff",
            "Maximin: min_e max_v V(v,e) — ego's best constrained outcome",
            "Saddle point (i*,j*): V[i*][j*] = minimax = maximin value",
            "Nash equilibrium in mixed strategies when no pure saddle point",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "minimax = max_{v} min_{e} V(v,e)",
            "maximin = min_{e} max_{v} V(v,e)",
            "Saddle point: V[i*][j*] ≤ V[i*][j] ≤ V[i][j*] ∀i,j",
            "jihad_score = (minimax_value - min_payoff) / (max_payoff - min_payoff + ε)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Solve the minimax game and return optimal strategies and scores.

        Parameters
        ----------
        inputs:
            ego_strategies    : List[float] — payoffs for ego's moves.
            virtue_strategies : List[float] — virtue's weights.
            payoff_matrix     : List[List[float]] — V[i][j] matrix.

        Returns
        -------
        dict with keys:
            minimax_value   : float — max_{v} min_{e} V(v,e).
            ego_optimal     : int   — ego's best column (argmin of virtue's best row).
            virtue_optimal  : int   — virtue's best row (argmax over row minima).
            nash_equilibrium: list  — [virtue_optimal, ego_optimal].
            jihad_score     : float — normalised minimax value in [0,1].
            has_saddle_point: bool  — minimax == maximin.
            maximin_value   : float — min_{e} max_{v} V(v,e).
        """
        payoff_matrix: List[List[float]] = inputs.get(
            "payoff_matrix",
            [[0.8, 0.2, 0.5], [0.3, 0.9, 0.4], [0.6, 0.1, 0.7]],
        )

        n_virtue = len(payoff_matrix)
        n_ego = len(payoff_matrix[0]) if payoff_matrix else 0

        # Minimax: for each virtue row, take min over ego cols; then max of those
        row_mins = [min(payoff_matrix[i]) for i in range(n_virtue)]
        minimax_value = max(row_mins)
        virtue_optimal = row_mins.index(minimax_value)

        # Ego's optimal column: argmin of the chosen virtue row
        ego_optimal = payoff_matrix[virtue_optimal].index(
            min(payoff_matrix[virtue_optimal])
        )

        # Maximin: for each ego col, take max over virtue rows; then min of those
        col_maxes = [
            max(payoff_matrix[i][j] for i in range(n_virtue))
            for j in range(n_ego)
        ]
        maximin_value = min(col_maxes)

        has_saddle = abs(minimax_value - maximin_value) < 1e-9
        nash_equilibrium = [virtue_optimal, ego_optimal]

        all_payoffs = [
            payoff_matrix[i][j] for i in range(n_virtue) for j in range(n_ego)
        ]
        min_payoff = min(all_payoffs)
        max_payoff = max(all_payoffs)

        jihad_score = (minimax_value - min_payoff) / (max_payoff - min_payoff + 1e-10)

        return {
            "minimax_value": float(minimax_value),
            "ego_optimal": int(ego_optimal),
            "virtue_optimal": int(virtue_optimal),
            "nash_equilibrium": nash_equilibrium,
            "jihad_score": float(jihad_score),
            "has_saddle_point": bool(has_saddle),
            "maximin_value": float(maximin_value),
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "jihad_score_range",
            "passed": 0.0 <= result["jihad_score"] <= 1.0,
            "detail": "jihad_score must lie in [0, 1]",
        })
        checks.append({
            "name": "minimax_leq_maximin",
            "passed": result["minimax_value"] <= result["maximin_value"] + 1e-9,
            "detail": "Minimax theorem: minimax ≤ maximin always holds",
        })
        checks.append({
            "name": "nash_equilibrium_list",
            "passed": (
                isinstance(result["nash_equilibrium"], list)
                and len(result["nash_equilibrium"]) == 2
            ),
            "detail": "Nash equilibrium is a list of 2 strategy indices",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source or "Hadith" in self.islamic_source,
            "detail": "Islamic grounding is declared",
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
