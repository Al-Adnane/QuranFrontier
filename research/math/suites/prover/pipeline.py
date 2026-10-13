
"""Unified Math Frontier pipeline wiring all four mechanisms."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Hashable

from .parikh_map import ParikhHomomorphism, monoid_invariants
from .density_ops import transition_density, spectral_gap_proxy
from .tda_lite import vietoris_rips_betti0, persistence_pairs_1d
from .constitutional_prover import ConstitutionalProver, AttemptStatus


class MathFrontierPipeline:
    """
    Direct focus: all three pillars + constitutional wrapper.
    Output is always status-tagged. Never silent-upgrade to solved.
    """

    def __init__(self, lean_code_by_problem: Optional[Dict[str, str]] = None):
        from .lean_bridge import checker_for_problem
        checker = checker_for_problem(lean_code_by_problem or {}) if lean_code_by_problem else None
        self.prover = ConstitutionalProver(external_checker=checker)
        from .mcts import CreativeSandbox
        self.sandbox = CreativeSandbox()

    def combinatorial_sequence_analysis(self, sequences: Sequence[Sequence[Hashable]]) -> Dict[str, Any]:
        inv = monoid_invariants(sequences)
        # also density on concatenation marker-separated
        flat = []
        for s in sequences:
            flat.extend(list(s))
            flat.append("__SEP__")
        dens = transition_density([x for x in flat if x != "__SEP__"])
        return {
            "pillar": "parikh_monoid",
            "invariants": inv,
            "transition": dens,
            "status": "DESCRIPTIVE",
        }

    def quantum_algebra_proxy(self, seq: Sequence[Hashable]) -> Dict[str, Any]:
        return {
            "pillar": "density_ops",
            "density": transition_density(seq),
            "spectral": spectral_gap_proxy(seq),
            "status": "DESCRIPTIVE_PROXY",
        }

    def topology_analysis(
        self,
        points: Optional[Sequence[Sequence[float]]] = None,
        values_1d: Optional[Sequence[float]] = None,
        radius: float = 1.0,
    ) -> Dict[str, Any]:
        out: Dict[str, Any] = {"pillar": "tda_lite"}
        if points is not None:
            out["betti0"] = vietoris_rips_betti0(points, radius)
        if values_1d is not None:
            out["persistence_1d"] = persistence_pairs_1d(values_1d)
        out["status"] = "DESCRIPTIVE_TDA_LITE"
        return out

    def constitutional_attempt(
        self,
        problem_id: str,
        statement: str,
        domain: str,
        sketch: str,
        gaps: Optional[List[str]] = None,
        lean_goals: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        att = self.prover.propose(problem_id, statement, domain, sketch, gaps, lean_goals)
        att = self.prover.critique(att)
        return {"pillar": "constitutional_prover", **att.to_dict()}

    def demo_bundle(self) -> Dict[str, Any]:
        """Runnable demo across all pillars on toy data + open-problem attempt."""
        seqs = [
            (1, 2, 4, 5, 10, 11, 13, 14),  # 3-AP free example-ish
            (1, 2, 4, 5, 8),
            (3, 4, 6, 7, 12, 13, 15, 16),
        ]
        comb = self.combinatorial_sequence_analysis(seqs)
        dens = self.quantum_algebra_proxy([1, 2, 3, 1, 2, 4, 1, 3, 2])
        # points: Parikh rank-2 projections as 2D points
        points = [(float(len(s)), float(sum(s))) for s in seqs]
        tda = self.topology_analysis(points=points, values_1d=[len(s) for s in seqs], radius=5.0)
        proof = self.constitutional_attempt(
            "r3-asymptotic",
            "Determine the order of magnitude of r_3(N).",
            "combinatorics",
            sketch="Use Parikh fingerprints of AP-free sets as heuristic features only.",
            gaps=[
                "No new upper/lower bound proved",
                "No Lean formalization",
                "Toy TDA on 3 points is not moduli geometry",
            ],
            lean_goals=["theorem r3_order : False -- placeholder, do not claim"],
        )
        return {
            "engine": "MathFrontierPipeline",
            "combinatorial": comb,
            "density_ops": dens,
            "tda": tda,
            "constitutional": proof,
            "verdict": (
                "Machinery exercised on toy/open inputs. "
                "No open problem marked MACHINE_CHECKED."
            ),
        }
