#!/usr/bin/env python3
"""AlWahhabGiftTransfer: Al-Wahhab as optimal gift allocation without return expectation.

Al-Wahhab (الوهاب) — The Bestower — appears in Al-Imran:8 and Sad:9. Wahb means to
give unconditionally with no expectation of return. This model formalises Al-Wahhab
as optimal resource allocation maximising total utility subject to a budget constraint.
Wahhab-giving is unconstrained (infinite budget) and achieves the Pareto optimal
allocation where all receivers are maximally satisfied.
"""
from typing import Any, Dict, List, Optional
import math


class AlWahhabGiftTransfer:
    """Optimal gift allocation model of Al-Wahhab (The Bestower).

    Islamic source: Quran Al-Imran:8; Sad:9
    ('rabbi la tuzigh qulubana... wa hab lana... innaka anta al-Wahhab').
    """

    model_id = "QSM-586"
    islamic_source = "Quran Al-Imran:8; Sad:9 ('innaka anta al-Wahhab')"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Wahhab Gift Transfer"
        self.framework = "Optimal allocation, utility maximisation, Pareto optimality"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Maximise: sum_i u_i(x_i) subject to sum_i x_i <= W",
            "Wahhab: unconstrained giving (W = infinity)",
            "Log utility: u_i(x) = log(1 + x) (concave, diminishing returns)",
            "Pareto optimal: no reallocation improves one without harming another",
            "Equal marginal: u_i'(x_i*) = lambda for all i (optimal condition)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "max sum_i u_i(x_i)  s.t. sum_i x_i <= W",
            "Wahhab: W -> infinity, x_i* -> infinity for all i",
            "Log utility: u(x) = log(1 + x)",
            "Equal marginal condition: 1/(1+x_i) = lambda",
            "Total utility: U = sum_i log(1 + x_i)",
        ]

    def _log_utility(self, x: float) -> float:
        """Log utility function u(x) = log(1 + x)."""
        return math.log(1.0 + max(0.0, x))

    def _equal_allocation(self, W: float, n: int) -> List[float]:
        """Equal allocation x_i = W/n for n receivers."""
        if n <= 0:
            return []
        share = W / n
        return [share] * n

    def _total_utility(self, allocations: List[float]) -> float:
        """Total utility = sum_i u(x_i)."""
        return sum(self._log_utility(x) for x in allocations)

    def _marginal_utility(self, x: float) -> float:
        """Marginal utility u'(x) = 1/(1+x)."""
        return 1.0 / (1.0 + max(0.0, x))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute gift allocation metrics.

        Parameters
        ----------
        inputs:
            n_receivers : int   — number of gift recipients (default 5).
            budget      : float — total gift budget W (default 100.0; large = wahhab).
            allocations : list  — optional explicit allocations (overrides equal).

        Returns
        -------
        dict with keys:
            total_utility   : sum of log utilities.
            allocations     : list of gifts per receiver.
            is_pareto_optimal: True (equal allocation is Pareto optimal for identical receivers).
            marginal_utilities: list of u'(x_i).
            wahhab_ratio    : total_utility / n (average blessing per receiver).
        """
        n: int = int(inputs.get("n_receivers", 5))
        W: float = float(inputs.get("budget", 100.0))
        allocs: List[float] = inputs.get("allocations", [])

        if n < 1:
            n = 1
        if W <= 0:
            W = 1.0

        if not allocs:
            allocs = self._equal_allocation(W, n)
        else:
            allocs = [float(x) for x in allocs]

        total_u = self._total_utility(allocs)
        marginals = [self._marginal_utility(x) for x in allocs]

        # Pareto optimal: equal marginals (check if all approximately equal)
        if len(marginals) > 1:
            max_m = max(marginals)
            min_m = min(marginals)
            is_pareto = (max_m - min_m) < 0.01 * max(max_m, 1e-12)
        else:
            is_pareto = True

        wahhab_ratio = total_u / max(len(allocs), 1)

        return {
            "total_utility": total_u,
            "allocations": allocs,
            "is_pareto_optimal": is_pareto,
            "marginal_utilities": marginals,
            "wahhab_ratio": wahhab_ratio,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"n_receivers": 4, "budget": 100.0})
        checks.append({
            "name": "total_utility_positive",
            "passed": r["total_utility"] > 0,
            "detail": "Total utility is positive for positive allocations",
        })
        checks.append({
            "name": "equal_allocation_pareto",
            "passed": r["is_pareto_optimal"] is True,
            "detail": "Equal allocation is Pareto optimal for identical receivers",
        })
        # More budget → more utility
        r2 = self.compute({"n_receivers": 4, "budget": 1000.0})
        checks.append({
            "name": "more_budget_more_utility",
            "passed": r2["total_utility"] > r["total_utility"],
            "detail": "Larger budget yields higher total utility",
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
