#!/usr/bin/env python3
"""
Ihsan Optimization Model (QSM-055)

Mathematical Framework: Multi-objective Pareto optimization, Pareto front
identification, excellence frontier, hypervolume indicator.

Application: Modelling ihsan (excellence, doing beautiful) as Pareto
optimality -- the frontier of non-dominated solutions where no objective
can be improved without worsening another. True ihsan lies on this frontier.

Islamic Source:
  Quran 2:195 ("wa ahsinu inna Allah yuhibb al-muhsinin");
  Quran 16:90 ("inna Allah ya'mur bil-'adl wal-ihsan");
  Hadith Muslim 1/212: "al-ihsan an ta'bud Allah ka-annaka tarahu";
  Ibn al-Qayyim, Madarij al-Salikin (ihsan as the highest station).
"""

from typing import Any, Dict, List, Optional
import math


class IhsanOptimization:
    """
    Ihsan (excellence) as multi-objective Pareto optimality.

    Islamic Source: Quran 2:195, 16:90; Hadith Muslim 1/212;
    Ibn al-Qayyim, Madarij al-Salikin.
    """

    model_id = "QSM-055"
    islamic_source = (
        "Quran 2:195 (wa ahsinu inna Allah yuhibb al-muhsinin), 16:90 (al-'adl wal-ihsan); "
        "Hadith Muslim 1/212: al-ihsan an ta'bud Allah ka-annaka tarahu; "
        "Ibn al-Qayyim, Madarij al-Salikin"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Ihsan Optimization Model"
        self.framework = "Multi-Objective Pareto Optimization + Excellence Frontier"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Multi-objective optimization space R^k (k = number of objectives)",
            "Pareto dominance: x >(P) y iff all i: x_i >= y_i, some j: x_j > y_j",
            "Pareto front F* = {x in S : no y in S dominates x}",
            "Utopia point u* = (max f_1, ..., max f_k) over all solutions",
            "Nadir point n = (min f_1, ..., min f_k) over Pareto front",
            "Hypervolume indicator I_H(F*) measuring dominated objective space",
            "Ihsan distance d(x) = ||x - u*||_2 (proximity to utopia)",
            "Ihsan score I(x) = 1 - d(x) / d(nadir, utopia), range [0,1]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Pareto dominance: x dom y <=> (all i: x_i >= y_i) AND (exists j: x_j > y_j)",
            "Pareto front: F* = {x : NOT exists y s.t. y dom x}",
            "Utopia: u*_i = max_{x in S} x_i for each objective i",
            "Ihsan score: I(x) = 1 - ||x - u*||_2 / ||nadir - u*||_2",
            "Hypervolume 2D: I_H = area({q : exists x in F*, x_1>=q_1 AND x_2>=q_2})",
            "Dominated count: |S| - |F*|",
            "Average ihsan: I_avg = (1/|F*|) sum_{x in F*} I(x)",
            "Pareto efficiency: eta = |F*| / |S| (fraction of excellent solutions)",
        ]

    def _dominates(self, a: List[float], b: List[float]) -> bool:
        """True if a Pareto-dominates b (maximisation)."""
        at_least_one_better = False
        for ai, bi in zip(a, b):
            if ai < bi:
                return False
            if ai > bi:
                at_least_one_better = True
        return at_least_one_better

    def _find_pareto_front(self, vecs: List[List[float]]) -> List[int]:
        """Return indices of non-dominated solutions."""
        n = len(vecs)
        result = []
        for i in range(n):
            dominated = any(
                j != i and self._dominates(vecs[j], vecs[i]) for j in range(n)
            )
            if not dominated:
                result.append(i)
        return result

    def _dist(self, a: List[float], b: List[float]) -> float:
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    def _utopia(self, vecs: List[List[float]]) -> List[float]:
        k = len(vecs[0]) if vecs else 0
        return [max(v[m] for v in vecs) for m in range(k)]

    def _nadir(self, vecs: List[List[float]]) -> List[float]:
        k = len(vecs[0]) if vecs else 0
        return [min(v[m] for v in vecs) for m in range(k)]

    def _hypervolume_2d(self, pareto_vecs: List[List[float]], ref: List[float]) -> float:
        """Exact 2D hypervolume via sweep line."""
        pts = [(v[0], v[1]) for v in pareto_vecs if v[0] > ref[0] and v[1] > ref[1]]
        if not pts:
            return 0.0
        # Sort by first objective descending
        pts.sort(key=lambda p: -p[0])
        hv = 0.0
        max_y = ref[1]
        for i, (x, y) in enumerate(pts):
            if y > max_y:
                next_x = pts[i + 1][0] if i + 1 < len(pts) else ref[0]
                hv += (x - max(next_x, ref[0])) * (y - max_y)
                max_y = y
        return max(0.0, hv)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute ihsan excellence metrics for a set of candidate solutions.

        Args:
            inputs: dict with:
                - solutions (list of dicts with 'objectives' list of floats):
                  objective values per solution (maximisation).

        Returns:
            dict with pareto_front, ihsan_score, dominated_count,
            utopia_point, nadir_point, hypervolume, solution_scores.
        """
        if not isinstance(inputs, dict):
            inputs = {}

        raw = inputs.get("solutions", [
            {"objectives": [0.8, 0.3]},
            {"objectives": [0.5, 0.7]},
            {"objectives": [0.9, 0.1]},
            {"objectives": [0.3, 0.9]},
            {"objectives": [0.6, 0.6]},
        ])
        if not isinstance(raw, list) or len(raw) == 0:
            raw = [{"objectives": [0.5, 0.5]}]

        obj_vecs = []
        for sol in raw:
            if isinstance(sol, dict) and "objectives" in sol:
                obj_vecs.append([float(v) for v in sol["objectives"]])
            elif isinstance(sol, (list, tuple)):
                obj_vecs.append([float(v) for v in sol])
            else:
                obj_vecs.append([0.5])

        max_k = max(len(v) for v in obj_vecs)
        obj_vecs = [v + [0.0] * (max_k - len(v)) for v in obj_vecs]
        n = len(obj_vecs)

        pareto_idx = self._find_pareto_front(obj_vecs)
        pareto_vecs = [obj_vecs[i] for i in pareto_idx]

        utopia = self._utopia(obj_vecs)
        nadir = self._nadir(pareto_vecs) if pareto_vecs else self._nadir(obj_vecs)

        max_dist = self._dist(utopia, nadir)
        if max_dist < 1e-10:
            max_dist = 1.0

        solution_scores = [
            round(max(0.0, 1.0 - self._dist(v, utopia) / max_dist), 4)
            for v in obj_vecs
        ]

        ihsan_score = (
            sum(solution_scores[i] for i in pareto_idx) / len(pareto_idx)
            if pareto_idx else 0.0
        )

        if max_k >= 2:
            ref = nadir[:2]
            hv = self._hypervolume_2d([v[:2] for v in pareto_vecs], ref)
        else:
            hv = (max(v[0] for v in pareto_vecs) - nadir[0]) if pareto_vecs else 0.0

        return {
            "pareto_front": pareto_idx,
            "ihsan_score": round(ihsan_score, 4),
            "dominated_count": n - len(pareto_idx),
            "utopia_point": [round(u, 4) for u in utopia],
            "nadir_point": [round(nd, 4) for nd in nadir],
            "hypervolume": round(hv, 6),
            "solution_scores": solution_scores,
            "n_solutions": n,
            "pareto_front_size": len(pareto_idx),
            "verse_reference": "Quran 2:195, 16:90; Hadith Muslim: al-ihsan an ta'bud Allah ka-annaka tarahu",
            "islamic_source": self.islamic_source,
            "framework": self.framework,
        }

    def verify(self) -> Dict[str, Any]:
        """Verify model correctness via internal consistency checks."""
        checks = []

        # Check 1: [0.9,0.9] dominates [0.5,0.5]; latter excluded from Pareto front
        r = self.compute({"solutions": [
            {"objectives": [0.9, 0.9]},
            {"objectives": [0.5, 0.5]},
            {"objectives": [0.3, 0.8]},
        ]})
        checks.append({
            "name": "dominated_solution_excluded",
            "passed": 0 in r["pareto_front"] and 1 not in r["pareto_front"],
        })

        # Check 2: Ihsan score in [0,1]
        checks.append({
            "name": "ihsan_score_in_unit_interval",
            "passed": 0.0 <= r["ihsan_score"] <= 1.0,
        })

        # Check 3: Single solution is its own Pareto front
        r2 = self.compute({"solutions": [{"objectives": [0.7, 0.3]}]})
        checks.append({
            "name": "single_solution_is_pareto_front",
            "passed": r2["pareto_front"] == [0],
        })

        # Check 4: Equal solutions are all non-dominated
        r3 = self.compute({"solutions": [
            {"objectives": [0.5, 0.5]},
            {"objectives": [0.5, 0.5]},
        ]})
        checks.append({
            "name": "equal_solutions_all_non_dominated",
            "passed": len(r3["pareto_front"]) == 2,
        })

        # Check 5: Utopia >= all solutions per objective
        utopia = r["utopia_point"]
        check5 = all(utopia[m] >= v - 1e-4 for v in [0.9, 0.5, 0.3] for m in [0])
        checks.append({
            "name": "utopia_geq_all_solutions",
            "passed": utopia[0] >= 0.9 - 1e-4 and utopia[1] >= 0.9 - 1e-4,
        })

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    model = IhsanOptimization()
    result = model.compute({
        "solutions": [
            {"objectives": [0.9, 0.2]},
            {"objectives": [0.5, 0.8]},
            {"objectives": [0.7, 0.6]},
            {"objectives": [0.4, 0.4]},
        ],
    })
    print(f"Pareto front indices: {result['pareto_front']}")
    print(f"Ihsan score: {result['ihsan_score']}")
    print(f"Dominated count: {result['dominated_count']}")
    v = model.verify()
    print(f"Verification: {v['valid']}")

