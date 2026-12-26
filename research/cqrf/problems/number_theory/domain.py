"""The number-theory folder: problem #1 (RH) and every problem the ledger places beside it.

"Close to its domain" is not a vibe. Each node carries the exact kind of relation it has to
RH, from a closed vocabulary, because the failure mode here is a diagram that draws an arrow
where only a shared technique exists:

    equivalent      each implies the other (a proved theorem)
    implies         one direction proved; the converse is not known
    shares_methods  the same analytic machinery is used, with no implication either way
    independent     both are open and neither implies the other as far as is known
    no_known_relation  same field, nothing more — recorded so the gap is explicit

Every edge names its source. `probes` in `rh.py` is where anything computes.
"""
from __future__ import annotations

from typing import Any, Dict, List

DOMAIN: Dict[str, Any] = {
    "id": "number_theory",
    "name": "Number theory and arithmetic",
    "head": "RH",
    "rule": ("A problem appears in this folder because the ledger places it in the same field. "
             "The edge to RH states exactly what is proved: an arrow is drawn only where a "
             "theorem exists."),
}

RELATION_KINDS = ("equivalent", "implies", "shares_methods", "independent", "no_known_relation")

NODES: List[Dict[str, str]] = [
    {"id": "RH", "label": "Riemann hypothesis", "status": "CLAIMED_UNVERIFIED",
     "role": "head", "statement": "Every non-trivial zero of ζ has real part 1/2."},
    {"id": "MERTENS", "label": "Mertens bound M(x) = O(x^{1/2+ε})",
     "status": "OPEN (equivalent to RH)", "role": "literature",
     "statement": "The summatory Möbius function grows slower than x^{1/2+ε} for every ε."},
    {"id": "GRH", "label": "Generalised Riemann hypothesis", "status": "OPEN",
     "role": "literature",
     "statement": "Every non-trivial zero of every Dirichlet L-function has real part 1/2."},
    {"id": "LINDELOF", "label": "Lindelöf hypothesis", "status": "OPEN", "role": "literature",
     "statement": "ζ(1/2+it) = O(t^ε) for every ε > 0."},
    {"id": "PNT", "label": "Prime number theorem", "status": "RESOLVED_LITERATURE",
     "role": "literature", "statement": "π(x) ~ x / log x."},
    {"id": "DBN", "label": "de Bruijn–Newman constant", "status": "OPEN (Λ ≥ 0 proved)",
     "role": "literature",
     "statement": "RH holds iff Λ ≤ 1/2; Rodgers–Tao proved Λ ≥ 0, Polymath 15 proved "
                  "Λ ≤ 0.2."},
    {"id": "PRIME_GAPS", "label": "Distribution of prime gaps", "status": "OPEN",
     "role": "literature",
     "statement": "How large p_{n+1} − p_n can be; RH bounds it by O(√p log p)."},
    {"id": "BSD", "label": "Birch and Swinnerton-Dyer", "status": "OPEN", "role": "ledger",
     "statement": "ord_{s=1} L(E,s) equals rank E(ℚ)."},
    {"id": "ABC", "label": "abc conjecture", "status": "OPEN", "role": "ledger",
     "statement": "rad(abc) < c^{1+ε} has finitely many coprime solutions per ε."},
    {"id": "COLLATZ", "label": "Collatz conjecture", "status": "OPEN", "role": "ledger",
     "statement": "Every positive integer reaches 1 under 3n+1 / n/2."},
    {"id": "GOLDBACH", "label": "Goldbach conjecture", "status": "OPEN", "role": "ledger",
     "statement": "Every even n ≥ 4 is a sum of two primes."},
    {"id": "TWIN", "label": "Twin prime conjecture", "status": "OPEN", "role": "ledger",
     "statement": "Infinitely many p have p+2 prime."},
    {"id": "ERDOS_STRAUS", "label": "Erdős–Straus", "status": "OPEN", "role": "ledger",
     "statement": "4/n = 1/a + 1/b + 1/c is solvable for every n ≥ 2."},
    {"id": "ODD_PERFECT", "label": "Odd perfect numbers", "status": "OPEN", "role": "ledger",
     "statement": "No odd n is the sum of its proper divisors."},
    {"id": "WEAK_GOLDBACH", "label": "Weak Goldbach", "status": "RESOLVED_LITERATURE",
     "role": "ledger", "statement": "Every odd n ≥ 7 is a sum of three primes."},
]

