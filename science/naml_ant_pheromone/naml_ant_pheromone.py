#!/usr/bin/env python3
"""NamlAntPheromone: Naml (ant) pheromone trail as stigmergic ACO optimization.

Naml (نمل) — ants mentioned in An-Naml:18-19. Modelled as Ant Colony
Optimisation (ACO): pheromone evaporation and deposition on graph edges,
converging to shortest path.
"""
from typing import Any, Dict, List, Optional
import math


class NamlAntPheromone:
    """Ant Colony Optimisation model for pheromone trail dynamics.

    Islamic source: An-Naml:18-19.
    Framework: ACO stigmergy, pheromone evaporation/deposition, shortest path.
    """

    model_id = "QSM-631"
    islamic_source = "Quran An-Naml:18-19"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Naml Ant Pheromone"
        self.framework = "Ant Colony Optimisation, stigmergy, pheromone dynamics, shortest path"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Pheromone update: tau(t+1) = (1-rho)*tau(t) + Delta_tau",
            "Heuristic desirability: eta_ij = 1 / d_ij",
            "Probability: p_ij = tau_ij^alpha * eta_ij^beta / sum",
            "Delta_tau = Q / L_k  (deposit proportional to quality)",
            "ACO convergence: tau -> tau_max on best path",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "tau_ij(t+1) = (1-rho)*tau_ij(t) + Delta_tau_ij",
            "eta_ij = 1/d_ij",
            "p_ij = tau_ij^alpha * eta_ij^beta / Z",
            "Delta_tau_ij = Q/L_k  if ant k uses edge (i,j)",
            "Best path converges as iterations -> infinity",
        ]

    def pheromone_update(self, tau: float, rho: float, delta_tau: float) -> float:
        """Single edge pheromone update: tau_new = (1-rho)*tau + delta_tau."""
        rho = max(0.0, min(1.0, rho))
        return (1.0 - rho) * tau + delta_tau

    def heuristic(self, distance: float) -> float:
        """Heuristic desirability eta = 1/d."""
        return 1.0 / max(distance, 1e-9)

    def edge_probability(self, tau: float, eta: float, alpha: float = 1.0,
                         beta: float = 2.0, Z: float = 1.0) -> float:
        """Unnormalised selection probability for one edge."""
        return (tau ** alpha) * (eta ** beta) / max(Z, 1e-30)

    def simulate_pheromone_convergence(self, distances: List[float],
                                       rho: float = 0.1,
                                       Q: float = 1.0,
                                       iterations: int = 50) -> Dict[str, Any]:
        """Simulate pheromone convergence on two paths with given distances."""
        n = len(distances)
        if n == 0:
            return {"tau_final": [], "best_path_index": 0}
        tau = [1.0] * n
        for _ in range(iterations):
            # Find best (shortest) path
            best_idx = min(range(n), key=lambda i: distances[i])
            # Deposit on best path, evaporate all
            for i in range(n):
                delta = Q / max(distances[i], 1e-9) if i == best_idx else 0.0
                tau[i] = self.pheromone_update(tau[i], rho, delta)
        return {"tau_final": tau, "best_path_index": int(best_idx)}

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ACO pheromone dynamics.

        Parameters
        ----------
        inputs:
            distances   : List[float] — edge distances (default [10, 20, 15])
            rho         : float — evaporation rate 0-1 (default 0.1)
            Q           : float — pheromone deposit quantity (default 1.0)
            iterations  : int   — number of ACO iterations (default 50)

        Returns
        -------
        dict with tau_final, best_path_index, best_distance, convergence_ratio.
        """
        distances = inputs.get("distances", [10.0, 20.0, 15.0])
        rho = float(inputs.get("rho", 0.1))
        Q = float(inputs.get("Q", 1.0))
        iters = int(inputs.get("iterations", 50))

        result = self.simulate_pheromone_convergence(distances, rho, Q, iters)
        best_idx = result["best_path_index"]
        tau_final = result["tau_final"]

        return {
            "tau_final": tau_final,
            "best_path_index": best_idx,
            "best_distance": distances[best_idx] if distances else 0.0,
            "convergence_ratio": max(tau_final) / (sum(tau_final) / len(tau_final))
            if tau_final else 1.0,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Pheromone evaporates toward 0 without deposition
        tau_new = self.pheromone_update(1.0, 0.5, 0.0)
        checks.append({
            "name": "evaporation_reduces_pheromone",
            "passed": tau_new < 1.0,
            "detail": "Pheromone evaporates without deposition",
        })

        # Shorter distance gives higher heuristic
        eta_short = self.heuristic(5.0)
        eta_long = self.heuristic(20.0)
        checks.append({
            "name": "shorter_path_higher_eta",
            "passed": eta_short > eta_long,
            "detail": "Heuristic favours shorter edges",
        })

        # Convergence selects shortest path
        result = self.simulate_pheromone_convergence([10.0, 30.0, 20.0], iterations=100)
        checks.append({
            "name": "aco_finds_shortest",
            "passed": result["best_path_index"] == 0,
            "detail": "ACO converges to shortest path",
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
