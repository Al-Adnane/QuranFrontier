"""The complexity folder: problem #3 (P vs NP) and the problems it actually touches.

Same rule as number theory: an edge is drawn only where a theorem exists, and its kind says
what kind. The two `no_known_relation` edges are deliberate — quantum speedups and
restricted-model lower bounds are the two most over-read results in this field, and the map
records that they settle nothing about P vs NP.
"""
from __future__ import annotations

from typing import Any, Dict, List

DOMAIN: Dict[str, Any] = {
    "id": "complexity",
    "name": "Computational complexity",
    "head": "PNP",
    "rule": ("A conditional arrow (P=NP would give X) is marked `implies` only where the "
             "implication is proved; hypotheses like ETH and UGC point at P≠NP, not the "
             "reverse."),
}

RELATION_KINDS = ("equivalent", "implies", "shares_methods", "independent", "no_known_relation")

NODES: List[Dict[str, str]] = [
    {"id": "PNP", "label": "P versus NP", "status": "OPEN", "role": "head",
     "statement": "Whether every language with a polynomial-time verifier has a "
                  "polynomial-time decider."},
    {"id": "CO_NP", "label": "NP versus coNP", "status": "OPEN", "role": "literature",
     "statement": "Whether NP is closed under complement."},
    {"id": "PH", "label": "Polynomial hierarchy", "status": "OPEN", "role": "literature",
     "statement": "The tower Σ₁ ⊆ Σ₂ ⊆ …; P=NP would collapse it to P."},
    {"id": "ETH", "label": "Exponential Time Hypothesis", "status": "OPEN",
     "role": "literature",
     "statement": "3-SAT requires 2^{Ω(n)} time; implies P≠NP."},
    {"id": "UGC", "label": "Unique Games Conjecture", "status": "OPEN", "role": "literature",
     "statement": "Approximating unique games within a constant is NP-hard; implies P≠NP."},
    {"id": "LADNER", "label": "NP-intermediate problems", "status": "OPEN",
     "role": "literature",
     "statement": "Ladner: P≠NP iff some NP language is neither in P nor NP-complete."},
    {"id": "GI", "label": "Graph Isomorphism", "status": "OPEN (quasi-polynomial known)",
     "role": "literature",
     "statement": "Deciding whether two graphs are isomorphic; in NP ∩ coNP; Babai 2015 "
                  "gave a quasi-polynomial algorithm."},
    {"id": "FACTORING", "label": "Integer factorisation", "status": "OPEN",
     "role": "literature",
     "statement": "Deciding whether n has a factor in [a,b]; in NP ∩ coNP, not known in P."},
    {"id": "P_PSPACE", "label": "P versus PSPACE", "status": "OPEN", "role": "literature",
     "statement": "Whether polynomial space buys more than polynomial time; P=PSPACE would "
                  "imply P=NP."},
    {"id": "BQP_BPP", "label": "BQP versus BPP", "status": "OPEN", "role": "literature",
     "statement": "Whether quantum polynomial time strictly contains classical randomised "
                  "polynomial time."},
    {"id": "CIRCUIT_LB", "label": "General circuit lower bounds", "status": "OPEN",
     "role": "literature",
     "statement": "Super-polynomial lower bounds for general Boolean circuits; would give "
                  "NP ⊄ P/poly, hence P≠NP."},
    {"id": "PARITY_AC0", "label": "Parity outside AC⁰", "status": "RESOLVED_LITERATURE",
     "role": "literature",
     "statement": "Parity needs super-polynomial size at constant depth (Furst–Saxe–Sipser, "
                  "Ajtai, 1983)."},
]

