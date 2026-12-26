"""The open-problem ledger: what each problem says, what its status is, and what we can check.

Why this exists. Asked to "solve" the great open problems, the framework's honest answer is
the one already in `open_problems.NO_CONTACT`: a Parikh vector does not touch the Riemann
hypothesis. What it *can* do is the part the 2026 record shows is hardest — state the problem
faithfully — and then run the only kind of check a finite machine can supply: search for a
counterexample in a bounded range, and say exactly what that does and does not establish.

Three grades of claim appear here, and they are never mixed:

    statement      the conjecture as a proposition (Lean, where its objects exist here)
    bounded        "no counterexample ≤ N" — refutation-only; silence proves nothing
    status         what the literature or an unverified announcement says, labelled as such

The ledger carries `establishes` and `doesNotEstablish` on every probe, because the failure
mode this project guards against is a computation whose scope is quietly widened into a proof.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from math import gcd, log
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "research" / "cqrf" / "data"
OUT = DATA / "open_problem_ledger.json"
LEAN = ROOT / "research" / "math" / "formal" / "OpenProblems.lean"

# status vocabulary — exhaustive by design, so nothing can be labelled ambiguously
OPEN = "OPEN"
CLAIMED_UNVERIFIED = "CLAIMED_UNVERIFIED"
ACTIVE_AT_CLAY = "ACTIVE_AT_CLAY"
INDEPENDENT = "INDEPENDENT_OF_ZFC"
RESOLVED = "RESOLVED_LITERATURE"
STATUSES = (OPEN, CLAIMED_UNVERIFIED, ACTIVE_AT_CLAY, INDEPENDENT, RESOLVED)

_NO_MATHLIB = ("core Lean 4.34.1, no Mathlib: the objects of the statement (ℂ, the zeta "
               "function, schemes, complexity classes) are not definable here, and a proxy "
               "would be the autoformalisation error of arXiv:2610.08144")


PROBLEMS: List[Dict[str, Any]] = [
    {"id": "RH", "name": "Riemann hypothesis", "field": "number theory",
     "statement": "Every non-trivial zero of the Riemann zeta function has real part 1/2.",
     "status": CLAIMED_UNVERIFIED,
     "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None,
     "statusBasis": "Alpöge announced a Lean proof on 2026-11-20; the independent replay "
                    "(rohanarun/alpoge-rh-replay) reports its source build, axiom audit and "
                    "Replay progress: 109,719/175,187 modules have recorded evidence; grh-lean builds with only propext, Classical.choice, Quot.sound (0 sorry). No verification receipt exists.",
     "sources": ["https://alpo.ge/remark.pdf", "https://github.com/rohanarun/alpoge-rh-replay"]},
    {"id": "NS", "name": "Navier–Stokes existence and smoothness", "field": "PDE",
     "statement": "For 3D incompressible Navier–Stokes: either global smooth solutions exist "
                  "for all smooth data, or there is a finite-time blow-up (statements C/D).",
     "status": ACTIVE_AT_CLAY,
     "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None,
     "statusBasis": "OpenAI announced a Lean-formalised forced blow-up on 2026-09-08; the Clay "
                    "Institute lists the problem as Active, not solved. Bastounis–Circelli–"
                    "Hansen (arXiv:2610.08144) argue the Lean statement does not correspond "
                    "to the natural-language claim.",
     "sources": ["https://www.claymath.org/millennium-problems/",
                 "https://arxiv.org/abs/2610.08144"]},
    {"id": "PNP", "name": "P versus NP", "field": "complexity theory",
     "statement": "P = NP or P ≠ NP for decision problems on a Turing machine.",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None, "statusBasis": "Clay lists it unsolved.", "sources": ["https://www.claymath.org/millennium-problems/"]},
    {"id": "BSD", "name": "Birch and Swinnerton-Dyer", "field": "arithmetic geometry",
     "statement": "The order of vanishing of L(E, s) at s = 1 equals the Mordell–Weil rank of E.",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None, "statusBasis": "Clay lists it unsolved.", "sources": ["https://www.claymath.org/millennium-problems/"]},
    {"id": "HODGE", "name": "Hodge conjecture", "field": "algebraic geometry",
     "statement": "Every Hodge class on a smooth projective variety over ℂ is a rational "
                  "linear combination of classes of algebraic cycles.",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None, "statusBasis": "Clay lists it unsolved.", "sources": ["https://www.claymath.org/millennium-problems/"]},
    {"id": "YM", "name": "Yang–Mills existence and mass gap", "field": "mathematical physics",
     "statement": "A non-trivial quantum Yang–Mills theory exists on ℝ⁴ for compact simple "
                  "gauge group G, with mass gap Δ > 0.",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None, "statusBasis": "Clay lists it unsolved.", "sources": ["https://www.claymath.org/millennium-problems/"]},
    {"id": "POINCARE", "name": "Poincaré conjecture", "field": "topology",
     "statement": "Every simply connected closed 3-manifold is homeomorphic to S³.",
     "status": RESOLVED, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None,
     "statusBasis": "Perelman 2002–2003; Clay award announced 2010, declined. Listed as the "
                    "contrast case: the only Clay problem with an accepted proof.",
     "sources": ["https://www.claymath.org/millennium-problems/"]},
    # --- statements this toolchain CAN carry ---------------------------------
    {"id": "COLLATZ", "name": "Collatz conjecture", "field": "number theory",
     "statement": "Every positive integer reaches 1 under n ↦ n/2 (even) or 3n+1 (odd).",
     "status": OPEN,
     "formalStatement": "CQRF.OpenProblems.Collatz", "formalisationGap": None,
     "probe": "collatz",
     "statusBasis": "Open. Verified computationally far beyond our probe limit; that is not "
                    "a proof, and our probe claims only its own range.",
     "sources": ["formal/OpenProblems.lean"]},
    {"id": "GOLDBACH", "name": "Goldbach conjecture", "field": "number theory",
     "statement": "Every even integer ≥ 4 is the sum of two primes.",
     "status": OPEN,
     "formalStatement": "CQRF.OpenProblems.Goldbach", "formalisationGap": None,
     "probe": "goldbach",
     "statusBasis": "Open (the weak/ternary form is proved). Our probe is a finite search.",
     "sources": ["formal/OpenProblems.lean"]},
    {"id": "TWIN", "name": "Twin prime conjecture", "field": "number theory",
     "statement": "Infinitely many primes p have p+2 prime.",
     "status": OPEN,
     "formalStatement": "CQRF.OpenProblems.TwinPrimes", "formalisationGap": None,
     "probe": "twins",
     "statusBasis": "Open. Bounded gaps are known (Zhang, Maynard, Polymath 8b); distance 2 "
                    "is not. A finite count cannot address infinitude.",
     "sources": ["formal/OpenProblems.lean"]},
    {"id": "CH", "name": "Continuum hypothesis", "field": "set theory",
     "statement": "There is no set whose cardinality lies strictly between ℵ₀ and 2^ℵ₀.",
     "status": INDEPENDENT, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None,
     "statusBasis": "Independent of ZFC (Gödel 1940, Cohen 1963). Not open: no proof can "
                    "settle it inside ZFC, so the live question is which axioms to adopt.",
     "sources": ["Gödel 1940", "Cohen 1963"]},
    {"id": "R55", "name": "Ramsey number R(5,5)", "field": "combinatorics",
     "statement": "The least n forcing a monochromatic K₅ in every red/blue colouring of K_n.",
     "status": OPEN, "formalStatement": None,
     "formalisationGap": "statable in core Lean, but the search space at n ≈ 43 is far beyond "
                         "this repository's compute; a probe here would establish nothing",
     "probe": None,
     "statusBasis": "Known bounds 43 ≤ R(5,5) ≤ 46 (Angeltveit–McKay 2024).",
     "sources": ["Angeltveit–McKay 2024"]},
]


# ---------------------------------------------------------------------------
# Probes: bounded, exact, refutation-only.
def _sieve(limit: int) -> bytearray:
    s = bytearray([1]) * (limit + 1)
    if limit >= 0:
        s[0] = 0
    if limit >= 1:
        s[1] = 0
    p = 2
    while p * p <= limit:
        if s[p]:
            s[p * p::p] = bytearray(len(s[p * p::p]))
        p += 1
    return s


def collatz_steps(n: int) -> int:
    """Steps for `n` to reach 1, or -1 if this path exceeds the safety cap."""
    steps, x = 0, n
    while x != 1:
        x = x // 2 if x % 2 == 0 else 3 * x + 1
        steps += 1
        if steps > 10_000:
            return -1
    return steps


def collatz(limit: int = 100_000) -> Dict[str, Any]:
    """Check every n ≤ limit reaches 1; report the longest trajectory and count."""
    cache: Dict[int, int] = {1: 0}
    worst_n, worst = 1, 0
    for n in range(2, limit + 1):
        path: List[int] = []
        x = n
        while x not in cache:
            if x == 1:
                break
            if len(path) > 10_000:        # a cycle not containing 1 would be a counterexample
                raise RuntimeError(f"trajectory from {n} exceeded the safety cap")
            path.append(x)
            x = x // 2 if x % 2 == 0 else 3 * x + 1
        base = cache.get(x, 0)
        for v in reversed(path):
            base += 1
            cache[v] = base
        if cache[n] > worst:
            worst, worst_n = cache[n], n
    return {"limit": limit, "checked": limit - 1, "allReachOne": True,
            "longestTrajectory": {"n": worst_n, "steps": worst},
            "establishes": f"no counterexample to Collatz among 1 ≤ n ≤ {limit:,}",
            "doesNotEstablish": "the universal statement; a wider search cannot close it",
            "method": "exact integer iteration, memoised"}


def goldbach(limit: int = 100_000) -> Dict[str, Any]:
    """Check every even n in [4, limit] is a sum of two primes."""
    prime = _sieve(limit)
    checked = 0
    for n in range(4, limit + 1, 2):
        found = None
        for p in range(2, n // 2 + 1):
            if prime[p] and prime[n - p]:
                found = (p, n - p)
                break
        if found is None:
            return {"limit": limit, "checked": checked, "allSumOfTwoPrimes": False,
                    "counterexample": n,
                    "establishes": f"a counterexample at {n}",
                    "doesNotEstablish": "nothing beyond that counterexample",
                    "method": "sieve of Eratosthenes + exact pair search"}
        checked += 1
    return {"limit": limit, "checked": checked, "allSumOfTwoPrimes": True,
            "example": {"6": list(goldbach_witness(6)), "100": list(goldbach_witness(100))},
            "establishes": f"no counterexample among even 4 ≤ n ≤ {limit:,}",
            "doesNotEstablish": "the universal statement",
            "method": "sieve of Eratosthenes + exact pair search"}


def goldbach_witness(n: int) -> Tuple[int, int]:
    """The smallest prime p with n-p also prime (raises if none)."""
    prime = _sieve(n)
    for p in range(2, n // 2 + 1):
        if prime[p] and prime[n - p]:
            return p, n - p
    raise ValueError(f"{n} is not a sum of two primes")


def twins(limit: int = 100_000) -> Dict[str, Any]:
    """Count twin prime pairs below `limit` and report the last one."""
    prime = _sieve(limit)
    pairs = [(p, p + 2) for p in range(2, limit - 1) if prime[p] and prime[p + 2]]
    return {"limit": limit, "pairsFound": len(pairs), "lastPair": list(pairs[-1]) if pairs else None,
            "deepestPrime": pairs[-1][1] if pairs else None,
            "establishes": f"this many twin pairs exist below {limit:,}",
            "doesNotEstablish": "infinitude; no finite count can",
            "method": "sieve of Eratosthenes"}


PROBES = {"collatz": collatz, "goldbach": goldbach, "twins": twins}


# ---------------------------------------------------------------------------
# Beyond the first list: the rest of the field, and the modes that apply to it.
PROBLEMS.extend([
    {"id": "ABC", "name": "abc conjecture", "field": "number theory",
     "statement": "For every ε>0 there are finitely many coprime a+b=c with "
                  "rad(abc) < c^(1+ε).",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": "abc_records",
     "refuteReason": "asymptotic in ε: no single finite triple refutes it, only a proof of "
                     "infinitely many above a threshold would",
     "statusBasis": "Mochizuki's IUT proof is disputed (Scholze–Stix); not accepted.",
     "sources": ["Mochizuki 2012", "Scholze–Stix 2018"]},
    {"id": "ERDOS_STRAUS", "name": "Erdős–Straus conjecture", "field": "number theory",
     "statement": "For every n ≥ 2 there are positive integers a,b,c with "
                  "4/n = 1/a + 1/b + 1/c.",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": "erdos_straus",
     "statusBasis": "Open; verified computationally far beyond our limit, which is not a proof.",
     "sources": ["Erdős–Straus 1948"]},
    {"id": "ODD_PERFECT", "name": "Odd perfect numbers", "field": "number theory",
     "statement": "No odd n equals the sum of its proper divisors.",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": "odd_perfect",
     "statusBasis": "None known; searches exceed 10^1500 by other methods. Our probe is a "
                    "bounded search with an even-number control.",
     "sources": ["Euler", "Ochem–Rao 2012"]},
    {"id": "WEAK_GOLDBACH", "name": "Weak (ternary) Goldbach", "field": "number theory",
     "statement": "Every odd integer ≥ 7 is the sum of three primes.",
     "status": RESOLVED,
     "formalStatement": None,
     "formalisationGap": "the theorem is proved (Helfgott 2013); re-proving it here is not "
                         "the task, and formalising it needs Mathlib's prime-counting",
     "probe": None, "confirmProbe": "weak_goldbach",
     "statusBasis": "Helfgott 2013, accepted. The contrast case for `confirm_bounded`: a "
                    "proved claim can be re-checked on a range, which is confirmation of "
                    "instances, not of the theorem.",
     "sources": ["Helfgott 2013"]},
    {"id": "SMOOTH_POINCARE4", "name": "Smooth 4-dimensional Poincaré", "field": "topology",
     "statement": "Every smooth 4-manifold homotopy equivalent to S⁴ is diffeomorphic to S⁴.",
     "status": OPEN, "formalStatement": None, "formalisationGap": _NO_MATHLIB,
     "probe": None,
     "refuteReason": "no finite search: a counterexample is a 4-manifold, not an integer",
     "statusBasis": "Open, and unlike its topological cousin (solved by Freedman).",
     "sources": ["Freedman 1982 (topological case)"]},
    {"id": "BB6", "name": "Busy Beaver BB(6)", "field": "computability",
     "statement": "The maximal number of steps a halting 6-state 2-symbol Turing machine runs.",
     "status": OPEN, "formalStatement": None,
     "formalisationGap": "statable in core Lean only via an explicit machine model, which this "
                         "repository does not carry; the value itself is a finite computation "
                         "no machine can currently finish",
     "probe": None,
     "refuteReason": "the search space is astronomically larger than any available compute; a "
                     "bounded run would establish nothing about the maximum",
     "statusBasis": "BB(5) = 47,176,870 was settled in 2024; BB(6) is already out of reach.",
     "sources": ["bbchallenge 2024"]},
])


# ---------------------------------------------------------------------------
# Three more probes. Each stays inside what a finite search can say.
def _spf(limit: int) -> List[int]:
    """Smallest prime factor for every n ≤ limit (0 and 1 map to themselves)."""
    spf = list(range(limit + 1))
    p = 2
    while p * p <= limit:
        if spf[p] == p:
            for m in range(p * p, limit + 1, p):
                if spf[m] == m:
                    spf[m] = p
        p += 1
    return spf


def _rad_many(nums: Tuple[int, ...], spf: List[int]) -> int:
    """rad of a product, from distinct primes of the factors (the product exceeds the sieve)."""
    primes = set()
    for n in nums:
        while n > 1:
            p = spf[n]
            primes.add(p)
            while n % p == 0:
                n //= p
    r = 1
    for p in primes:
        r *= p
    return r


def erdos_straus(limit: int = 5_000) -> Dict[str, Any]:
    """Search 4/n = 1/a + 1/b + 1/c for every n ≤ limit, with a ≤ b ≤ c."""
    missing: List[int] = []
    example = None
    for n in range(2, limit + 1):
        found = None
        a_lo, a_hi = max(1, n // 4), (3 * n) // 4 + 1
        for a in range(a_lo, a_hi + 1):
            r = 4 * a - n                       # (4/n - 1/a) = r/(a n)
            if r <= 0:
                continue
            b_lo = max(a, a * n // r + 1)
            b_hi = (2 * a * n) // r
            for b in range(b_lo, b_hi + 1):
                num = a * b * n
                den = 4 * a * b - n * (a + b)
                if den > 0 and num % den == 0:
                    found = (a, b, num // den)
                    break
            if found:
                break
        if not found:
            missing.append(n)
        elif example is None:
            example = {"n": n, "abc": list(found)}
    return {"limit": limit, "checked": limit - 1, "allSolved": not missing,
            "firstFailure": missing[0] if missing else None,
            "example": example,
            "establishes": f"no counterexample among 2 ≤ n ≤ {limit:,}",
            "doesNotEstablish": "the universal statement",
            "method": "exact rational search with a/b bounded from the equation"}


def odd_perfect(limit: int = 200_000) -> Dict[str, Any]:
    """Search odd n ≤ limit for σ(n) = 2n, with even perfect numbers as a positive control."""
    sigma = [1] * (limit + 1)                  # proper-divisor sums start with 1
    for d in range(2, limit // 2 + 1):
        for m in range(2 * d, limit + 1, d):   # 2*d, so n itself is never added
            sigma[m] += d
    odd_found = [n for n in range(3, limit + 1, 2) if sigma[n] == n]
    even = [n for n in range(2, limit + 1, 2) if sigma[n] == n]
    # the control must fire, or the sieve is wrong and the empty odd list means nothing
    control_ok = even[:3] == [6, 28, 496]
    return {"limit": limit, "oddFound": odd_found, "evenControl": even[:3],
            "controlOk": control_ok,
            "establishes": (f"no odd perfect number ≤ {limit:,}" if control_ok
                            else "nothing: the positive control failed"),
            "doesNotEstablish": "the non-existence conjecture; no finite search can establish it",
            "method": "proper-divisor sieve; even perfect numbers must appear as a control"}


def abc_records(limit: int = 300) -> Dict[str, Any]:
    """Quality records q = log c / log rad(abc) over coprime triples a+b=c ≤ limit."""
    spf = _spf(limit)
    best = None
    checked = above = 0
    for a in range(1, limit):
        for b in range(a + 1, limit - a + 1):
            c = a + b
            if c > limit:
                break
            if gcd(a, b) != 1:
                continue
            checked += 1
            q = log(c) / log(_rad_many((a, b, c), spf))
            if q > 1:
                above += 1
            if best is None or q > best["q"]:
                best = {"a": a, "b": b, "c": c, "q": round(q, 6)}
    return {"limit": limit, "checked": checked, "withQAbove1": above, "best": best,
            "establishes": f"the observed quality record for c ≤ {limit}",
            "doesNotEstablish": "the conjecture — asymptotic in ε; no finite set of triples "
                                "confirms or refutes it",
            "method": "coprime triples + radical from a smallest-prime-factor sieve"}


def weak_goldbach(limit: int = 50_000) -> Dict[str, Any]:
    """Confirm instances of the proved theorem: every odd n in [7, limit] is p+q+r."""
    prime = _sieve(limit)
    primes = [p for p in range(2, limit + 1) if prime[p]]
    checked = 0
    for n in range(7, limit + 1, 2):
        ok = False
        for p in primes:
            if p > n:
                break
            rest = n - p
            for q in primes:
                if q > rest:
                    break
                if prime[rest - q]:
                    ok = True
                    break
            if ok:
                break
        if not ok:
            return {"limit": limit, "checked": checked, "failedAt": n,
                    "establishes": f"a failure at {n}", "doesNotEstablish": "nothing",
                    "method": "exact search over primes"}
        checked += 1
    return {"limit": limit, "checked": checked, "allThree": True,
            "example": {"7": [2, 2, 3], "9": [3, 3, 3]},
            "establishes": f"instances for odd 7 ≤ n ≤ {limit:,}",
            "doesNotEstablish": "the theorem — it is proved independently (Helfgott 2013); "
                                "this only re-checks instances",
            "method": "exact search over primes"}


PROBES.update({"erdos_straus": erdos_straus, "odd_perfect": odd_perfect,
               "abc_records": abc_records, "weak_goldbach": weak_goldbach})


# ---------------------------------------------------------------------------
# The matrix: every problem × every mode, done or refused with a reason.
MODES = ("statement", "refute_bounded", "confirm_bounded", "claim_audit", "corpus_contact")

_NO_CORPUS = ("no contact: the conjecture's objects (integers, zeros, schemes, complexity "
              "classes) are not definable from verse data; the corpus's genuine contacts are "
              "combinatorial (sunflower, Frankl, Brouwer) and live in open_problems.py")


def matrix() -> Dict[str, Dict[str, Dict[str, Any]]]:
    rows: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for p in PROBLEMS:
        row: Dict[str, Dict[str, Any]] = {}
        if p["formalStatement"]:
            row["statement"] = {"state": "done", "result": p["formalStatement"]}
        else:
            row["statement"] = {"state": "refused", "reason": p["formalisationGap"]}

        if p.get("probe") in ("collatz", "goldbach", "twins", "erdos_straus", "odd_perfect"):
            row["refute_bounded"] = {"state": "done", "result": f"probe:{p['probe']}"}
        else:
            row["refute_bounded"] = {
                "state": "refused",
                "reason": p.get("refuteReason")
                          or ("no enumerable counterexample: refutation is not a finite "
                              "integer search")}

        if p.get("confirmProbe"):
            row["confirm_bounded"] = {"state": "done", "result": f"probe:{p['confirmProbe']}"}
        elif p["status"] == RESOLVED:
            row["confirm_bounded"] = {
                "state": "refused",
                "reason": "a proof of the general statement cannot be confirmed by instances"}
        else:
            row["confirm_bounded"] = {
                "state": "refused", "reason": "no resolved claim exists to confirm"}

        if p.get("claim"):
            row["claim_audit"] = {"state": "done", "result": p["claim"]}
        elif p["status"] == CLAIMED_UNVERIFIED or p["status"] == ACTIVE_AT_CLAY:
            row["claim_audit"] = {
                "state": "done",
                "result": "no verification receipt: source build, axiom audit, fresh kernel, "
                          "and statement-fidelity check all outstanding"}
        else:
            row["claim_audit"] = {
                "state": "refused", "reason": "no proof claim is on record for this problem"}

        row["corpus_contact"] = {"state": "refused",
                                 "reason": p.get("corpusContact") or _NO_CORPUS}
        rows[p["id"]] = row
    return rows


# ---------------------------------------------------------------------------
# Which folder holds each field's map. One folder per domain, added one domain at a time.
DOMAIN_FOLDERS = {
    "number theory": "research/cqrf/problems/number_theory/",
    "arithmetic geometry": "research/cqrf/problems/number_theory/",
    "complexity theory": "research/cqrf/problems/complexity/",
    "mathematical physics": "research/cqrf/problems/mathematical_physics/",
}


# ---------------------------------------------------------------------------
# Per-probe caps: each probe runs at the largest size that is still cheap here.
PROBE_CAP = {
    "collatz": lambda L: L,
    "goldbach": lambda L: L,
    "twins": lambda L: L,
    "erdos_straus": lambda L: min(L, 5_000),
    "odd_perfect": lambda L: min(L, 200_000),
    "abc_records": lambda L: min(L, 300),
    "weak_goldbach": lambda L: min(L, 50_000),
}


def build(limit: int = 200_000) -> Dict[str, Any]:
    names = sorted({p["probe"] for p in PROBLEMS if p.get("probe")} |
                   {p["confirmProbe"] for p in PROBLEMS if p.get("confirmProbe")})
    probes = {n: PROBES[n](PROBE_CAP[n](limit)) for n in names}
    body: Dict[str, Any] = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "producer": "research.cqrf.core.open_problem_ledger",
        "probeLimit": limit,
        "leanStatements": LEAN.relative_to(ROOT).as_posix() if LEAN.exists() else None,
        "problems": PROBLEMS,
        "probes": probes,
        "modes": list(MODES),
        "matrix": matrix(),
        "domainFolders": {p["id"]: DOMAIN_FOLDERS[p["field"]]
                          for p in PROBLEMS if p["field"] in DOMAIN_FOLDERS},
        "counts": {s: sum(1 for p in PROBLEMS if p["status"] == s) for s in STATUSES},
        "note": ("No entry here is a solution. `status` records the literature or an "
                 "announcement; `probe` records a bounded search with its own scope stated; "
                 "`matrix` records, for every problem, which modes of contact are done and "
                 "which are refused with a reason. The framework's contact with most of "
                 "these problems is none, and that is recorded rather than dressed up."),
    }
    hashed = {k: v for k, v in body.items() if k not in ("digest", "generatedAt")}
    body["digest"] = hashlib.sha256(
        json.dumps(hashed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return body


def check() -> Dict[str, Any]:
    """Is the written ledger current, and does any status disagree with the recomputation?"""
    if not OUT.exists():
        return {"ok": False, "reason": "ledger missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = build(stored.get("probeLimit", 200_000))
    old = {p["id"]: p for p in stored.get("problems", [])}
    changed = [p["id"] for p in live["problems"]
               if old.get(p["id"], {}).get("status") != p["status"]
               or old.get(p["id"], {}).get("statement") != p["statement"]]
    stale = []
    for pid, probe in live["probes"].items():
        if (stored.get("probes") or {}).get(pid) != probe:
            stale.append(pid)
    return {"ok": not changed and not stale, "changedProblems": changed,
            "staleProbes": stale, "digest": live["digest"]}


def main(argv=None) -> int:
    args = list(argv or [])
    if "--check" in args:
        r = check()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    limit = 200_000
    for a in args:
        if a.startswith("--limit="):
            limit = int(a.split("=", 1)[1])
    doc = build(limit)
    if "--write" in args:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    summary = {k: {kk: vv for kk, vv in v.items()
                   if kk not in ("establishes", "doesNotEstablish", "method")}
               for k, v in doc["probes"].items()}
    print(json.dumps({"counts": doc["counts"], "probes": summary,
                      "matrixCells": sum(len(r) for r in doc["matrix"].values()),
                      "digest": doc["digest"][:16]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
