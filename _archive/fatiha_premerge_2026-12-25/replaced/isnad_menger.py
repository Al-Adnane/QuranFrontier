"""Stratified Menger gate for tawātur: computable cut, curated independence.

Honest split (QURANMATH_IDEAS_NOTE idea 1):
  * kappa_stratified is a property of the graph — computed here by max-flow
    with vertex splitting, per generation slice.
  * Independence of attestation is NOT a graph property. It must be supplied
    as an IndependenceWitness: typed, provenance-anchored, path-disjointness
    mechanically rechecked. A bare string/bool is rejected (no presence-checks).
A cut >= k alone yields NECESSARY_ONLY, never tawātur.
"""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Sequence, Tuple

from research.cqrf.qmath.errors import SpecViolation


class GateVerdict(Enum):
    TA_WATUR_ATTESTED = "tawatur_attested"
    NECESSARY_ONLY = "necessary_only"
    NOT_TAWATUR = "not_tawatur"


@dataclass(frozen=True)
class IndependenceWitness:
    """Curated claim that the named paths attest independently.

    paths: narrator paths (tuples of node names), must be pairwise
    vertex-disjoint; disjointness is rechecked mechanically.
    anchor: provenance anchor (work + locus) — required, non-empty.
    """
    paths: Tuple[Tuple[str, ...], ...]
    anchor: str
    curator: str

    def __post_init__(self) -> None:
        if not isinstance(self.anchor, str) or not self.anchor.strip():
            raise SpecViolation("independence witness needs a provenance anchor")
        if not isinstance(self.curator, str) or not self.curator.strip():
            raise SpecViolation("independence witness needs a named curator")
        seen: set = set()
        for p in self.paths:
            if not p:
                raise SpecViolation("empty path in independence witness")
            if seen & set(p):
                raise SpecViolation(f"witness paths are not vertex-disjoint at {seen & set(p)}")
            seen |= set(p)


class IsnadGraph:
    """Nodes carry a generation (ṭabaqah); edges go narrator -> narrator."""

    def __init__(self, generations: Dict[str, int], edges: Sequence[Tuple[str, str]]) -> None:
        self.generations = dict(generations)
        self.edges = tuple(edges)
        for a, b in self.edges:
            if a not in self.generations or b not in self.generations:
                raise SpecViolation(f"edge to unknown narrator: {(a, b)}")
            if self.generations[b] != self.generations[a] + 1:
                raise SpecViolation(f"edge {(a, b)} does not span consecutive generations")
        self.max_gen = max(self.generations.values()) if self.generations else -1

    def layer(self, g: int) -> List[str]:
        return sorted(n for n, gg in self.generations.items() if gg == g)

    def slice_edges(self, g: int) -> List[Tuple[str, str]]:
        return [(a, b) for a, b in self.edges if self.generations[a] == g]


def _mincut_slice(graph: IsnadGraph, g: int) -> int:
    """Max flow on the node-split slice L_g -> L_{g+1}; vertex capacities 1."""
    left, right = graph.layer(g), graph.layer(g + 1)
    if not left or not right:
        return 0
    # node ids: ('in',v) -> ('out',v) cap 1 ; source S, sink T, inf edges
    INF = 10 ** 9
    adj: Dict[object, Dict[object, int]] = defaultdict(dict)

    def add(u, v, c):
        adj[u][v] = adj[u].get(v, 0) + c
        adj[v].setdefault(u, 0)

    for v in left + right:
        add((v, "in"), (v, "out"), 1)
    for v in left:
        add("S", (v, "in"), INF)
    for a, b in graph.slice_edges(g):
        add((a, "out"), (b, "in"), INF)
    for v in right:
        add((v, "out"), "T", INF)

    flow = 0
    while True:
        parent: Dict[object, Optional[object]] = {"S": None}
        q = deque(["S"])
        while q and "T" not in parent:
            u = q.popleft()
            for v, c in adj[u].items():
                if c > 0 and v not in parent:
                    parent[v] = u
                    q.append(v)
        if "T" not in parent:
            break
        aug, v = INF, "T"
        while parent[v] is not None:
            aug = min(aug, adj[parent[v]][v])
            v = parent[v]
        v = "T"
        while parent[v] is not None:
            u = parent[v]
            adj[u][v] -= aug
            adj[v][u] = adj[v].get(u, 0) + aug
            v = u
        flow += aug
    return flow


@dataclass(frozen=True)
class GateResult:
    verdict: GateVerdict
    kappa_stratified: int
    slice_cuts: Tuple[int, ...]
    k_required: int
    note: str


def tawatur_gate(graph: IsnadGraph, k: int,
                 witness: Optional[IndependenceWitness] = None) -> GateResult:
    """k: school-relative threshold (declared by the caller, never defaulted here
    beyond requiring an explicit positive int)."""
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise SpecViolation("k must be a positive int declared by the school fibre")
    if witness is not None and not isinstance(witness, IndependenceWitness):
        raise SpecViolation(
            "independence must be an IndependenceWitness, not truthiness: "
            f"got {type(witness).__name__}")
    cuts = tuple(_mincut_slice(graph, g) for g in range(graph.max_gen))
    kappa = min(cuts) if cuts else 0
    if kappa < k:
        return GateResult(GateVerdict.NOT_TAWATUR, kappa, cuts, k,
                          f"stratified cut {kappa} < k={k}: a bottleneck (madār) exists")
    if witness is None:
        return GateResult(GateVerdict.NECESSARY_ONLY, kappa, cuts, k,
                          "cut condition met; independence not curated — necessary, not sufficient")
    if len(witness.paths) < k:
        return GateResult(GateVerdict.NECESSARY_ONLY, kappa, cuts, k,
                          f"only {len(witness.paths)} disjoint paths witnessed, k={k} required")
    known = set(graph.generations)
    for p in witness.paths:
        if any(n not in known for n in p):
            raise SpecViolation(f"witness path names unknown narrator: {p}")
    return GateResult(GateVerdict.TA_WATUR_ATTESTED, kappa, cuts, k,
                      "cut >= k and >= k vertex-disjoint paths curated with anchor "
                      f"{witness.anchor!r}")


def demo() -> Dict[str, GateResult]:
    """The madār case vs the independent case — the required empirical shape,
    on synthetic graphs (no isnad dataset is on file; that absence is the point)."""
    # Bottleneck: every L2 node is reachable only through `madar`, so the
    # L1->L2 slice cut is 1 however many companions feed L1.
    madar = IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "madar": 1, "s2": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "madar"), ("c3", "s2"),
         ("madar", "t1"), ("madar", "t2"), ("madar", "t3")])
    indep = IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "s2": 1, "s3": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "s2"), ("c3", "s3"),
         ("s1", "t1"), ("s2", "t2"), ("s3", "t3")])
    wit = IndependenceWitness(
        paths=(("c1", "s1", "t1"), ("c2", "s2", "t2"), ("c3", "s3", "t3")),
        anchor="synthetic fixture — no isnad dataset on file", curator="demo")
    return {"madar_k2": tawatur_gate(madar, 2),
            "indep_k3_no_witness": tawatur_gate(indep, 3),
            "indep_k3_witnessed": tawatur_gate(indep, 3, wit)}


if __name__ == "__main__":
    for name, r in demo().items():
        print(f"{name}: verdict={r.verdict.value} kappa={r.kappa_stratified} "
              f"cuts={r.slice_cuts} — {r.note}")