EDGES: List[Dict[str, str]] = [
    {"from": "ETH", "to": "PNP", "kind": "implies",
     "source": "Impagliazzo–Paturi: 3-SAT ∉ 2^{o(n)} ⇒ P ≠ NP",
     "note": "One direction only; P≠NP does not give ETH."},
    {"from": "UGC", "to": "PNP", "kind": "implies",
     "source": "Khot: if P=NP, unique games are solvable exactly, so UGC fails",
     "note": "The conjecture is about hardness of approximation, not about P vs NP."},
    {"from": "PNP", "to": "LADNER", "kind": "equivalent",
     "source": "Ladner 1975: P≠NP ⇔ an NP-intermediate language exists",
     "note": "An exact equivalence; it locates the open question, it does not answer it."},
    {"from": "PNP", "to": "PH", "kind": "implies",
     "source": "P=NP ⇒ every level of PH equals P",
     "note": "Stated contrapositively: if PH does not collapse, P≠NP. Collapse would not "
             "prove P=NP."},
    {"from": "PNP", "to": "P_PSPACE", "kind": "implies",
     "source": "P=PSPACE ⇒ P=NP (since NP ⊆ PSPACE)",
     "note": "So P≠NP gives P ⊊ PSPACE; the converse is not known."},
    {"from": "PNP", "to": "CO_NP", "kind": "implies",
     "source": "P=NP ⇒ NP = coNP, because P is closed under complement",
     "note": "NP=coNP is open and does not by itself give P=NP."},
    {"from": "PNP", "to": "GI", "kind": "implies",
     "source": "P=NP ⇒ GI ∈ P, since GI ∈ NP",
     "note": "Babai's quasi-polynomial algorithm means GI is not expected to be the hard case."},
    {"from": "PNP", "to": "FACTORING", "kind": "implies",
     "source": "P=NP ⇒ FACTORING ∈ P (the decision version is in NP)",
     "note": "So a proof of P≠NP would not by itself protect RSA."},
    {"from": "CIRCUIT_LB", "to": "PNP", "kind": "implies",
     "source": "NP ⊄ P/poly ⇒ P ≠ NP: a super-polynomial general-circuit bound separates them",
     "note": "Current general-circuit bounds are linear; super-polynomial is open."},
    {"from": "GI", "to": "PH", "kind": "implies",
     "source": "Boole–Schöning: GI NP-complete ⇒ PH collapses to Σ₂",
     "note": "This is why GI being in NP ∩ coNP is evidence against NP-completeness."},
    {"from": "FACTORING", "to": "BQP_BPP", "kind": "shares_methods",
     "source": "Shor 1994: FACTORING ∈ BQP",
     "note": "Quantum speedup for a problem whose classical status is open; says nothing "
             "about BQP vs BPP."},
    {"from": "PARITY_AC0", "to": "CIRCUIT_LB", "kind": "shares_methods",
     "source": "a proved lower bound in a restricted circuit class",
     "note": "AC⁰ techniques do not extend to general circuits; the general bound stays open."},
    {"from": "PARITY_AC0", "to": "PNP", "kind": "no_known_relation",
     "source": "a constant-depth result imposes no constraint at polynomial time",
     "note": "Recorded so the diagram cannot be read as progress on P vs NP."},
    {"from": "BQP_BPP", "to": "PNP", "kind": "no_known_relation",
     "source": "BQP ⊆ PSPACE; neither class is known to contain or be contained in NP",
     "note": "Quantum computing does not settle P vs NP either way."},
]


def digest() -> str:
    """A hash over the nodes and edges, so a receipt can pin the map it was written against."""
    import hashlib
    import json
    payload = {"nodes": NODES, "edges": EDGES}
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def graph() -> Dict[str, Any]:
    from collections import Counter
    return {
        "domain": DOMAIN,
        "nodes": NODES,
        "edges": EDGES,
        "byKind": dict(Counter(e["kind"] for e in EDGES)),
        "byRole": dict(Counter(n["role"] for n in NODES)),
        "note": ("Every `implies`/`equivalent` edge names its theorem. The two "
                 "`no_known_relation` edges are the field's two most over-read results, "
                 "recorded as not bearing on P vs NP."),
    }
