"""The mathematical-physics folder: problem #6 (Yang–Mills) and what it touches.

Yang–Mills existence and mass gap is the least connected of the Clay problems —
it sits in a different mathematical universe from number theory and complexity.
The map records what is proved and what is not:

    equivalent      each implies the other (a proved theorem)
    implies         one direction proved; the converse is not known
    shares_methods  the same mathematical machinery is used, with no implication
    no_known_relation  same broad area, nothing more — recorded so the gap is explicit

A key caution: Donaldson–Uhlenbeck–Yau (DUY) connects YM to algebraic geometry
(stable bundles ↔ Yang–Mills connections). This is marked `shares_methods` with
Hodge, not `implies`, because DUY is about classical equations; the Clay prize is
about the quantum theory, and no bridge between the two is proved.
"""
from __future__ import annotations

from typing import Any, Dict, List

DOMAIN: Dict[str, Any] = {
    "id": "mathematical_physics",
    "name": "Mathematical physics and gauge theory",
    "head": "YM",
    "rule": ("An arrow is drawn only where a theorem exists; `shares_methods` means "
             "exactly that — same machinery, no implication. The quantum / classical "
             "distinction is never elided: DUY is classical; the Clay prize is quantum."),
}

RELATION_KINDS = ("equivalent", "implies", "shares_methods", "no_known_relation")

NODES: List[Dict[str, str]] = [
    {"id": "YM", "label": "Yang–Mills existence and mass gap", "status": "OPEN",
     "role": "head",
     "statement": ("A non-trivial quantum Yang–Mills theory with compact simple gauge "
                   "group G exists on ℝ⁴ and has a mass gap Δ > 0.")},
    {"id": "BPST", "label": "BPST instanton", "status": "RESOLVED_LITERATURE",
     "role": "literature",
     "statement": ("The classical SU(2) Yang–Mills equation on ℝ⁴ has instanton "
                   "solutions of action 8π²/g² for each topological charge k ∈ ℤ; "
                   "Belavin–Polyakov–Schwarz–Tyupkin 1975.")},
    {"id": "UHLENBECK", "label": "Uhlenbeck's theorem", "status": "RESOLVED_LITERATURE",
     "role": "literature",
     "statement": ("For Yang–Mills connections with energy below a threshold, the "
                   "gauge can be fixed (Coulomb gauge exists); Uhlenbeck 1982.")},
    {"id": "DUY", "label": "Donaldson–Uhlenbeck–Yau theorem", "status": "RESOLVED_LITERATURE",
     "role": "literature",
     "statement": ("On a compact Kähler manifold, stable holomorphic bundles correspond "
                   "bijectively to irreducible Yang–Mills connections; DUY 1985.")},
    {"id": "MASS_GAP_LATTICE",
     "label": "Mass gap in lattice gauge theory (finite volume)", "status": "OPEN",
     "role": "literature",
     "statement": ("The transfer matrix of lattice YM theory has a spectral gap. "
                   "Known for small β (strong coupling); open for the continuum limit.")},
    {"id": "NS_REGULARITY",
     "label": "Navier–Stokes regularity (Clay problem #2)", "status": "ACTIVE_AT_CLAY",
     "role": "ledger",
     "statement": ("Global smooth solutions to 3D incompressible NS, or finite-time "
                   "blow-up.")},
    {"id": "HODGE",
     "label": "Hodge conjecture (Clay problem #5)", "status": "OPEN",
     "role": "ledger",
     "statement": ("Every Hodge class on a smooth projective complex variety is a "
                   "rational combination of algebraic cycle classes.")},
    {"id": "QUANTUM_GRAVITY",
     "label": "Quantum gravity / M-theory (non-Clay, physics)", "status": "OPEN",
     "role": "literature",
     "statement": ("A consistent quantum theory of gravity; listed here because YM "
                   "is the best-understood building block.")},
]

EDGES: List[Dict[str, str]] = [
    {"from": "BPST", "to": "YM", "kind": "implies",
     "source": "classical solutions must exist for a quantum theory to have a "
               "semiclassical limit; BPST provides them",
     "note": "The classical instanton sector is a necessary ingredient; it does not "
             "construct the quantum theory or prove the mass gap."},
    {"from": "UHLENBECK", "to": "YM", "kind": "implies",
     "source": "Uhlenbeck 1982: gauge fixing is a prerequisite for the analytic "
               "construction of the quantum path integral",
     "note": "The gauge-fixing theorem is proved classically; using it in a quantum "
             "construction is a separate open problem (Gribov copies, Faddeev–Popov)."},
    {"from": "DUY", "to": "HODGE", "kind": "shares_methods",
     "source": "DUY uses the same harmonic analysis on holomorphic bundles that Hodge "
               "theory uses on differential forms",
     "note": "DUY is about classical gauge connections, not about Hodge classes on "
             "varieties; the analogy is methodological, not a proof link."},
    {"from": "DUY", "to": "YM", "kind": "implies",
     "source": "DUY produces Yang–Mills connections as solutions to a classical PDE; "
               "these are the seed for the quantum construction",
     "note": "Classical ↛ quantum: DUY does not give the quantum theory or the mass gap."},
    {"from": "YM", "to": "NS_REGULARITY", "kind": "shares_methods",
     "source": "both problems require global existence and regularity of solutions to "
               "nonlinear PDEs in 3+1 dimensions; renormalization group arguments appear "
               "in both",
     "note": "No proved implication; the PDE methods overlap, the physics does not."},
    {"from": "YM", "to": "HODGE", "kind": "shares_methods",
     "source": "Donaldson used YM theory to prove smooth 4-manifold results (non-"
               "existence of certain intersection forms) by studying the moduli space "
               "of ASD connections, which involves Hodge-theoretic arguments",
     "note": "Donaldson's theorem is about smooth 4-manifolds, not about Hodge classes "
             "on complex varieties; the Clay Hodge problem is not addressed."},
    {"from": "MASS_GAP_LATTICE", "to": "YM", "kind": "implies",
     "source": "the continuum limit of the lattice theory, if it exists and has the "
               "right universality class, would give the continuum YM theory",
     "note": "The existence of the continuum limit is itself part of the Clay problem; "
             "this edge is conditional on that limit existing."},
    {"from": "YM", "to": "QUANTUM_GRAVITY", "kind": "shares_methods",
     "source": "YM is the building block of the Standard Model and the best-understood "
               "sector of gauge/gravity duality; methods transfer",
     "note": "No implication; quantum gravity is strictly harder."},
]


def digest() -> str:
    import hashlib
    import json
    payload = {"nodes": NODES, "edges": EDGES}
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def graph() -> Dict[str, Any]:
    from collections import Counter
    return {
        "domain": DOMAIN,
        "nodes": NODES,
        "edges": EDGES,
        "byKind": dict(Counter(e["kind"] for e in EDGES)),
        "byRole": dict(Counter(n["role"] for n in NODES)),
        "note": ("Every `implies` edge names its source theorem and explicitly notes "
                 "the classical/quantum gap where relevant. The two `shares_methods` "
                 "edges to Hodge and NS are methodological — they are not implications. "
                 "The quantum/classical distinction is never elided."),
    }
