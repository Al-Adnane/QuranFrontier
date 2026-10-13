
"""Constitutional math-reasoning module (repurposed CQRF machinery).

Not a claim that CQRF solves open problems. Tools + status lattice + critic.
"""
from .parikh_map import ParikhHomomorphism, sequence_to_parikh, monoid_invariants
from .density_ops import transition_density, spectral_gap_proxy
from .tda_lite import vietoris_rips_betti0, persistence_pairs_1d
from .constitutional_prover import ConstitutionalProver, ProofAttempt, AttemptStatus
from .pipeline import MathFrontierPipeline
from .lean_bridge import check_lean_snippet, checker_for_problem, LEAN_AVAILABLE, LeanResult
from .mcts import MCTSProofSearch, MCTSNode, CreativeSandbox

__all__ = [
    "ParikhHomomorphism",
    "sequence_to_parikh",
    "monoid_invariants",
    "transition_density",
    "spectral_gap_proxy",
    "vietoris_rips_betti0",
    "persistence_pairs_1d",
    "ConstitutionalProver",
    "ProofAttempt",
    "AttemptStatus",
    "MathFrontierPipeline",
    "check_lean_snippet", "checker_for_problem", "LEAN_AVAILABLE", "LeanResult",
    "MCTSProofSearch", "MCTSNode", "CreativeSandbox",
]
