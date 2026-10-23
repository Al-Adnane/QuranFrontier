"""MCTS with Lean-in-the-loop evaluation (v6 frontier upgrade, wired).

Search space: candidate gap claims "alpha A is (not) a sum of two Abjad values"
for A near the top boundary. eval_fn uses the EXACT Python oracle for reward
shaping, and the winning claim is certified by a real Lean `decide` run —
MACHINE_CHECKED only on Lean exit 0.
"""
from __future__ import annotations
from typing import Dict, List
from .mcts import MCTSProofSearch
from .lean_bridge import check_lean_snippet, LEAN_AVAILABLE
from research.math.suites.frontier.additive import r3_bruteforce  # noqa (keeps additive instrument in scope)
from research.cqrf.core.abjad import ABJAD_MASHRIQI

VALS = sorted(ABJAD_MASHRIQI.values())
SUMS = {a + b for a in VALS for b in VALS}


def _lean_table() -> str:
    from research.cqrf.core.normalizer import ARABIC_ALPHABET_28
    vals = [ABJAD_MASHRIQI[c] for c in ARABIC_ALPHABET_28]
    rows = []
    for i in range(0, 28, 7):
        rows.append("  | " + " | ".join(f"{i + j} => {vals[i + j]}" for j in range(7)))
    rows.append("  | _ => 0")
    return "def abjadTable : Nat → Nat\n" + "\n".join(rows)


LEAN_TMPL = """namespace SearchCert
set_option maxRecDepth 100000
set_option maxHeartbeats 1000000
{TABLE}
def allPairs : List (Nat × Nat) :=
  (List.finRange 28).flatMap fun i => (List.finRange 28).map fun j =>
    (abjadTable i.val, abjadTable j.val)
def isPairSum (a : Nat) : Bool :=
  allPairs.any fun p => decide (p.1 + p.2 = a)
theorem cert_gap_{a} : isPairSum {a} = false := by decide
end SearchCert
"""


def oracle(alpha: int) -> bool:
    """Exact ground truth: is alpha a sum of two Abjad values?"""
    return alpha in SUMS


def expand_candidates(state: str) -> List[tuple]:
    """From a frontier alpha, propose neighboring alphas as actions."""
    try:
        base = int(state.split(":")[1])
    except Exception:
        base = 1950
    return [(f"alpha:{base + d}", 0.5) for d in (-3, -1, 1, 3)
            if 1800 <= base + d <= 2000]


def eval_gap_claim(action: str) -> tuple:
    """Reward 1.0 iff the claim 'alpha is a gap' is exactly true."""
    a = int(action.split(":")[1])
    is_gap = not oracle(a)
    return (1.0 if is_gap else 0.0, True)


def certify_gap(alpha: int, timeout: int = 120):
    """Lean certification of a single gap claim. Returns LeanResult."""
    return check_lean_snippet(LEAN_TMPL.format(TABLE=_lean_table(), a=alpha), timeout=timeout)


def search_gaps(start_alpha: int = 1950, iterations: int = 30) -> Dict:
    """MCTS over gap candidates + Lean certification of the winner."""
    search = MCTSProofSearch(expand_fn=expand_candidates,
                             eval_fn=eval_gap_claim, iterations=iterations)
    out = search.search(f"alpha:{start_alpha}")
    best_alpha = int(out["best_action"].split(":")[1])
    cert = certify_gap(best_alpha)
    out["certified_alpha"] = best_alpha
    out["lean_ok"] = cert.ok
    out["lean_available"] = LEAN_AVAILABLE
    out["status"] = ("MACHINE_CHECKED" if cert.ok
                     else "GAPS_REMAIN" if LEAN_AVAILABLE
                     else "LEAN_UNAVAILABLE")
    return out


# ---------------- Second domain: 3-AP-free extremal search ----------------

def apfree_oracle(subset: frozenset, n: int) -> bool:
    """Exact ground truth: subset of range(n) contains no 3-term AP."""
    s = set(subset)
    for a in s:
        for b in s:
            if b > a and (2 * b - a) in s:
                return False
    return True


def _parse_subset(state: str) -> frozenset:
    try:
        body = state.split(":", 1)[1]
        return frozenset(int(x) for x in body.split(",") if x != "")
    except Exception:
        return frozenset()


def expand_subsets(n: int):
    def fn(state: str) -> List[tuple]:
        cur = _parse_subset(state)
        acts = []
        for x in range(n):
            if x not in cur:
                acts.append((f"subset:{','.join(map(str, sorted(cur | {x})))}", 0.5))
        if cur:
            for x in cur:
                acts.append((f"subset:{','.join(map(str, sorted(cur - {x})))}", 0.3))
        return acts
    return fn


def eval_apfree(n: int):
    def fn(action: str) -> tuple:
        cur = _parse_subset(action)
        if not apfree_oracle(cur, n):
            return (0.0, False)
        return (len(cur) / float(n), False)
    return fn


APFREE_TMPL = """namespace SearchAPFree
set_option maxRecDepth 100000
set_option maxHeartbeats 1000000
def triples{nn} : List (Nat × Nat × Nat) := {triples}
def maskHas3AP{nn} (mask : Nat) : Bool :=
  triples{nn}.any fun t =>
    decide (mask &&& (1 <<< t.1) != 0) &&
    decide (mask &&& (1 <<< t.2.1) != 0) &&
    decide (mask &&& (1 <<< t.2.2) != 0)
def pop{nn} (mask : Nat) : Nat :=
  ((List.finRange {nn}).filter fun i => decide (mask &&& (1 <<< i.val) != 0)).length
theorem cert_witness{nn} : maskHas3AP{nn} {mask} = false ∧ pop{nn} {mask} = {k} := by
  decide
end SearchAPFree
"""


def _triples_lean(n: int) -> str:
    trips = [(a, a + d, a + 2 * d) for a in range(n)
             for d in range(1, (n - a - 1) // 2 + 1)]
    return "[" + ",".join(f"({a},{b},{c})" for a, b, c in trips) + "]"


def certify_apfree_witness(subset: frozenset, n: int, timeout: int = 120):
    """Lean certification that a concrete subset is 3-AP-free of claimed size."""
    mask = sum(1 << x for x in subset)
    code = APFREE_TMPL.format(nn=n, triples=_triples_lean(n),
                              mask=mask, k=len(subset))
    return check_lean_snippet(code, timeout=timeout)


def search_apfree(n: int = 10, iterations: int = 60, seed: int = 0) -> Dict:
    """MCTS for large 3-AP-free subsets + Lean certification of the winner.

    Seeded by default: expansion picks uniformly among children, so an unseeded run
    returns a different subset each time and a test comparing sizes is asserting
    nothing stable. Pass `seed=None` for a genuinely random search.
    """
    search = MCTSProofSearch(expand_fn=expand_subsets(n),
                             eval_fn=eval_apfree(n), iterations=iterations,
                             seed=seed)
    out = search.search("subset:")
    best = _parse_subset(out["best_action"])
    cert = certify_apfree_witness(best, n)
    out["best_subset"] = sorted(best)
    out["best_size"] = len(best)
    out["lean_ok"] = cert.ok
    out["lean_available"] = LEAN_AVAILABLE
    out["status"] = ("MACHINE_CHECKED" if cert.ok
                     else "GAPS_REMAIN" if LEAN_AVAILABLE
                     else "LEAN_UNAVAILABLE")
    return out
