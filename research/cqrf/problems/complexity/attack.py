"""P vs NP, attack #1: what the framework's two closest structural links actually establish.

The ranking put P vs NP first: the master model has a two-stage admission/defeat
architecture (`ml/fatiha_master.py:1252-1346`) and an ARS saturation semantics
(`StaticRule` / `confluence_status_static`, `:1957-2035`). This module runs both of them
on the P vs NP question and states exactly how far each reaches.

  proof_strategy_dispute   the field's proof strategies in an attack graph: diagonalisation
                           and natural-proof circuit bounds as arguments; the barrier
                           theorems (relativization, natural proofs, algebrization) as
                           undercutters; Cook–Levin and Parity∉AC⁰ as established results.
                           Dung semantics are computed exactly. The same graph is then
                           re-run with the barriers left `unmodeled` (not admitted): the
                           admission gate alone decides whether the techniques survive.

  ars_confluence           the master model's saturation semantics on a 3-element universe:
                           every static rule system is enumerated (72 systems) and
                           checked for order-independence; the framework's own
                           state-dependent counterexample is measured for comparison.

Neither experiment is a step toward a complexity separation. The saturation model has no
resource bound and is order-independent by construction (one pass, one normal form); the
dispute graph is bookkeeping over published barrier theorems. That is the finding, and it
is stated in each probe's `doesNotEstablish`.
"""
from __future__ import annotations

import itertools
from typing import Any, Dict, List

from research.cqrf.qmath.dispute import ADMITTED, UNDERCUT, UNMODELED, Attack, Graph

TECHNIQUES: Dict[str, Dict[str, str]] = {
    "DIAG": {
        "label": "Diagonalisation",
        "statement": "Cantor-style diagonal construction over the polynomial-time machines "
                     "to build a language outside the class.",
        "source": "standard method; relativises by Baker–Gill–Solovay 1975",
    },
    "CIRCUIT": {
        "label": "Circuit lower bounds via natural proof methods",
        "statement": "A property of Boolean functions that is constructive and large, used "
                     "to prove super-polynomial circuit size lower bounds.",
        "source": "Razborov–Rudich 1997 characterisation of natural proofs",
    },
}

BARRIERS: Dict[str, Dict[str, str]] = {
    "BGS": {
        "label": "Relativization",
        "statement": "There are oracles A and B with P^A = NP^A and P^B ≠ NP^B, so any "
                     "argument that is invariant under oracle access (relativizes) cannot "
                     "separate the two classes.",
        "source": "Baker, Gill, Solovay, SIAM J. Comput. 4 (1975) 431–442",
    },
    "RR": {
        "label": "Natural proofs",
        "statement": "If strong one-way functions exist, no natural proof can prove "
                     "super-polynomial general circuit lower bounds.",
        "source": "Razborov–Rudich, STOC 1994 / JCSS 55 (1997) 24–35",
    },
    "AW": {
        "label": "Algebrization",
        "statement": "A larger class of techniques (algebrizing ones, including all "
                     "relativizing techniques over algebraic oracles) cannot separate P "
                     "from NP.",
        "source": "Aaronson–Wigderson 2008",
    },
}

RESULTS: Dict[str, Dict[str, str]] = {
    "CL": {
        "label": "Cook–Levin theorem",
        "statement": "SAT is NP-complete: NP membership and NP-hardness are proved.",
        "source": "Cook 1971; Levin 1973",
    },
    "PARITY": {
        "label": "Parity is not in AC⁰",
        "statement": "Parity requires super-polynomial size at constant depth.",
        "source": "Furst–Saxe–Sipser 1983; Ajtai 1983",
    },
}

#: (source, target, reason) — an admitted undercut fails the target's method, not a statement
_EDGES: List[tuple] = [
    ("BGS", "DIAG", "diagonalisation is invariant under oracle access"),
    ("AW", "DIAG", "algebrizing techniques include all relativizing ones"),
    ("RR", "CIRCUIT", "natural proofs fail if strong one-way functions exist"),
]


def _build(status: str) -> Graph:
    args = list(TECHNIQUES) + list(BARRIERS) + list(RESULTS)
    attacks = [Attack(s, t, UNDERCUT, status, reason) for s, t, reason in _EDGES]
    return Graph(args, attacks)


def proof_strategy_dispute() -> Dict[str, Any]:
    """Run the proof-strategy attack graph with and without admitted barriers."""
    admitted = _build(ADMITTED)
    unmodeled = _build(UNMODELED)
    g_on = sorted(admitted.grounded())
    g_off = sorted(unmodeled.grounded())
    techniques_on = sorted(x for x in g_on if x in TECHNIQUES)
    techniques_off = sorted(x for x in g_off if x in TECHNIQUES)
    return {
        "nodes": len(admitted.args),
        "attacks": len(_EDGES),
        "grounded": g_on,
        "techniquesInGrounded": techniques_on,
        "groundedWhenBarriersUnmodeled": g_off,
        "techniquesInGroundedWhenUnmodeled": techniques_off,
        "preferredCount": len(admitted.preferred()),
        "stableCount": len(admitted.stable()),
        "establishes": (
            "with the three barrier theorems admitted as undercutters, no proof-strategy "
            "node is in the grounded, preferred or stable extensions; the grounded "
            "extension holds only the barriers and the two established results. With the "
            "barriers left unmodeled the two strategies reappear in the grounded "
            "extension — the admission gate alone controls the outcome."),
        "doesNotEstablish": (
            "whether the classes P and NP are equal or distinct. Barriers refute proof "
            "methods, not statements, and the graph is a bookkeeping device over known "
            "theorems with the edge reasons recorded as assertions, not re-proved here."),
    }


def ars_confluence() -> Dict[str, Any]:
    """Enumerate static rule systems on a 3-element universe; measure order-independence."""
    from research.cqrf.ml import fatiha_master as fm

    universe = frozenset({0, 1, 2})
    subsets = [frozenset(s) for r in range(len(universe) + 1)
               for s in itertools.combinations(universe, r)]
    checked = 0
    nonconfluent = 0
    for k in (1, 2):
        names = ["a", "b"][:k]
        for scopes in itertools.product(subsets, repeat=k):
            rules = [fm.StaticRule(n, sc) for n, sc in zip(names, scopes)]
            ok, _nfs = fm.confluence_status_static(rules, universe)
            checked += 1
            nonconfluent += 0 if ok else 1
    dyn_rules, dyn_universe, dyn_nfs = fm.state_dependent_counterexample()
    dyn_status = fm.claim_confluence(dyn_rules, dyn_universe)
    return {
        "universe": "3 elements",
        "systemsChecked": checked,
        "nonconfluent": nonconfluent,
        "dynamicNormalForms": len(dyn_nfs),
        "dynamicStatus": dyn_status,
        "establishes": (
            "for every static rule system over a 3-element universe (72 systems: 8 with "
            "one rule, 64 with two) every rule order reaches the same normal form in at "
            "most one pass per rule; order-dependence appears only when rule admission is "
            "state-dependent, and the model's own counterexample yields two normal forms."),
        "doesNotEstablish": (
            "anything about a time or length separation between deterministic and "
            "nondeterministic computation: the saturation has no resource bound and its "
            "static normal form is order-independent by construction, so the model cannot "
            "express the quantity a complexity separation is about."),
    }
