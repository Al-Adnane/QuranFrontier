#!/usr/bin/env python3
"""AlNamlAntColony: Ant Colony Optimization inspired by Quran 27:18-19.

Quran 27:18-19 describes an ant colony coordinating around Solomon's army:
"Until when they came to the valley of the ants, an ant said: O ants, enter
your dwellings that Solomon and his hosts may not crush you." This collective
intelligence — emergent coordination through local chemical signals — is the
biological inspiration for Ant Colony Optimization (ACO).
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlNamlAntColony:
    """Ant Colony Optimization for the Travelling Salesman Problem.

    Islamic source: Quran 27:18-19 — ant coordinating colony to avoid Solomon's army.
    """

    model_id = "QSM-327"
    islamic_source = "Quran 27:18-19 — ant saying 'enter your homes so Solomon's army doesn't crush you'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Naml Ant Colony"
        self.framework = "Ant Colony Optimization (ACO), pheromone trails"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Transition probability: p_{ij} = τ_{ij}^α * η_{ij}^β / Σ τ_{ik}^α * η_{ik}^β",
            "Pheromone update: τ_{ij} ← (1-ρ)*τ_{ij} + Δτ_{ij}",
            "Pheromone deposit: Δτ_{ij} = Q / L_k if edge (i,j) used by ant k",
            "Heuristic: η_{ij} = 1 / d_{ij}",
            "Tour length: L = Σ d_{i,π(i)} for permutation π",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "p_{ij} = τ_{ij}^α * η_{ij}^β / Σ τ_{ik}^α * η_{ik}^β",
            "τ_{ij}(t+1) = (1-ρ)*τ_{ij}(t) + ΔτQ/L",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _euclidean(a, b):
        return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)

    def _build_cities(self, n: int, rng: random.Random):
        return [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(n)]

    def _tour_length(self, tour, cities):
        return sum(self._euclidean(cities[tour[i]], cities[tour[(i+1) % len(tour)]]) for i in range(len(tour)))

    def _run_aco(self, cities, n_ants, n_iter, alpha=1.0, beta=2.0, rho=0.5, Q=100.0, rng=None):
        n = len(cities)
        if rng is None:
            rng = random.Random(42)

        # Distance matrix
        dist = [[0.0]*n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    dist[i][j] = self._euclidean(cities[i], cities[j])

        # Pheromone matrix
        tau = [[1.0]*n for _ in range(n)]
        best_tour = list(range(n))
        best_len = self._tour_length(best_tour, cities)

        for _ in range(n_iter):
            all_tours = []
            all_lens = []

            for _ in range(n_ants):
                start = rng.randrange(n)
                visited = [False] * n
                visited[start] = True
                tour = [start]

                for _ in range(n - 1):
                    cur = tour[-1]
                    # Compute probabilities for unvisited cities
                    probs = []
                    candidates = []
                    for j in range(n):
                        if not visited[j] and dist[cur][j] > 0:
                            eta = 1.0 / dist[cur][j]
                            p = (tau[cur][j] ** alpha) * (eta ** beta)
                            probs.append(p)
                            candidates.append(j)

                    if not candidates:
                        break

                    total = sum(probs)
                    if total == 0:
                        nxt = rng.choice(candidates)
                    else:
                        r = rng.random() * total
                        cum = 0.0
                        nxt = candidates[-1]
                        for c, p in zip(candidates, probs):
                            cum += p
                            if cum >= r:
                                nxt = c
                                break
                    visited[nxt] = True
                    tour.append(nxt)

                length = self._tour_length(tour, cities)
                all_tours.append(tour)
                all_lens.append(length)

                if length < best_len:
                    best_len = length
                    best_tour = tour[:]

            # Pheromone evaporation
            for i in range(n):
                for j in range(n):
                    tau[i][j] *= (1.0 - rho)
                    if tau[i][j] < 1e-10:
                        tau[i][j] = 1e-10

            # Pheromone deposit
            for tour, length in zip(all_tours, all_lens):
                deposit = Q / (length + 1e-9)
                for k in range(len(tour)):
                    i, j = tour[k], tour[(k+1) % len(tour)]
                    tau[i][j] += deposit
                    tau[j][i] += deposit

        return best_tour, best_len

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run ACO on a random TSP instance.

        Parameters
        ----------
        inputs:
            n_ants      : int (default 10).
            n_cities    : int (default 8).
            n_iterations: int (default 20).
            seed        : int (default 42).

        Returns
        -------
        dict: best_tour_length, best_tour, convergence, naml_score.
        """
        n_ants = int(inputs.get("n_ants", 10))
        n_cities = int(inputs.get("n_cities", 8))
        n_iter = int(inputs.get("n_iterations", 20))
        seed = int(inputs.get("seed", 42))

        n_ants = max(1, n_ants)
        n_cities = max(2, n_cities)
        n_iter = max(1, n_iter)

        rng = random.Random(seed)
        cities = self._build_cities(n_cities, rng)

        best_tour, best_len = self._run_aco(cities, n_ants, n_iter, rng=random.Random(seed))

        # Convergence: compare to greedy nearest-neighbour baseline
        greedy_len = self._greedy_tour(cities)
        convergence = min(1.0, greedy_len / (best_len + 1e-9))

        # Naml score: quality relative to trivial upper bound
        max_possible = n_cities * 141.4  # rough max diagonal of 100x100
        naml_score = max(0.0, 1.0 - best_len / (max_possible + 1e-9))

        return {
            "best_tour_length": best_len,
            "best_tour": best_tour,
            "convergence": convergence,
            "naml_score": naml_score,
        }

    def _greedy_tour(self, cities):
        n = len(cities)
        visited = [False] * n
        visited[0] = True
        tour = [0]
        for _ in range(n - 1):
            cur = tour[-1]
            best_d, best_j = float("inf"), -1
            for j in range(n):
                if not visited[j]:
                    d = self._euclidean(cities[cur], cities[j])
                    if d < best_d:
                        best_d, best_j = d, j
            visited[best_j] = True
            tour.append(best_j)
        return self._tour_length(tour, cities)

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_ants": 5, "n_cities": 5, "n_iterations": 10, "seed": 0})

        checks.append({
            "name": "tour_visits_all_cities",
            "passed": len(r["best_tour"]) == 5,
            "detail": "Best tour visits all cities",
        })
        checks.append({
            "name": "tour_length_positive",
            "passed": r["best_tour_length"] > 0,
            "detail": "Tour length is positive",
        })
        checks.append({
            "name": "naml_score_range",
            "passed": 0.0 <= r["naml_score"] <= 1.0,
            "detail": "Naml score in [0,1]",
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
