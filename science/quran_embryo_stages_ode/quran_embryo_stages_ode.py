#!/usr/bin/env python3
"""QuranEmbryoStagesOde: ODE model of embryonic stage transitions.

The Quran describes human embryonic development in Surah 23:12-14
(nutfa → alaqa → mudgha), Surah 22:5 (stages of creation), and 96:2
(creation from alaqa). This module formalises these stages as an
exponential-growth ODE within each stage, with stage-specific doubling
rates and physiological annotations.
"""
from typing import Any, Dict, List, Optional
import math


class QuranEmbryoStagesOde:
    """ODE model of Quranic embryonic stages: nutfa, alaqa, mudgha, full.

    Islamic source: Quran 23:12-14 (nutfa→alaqa→mudgha), 22:5 (stages of
    creation), 96:2 (creation from alaqa/leech-like clot).

    The four stages are modelled as piecewise exponential growth:
      S1 = nutfa   (zygote/cleavage,  day  0–6)
      S2 = alaqa   (implantation,      day  6–28)
      S3 = mudgha  (somite period,     day 28–56)
      S4 = full    (organogenesis+,    day 56+)
    """

    model_id = "QSM-516"
    islamic_source = (
        "Quran 23:12-14 (nutfa→alaqa→mudgha), 22:5 (stages of creation), 96:2"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    STAGE_NAMES = ["nutfa", "alaqa", "mudgha", "full"]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Quran Embryo Stages ODE"
        self.framework = (
            "Piecewise exponential ODE, embryonic stage transitions, "
            "alaqa leech-similarity index"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Exponential growth ODE: dN/dt = r*N",
            "Analytic solution: N(t) = N0 * exp(r * t)",
            "Stage transition at cumulative day t_i = sum(stage_durations[:i])",
            "Alaqa leech-similarity index: L = SA/V = 6/d (sphere diameter d)",
            "Doubling time: T_d = ln(2) / r",
            "Total cell count: N_final = N0 * product(exp(r_i * d_i))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dN/dt = r*N  →  N(t) = N0*e^(r*t)",
            "Stage transition at t_i = cumsum(stage_durations)[i]",
            "Alaqa leech-similarity index = surface_area / volume = 6/diameter",
            "Surprise of stage: -log2(P_stage)",
            "Growth ratio per stage: exp(r_i * duration_i)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _exp_growth(self, n0: float, rate: float, duration: float) -> float:
        """Cells after `duration` days starting from n0 with rate r."""
        return n0 * math.exp(rate * duration)

    def _alaqa_index(self, cell_count: float) -> float:
        """Surface-area/volume ratio proxy: model embryo as sphere.

        Assuming each cell is ~10 µm diameter, the embryo diameter scales as
        the cube-root of cell count (in relative units). SA/V = 6/d.
        """
        # relative diameter proportional to cbrt(cell_count)
        diameter = cell_count ** (1.0 / 3.0)
        if diameter == 0:
            return 0.0
        return 6.0 / diameter

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run the piecewise ODE embryo stage model.

        Parameters
        ----------
        inputs:
            initial_cells   : float  — cell count at day 0 (default 1).
            stage_durations : list   — days in each stage (default [6,22,28,84]).
            growth_rates    : list   — rate r_i per stage (default [1.0,0.8,0.5,0.2]).

        Returns
        -------
        dict with keys:
            stage_populations  : list of cell counts at end of each stage.
            stage_names        : list of stage names.
            alaqa_index        : SA/V leech-similarity at end of alaqa stage.
            doubling_times     : list of doubling times per stage.
            total_days         : total duration modelled.
            growth_ratios      : fold-change per stage.
            final_cell_count   : N at end of last stage.
        """
        initial_cells: float = float(inputs.get("initial_cells", 1))
        stage_durations: List[float] = [
            float(x) for x in inputs.get("stage_durations", [6, 22, 28, 84])
        ]
        growth_rates: List[float] = [
            float(x) for x in inputs.get("growth_rates", [1.0, 0.8, 0.5, 0.2])
        ]

        # Pad or truncate to 4 stages
        n_stages = 4
        while len(stage_durations) < n_stages:
            stage_durations.append(1.0)
        while len(growth_rates) < n_stages:
            growth_rates.append(0.1)
        stage_durations = stage_durations[:n_stages]
        growth_rates = growth_rates[:n_stages]

        stage_populations: List[float] = []
        growth_ratios: List[float] = []
        doubling_times: List[float] = []

        current_n = initial_cells
        for i in range(n_stages):
            r = growth_rates[i]
            d = stage_durations[i]
            n_end = self._exp_growth(current_n, r, d)
            stage_populations.append(n_end)
            growth_ratios.append(n_end / current_n if current_n > 0 else 1.0)
            doubling_times.append(math.log(2) / r if r > 0 else float("inf"))
            current_n = n_end

        # Alaqa index at end of stage S2 (index 1)
        alaqa_index = self._alaqa_index(stage_populations[1])

        return {
            "stage_populations": stage_populations,
            "stage_names": self.STAGE_NAMES,
            "alaqa_index": alaqa_index,
            "doubling_times": doubling_times,
            "total_days": sum(stage_durations),
            "growth_ratios": growth_ratios,
            "final_cell_count": stage_populations[-1],
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        default_inputs = {
            "initial_cells": 1,
            "stage_durations": [6, 22, 28, 84],
            "growth_rates": [1.0, 0.8, 0.5, 0.2],
        }
        result = self.compute(default_inputs)

        # Check 1: cell count grows through stages
        pops = result["stage_populations"]
        checks.append({
            "name": "monotone_growth",
            "passed": all(pops[i] >= pops[i - 1] for i in range(1, len(pops))),
            "detail": "Cell count is non-decreasing across stages",
        })

        # Check 2: alaqa_index > 0
        checks.append({
            "name": "alaqa_index_positive",
            "passed": result["alaqa_index"] > 0,
            "detail": "SA/V leech-similarity index is positive",
        })

        # Check 3: 4 stages returned
        checks.append({
            "name": "four_stages",
            "passed": len(result["stage_populations"]) == 4,
            "detail": "Model returns exactly 4 embryonic stages",
        })

        # Check 4: exponential growth exact for single stage
        r1 = self.compute({"initial_cells": 1, "stage_durations": [1, 1, 1, 1],
                           "growth_rates": [1.0, 0.0, 0.0, 0.0]})
        expected = math.exp(1.0)
        checks.append({
            "name": "exp_growth_exact",
            "passed": abs(r1["stage_populations"][0] - expected) < 1e-10,
            "detail": "N(1) = e for r=1, t=1",
        })

        # Check 5: islamic source present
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
