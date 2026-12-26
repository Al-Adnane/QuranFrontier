"""Problem #3, P versus NP: what a finite machine can check about it.

No finite search can settle P vs NP — the statement quantifies over all languages and all
polynomials, so there is no smallest counterexample to find. What can be executed is the
machinery the question rests on, with controls that make each probe falsifiable:

    sat_vs_bruteforce   the DPLL solver agrees with exhaustive search on random instances
    cook_levin          the 3-SAT → CLIQUE reduction preserves satisfiability on instances
    gi_certificates     an isomorphism witness is checkable, and a corrupted one is rejected
    shor_reduction      the classical reduction in Shor's algorithm factors small semiprimes
    proof_strategy_dispute   barrier theorems as admitted undercutters in the attack graph
    ars_confluence      the master model's saturation: order-independence for all 72
                        static 3-element rule systems; order-dependence only when rule
                        admission is state-dependent

None of these is evidence for P≠NP, and each says so. The last two are attack #1 on the
framework's own links (`attack.py`): they measure what two-stage admission and ARS
confluence reach — a bookkeeping result, not a complexity separation. FACTORING ∈ BQP
does not bear on BQP vs BPP or on P vs NP, which is why the map marks it `no_known_relation`.

    python3.14 -m research.cqrf.problems.complexity.pnp --write
    python3.14 -m research.cqrf.problems.complexity.pnp --check
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import sys
from datetime import datetime, timezone
from math import gcd
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import domain as D

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "research" / "cqrf" / "data" / "problem_PNP.json"

Clause = Tuple[int, ...]
CNF = List[Clause]


# ---------------------------------------------------------------------------
def _random_cnf(rng: random.Random, n: int, m: int) -> CNF:
    clauses: CNF = []
    for _ in range(m):
        vars_ = rng.sample(range(1, n + 1), 3)
        clauses.append(tuple(v if rng.random() < 0.5 else -v for v in vars_))
    return clauses


def sat_bruteforce(cnf: CNF, n: int) -> bool:
    for bits in itertools.product((False, True), repeat=n):
        if all(any(bits[abs(l) - 1] == (l > 0) for l in cl) for cl in cnf):
            return True
    return False


def dpll(cnf: CNF, counter: Optional[List[int]] = None) -> bool:
    """Minimal DPLL with unit propagation; `counter[0]` records recursion nodes."""
    if counter is None:
        counter = [0]

    def solve(assign: Dict[int, bool]) -> bool:
        counter[0] += 1
        unresolved: List[List[int]] = []
        unit: Optional[int] = None
        for cl in cnf:
            unassigned: List[int] = []
            satisfied = False
            for lit in cl:
                val = assign.get(abs(lit))
                if val is None:
                    unassigned.append(lit)
                elif val == (lit > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not unassigned:
                return False
            if len(unassigned) == 1:
                unit = unassigned[0]
            unresolved.append(unassigned)
        if not unresolved:
            return True
        if unit is not None:
            v = abs(unit)
            assign[v] = unit > 0
            ok = solve(assign)
            del assign[v]
            return ok
        v = abs(unresolved[0][0])
        for val in (True, False):
            assign[v] = val
            if solve(assign):
                del assign[v]
                return True
            del assign[v]
        return False

    return solve({})


def sat_vs_bruteforce(trials: int = 40, seed: int = 7) -> Dict[str, Any]:
    """The solver and exhaustive search must agree on every random instance."""
    rng = random.Random(seed)
    agree = 0
    for _ in range(trials):
        cnf = _random_cnf(rng, n=5, m=6)
        if dpll(cnf) == sat_bruteforce(cnf, 5):
            agree += 1
    return {"available": True, "trials": trials, "agree": agree,
            "establishes": "the DPLL implementation agrees with exhaustive search on the "
                           "sampled instances",
            "doesNotEstablish": "anything about worst-case complexity; agreement on 40 "
                                "instances is a correctness check, not a lower bound",
            "method": "random 3-CNF, n=5, m=6, seeded"}


# ---------------------------------------------------------------------------
def to_clique(cnf: CNF) -> Dict[str, Any]:
    """3-SAT → CLIQUE: one vertex per literal occurrence, edges between compatible ones."""
    verts: List[Tuple[int, int]] = []          # (clause index, literal)
    for ci, cl in enumerate(cnf):
        for lit in cl:
            verts.append((ci, lit))
    edges = set()
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            (ci, li), (cj, lj) = verts[i], verts[j]
            if ci != cj and li != -lj:
                edges.add((i, j))
    return {"vertices": verts, "edges": edges, "k": len(cnf)}


def has_clique(verts, edges, k: int) -> bool:
    for comb in itertools.combinations(range(len(verts)), k):
        if all(tuple(sorted((a, b))) in edges
               for a, b in itertools.combinations(comb, 2)):
            return True
    return False


def cook_levin(trials: int = 15, seed: int = 11) -> Dict[str, Any]:
    rng = random.Random(seed)
    agree = 0
    for _ in range(trials):
        cnf = _random_cnf(rng, n=4, m=4)
        g = to_clique(cnf)
        if has_clique(g["vertices"], g["edges"], g["k"]) == sat_bruteforce(cnf, 4):
            agree += 1
    return {"available": True, "trials": trials, "agree": agree,
            "establishes": "the reduction preserves satisfiability on every sampled instance",
            "doesNotEstablish": "the Cook–Levin theorem, which is proved independently; these "
                                "are instances of a known theorem",
            "method": "explicit reduction + exhaustive clique search"}


# ---------------------------------------------------------------------------
def _relabel(n: int, edges: set, perm: Sequence[int]) -> set:
    return {tuple(sorted((perm[u], perm[v]))) for u, v in edges}


def _random_graph(rng: random.Random, n: int, p: float) -> set:
    return {(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p}


def _is_valid_witness(n: int, g1: set, g2: set, perm: Sequence[int]) -> bool:
    return sorted(perm) == list(range(n)) and _relabel(n, g1, perm) == g2


def gi_certificates(trials: int = 10, seed: int = 3) -> Dict[str, Any]:
    """An isomorphism witness is checkable; a corrupted one must be rejected."""
    rng = random.Random(seed)
    accepted = rejected = 0
    for _ in range(trials):
        n = 8
        g = _random_graph(rng, n, 0.45)
        perm = list(range(n))
        rng.shuffle(perm)
        h = _relabel(n, g, perm)
        if _is_valid_witness(n, g, h, perm):
            accepted += 1
        bad = perm[:]
        bad[0], bad[1] = bad[1], bad[0]
        if not _is_valid_witness(n, g, h, bad):
            rejected += 1
    return {"available": True, "trials": trials, "accepted": accepted, "rejected": rejected,
            "establishes": "the witness relation for GI is checkable in polynomial time and a "
                           "corrupted witness fails",
            "doesNotEstablish": "membership in P, or non-isomorphism of any pair: checking a "
                                "witness is the easy half",
            "method": "random 8-vertex graphs, permutation relabelling"}


# ---------------------------------------------------------------------------
SHOR_TARGETS = (15, 21, 33, 35, 77, 143, 323, 899)


def _multiplicative_order(a: int, n: int, cap: int = 100_000) -> Optional[int]:
    x, r = a % n, 1
    while x != 1:
        x = (x * a) % n
        r += 1
        if r > cap:
            return None
    return r


def shor_reduction() -> Dict[str, Any]:
    """The classical part of Shor: an even order yields a factor with good probability."""
    rows = []
    for n in SHOR_TARGETS:
        found = None
        for a in range(2, n):
            if gcd(a, n) != 1:
                found = {"n": n, "a": a, "factor": gcd(a, n), "via": "gcd shortcut"}
                break
            r = _multiplicative_order(a, n)
            if not r or r % 2:
                continue
            x = pow(a, r // 2, n)
            if x in (1, n - 1):
                continue
            f = gcd(x - 1, n)
            if 1 < f < n:
                found = {"n": n, "a": a, "order": r, "factor": f,
                         "cofactor": n // f, "via": "order"}
                break
            f = gcd(x + 1, n)
            if 1 < f < n:
                found = {"n": n, "a": a, "order": r, "factor": f,
                         "cofactor": n // f, "via": "order"}
                break
        rows.append(found or {"n": n, "factor": None})
    ok = [r for r in rows if r.get("factor") and r["n"] % r["factor"] == 0]
    return {"available": True, "targets": list(SHOR_TARGETS), "rows": rows,
            "factored": len(ok),
            "establishes": "the classical reduction factors every listed semiprime once an "
                           "even order is supplied",
            "doesNotEstablish": "that factoring is easy, that BQP ⊋ BPP, or anything about "
                                "P vs NP — the quantum part is a hypothesis here, not a machine",
            "method": "brute-force multiplicative order + gcd; no quantum simulation"}


from . import attack as _attack

proof_strategy_dispute = _attack.proof_strategy_dispute
ars_confluence = _attack.ars_confluence

PROBES = {"sat_vs_bruteforce": sat_vs_bruteforce, "cook_levin": cook_levin,
          "gi_certificates": gi_certificates, "shor_reduction": shor_reduction,
          "proof_strategy_dispute": proof_strategy_dispute,
          "ars_confluence": ars_confluence}


def build() -> Dict[str, Any]:
    body: Dict[str, Any] = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "problem": "PNP",
        "domain": "complexity",
        "status": "OPEN",
        "map": {"digest": D.digest(), "byKind": D.graph()["byKind"]},
        "formalStatement": None,
        "formalisationGap": ("core Lean has no Turing machines, complexity classes or "
                             "asymptotics over languages; stating P vs NP would need a "
                             "machine model and a formalised class hierarchy"),
        "probes": {name: fn() for name, fn in PROBES.items()},
        "note": ("No probe here bears on P vs NP: the question quantifies over all languages "
                 "and all polynomials, so there is no finite counterexample to search for. "
                 "Each probe checks a proved ingredient with its scope stated."),
    }
    hashed = {k: v for k, v in body.items() if k not in ("digest", "generatedAt")}
    body["digest"] = hashlib.sha256(
        json.dumps(hashed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return body


def check() -> Dict[str, Any]:
    if not OUT.exists():
        return {"ok": False, "reason": "receipt missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = build()
    drift = []
    if (stored.get("map") or {}).get("digest") != live["map"]["digest"]:
        drift.append("map")
    keys = ("agree", "accepted", "rejected", "factored", "systemsChecked", "nonconfluent",
            "dynamicNormalForms", "grounded", "techniquesInGrounded",
            "techniquesInGroundedWhenUnmodeled", "preferredCount", "stableCount")
    for name, probe in live["probes"].items():
        old = (stored.get("probes") or {}).get(name, {})
        if any(old.get(k) != probe.get(k) for k in keys if k in probe):
            drift.append(name)
    return {"ok": not drift, "drift": drift, "digest": live["digest"]}


def main(argv=None) -> int:
    args = list(argv or [])
    if "--check" in args:
        r = check()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    doc = build()
    if "--write" in args:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    summary = {name: {k: v for k, v in p.items()
                      if k in ("trials", "agree", "accepted", "rejected", "factored",
                               "available", "systemsChecked", "nonconfluent",
                               "dynamicNormalForms", "techniquesInGrounded")}
               for name, p in doc["probes"].items()}
    print(json.dumps({"problem": "PNP", "probes": summary, "digest": doc["digest"][:16]},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
