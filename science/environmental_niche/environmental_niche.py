#!/usr/bin/env python3
"""EnvironmentalNiche: Womb as developmental niche - ecological niche theory applied to embryogenesis.

The Quran (23:13-14) describes successive stages of human creation within
a 'qarar makin' (secure/established dwelling), a concept mapped here onto
ecological niche theory. The womb provides the full set of environmental
conditions under which genotypic fitness is maximised. Niche width (Levins
breadth) quantifies developmental tolerance; fitness is the weighted mean
of relative survivorship across micro-environments.
"""
from typing import Any, Dict, List, Optional


class EnvironmentalNiche:
    """Womb-as-niche model grounded in ecological niche theory.

    Islamic source: Quran 23:13-14 ('thumma khalaqna al-nutfata alaqatan...
    fi qararin makin') — the secure dwelling as a developmental niche.
    """

    model_id = "QSM-661"
    islamic_source = "Quran 23:13-14 ('fi qararin makin' — secure dwelling as developmental niche)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Environmental Niche"
        self.framework = "Ecological niche theory, Levins niche width, fitness landscape, embryogenesis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Fitness: W(genotype, env) = sum_i w_i * freq_i",
            "Levins niche width: B = 1 / sum_i p_i^2",
            "Niche overlap: alpha_ij = sum_k p_ik * p_jk / sum_k p_jk^2",
            "Hutchinsonian n-dim hypervolume: niche = product of tolerance ranges",
            "Optimal niche breadth: B* maximises mean fitness across variable environments",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "W = sum_i w_i * freq_i  (mean fitness over resource states)",
            "B = 1 / sum_i p_i^2    (Levins niche breadth; max = n_states)",
            "B_max = n  (uniform use of all states)",
            "B_min = 1  (specialist using single state)",
            "fitness_variance = sum_i freq_i*(w_i - W)^2",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute niche width and mean fitness.

        Parameters
        ----------
        inputs:
            fitnesses  : List[float] — fitness values w_i per resource state.
            frequencies: List[float] — use frequencies p_i per resource state
                         (need not sum to 1; normalised internally).

        Returns
        -------
        dict with keys:
            mean_fitness   : weighted mean fitness W.
            niche_width    : Levins B = 1/sum(p_i^2).
            niche_width_std: B normalised to [0,1] by dividing by n_states.
            fitness_variance: variance of fitness across states.
            n_states       : number of resource states considered.
        """
        fitnesses: List[float] = inputs.get("fitnesses", [0.8, 0.9, 0.7, 0.85])
        frequencies: List[float] = inputs.get("frequencies", [0.25, 0.35, 0.15, 0.25])

        n = min(len(fitnesses), len(frequencies))
        if n == 0:
            fitnesses = [1.0]
            frequencies = [1.0]
            n = 1

        fitnesses = fitnesses[:n]
        frequencies = frequencies[:n]

        total = sum(frequencies)
        if total <= 0:
            total = 1.0
        p = [f / total for f in frequencies]

        mean_fitness = sum(fitnesses[i] * p[i] for i in range(n))
        niche_width = 1.0 / sum(pi ** 2 for pi in p)
        niche_width_std = niche_width / n
        fitness_variance = sum(p[i] * (fitnesses[i] - mean_fitness) ** 2 for i in range(n))

        return {
            "mean_fitness": mean_fitness,
            "niche_width": niche_width,
            "niche_width_std": niche_width_std,
            "fitness_variance": fitness_variance,
            "n_states": n,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: uniform use -> niche_width == n_states
        n = 4
        r = self.compute({"fitnesses": [1.0] * n, "frequencies": [0.25] * n})
        checks.append({
            "name": "uniform_niche_width",
            "passed": abs(r["niche_width"] - n) < 1e-9,
            "detail": "Uniform resource use yields maximum niche width equal to n_states",
        })

        # Check 2: specialist -> niche_width == 1
        r2 = self.compute({"fitnesses": [1.0, 0.0, 0.0], "frequencies": [1.0, 0.0, 0.0]})
        checks.append({
            "name": "specialist_niche_width",
            "passed": abs(r2["niche_width"] - 1.0) < 1e-9,
            "detail": "Complete specialist has niche width of 1",
        })

        # Check 3: niche_width_std in [0,1]
        checks.append({
            "name": "niche_width_std_range",
            "passed": 0.0 < r["niche_width_std"] <= 1.0,
            "detail": "Standardised niche width in (0,1]",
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