EDGES: List[Dict[str, str]] = [
    {"from": "GRH", "to": "RH", "kind": "implies",
     "source": "definition: RH is the ζ-case of GRH",
     "note": "GRH proves RH; nothing known gives the converse."},
    {"from": "RH", "to": "MERTENS", "kind": "equivalent",
     "source": "von Koch 1901 / Littlewood: RH ⇔ M(x) = O(x^{1/2+ε}) for all ε",
     "note": "An exact equivalence, and the reason the Mertens probe below is the closest "
             "numeric handle on RH available at this size."},
    {"from": "RH", "to": "LINDELOF", "kind": "implies",
     "source": "classical: RH bounds ζ(1/2+it) well inside Lindelöf's exponent",
     "note": "Lindelöf does not imply RH."},
    {"from": "RH", "to": "PNT", "kind": "implies",
     "source": "RH gives π(x) = li(x) + O(√x log x), stronger than PNT",
     "note": "PNT is proved unconditionally (1896), so this arrow is historical, not a route."},
    {"from": "RH", "to": "DBN", "kind": "equivalent",
     "source": "Newman's conjecture, proved equivalent by Csordas–Smith–Varga",
     "note": "Rodgers–Tao (2018): Λ ≥ 0. Polymath 15: Λ ≤ 0.2, so RH is not yet decided."},
    {"from": "RH", "to": "PRIME_GAPS", "kind": "implies",
     "source": "explicit formula: RH ⇒ p_{n+1} − p_n = O(√p_n log p_n)",
     "note": "A bound on gaps, not on their limiting difference; twin primes stay open."},
    {"from": "BSD", "to": "RH", "kind": "shares_methods",
     "source": "both are statements about L-functions and their zeros",
     "note": "Neither implies the other. GRH is used conditionally in algorithms for BSD data."},
    {"from": "ABC", "to": "RH", "kind": "no_known_relation",
     "source": "abc is Diophantine; it constrains solutions of equations, not zeros",
     "note": "Recorded so a diagram cannot imply a connection that does not exist."},
    {"from": "GOLDBACH", "to": "TWIN", "kind": "shares_methods",
     "source": "both attacked by sieve methods and circle-method variants",
     "note": "Neither implies the other."},
    {"from": "GOLDBACH", "to": "RH", "kind": "shares_methods",
     "source": "both use the distribution of primes; RH is not known to imply Goldbach",
     "note": "Conditional results use GRH, not RH alone."},
    {"from": "TWIN", "to": "RH", "kind": "shares_methods",
     "source": "prime distribution; bounded gaps proved by Zhang–Maynard without RH",
     "note": "RH neither implies nor is implied by bounded gaps."},
    {"from": "ERDOS_STRAUS", "to": "RH", "kind": "no_known_relation",
     "source": "an elementary Diophantine equation in three variables",
     "note": "Same field, unrelated objects."},
    {"from": "ODD_PERFECT", "to": "RH", "kind": "no_known_relation",
     "source": "divisor sums; Euler's form n = p^a m^2 constrains the search",
     "note": "Same field, unrelated objects."},
    {"from": "COLLATZ", "to": "RH", "kind": "no_known_relation",
     "source": "iteration of an arithmetic map; no analytic input",
     "note": "Recorded explicitly rather than left to look like an omission."},
    {"from": "WEAK_GOLDBACH", "to": "GOLDBACH", "kind": "shares_methods",
     "source": "Helfgott's proof uses the circle method; the binary case resists it",
     "note": "The ternary theorem is proved; binary Goldbach is open."},
]


def digest() -> str:
    """A hash over the nodes and edges, so a receipt can pin the map it was written against."""
    import hashlib
    import json
    payload = {"nodes": NODES, "edges": EDGES}
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def graph() -> Dict[str, Any]:
    """The map as data, with the edge kinds tallied so the shape is auditable."""
    from collections import Counter
    return {
        "domain": DOMAIN,
        "nodes": NODES,
        "edges": EDGES,
        "byKind": dict(Counter(e["kind"] for e in EDGES)),
        "byRole": dict(Counter(n["role"] for n in NODES)),
        "note": ("Every `implies` and `equivalent` edge is a theorem with the source named. "
                 "`shares_methods` means exactly that and nothing stronger. The four "
                 "`no_known_relation` edges exist so the map cannot be read as more "
                 "connected than it is."),
    }
