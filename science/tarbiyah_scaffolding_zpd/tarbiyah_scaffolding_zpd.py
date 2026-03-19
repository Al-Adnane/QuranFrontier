#!/usr/bin/env python3
"""TarbiyahScaffoldingZpd: Tarbiyah (upbringing/education) as Vygotsky scaffolding.

Al-Baqarah 31 describes Allah teaching Adam all the names — divine pedagogy
in the ZPD (zone of proximal development). Ar-Rahman 1-4 notes that the
Merciful taught the Quran and taught man speech. Tarbiyah is modelled as
scaffolded instruction in the ZPD: the gap between actual developmental level
and potential level with guidance. Learning rate dL/dt = k*(ZPD_width).
"""
from typing import Any, Dict, List, Optional


class TarbiyahScaffoldingZpd:
    """Vygotsky ZPD scaffolding model of Quranic tarbiyah.

    Islamic source: Quran Al-Baqarah:31; Ar-Rahman:1-4 (tarbiyah as
    divine scaffolding within ZPD — teaching at the edge of competence).
    """

    model_id = "QSM-694"
    islamic_source = "Quran Al-Baqarah:31; Ar-Rahman:1-4 (tarbiyah as ZPD scaffolding)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tarbiyah Scaffolding ZPD"
        self.framework = "Vygotsky ZPD, scaffolding, zone of proximal development, educational psychology"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "ZPD = [actual_level, potential_level]  (interval of learning)",
            "ZPD_width = potential_level - actual_level",
            "Learning rate: dL/dt = k * ZPD_width",
            "Scaffold fade: support S(t) = S0 * exp(-lambda * (L - actual_level))",
            "Transfer: L_new = L_old + learning_rate * time_step",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ZPD_width = potential - actual",
            "dL/dt = k * ZPD_width",
            "L(t) = actual + ZPD_width * (1 - exp(-k*t))",
            "scaffold_S = S0 * exp(-lambda * (L - actual))",
            "mastery = L >= potential  (exits ZPD)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ZPD learning progression.

        Parameters
        ----------
        inputs:
            actual_level   : float — current competence level [0,1].
            potential_level: float — level achievable with guidance [0,1].
            learning_rate_k: float — proportionality constant k.
            time_steps     : int   — number of learning steps.
            step_size      : float — duration of each step.

        Returns
        -------
        dict with keys:
            zpd_width         : potential - actual.
            final_level       : competence after learning.
            mastery_reached   : True if final_level >= potential.
            progress_fraction : (final - actual) / zpd_width.
            learning_trajectory: list of L(t) values.
        """
        import math
        actual: float = float(inputs.get("actual_level", 0.4))
        potential: float = float(inputs.get("potential_level", 0.8))
        k: float = float(inputs.get("learning_rate_k", 0.1))
        steps: int = max(int(inputs.get("time_steps", 20)), 1)
        dt: float = float(inputs.get("step_size", 1.0))

        actual = max(0.0, min(1.0, actual))
        potential = max(actual, min(1.0, potential))
        k = max(k, 1e-9)

        zpd_width = potential - actual
        T = steps * dt
        final_level = actual + zpd_width * (1.0 - math.exp(-k * T))
        mastery = final_level >= potential - 1e-6

        trajectory = []
        for step in range(steps + 1):
            t = step * dt
            L_t = actual + zpd_width * (1.0 - math.exp(-k * t))
            trajectory.append(round(L_t, 4))

        progress = (final_level - actual) / max(zpd_width, 1e-9)

        return {
            "zpd_width": zpd_width,
            "final_level": final_level,
            "mastery_reached": mastery,
            "progress_fraction": min(progress, 1.0),
            "learning_trajectory": trajectory,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher k -> faster learning
        r1 = self.compute({"actual_level": 0.3, "potential_level": 0.8, "learning_rate_k": 0.05})
        r2 = self.compute({"actual_level": 0.3, "potential_level": 0.8, "learning_rate_k": 0.5})
        checks.append({
            "name": "higher_k_faster_learning",
            "passed": r2["final_level"] >= r1["final_level"],
            "detail": "Higher learning rate yields faster competence growth",
        })

        # Check 2: ZPD width = potential - actual
        r = self.compute({"actual_level": 0.4, "potential_level": 0.7})
        checks.append({
            "name": "zpd_width_correct",
            "passed": abs(r["zpd_width"] - 0.3) < 1e-9,
            "detail": "ZPD width = potential - actual",
        })

        # Check 3: progress_fraction in [0,1]
        checks.append({
            "name": "progress_range",
            "passed": 0.0 <= r["progress_fraction"] <= 1.0,
            "detail": "Progress fraction in [0,1]",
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
