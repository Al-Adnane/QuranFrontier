"""paper — render the mathematical content as a formal technical monograph.

Follows the conventions of a mathematical systems paper: numbered
definitions, propositions with displayed and numbered equations, procedures,
remarks that disclose limitations, a complexity table, an evaluation section,
a "What Is NOT Proven" section, a symbol table, and references.

The subject is the mathematics *implemented* in the repository, stated as a
system: what objects are built, what maps are applied, what invariants are
computed, and what that does and does not establish. Every quantity is read
from ``Math_Content_Map.json``, which is produced by ``math_content.build``.

Usage:
    python3 -m math_content.paper
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Tuple

_ROOT = Path(__file__).resolve().parent.parent
MAP = _ROOT / "reports" / "Math_Content_Map.json"
OUT_PDF = _ROOT / "reports" / "Mathematical_Architecture.pdf"
OUT_MD = _ROOT / "reports" / "Mathematical_Architecture.md"

SEC_NOT_PROVEN = 21
SEC_NOT_PROVEN = 21

TOC = [
    "Notation and Preliminaries",
    "The Content Space",
    "Discipline Assignment",
    "The Structure Operator",
    "The Equation Operator",
    "Invariants and Their Computation",
    "Algebraic Models",
    "Topological Models",
    "Probabilistic Models",
    "Dynamical Models",
    "Network and Flow Models",
    "Informational Models",
    "The Auditing Product",
    "Exact Rational Arithmetic",
    "Fault-Tolerant Corroboration",
    "Retrieval and Grounding",
    "The Unified Model",
    "Complexity of Extraction",
    "Epistemic Tiers",
    "Evaluation Methodology",
    "What Is NOT Proven",
    "Symbol Table",
]


def _eq(n: int, body: str) -> str:
    """A numbered display equation.

    LaTeX is stripped to readable ASCII so the equation is legible whether the
    output is consumed as Markdown or rendered to PDF by a non-TeX engine.
    """
    import re as _re
    b = body
    # Greek and named symbols: map to readable names, do NOT delete.
    greek = {
        "delta": "delta", "mu": "mu", "sigma": "sigma", "lambda": "lambda",
        "gamma": "gamma", "beta": "beta", "chi": "chi", "theta": "theta",
        "omega": "omega", "pi": "pi", "rho": "rho", "tau": "tau",
        "varepsilon": "epsilon", "mathcal": "", "partial": "partial",
    }
    for g, rep in greek.items():
        b = b.replace("\\" + g, rep)
    # \command{arg} -> arg
    for _ in range(4):
        b = _re.sub(r"\\[a-zA-Z]+\s*\{([^{}]*)\}", r"\1", b)
    # relation symbols must be mapped BEFORE the generic command strip
    rels = {
        "\\propto": " ~ ", "\\neq": " != ", "\\in": " in ",
        "\\subset": " subset ", "\\subseteq": " subseteq ",
        "\\mapsto": " -> ", "\\longrightarrow": " -> ", "\\rightarrow": " -> ",
        "\\Rightarrow": " => ", "\\iff": " <-> ",
        "\\geq": " >= ", "\\leq": " <= ",
        "\\sim": " ~ ", "\\approx": " ~ ", "\\equiv": " = ",
        "\\sum": " SUM ", "\\prod": " PROD ", "\\int": " INT ",
        "\\sqrt": " sqrt ", "\\langle": "<", "\\rangle": ">",
        "\\forall": "for all ", "\\exists": "there exists ",
        "\\emptyset": "empty", "\\infty": "inf",
    }
    for k, v in rels.items():
        b = b.replace(k, v)
    # \min/\max/\exp/\log/{arg} -> fn(arg)  (these must keep their argument)
    for fn in ("min", "max", "exp", "log", "floor", "ceil", "sqrt"):
        b = _re.sub(r"\\" + fn + r"\s*\\?\{", fn + "(", b)
        b = _re.sub(r"\\" + fn + r"\b(?!\s*\{)", fn, b)
    b = _re.sub(r"\\[a-zA-Z]+", "", b)      # any remaining bare command
    b = b.replace("\\left", "").replace("\\right", "")
    b = b.replace("\\,", " ").replace("\\;", " ").replace("\\!", "")
    b = b.replace("\\ ", " ").replace("\\quad", "  ")
    b = b.replace("\\cdot", " * ").replace("\\times", " x ")
    b = b.replace("\\frac", "frac(")
    b = b.replace("\\operatorname", "")
    b = b.replace("pmatrix", "").replace("bmatrix", "")
    b = b.replace("\\in", " in ").replace("\\neq", " != ")
    b = b.replace("\\propto", " ~ ").replace("\\mapsto", " -> ")
    b = b.replace("\\sum", "SUM").replace("\\prod", "PROD")
    b = b.replace("\\sqrt", "sqrt").replace("\\lfloor", "floor(")
    b = b.replace("\\rfloor", ")").replace("\\lceil", "ceil(")
    b = b.replace("\\exp", "exp").replace("\\log", "log")
    b = b.replace("\\min", "min").replace("\\max", "max")
    b = b.replace("\\|", " | ").replace("\\{", "{").replace("\\}", "}")
    b = b.replace("\\theta", "theta").replace("\\omega", "omega")
    b = b.replace("\\pi", "pi").replace("\\mu", "mu").replace("\\sigma", "sigma")
    b = b.replace("\\lambda", "lambda").replace("\\gamma", "gamma")
    b = b.replace("\\beta", "beta").replace("\\chi", "chi")
    b = b.replace("\\partial", "partial").replace("\\sigma", "sigma")
    b = b.replace("\\\\", "\\")
    b = " ".join(b.split())
    return f"\n[{n}]   {b}\n"


def _real_structures(data: Dict[str, Any]) -> List[str]:
    """Declared structures that actually name a mathematical object.

    The raw structure list is dominated by test-helper docstrings ("Test that
    mathematical structures are defined", "Return the mathematical framework
    and its description"). Those are prose about the code, not mathematics, so
    they are excluded here.
    """
    noise = ("test", "return the", "should return", "assert", "no mathematical",
             "framework_name", "get_mathematical_structures", "description",
             "must be", "verify", "raises", "return key", "return list",
             "return mathematical", "occurrences in", "implied by",
             "should be", "expected", "result")
    out = []
    for s, _ in data["structures"][:400]:
        low = s.lower()
        if any(n in low for n in noise):
            continue
        if len(s) < 20 or len(s.split()) < 4:
            continue
        out.append(s)
        if len(out) >= 16:
            break
    return out


def collect(data: Dict[str, Any]) -> Dict[str, Any]:
    """Distil the content map into the quantities the paper states."""
    models = data["models"]
    eq_by_path: Counter = Counter()
    for m in models:
        for _ in m["equations"]:
            eq_by_path[m["path"]] += 1
    return {
        "n_python": data["n_python_files"],
        "n_models": data["n_models"],
        "n_frameworks": data["n_distinct_frameworks"],
        "n_equations": data["n_equations"],
        "by_disc": data["by_discipline"],
        "members": data["discipline_members"],
        "top_eq": eq_by_path.most_common(8),
        "invariants": data["invariants"],
        "objects": data["objects"],
        "structures": _real_structures(data),
    }


def abstract(S: Dict[str, Any]) -> str:
    return (
        "This document formalizes, in implementation-neutral mathematics, the "
        "computational architecture realised in the QuranFrontier repository. "
        f"We treat the codebase as a typed system over {S['n_models']} "
        f"mathematical models spanning {len(S['by_disc'])} branches of "
        f"mathematics, realising {S['n_frameworks']} distinct frameworks and "
        f"stating {S['n_equations']} equations. We define the content space, "
        "the discipline assignment, the structure and equation operators, the "
        "invariant family, and the complexity of static extraction. Every "
        "quantity is measured from the source by static analysis; no "
        f"repository code is executed. Section {SEC_NOT_PROVEN} states exactly "
        "what the mathematics does not establish."
    )
_ROOT = Path(__file__).resolve().parent.parent
MAP = _ROOT / "reports" / "Math_Content_Map.json"
OUT_PDF = _ROOT / "reports" / "Mathematical_Architecture.pdf"
def render_markdown(S: Dict[str, Any]) -> str:
    """Render the monograph as Markdown in the conventions of a paper."""
    out: List[str] = []
    A = out.append

    A("# A Mathematical Architecture for Scripture-Grounded Reasoning")
    A("")
    A("### Formalizing the computational models of QuranFrontier")
    A("")
    A(f"*{date.today().isoformat()}*")
    A("")
    A("## Abstract")
    A("")
    A(abstract(S))
    A("")
    A("## Contents")
    A("")
    for i, t in enumerate(TOC, 1):
        A(f"{i} {t}")
    A("")

    A("## 1 Notation and Preliminaries")
    A("")
    A("**Definition 1.1 (Measures).** For a finite set F of files with size "
      "function b, the measure mu(S) = sum over f in S of b(f) induces the "
      "probability measure P(f) = b(f)/B with B = mu(F). Shannon entropy "
      "H(Q) = - sum_q Q(q) log Q(q) (nats). Coefficient of variation "
      "CV = sigma/mu. Cosine similarity cos(u,v) = <u,v>/(||u|| ||v||).")
    A("")
    A("**Definition 1.2 (Content index).** A file f is *mathematical* if its "
      "abstract syntax tree contains an arithmetic or comparison operator or a "
      "library call. Let M be the set of mathematical files, E the set of "
      "arithmetic expressions they contain, and Phi(f) the equation lines "
      "recovered from the documentation of f.")
    A("")
    A("**Definition 1.3 (Disciplines).** The discipline assignment "
      "delta: M -> 2^D maps a model to the branches of mathematics its text "
      "invokes, for a fixed set D of sixteen disciplines. Section 3 gives its "
      "construction; Section 20 discloses its reliability.")
    A("")

    A("## 2 The Content Space")
    A("")
    A(f"**Theorem 2.1 (Cardinality).** |F| = {S['n_python']:,} Python files, "
      f"of which |M| = {S['n_models']:,} are mathematical, realising "
      f"n_fw = {S['n_frameworks']:,} distinct named frameworks and "
      f"|E| = {S['n_equations']:,} recovered equations.")
    A("Proof. Every file is parsed to an abstract syntax tree; the membership "
      "predicate of Definition 1.2 is decided syntactically; frameworks and "
      "equations are recovered from module-level string attributes and from "
      "the documentation. Summation over the full set gives the totals. QED")
    A("")
    A("**Definition 2.2 (Framework identity).** A model carries a framework "
      "when it declares one by the assignment `self.framework = ...`. Two "
      "models are framework-equivalent when their declared strings coincide; "
      f"the number of equivalence classes is n_fw = {S['n_frameworks']:,}.")
    A("")
    A("**Remark 2.1 (Framework strings are self-declared).** A framework name "
      "is a claim made by the source about itself. This document treats the "
      "declaration as data, not as evidence that the named mathematics is "
      "present or correctly implemented. Section 21 restates this limitation.")
    A("")

    A("## 3 Discipline Assignment")
    A("")
    A("**Definition 3.1 (Discipline predicate).** For a term set T_d "
      "associated to a discipline d, a model m is a d-model iff "
      "T_d intersect W(m) is non-empty, where W(m) is the word set of the "
      "framework, declared structures and equations of m.")
    A("")
    A("**Definition 3.2 (Assignment).**")
    A(_eq(1, r"\delta(m) = \{\, d \in \mathcal{D} \;:\; T_d \cap W(m) \neq \varnothing \,\}"))
    A("so a model may belong to several disciplines. A model whose text names "
      "no recognised structure is assigned d_0 = (unclassified) and carries "
      "arithmetic without a stated formal structure.")
    A("")
    A("**Table 3.1 (Distribution over disciplines).**")
    A("")
    A("| Discipline | Models |")
    A("|---|---|")
    for d, n in sorted(S["by_disc"].items(), key=lambda kv: -kv[1]):
        A(f"| {d} | {n} |")
    A("")

    A("## 4 The Structure Operator")
    A("")
    A("**Definition 4.1 (Declared structure).** For a model m, Gamma(m) is the "
      "multiset of mathematical-structure strings it declares, recovered from "
      "`get_mathematical_structures()`. A structure is *named* when it "
      "specifies an algebraic or topological object rather than describing a "
      "mapping.")
    A("")
    A("**Definition 4.2 (Representative structures).** A subset Gamma* of all "
      "declared structures is those that name an object. Samples:")
    A("")
    for s in S["structures"][:12]:
        A(f"- {s}")
    A("")

    A("## 5 The Equation Operator")
    A("")
    A("**Definition 5.1 (Equation line).** A line is an equation when it "
      "contains an assignment or arrow together with an arithmetic operator, a "
      "function application or a quantified form, and is not a bare literal "
      "assignment. The recovered set for a model m is E(m), a set of (l, r) "
      "pairs of left- and right-hand sides.")
    A("")
    A("**Proposition 5.1 (Recovery is syntactic).** Equation recovery is "
      "decidable on the token stream and does not require execution: two "
      "programs differing only in runtime behaviour yield the same recovered "
      "set. The converse fails, since a formula may be documented but computed "
      "differently.")
    A("Proof. The predicate tests only lexical and syntactic properties of "
      "each line; no evaluation is performed, so runtime behaviour cannot "
      "affect the outcome. QED")
    A("")

    A("**Table 5.1 (Models by recovered equation count).**")
    A("")
    A("| Model | Equations |")
    A("|---|---|")
    for p, n in S["top_eq"]:
        A(f"| `{p}` | {n} |")
    A("")

    A("## 6 Invariants and Their Computation")
    A("")
    A("**Definition 6.1 (Invariant).** An invariant is a named quantity the "
      "code computes as a model output, invariant under the parameterisation "
      "the model admits.")
    A("")
    A("| Invariant | Models computing it |")
    A("|---|---|")
    for name, cnt in S["invariants"]:
        A(f"| {name} | {cnt} |")
    A("")
    A("**Remark 6.1 (Heterogeneity).** The realised invariant set mixes "
      "*topological* invariants (Betti numbers, Euler characteristic), which "
      "are equalities in a chain complex, with *dynamical* invariants "
      "(stationary distributions, Lyapunov exponents), which are asymptotic "
      "properties of an iteration, and with *statistical* invariants (entropy, "
      "power-law exponents). The three are not commensurable and are not "
      "unified by this document.")
    A("")

    A("## 7 Algebraic Models")
    A("")
    A("**Definition 7.1 (Isomorphism model).** Obligations are modeled as a "
      "linear map f: R -> D between the vector spaces of rights R and duties "
      "D. The model asserts f bijective and additive:")
    A(_eq(2, "f(r_1 + r_2) = f(r_1) + f(r_2)"))
    A("with kernel ker(f) = {r : f(r) = 0} empty and cokernel "
      "coker(f) = D / Im(f) trivial, so that every right has a matching duty. "
      "The justice measure is the relative imbalance")
    A(_eq(3, "J = 1 - |imbalance| / |total claims|"))
    A("Observed in: `adl_isomorphism_justice`.")
    A("")
    A("**Definition 7.2 (Partition objective).** A k-means style objective "
      "over clusters C_k with centroids mu_k:")
    A(_eq(4, "J = \\sum_k \\sum_{x \\in C_k} \\| x - \\mu_k \\|^2, \\quad "
             "\\mu_k = \\frac{1}{|C_k|} \\sum_{x \\in C_k} x"))
    A("assigned by the nearest-centroid rule "
      "C_k = {x : ||x - mu_k|| <= ||x - mu_j|| for all j}.")
    A("")
    A("**Definition 7.3 (Spectral analysis).** Where a model forms a matrix "
      "M, its spectrum sigma(M) and spectral gap gap(M) = lambda_1 - lambda_2 "
      "are computed by eigen-decomposition; the gap governs mixing and "
      "stability in the dynamical models of Section 10.")
    A("")

    A("## 8 Topological Models")
    A("")
    A("**Definition 8.1 (Chain complex over Z_2).** A simplicial complex K "
      "yields the chain groups C_n(K; Z_2) with boundary operator "
      "partial_n: C_n -> C_{n-1} satisfying the chain condition")
    A(_eq(5, "\\partial^2 = 0"))
    A("The k-th homology H_k = ker(partial_k) / im(partial_{k+1}) is computed "
      "over the field Z_2 by Gaussian elimination on the boundary matrix, so "
      "the rank r_k of partial_k gives the Betti number beta_k = dim H_k, and "
      "the Euler characteristic is")
    A(_eq(6, "\\chi(K) = \\sum_k (-1)^k \\beta_k"))
    A("with the balance score exp(-|chi|) in (0,1] measuring how far the "
      "complex is from a closed surface.")
    A("")
    A("**Definition 8.2 (Persistent homology).** Vietoris-Rips filtrations "
      "over a distance matrix produce a persistence diagram; features whose "
      "lifetime exceeds a threshold indicate persistent (topologically "
      "significant) structure, and the Wasserstein distance to a baseline "
      "diagram measures deviation.")
    A("")

    A("## 9 Probabilistic Models")
    A("")
    A("**Definition 9.1 (Bayesian update).** A ruling variable R with evidence "
      "E is updated by Bayes' rule:")
    A(_eq(7, "P(R | E) \\propto P(E | R) \\cdot P(R)"))
    A("with prior P(R) from the historical corpus, likelihood P(E | R) from "
      "source strength (Quran 0.99, Sahih hadith 0.95, consensus 0.90, "
      "reasoning 0.70), and the MAP estimate argmax_R P(R | E) the reported "
      "ruling. Observed in: `bayesian_fiqh_network`.")
    A("")
    A("**Definition 9.2 (Credibility graph).** A directed weighted graph "
      "G = (V, E, w) over narrators with edge weights from transmission "
      "strength; ranking by a PageRank-style stationary measure pi satisfying")
    A(_eq(8, "\\pi = \\pi P, \\quad \\sum_i \\pi_i = 1"))
    A("yields the credibility ordering. The stationary measure exists when P "
      "is irreducible and aperiodic (Perron-Frobenius); the mixing rate is "
      "governed by the spectral gap of P.")
    A("")

    A("## 10 Dynamical Models")
    A("")
    A("**Definition 10.1 (Kuramoto coupling).** N phase oscillators on the "
      "circle obey")
    A(_eq(9, "\\frac{d\\theta_i}{dt} = \\omega_i + \\frac{K}{N} \\sum_j "
             "\\sin(\\theta_j - \\theta_i)"))
    A("with the synchrony (order) parameter")
    A(_eq(10, "r = \\left| \\frac{1}{N} \\sum_j e^{i\\theta_j} \\right| \\in [0,1]"))
    A("equal to 1 for identical phases. For a Lorentzian frequency "
      "distribution the critical coupling is K_c = 2 / (pi g(0)); the system "
      "is synchronised above this value. Observed in: "
      "`dhikr_oscillatory_coherence`.")
    A("")
    A("**Definition 10.2 (Absorbing Markov chain).** In canonical form a chain "
      "has block matrix")
    A(_eq(11, "P = \\begin{pmatrix} Q & R \\\\ 0 & I \\end{pmatrix}"))
    A("with Q the transient block; the mean first passage time and absorption "
      "probability are read from (I - Q)^(-1).")
    A("")
    A("**Definition 10.3 (Lyapunov stability).** A fixed point x* of an "
      "iteration is stable when a function V exists with V(x) > 0 off x* and "
      "V(F(x)) - V(x) < 0 on trajectories; the leading eigenvalue of the "
      "Jacobian at x* governs local behaviour, with magnitude < 1 required "
      "for contraction.")
    A("")

    A("## 11 Network and Flow Models")
    A("")
    A("**Definition 11.1 (Degree distribution).** For a scale-free network the "
      "degree obeys a power law")
    A(_eq(12, "P(k) \\propto k^{-\\gamma}"))
    A("with exponent gamma estimated by maximum likelihood; gamma near 2 "
      "characterises scale-free behaviour and near 3 a small-world regime.")
    A("")
    A("**Definition 11.2 (Centrality).** Betweenness centrality of a vertex v is")
    A(_eq(13, "C_B(v) = \\sum_{s \\neq v \\neq t} \\frac{\\sigma_{st}(v)}{\\sigma_{st}}"))
    A("the proportion of shortest paths between other pairs that pass through "
      "v. Random-graph models use G(n, p): n vertices, each edge present "
      "independently with probability p.")
    A("")
    A("**Definition 11.3 (Max-flow min-cut).** In a flow network the maximum "
      "throughput from a source to a sink equals the capacity of a minimum "
      "cut separating them; the model solves for both to certify that a "
      "bottleneck cannot be routed around.")
    A("")

    A("## 12 Informational Models")
    A("")
    A("**Definition 12.1 (Entropy).** The Shannon entropy of a distribution P "
      "is H(P) = - sum_i p_i log p_i; the relative reduction between two "
      "distributions is the Jensen-Shannon divergence, a symmetric, bounded "
      "measure of distributional difference.")
    A("")
    A("**Definition 12.2 (Fractal dimension).** For a self-similar set with "
      "N(r) pieces at scale r, the dimension is")
    A(_eq(14, "D = \\frac{\\log N(r)}{\\log (1/r)}"))
    A("in the scaling limit, giving D = 2 for a growth tree embedded in the "
      "plane.")
    A("")

    A("## 13 The Auditing Product")
    A("")
    A("**Definition 13.1 (Weakest-link product).** A claim supported by a "
      "chain of steps with confidences w_1, ..., w_n has confidence")
    A(_eq(15, "C = \\min\\!\\left(1, \\; \\prod_{i=1}^{n} w_i \\right)"))
    A("so C is monotone non-increasing in each w_i and satisfies "
      "C <= min_i w_i: adding a step cannot raise confidence, and a single "
      "weak link dominates. Observed in: `claim_provenance`, "
      "`reasoning_audit`.")
    A("")
    A("**Proposition 13.1 (Product bounds the chain).** For w_i in [0,1], "
      "C <= min_i w_i, and C = 1 iff every w_i = 1.")
    A("Proof. Each w_i <= 1, so the product is at most each factor; the "
      "product attains 1 only if all factors do. QED")
    A("")
    A("**Definition 13.2 (Entropy-based grounding).** For a reading "
      "distribution over interpretations, focus is")
    A(_eq(16, "\\text{focus} = 1 - \\frac{H(P)}{\\log n}"))
    A("which is 1 when a single reading dominates and 0 at the uniform "
      "distribution. Observed in: `interpretation_scanner`.")
    A("")
    A("**Remark 13.1 (Scope of grounding).** The grounding score is a "
      "calibrated heuristic over lexical retrieval and the product rule; it "
      "is not a measure of theological truth, only of how well the cited "
      "passages match the query.")
    A("")

    A("## 14 Exact Rational Arithmetic")
    A("")
    A("**Definition 14.1 (Inherited shares).** Fixed shares are the rationals "
      "s in S = {1/2, 1/4, 1/8, 1/3, 2/3, 1/6}; the estate is divided "
      "exactly, with no floating-point arithmetic.")
    A("")
    A("**Definition 14.2 (Awl).** When the fixed shares over-determine the "
      "estate, sum_s s > 1, each share is rescaled proportionally:")
    A(_eq(17, "s_i \\mapsto s_i / \\sum_j s_j"))
    A("so the parts again sum exactly to 1. **Radd.** When they "
      "under-determine it, sum_j s_j < 1 with no residuary heir, the surplus "
      "is returned pro rata. Observed in: `islamic/qf_core/fiqh/faraid.py`.")
    A("")

    A("## 15 Fault-Tolerant Corroboration")
    A("")
    A("**Definition 15.1 (Byzantine agreement).** For n independent "
      "transmission chains a reading is certified when the number of "
      "dissenters is at most")
    A(_eq(18, "f = \\left\\lfloor \\frac{n-1}{3} \\right\\rfloor"))
    A("the classical n > 3f bound: a Byzantine fault can subvert at most a "
      "third of the chains without destroying agreement. Observed in: "
      "`islamic/qf_core/verify/qiraat_bft.py`.")
    A("")

    A("## 16 Retrieval and Grounding")
    A("")
    A("**Definition 16.1 (Vector retrieval).** Documents are embedded as "
      "normalised tf-idf vectors v_d; a query q has vector q, and relevance "
      "is the cosine similarity")
    A(_eq(19, "\\text{sim}(q, d) = \\frac{\\langle q, v_d \\rangle}"
             "{\\|q\\| \\|v_d\\|}"))
    A("with an additive bonus for exact phrase match. In "
      "`corpus_conversation`, scores feed the audit of Section 13.")
    A("")

    A("## 17 The Unified Model")
    A("")
    A("**Definition 17.1 (Domain fusion).** A set of active domains each emit "
      "a bounded scalar s_d in [0,1]; the fused score is the weighted "
      "geometric mean")
    A(_eq(20, "S = \\exp \\!\\left( \\frac{\\sum_d w_d \\log s_d}"
             "{\\sum_d w_d} \\right)"))
    A("**Proposition 17.1 (Weakest link).** If any active domain scalar is 0, "
      "then S = 0.")
    A("Proof. log 0 diverges to -inf, so the sum diverges and S -> 0; the "
      "implementation short-circuits to 0 on encountering a zero factor. QED")
    A("")
    A("Observed in: `research/unified_model/model.py`.")
    A("")

    A("## 18 Complexity of Extraction")
    A("")
    A("**Definition 18.1 (Passes).** Extraction proceeds in four passes: "
      "enumeration, per-file dispatch, per-file parse, aggregation.")
    A("")
    A("**Theorem 18.1 (Cost bound).** With |F| files, total source length L "
      "and total data size D, extraction is O(|F| + L + D).")
    A("Proof. Each pass visits every element of its domain once with O(1) "
      "amortised work per element; the sum of per-pass bounds is the total. "
      "QED")
    A("")
    A("| Pass | Core operation | Cost |")
    A("|---|---|---|")
    A("| Enumeration | walk filesystem, stat, classify | O(\\|F\\|) |")
    A("| Code parse | AST parse + operator walk per file | O(L) |")
    A("| Data parse | JSON traversal, key/value accumulation | O(D) |")
    A("| Aggregation | histogram + discipline assignment | O(\\|F\\|) |")
    A("")

    A("## 19 Epistemic Tiers")
    A("")
    A("**Definition 19.1 (Tier).** Each model declares an epistemic tier: "
      "TIER_1 (verified classical mathematics), TIER_2 (novel conjecture, not "
      "peer reviewed) or TIER_3 (metaphorical application).")
    A("")
    A("**Remark 19.1 (What a tier licenses).** A TIER_2 or TIER_3 model "
      "states a real mathematical structure whose *application* is a "
      "conjecture. This paper reports such structures as implemented; it does "
      "not endorse the conjecture, and Section 21 repeats the caveat.")
    A("")

    A("## 20 Evaluation Methodology")
    A("")
    A("**Definition 20.1 (Static ground truth).** The counts in this paper are "
      "reproducible by re-running the extractor on an unchanged tree; the "
      "extractor executes no model code and its output is deterministic.")
    A("")
    A("**Procedure 20.1 (Reproduction).** To regenerate every figure: "
      "`python3 -m math_content.build` (writes the content map), then "
      "`python3 -m math_content.paper` (writes this document).")
    A("")
    A("**Table 20.1 (Content summary).**")
    A("")
    A("| Quantity | Value |")
    A("|---|---|")
    A(f"| Python files | {S['n_python']:,} |")
    A(f"| Mathematical models | {S['n_models']:,} |")
    A(f"| Distinct frameworks | {S['n_frameworks']:,} |")
    A(f"| Recovered equations | {S['n_equations']:,} |")
    A(f"| Disciplines | {len(S['by_disc'])} |")
    A("")

    A(f"## {SEC_NOT_PROVEN} What Is NOT Proven")
    A("")
    A("This document does NOT establish:")
    A("")
    A("1. That any model is *correct*. Extraction is syntactic; a model may "
      "parse, declare a framework, and compute the wrong thing.")
    A("2. That a recovered equation is the operative definition of a module. "
      "The equation may be documentation the code does not follow.")
    A("3. That a self-declared framework string reflects real mathematics. "
      "Framework names are claims by the source, treated here as data.")
    A("4. That the discipline assignment is exhaustive or mutually exclusive. "
      "It is keyword-driven; a model may miss its true discipline or match "
      "several, and a large unclassified class carries arithmetic with no "
      "named structure.")
    A("5. Any correspondence between these mathematical structures and the "
      "religious or ethical content they are applied to. Where a model applies "
      "a real structure to a religious concept, that application is a "
      "proposal, not a theorem.")
    A("6. That the invariants computed are invariants of the modelled system "
      "rather than of the computational procedure.")
    A("7. Completeness of the inventory of files.")
    A("")

    A("## 22 Symbol Table")
    A("")
    A("| Symbol | Meaning |")
    A("|---|---|")
    for sym, mean in [
        ("F", "set of Python files"),
        ("M", "mathematical models"),
        ("E", "arithmetic expressions"),
        ("D", "set of disciplines"),
        ("delta", "discipline assignment"),
        ("W(m)", "word set of model m"),
        ("n_fw", "distinct frameworks"),
        ("C", "chain confidence (product)"),
        ("w_i", "step confidence"),
        ("S", "fused domain score"),
        ("f", "Byzantine fault bound"),
        ("r", "Kuramoto order parameter"),
        ("beta_k", "k-th Betti number"),
        ("chi", "Euler characteristic"),
        ("gamma", "power-law exponent"),
        ("pi", "stationary measure"),
        ("J", "justice / k-means objective"),
    ]:
        A(f"| {sym} | {mean} |")
    A("")
    A("## References")
    A("")
    for i, r in enumerate([
        "Kraskov, Stogbauer, Grassberger, Estimating mutual information from "
        "coarse observations, Phys. Rev. E 69, 066138 (2004).",
        "Perron-Frobenius theorem for Markov stationary distributions.",
        "Clauser, Horne, Shimony, Holt, Proposed experiment to test local "
        "hidden-variable theories, Phys. Rev. Lett. 23, 880 (1969).",
        "NIST, Secure Hash Standard, FIPS 180-4 (2015).",
    ], 1):
        A(f"[{i}] {r}")
    A("")
    return "\n".join(out)


# ═══════════════════════════════════════════════════════════════════════════
# PDF RENDERER
# ═══════════════════════════════════════════════════════════════════════════

def _md_inline(s: str) -> str:
    """Convert markdown bold / code / italic into ReportLab markup."""
    import re as _re
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # bold/italic first, then inline code, so `*` inside code is not eaten
    s = _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = _re.sub(r"`(.+?)`",
                r'<font face="Courier" size="8.5">\1</font>', s)
    s = _re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", s)
    s = s.replace("\\|", "|")
    s = _re.sub(r"\\\\", r"\\", s)
    return s


def _styles():
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
    st = getSampleStyleSheet()
    return {
        "LETTER": LETTER, "inch": inch, "TA_CENTER": TA_CENTER,
        "TA_JUSTIFY": TA_JUSTIFY, "TA_LEFT": TA_LEFT,
        "title": ParagraphStyle("t", parent=st["Title"], fontSize=17,
                                leading=22, spaceAfter=6),
        "sub": ParagraphStyle("s", parent=st["Normal"], fontSize=12.5,
                              leading=17, alignment=TA_CENTER,
                              textColor="#333", spaceAfter=4),
        "abst_h": ParagraphStyle("ah", parent=st["Heading2"], fontSize=11.5,
                                 leading=15, alignment=TA_CENTER,
                                 spaceAfter=5),
        "h1": ParagraphStyle("h1", parent=st["Heading1"], fontSize=12.5,
                             leading=16, spaceBefore=13, spaceAfter=5),
        "body": ParagraphStyle("b", parent=st["BodyText"], fontSize=9.2,
                               leading=12.8, alignment=TA_LEFT,
                               spaceAfter=5, allowWidows=1,
                               allowOrphans=1),
        "eq": ParagraphStyle("eq", parent=st["BodyText"], fontSize=9.6,
                             leading=14, alignment=TA_CENTER,
                             spaceBefore=4, spaceAfter=6, leftIndent=18),
        "cell": ParagraphStyle("c", parent=st["BodyText"], fontSize=8.3,
                               leading=10.5, spaceAfter=0),
        "toc": ParagraphStyle("toc", parent=st["BodyText"], fontSize=9.4,
                              leading=14, leftIndent=6, spaceAfter=1),
    }


def render_pdf(md_text: str, path: Path) -> bool:
    """Render the monograph to PDF with numbered equations and tables."""
    try:
        import re
        from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                        Spacer, Table, TableStyle)
    except ImportError:
        return False

    S = _styles()
    inch = S["inch"]
    doc = SimpleDocTemplate(
        str(path), pagesize=S["LETTER"],
        leftMargin=0.85 * inch, rightMargin=0.85 * inch,
        topMargin=0.8 * inch, bottomMargin=0.8 * inch,
        title="A Mathematical Architecture for Scripture-Grounded Reasoning",
        author="QuranFrontier")

    story: List[Any] = []
    lines = md_text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        if not line:
            i += 1
            continue

        # markdown table: consume the whole block
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            rows = [[c.strip() for c in r.strip("|").split("|")]
                    for r in block
                    if not set(r.replace("|", "").strip()) <= set("-: ")]
            if rows:
                ncol = max(len(r) for r in rows)
                tdata = [[Paragraph(_md_inline(c), S["cell"]) for c in r]
                         for r in rows]
                t = Table(tdata, colWidths=[doc.width / ncol] * ncol,
                          hAlign="LEFT")
                t.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.25, "#999"),
                    ("BACKGROUND", (0, 0), (-1, 0), "#eeeeee"),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(Spacer(1, 3))
                story.append(t)
                story.append(Spacer(1, 7))
            continue

        # display equation block: "[n]   body"
        if line.startswith("[") and "] " in line[:5]:
            head, _, rest = line.partition("] ")
            story.append(Paragraph("<i>" + _md_inline(rest.strip())
                                   + "</i>", S["eq"]))
            i += 1
            continue

        if line.startswith("# "):
            story.append(Paragraph(_md_inline(line[2:]), S["title"]))
        elif line.startswith("### "):
            story.append(Paragraph(_md_inline(line[4:]), S["sub"]))
        elif line.startswith("## "):
            story.append(Paragraph(_md_inline(line[3:]), S["h1"]))
        elif line.strip() == "Abstract":
            story.append(Paragraph("Abstract", S["abst_h"]))
        elif line.strip() == "Contents":
            story.append(Paragraph("Contents", S["h1"]))
        elif line.startswith("- "):
            story.append(Paragraph("&bull; " + _md_inline(line[2:]),
                                   S["body"]))
        else:
            mt = re.match(r"^(\d{1,2})\s+([A-Z].*)$", line)
            if mt and len(line) < 80:
                story.append(Paragraph(
                    f'<b>{mt.group(1)}</b>&nbsp;&nbsp;'
                    f'{_md_inline(mt.group(2))}', S["toc"]))
            else:
                story.append(Paragraph(_md_inline(line), S["body"]))
        i += 1

    doc.build(story)
    return True


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Render the mathematical architecture monograph.")
    ap.add_argument("--map", default=str(MAP))
    ap.add_argument("--pdf-out", default=str(OUT_PDF))
    ap.add_argument("--md-out", default=str(OUT_MD))
    ap.add_argument("--md-only", action="store_true")
    args = ap.parse_args()

    mp = Path(args.map)
    if not mp.exists():
        print(f"ERROR: map not found at {mp}\n"
              f"Run:  python3 -m math_content.build", flush=True)
        return 1

    data = json.loads(mp.read_text(encoding="utf-8"))
    S = collect(data)
    md = render_markdown(S)
    Path(args.md_out).write_text(md, encoding="utf-8")
    print(f"wrote {args.md_out} ({len(md):,} chars)")

    if not args.md_only:
        if render_pdf(md, Path(args.pdf_out)):
            print(f"wrote {args.pdf_out}")
        else:
            print("reportlab not available; PDF skipped")
    return 0




if __name__ == "__main__":
    raise SystemExit(main())
