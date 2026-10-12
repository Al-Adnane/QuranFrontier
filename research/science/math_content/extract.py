"""Recover the mathematics a source file actually carries.

For each model-bearing Python file this extracts:

* the named framework, model id, domain and scholarly tier;
* the mathematical structures declared by ``get_mathematical_structures()``;
* the equations stated in the module documentation, as (LHS, RHS) pairs;
* the algebraic objects the code constructs (matrices, graphs, chains,
  distributions, ...);
* the invariants the code computes (Betti numbers, spectral gaps, entropy,
  Lyapunov exponents, ...);
* the branches of mathematics the file invokes.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# ── mathematical object vocabulary, grouped by discipline ────────────────
DISCIPLINES: Dict[str, List[str]] = {
    "algebra": ["group", "ring", "field", "homomorphism", "isomorphism",
                "category", "functor", "monad", "operad", "vector space",
                "linear map", "eigenvalue", "tensor product"],
    "topology": ["topological space", "manifold", "simplicial complex",
                 "chain group", "homology", "cohomology", "betti number",
                 "euler characteristic", "homotopy", "bundle", "sheaf",
                 "topos", "persistent homology", "morse theory", "stratified",
                 "intersection homology", "cobordism"],
    "analysis": ["markov chain", "absorbing", "stationary distribution",
                 "spectral gap", "mixing time", "martingale", "poisson",
                 "diffusion", "langevin", "heat equation", "burgers equation",
                 "navier-stokes", "wave equation", "schrodinger",
                 "hamiltonian", "lagrangian", "dynamical system", "chaos",
                 "lyapunov", "periodic orbit", "conservation law"],
    "probability": ["probability space", "probability distribution",
                    "bayesian", "posterior", "prior", "likelihood",
                    "bellman", "entropy", "mutual information", "divergence",
                    "expectation", "variance", "large deviation",
                    "stochastic dominance", "credible interval"],
    "optimization": ["optimization", "convex", "gradient descent", "pareto",
                     "dominance", "linear programming", "constraint",
                     "feasible set", "multi-objective", "kkt",
                     "stochastic control", "optimal stopping",
                     "mechanism design", "incentive compatibility"],
    "geometry": ["geometry", "geodesic", "metric space", "curvature",
                 "riemannian", "symplectic", "symmetry", "mirror symmetry",
                 "duality", "langlands", "conformal", "hilbert space",
                 "rkhs", "reproducing kernel", "fractal", "self-similar"],
    "information": ["information", "entropy", "shannon",
                    "kolmogorov complexity", "mutual information",
                    "information bottleneck", "rate-distortion",
                    "channel capacity", "compression"],
    "numerics": ["finite element", "finite difference", "discretization",
                 "convergence order", "condition number", "least squares",
                 "newton", "eigen-decomposition", "solver", "iteration"],
    "control": ["control", "pid", "lyapunov", "stability", "feedback",
                "observer", "controllability", "state space", "robustness"],
    "logic": ["logic", "modal", "necessity", "possibility", "propositional",
              "predicate", "tetralemma", "seven-valued", "truth value",
              "validity", "soundness"],
    "game_theory": ["game theory", "strategy", "payoff", "nash equilibrium",
                    "cooperative game", "mechanism", "auction", "incentive"],
    "network_science": ["graph", "network", "degree distribution",
                        "centrality", "betweenness", "pagerank",
                        "community detection", "percolation", "scale-free",
                        "max-flow", "min-cut", "pathfinding", "spanning tree"],
    "combinatorics": ["partition", "permutation", "binomial",
                      "inclusion-exclusion", "hypergraph", "design"],
    "social": ["utility", "welfare", "social choice", "preference",
               "fairness", "fair division", "justice", "harm"],
    "linguistics": ["morpholog", "root", "stem", "semantic field", "synset",
                    "grammar", "phonolog", "tokeniz", "corpus", "discriminant",
                    "ergodic"],
}

# Equation pattern: LHS symbol or call, then a relation, then RHS.
_EQ_RE = re.compile(
    r"([A-Za-z\u0391-\u03a9][A-Za-z0-9_^{}\(\),\\\s\.\|]{0,40}?)\s*"
    r"(?:=|:=|≡|≈|∝|→)\s*"
    r"([^\n]{1,90})"
)
_MATHY = re.compile(r"[=<>∝∑∏∫√∂∇∈⊆≡≈→∞παβγδλμσθφω]")
# an assignment that merely stores a literal string/bool is not an equation
_TRIVIAL_LHS = re.compile(r"^[A-Z_]{3,}$")
_MATH_MODULES = {"numpy", "scipy", "networkx", "sympy", "math",
                 "itertools", "fractions", "random", "statistics"}


@dataclass
class MathContent:
    """The mathematics a single file actually carries."""

    path: str
    framework: str = ""
    model_id: str = ""
    domain: str = ""
    tier: str = ""
    structures: List[str] = field(default_factory=list)
    equations: List[Tuple[str, str]] = field(default_factory=list)
    objects: List[str] = field(default_factory=list)
    invariants: List[str] = field(default_factory=list)
    disciplines: List[str] = field(default_factory=list)
    imports_math: List[str] = field(default_factory=list)
    n_math_fns: int = 0

    def is_empty(self) -> bool:
        return not (self.structures or self.equations or self.objects
                    or self.invariants)


def _disciplines_for(text: str) -> List[str]:
    """Which branches of mathematics the text invokes."""
    low = text.lower()
    hits = []
    for disc, terms in DISCIPLINES.items():
        for t in terms:
            if t in low:
                hits.append(disc)
                break
    return hits


def _objects_constructed(source: str) -> List[str]:
    """Algebraic objects the code builds (detected from literal patterns)."""
    low = source.lower()
    patterns = {
        "matrix / linear operator": ("np.array", "np.zeros", "np.eye",
                                      "linalg.", "matrix ="),
        "graph": ("networkx.", "nx.graph", "add_edge", "add_node"),
        "simplicial complex": ("simplex", "simplices", "face =",
                               "boundary_matrix"),
        "chain complex / homology": ("chain", "_rank", "betti", "homology"),
        "probability distribution": ("prior", "posterior", "likelihood",
                                     "np.random", "dist ="),
        "state space / transition": ("state", "transition", "absorbing"),
        "kernel / eigenbasis": ("kernel", "basis", "orthonormal", "eigvec"),
        "partition of shares": ("shares", "awl", "radd", "heirs"),
        "ODE / dynamical system": ("ode", "differential", "solve_ivp",
                                   "deriv"),
    }
    return [label for label, needles in patterns.items()
            if any(n in low for n in needles)]


def _invariants_returned(source: str) -> List[str]:
    """Named invariants the code computes as outputs."""
    low = source.lower()
    patterns = {
        "Betti numbers": ("betti", "beta_"),
        "Euler characteristic": ("euler_characteristic", "chi ="),
        "spectral gap": ("spectral_gap",),
        "stationary distribution": ("stationary", "equilibrium", "fixed_point"),
        "Shannon entropy": ("entropy",),
        "Lyapunov exponent": ("lyapunov",),
        "eigenvalue spectrum": ("eigvals", "eigenvalue", "spectrum"),
        "PageRank / centrality": ("pagerank", "centrality", "betweenness"),
        "power-law exponent": ("zipf", "gamma =", "power_law"),
        "synchrony order parameter": ("order_parameter", "coherence"),
        "rank / nullity": ("nullity", "null_space"),
    }
    return [label for label, needles in patterns.items()
            if any(n in low for n in needles)]


def extract_math_content(path: str, source: str) -> MathContent:
    """Recover the mathematics a Python source file actually carries."""
    mc = MathContent(path=path)
    try:
        tree = ast.parse(source)
    except SyntaxError:
        tree = None

    if tree is not None:
        # framework/domain/tier are frequently assigned inside __init__
        # (self.framework = "...") rather than at class level.
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                # (a) self.framework = "..." form
                targets = node.targets
                if isinstance(node.value, ast.Constant) and \
                        isinstance(node.value.value, str):
                    val = node.value.value
                    for t in targets:
                        if isinstance(t, ast.Attribute) and \
                                isinstance(t.value, ast.Name) and \
                                t.value.id == "self":
                            if t.attr == "framework" and not mc.framework:
                                mc.framework = val
                            elif t.attr == "name" and not mc.framework:
                                mc.framework = val
                            elif t.attr == "domain" and not mc.domain:
                                mc.domain = val
                            elif t.attr in ("tier",) and not mc.tier:
                                mc.tier = val
                # (b) module-level NAME = "..." form
                for t in targets:
                    if isinstance(t, ast.Name) and \
                            isinstance(node.value, ast.Constant):
                        val = node.value.value
                        if not isinstance(val, str):
                            continue
                        nm = t.id
                        if nm == "framework" and not mc.framework:
                            mc.framework = val
                        elif nm == "model_id" and not mc.model_id:
                            mc.model_id = val
                        elif nm == "domain" and not mc.domain:
                            mc.domain = val
                        elif nm in ("SCHOLARLY_TIER", "tier") and not mc.tier:
                            mc.tier = val
            if isinstance(node, ast.FunctionDef):
                if "mathematical_structure" in node.name.lower():
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Constant) and \
                                isinstance(sub.value, str) and len(sub.value) > 8:
                            mc.structures.append(sub.value)
                if any(isinstance(s, (ast.BinOp, ast.Compare))
                       for s in ast.walk(node)):
                    mc.n_math_fns += 1
            if isinstance(node, ast.ImportFrom) and node.module:
                if node.module.split(".")[0] in _MATH_MODULES:
                    mc.imports_math.append(node.module)
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.split(".")[0] in _MATH_MODULES:
                        mc.imports_math.append(a.name)

    head = source[:8000]
    seen: set = set()
    for raw in head.splitlines():
        s = raw.strip().lstrip("#").strip()
        if not s or len(s) > 130 or not _MATHY.search(s):
            continue
        m = _EQ_RE.search(s)
        if not m:
            continue
        lhs, rhs = m.group(1).strip(), m.group(2).strip()
        if len(lhs) < 2 or not rhs or (lhs, rhs) in seen:
            continue
        # Reject constant bindings (SOURCE = "Quran 4:11", bool = False).
        if _TRIVIAL_LHS.match(lhs):
            continue
        if rhs.startswith(('"', "'")) and "(" not in rhs:
            continue
        if rhs.strip() in ("True", "False", "None", "0", "1", "{}"):
            continue
        seen.add((lhs, rhs))
        mc.equations.append((lhs, rhs))

    mc.objects = _objects_constructed(source)
    mc.invariants = _invariants_returned(source)
    mc.disciplines = _disciplines_for(
        " ".join([mc.framework] + mc.structures +
                 [f"{a} = {b}" for a, b in mc.equations]))
    return mc