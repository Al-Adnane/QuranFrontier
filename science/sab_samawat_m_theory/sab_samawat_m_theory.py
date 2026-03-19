#!/usr/bin/env python3
"""SabSamawatMTheory: The 7 heavens as 7 compactified dimensions in 11D M-theory.

The seven samawat (heavens) of Quranic cosmology are modelled as the 7 extra
dimensions of M-theory compactified on a Calabi-Yau-like manifold. The 4
observable spacetime dimensions plus 7 compactified give the 11 total dimensions
required by M-theory. Each heaven corresponds to a compactification radius R_i;
the Kaluza-Klein mass gap m_gap = 1/R_max sets the lightest KK mode.
"""
from typing import Any, Dict, List, Optional
import math
from functools import reduce


class SabSamawatMTheory:
    """7 heavens as 7 compactified M-theory dimensions.

    Islamic source: Quran 65:12 ('Allah created seven heavens and of the earth,
    the like of them'), 41:12. The seven samawat are formalised as the 7 extra
    dimensions of 11-dimensional M-theory, each with a compactification radius
    measured in Planck units.
    """

    model_id = "QSM-506"
    islamic_source = (
        "Quran 65:12 ('Allah created seven heavens and of the earth, the like of them'), 41:12"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sab Samawat M-Theory"
        self.framework = (
            "M-theory compactification, Calabi-Yau manifolds, "
            "7 extra dimensions, Kaluza-Klein spectrum"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "11D M-theory: n_total = 4 (observable) + 7 (compactified)",
            "Compactification volume: V_7 = product(R_i) for i in 1..7",
            "Kaluza-Klein mass: m_n = n / R  (natural units)",
            "Mass gap: m_gap = 1 / R_max  (lightest KK mode)",
            "Hierarchy ratio: H = R_max / R_min  (hierarchy problem measure)",
            "Samawat score: tanh(V_7 * m_gap / (1 + H))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "n_dimensions = 4 + 7 = 11",
            "V_7 = R_1 * R_2 * ... * R_7  [Planck^7]",
            "m_gap = 1 / max(R_i)",
            "H = max(R_i) / min(R_i)",
            "samawat_score = tanh(V_7 * m_gap / (1 + H))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute M-theory compactification observables.

        Parameters
        ----------
        inputs:
            heaven_radii : List[float] — 7 compactification radii in Planck
                           units (default [1.0, 0.8, 0.6, 0.4, 0.3, 0.2, 0.1]).

        Returns
        -------
        dict with keys:
            n_dimensions           : int   — always 11.
            compactification_volume: float — V_7 in Planck^7.
            kk_mass_gap            : float — m_gap = 1/R_max.
            hierarchy_ratio        : float — R_max/R_min.
            samawat_score          : float — tanh-normalised measure [0, 1).
        """
        radii: List[float] = list(
            inputs.get("heaven_radii", [1.0, 0.8, 0.6, 0.4, 0.3, 0.2, 0.1])
        )

        # Validate: must be exactly 7; pad or truncate
        if len(radii) != 7:
            if len(radii) < 7:
                radii = radii + [1.0] * (7 - len(radii))
            else:
                radii = radii[:7]

        # Ensure positive radii
        radii = [max(r, 1e-30) for r in radii]

        n_total = 4 + 7  # 11D M-theory

        # Volume of compactification manifold
        v_7 = reduce(lambda acc, r: acc * r, radii, 1.0)

        r_max = max(radii)
        r_min = min(radii)

        # Kaluza-Klein mass gap (lowest mode)
        kk_mass_gap = 1.0 / r_max

        # Hierarchy ratio
        hierarchy_ratio = r_max / r_min

        # Samawat score
        samawat_score = math.tanh(v_7 * kk_mass_gap / (1.0 + hierarchy_ratio))

        return {
            "n_dimensions": n_total,
            "compactification_volume": v_7,
            "kk_mass_gap": kk_mass_gap,
            "hierarchy_ratio": hierarchy_ratio,
            "samawat_score": samawat_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "n_dimensions_eleven",
            "passed": result["n_dimensions"] == 11,
            "detail": "M-theory requires exactly 11 dimensions (4 + 7)",
        })

        checks.append({
            "name": "volume_positive",
            "passed": result["compactification_volume"] > 0,
            "detail": "Compactification volume must be positive",
        })

        checks.append({
            "name": "kk_mass_gap_positive",
            "passed": result["kk_mass_gap"] > 0,
            "detail": "Kaluza-Klein mass gap must be positive",
        })

        checks.append({
            "name": "samawat_score_range",
            "passed": 0.0 <= result["samawat_score"] < 1.0,
            "detail": "Samawat score is tanh-normalised to [0, 1)",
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
