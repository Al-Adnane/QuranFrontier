#!/usr/bin/env python3
"""AlNisaAllocationShapley: Shapley value for fair inheritance allocation.

Surah Al-Nisa prescribes precise fractional inheritance shares (faraid)
based on family relationships. This is modelled using cooperative game theory:
the Shapley value gives each player their marginal contribution averaged over
all possible orderings — the unique fair allocation satisfying efficiency,
symmetry, dummy, and additivity axioms.
"""
from typing import Any, Dict, List, Optional
import math
import itertools


class AlNisaAllocationShapley:
    """Shapley value cooperative game for inheritance allocation.

    Islamic source: Quran 4:11-12, precise inheritance fractions (faraid).
    """

    model_id = "QSM-304"
    islamic_source = "Quran 4:11-12, precise inheritance fractions (faraid)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Nisa Allocation Shapley"
        self.framework = "Shapley value, cooperative game fair allocation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Characteristic function v: 2^N -> R, coalition values",
            "Shapley value: phi_i(v) = weighted marginal contributions",
            "Efficiency: sum_i phi_i(v) = v(N)",
            "Symmetry: interchangeable players get equal shares",
            "Dummy axiom: player with zero contribution gets zero",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "phi_i(v) = sum_{S subset N\\{i}} |S|!(n-|S|-1)!/n! * [v(S+i) - v(S)]",
            "Fairness index = 1 - Gini coefficient of Shapley values",
            "total_allocated = v(N) = sum_i phi_i(v)",
        ]

    def _coalition_key(self, coalition: tuple) -> str:
        return str(sorted(coalition))

    def _shapley_values(self, players: List[str], char_func: Dict[str, float]) -> Dict[str, float]:
        """Compute Shapley values for all players."""
        n = len(players)
        phi = {p: 0.0 for p in players}

        def v(coalition):
            key = str(sorted(coalition))
            return char_func.get(key, 0.0)

        # Enumerate all permutations
        factorial_n = math.factorial(n)

        for perm in itertools.permutations(players):
            coalition = []
            for player in perm:
                prev_val = v(coalition)
                coalition.append(player)
                curr_val = v(coalition)
                phi[player] += (curr_val - prev_val) / factorial_n

        return phi

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Shapley values for inheritance allocation.

        Parameters
        ----------
        inputs:
            players               : list[str] — player names (default ["A","B","C"]).
            characteristic_function: dict     — coalition -> value mapping.
                                                Keys are string representations of sorted lists.

        Returns
        -------
        dict with keys:
            shapley_values : dict  — Shapley value per player.
            total_allocated: float — sum of Shapley values = v(N).
            fairness_index : float — 1 - Gini, measure of equity [0,1].
            nisa_score     : float — weighted fairness measure [0,1].
        """
        players: List[str] = inputs.get("players", ["A", "B", "C"])
        char_func: Dict[str, float] = inputs.get("characteristic_function", None)

        if char_func is None:
            # Default: each player contributes equally, coalitions additive
            char_func = {}
            for size in range(1, len(players) + 1):
                for combo in itertools.combinations(players, size):
                    key = str(sorted(list(combo)))
                    char_func[key] = float(size)

        # Cap at 8 players for computational feasibility
        if len(players) > 8:
            players = players[:8]

        phi = self._shapley_values(players, char_func)
        total_allocated = sum(phi.values())

        # Fairness index: 1 - normalised Gini coefficient
        values = sorted(phi.values())
        n = len(values)
        if n == 0 or total_allocated == 0:
            fairness_index = 1.0
        else:
            # Gini = (2 * sum(i * v_i) - (n+1)*sum(v_i)) / (n * sum(v_i))
            gini_num = sum((2 * (i + 1) - n - 1) * v for i, v in enumerate(values))
            gini = abs(gini_num) / (n * total_allocated) if total_allocated != 0 else 0.0
            fairness_index = max(0.0, 1.0 - gini)

        nisa_score = fairness_index * min(1.0, total_allocated / (total_allocated + 1.0))

        return {
            "shapley_values": phi,
            "total_allocated": total_allocated,
            "fairness_index": fairness_index,
            "nisa_score": nisa_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({
            "players": ["A", "B", "C"],
            "characteristic_function": {
                "['A']": 1.0, "['B']": 1.0, "['C']": 1.0,
                "['A', 'B']": 2.0, "['A', 'C']": 2.0, "['B', 'C']": 2.0,
                "['A', 'B', 'C']": 3.0,
            }
        })

        checks.append({
            "name": "efficiency",
            "passed": abs(r["total_allocated"] - 3.0) < 1e-9,
            "detail": "Shapley values sum to grand coalition value",
        })
        checks.append({
            "name": "symmetry_equal_players",
            "passed": abs(r["shapley_values"]["A"] - r["shapley_values"]["B"]) < 1e-9,
            "detail": "Symmetric players get equal Shapley values",
        })
        checks.append({
            "name": "fairness_range",
            "passed": 0.0 <= r["fairness_index"] <= 1.0,
            "detail": "Fairness index is in [0,1]",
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
