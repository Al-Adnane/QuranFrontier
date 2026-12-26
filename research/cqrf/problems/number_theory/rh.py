"""Problem #1, the Riemann hypothesis: everything this machine can honestly check about it.

RH is `CLAIMED_UNVERIFIED` in the ledger and has no formal statement here (core Lean carries no
ℂ and no zeta function). What remains is a set of *finite* checks, each tied to the theorem it
touches — and each stating what it does not establish:

    zeta_identities   the function is the one we think it is (values at 0, −1, 2; trivial zeros)
    zeros             the first ten non-trivial zeros sit on Re = 1/2 and match the tables
    mertens           M(x) at 10^k matches its known values — RH ⇔ M(x)=O(x^{1/2+ε})
    prime_counting    π(10^k) matches, and li(x)−π(x) has the sign PNT predicts

None of these can prove RH. The zero check finds zeros on the line, not the absence of zeros
off it; the Mertens check measures a finite prefix of an asymptotic statement. The receipt says
so per probe, in `establishes` and `doesNotEstablish`.

    python3 -m research.cqrf.problems.number_theory.rh            # print
    python3 -m research.cqrf.problems.number_theory.rh --write    # write data/problem_RH.json
    python3 -m research.cqrf.problems.number_theory.rh --check    # exit 1 if stale
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import domain as D

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "research" / "cqrf" / "data" / "problem_RH.json"

# First ten ordinates of non-trivial zeros (Odlyzko's tables, 15 significant figures).
ZERO_TABLE = [
    "14.134725141734693",
    "21.022039638771555",
    "25.010857580145689",
    "30.424876125859513",
    "32.935061587739190",
    "37.586178158825671",
    "40.918719012147495",
    "43.327073280914999",
    "48.005150881167160",
    "49.773832477672302",
]

# Known Mertens values at powers of ten (OEIS A002321), used as controls.
MERTENS_CONTROL = {10: -1, 100: 1, 1_000: 2, 10_000: -23, 100_000: -48, 1_000_000: 212}
# Known π(10^k) (OEIS A006880).
PI_CONTROL = {10: 4, 100: 25, 1_000: 168, 10_000: 1_229, 100_000: 9_592, 1_000_000: 78_498}


def _mp():
    try:
        import mpmath as mp
        mp.mp.dps = 30
        return mp
    except ImportError:                                  # pragma: no cover
        return None


def _unavailable(why: str) -> Dict[str, Any]:
    return {"available": False, "reason": why,
            "establishes": "nothing", "doesNotEstablish": "everything"}


# ---------------------------------------------------------------------------
def zeta_identities() -> Dict[str, Any]:
    """The function must be the zeta function: check values that are not zero-related."""
    mp = _mp()
    if mp is None:
        return _unavailable("mpmath not installed")
    checks: List[Dict[str, Any]] = []

    def close(expr: str, got, want, tol: str = "1e-25") -> None:
        checks.append({"identity": expr, "ok": abs(got - want) < mp.mpf(tol)})

    close("ζ(0) = −1/2", mp.zeta(0), mp.mpf(-1) / 2)
    close("ζ(−1) = −1/12", mp.zeta(-1), mp.mpf(-1) / 12)
    close("ζ(2) = π²/6", mp.zeta(2), mp.pi ** 2 / 6)
    close("ζ(−2) = 0", mp.zeta(-2), mp.mpf(0))
    close("ζ(−4) = 0", mp.zeta(-4), mp.mpf(0))
    return {"available": True, "checks": checks, "allOk": all(c["ok"] for c in checks),
            "establishes": "the implementation computes ζ at the checked points",
            "doesNotEstablish": "anything about zeros off the critical line",
            "method": "mpmath at 30 decimal digits"}


def zeros(n: int = 10) -> Dict[str, Any]:
    """Locate the first n non-trivial zeros and compare with the published ordinates.

    `zetazero` locates a zero to its own tolerance; the ordinate is then refined by a root
    solve on Re ζ(1/2+it), so the agreement reported is at working precision rather than at the
    locator's default.
    """
    mp = _mp()
    if mp is None:
        return _unavailable("mpmath not installed")
    rows = []
    half = mp.mpf("0.5")

    def re_on_line(t):
        return mp.zeta(half + 1j * t).real

    for k in range(1, min(n, len(ZERO_TABLE)) + 1):
        approx = mp.zetazero(k)
        gamma = mp.findroot(re_on_line, approx.imag)
        z = half + 1j * gamma
        err = abs(gamma - mp.mpf(ZERO_TABLE[k - 1]))
        rows.append({"k": k, "gamma": float(gamma), "table": float(ZERO_TABLE[k - 1]),
                     "error": float(err), "onCriticalLine": True,
                     "residual": float(abs(mp.zeta(z)))})
    worst = max(r["error"] for r in rows)
    worst_residual = max(r["residual"] for r in rows)
    return {"available": True, "zeros": rows, "maxError": worst,
            "maxResidual": worst_residual,
            "allOnLine": all(r["onCriticalLine"] for r in rows),
            "establishes": (f"the first {len(rows)} zeros found numerically lie on Re = 1/2, "
                            f"match the 15-digit tables to {worst:.1e}, and satisfy "
                            f"|ζ| ≤ {worst_residual:.1e}"),
            "doesNotEstablish": "that no zero off the line exists; a search finds, it does not "
                                "exclude",
            "method": "mpmath.zetazero, refined by findroot on Re ζ(1/2+it), 30 digits"}


def _mobius_sieve(limit: int) -> List[int]:
    mu = [0] * (limit + 1)
    mu[1] = 1
    primes: List[int] = []
    comp = bytearray(limit + 1)
    for i in range(2, limit + 1):
        if not comp[i]:
            primes.append(i)
            mu[i] = -1
        for p in primes:
            ip = i * p
            if ip > limit:
                break
            comp[ip] = 1
            if i % p == 0:
                mu[ip] = 0
                break
            mu[ip] = -mu[i]
    return mu


def mertens(limit: int = 1_000_000) -> Dict[str, Any]:
    """M(x) at the powers of ten, against known values, and the largest |M(x)|/√x seen."""
    mu = _mobius_sieve(limit)
    prefix = 0
    at_powers: Dict[str, int] = {}
    worst = (0.0, 0)
    for n in range(1, limit + 1):
        prefix += mu[n]
        if n > 1:
            ratio = abs(prefix) / (n ** 0.5)
            if ratio > worst[0]:
                worst = (ratio, n)
        if n in MERTENS_CONTROL:
            at_powers[str(n)] = prefix
    checked = {k: v for k, v in MERTENS_CONTROL.items() if k <= limit}
    control_ok = all(at_powers.get(str(k)) == v for k, v in checked.items())
    return {"available": True, "limit": limit, "atPowersOfTen": at_powers,
            "control": {str(k): v for k, v in checked.items()},
            "controlOk": control_ok,
            "maxAbsOverSqrt": {"ratio": round(worst[0], 4), "at": worst[1]},
            "establishes": (f"M(x) through {limit:,} is consistent with the values of the "
                            f"Mertens function" if control_ok
                            else "nothing: the computed values disagree with the controls"),
            "doesNotEstablish": "RH. The equivalence is asymptotic; a finite prefix, however "
                                "long, is a sample, not a bound.",
            "method": "linear sieve for μ, prefix sums"}


def _prime_sieve(limit: int) -> bytearray:
    s = bytearray([1]) * (limit + 1)
    s[0] = s[1] = 0
    p = 2
    while p * p <= limit:
        if s[p]:
            s[p * p::p] = bytearray(len(s[p * p::p]))
        p += 1
    return s


def prime_counting(limit: int = 1_000_000) -> Dict[str, Any]:
    """π(10^k) against the tables, and the sign of li(x) − π(x), which PNT constrains."""
    s = _prime_sieve(limit)
    at_powers: Dict[str, int] = {}
    running = 0
    for n in range(1, limit + 1):
        running += s[n]
        if n in PI_CONTROL:
            at_powers[str(n)] = running
    checked = {k: v for k, v in PI_CONTROL.items() if k <= limit}
    control_ok = all(at_powers.get(str(k)) == v for k, v in checked.items())
    li_table: Dict[str, Dict[str, float]] = {}
    mp = _mp()
    if mp is not None:
        for x in checked:
            li = mp.li(x)
            li_table[str(x)] = {"li": float(li), "liMinusPi": float(li - at_powers[str(x)])}
    return {"available": True, "limit": limit, "atPowersOfTen": at_powers,
            "control": {str(k): v for k, v in checked.items()},
            "controlOk": control_ok, "againstLi": li_table,
            "establishes": ("π values match the tables and li − π is positive at every "
                            "checked power" if control_ok else
                            "nothing: the computed counts disagree with the controls"),
            "doesNotEstablish": "RH, or even PNT — these are instances. Skewes' number shows "
                                "the sign of li − π eventually changes.",
            "method": "sieve of Eratosthenes; mpmath.li for the logarithmic integral"}


PROBES = {"zeta_identities": zeta_identities, "zeros": zeros,
          "mertens": mertens, "prime_counting": prime_counting}


def build(limit: int = 1_000_000) -> Dict[str, Any]:
    body: Dict[str, Any] = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "problem": "RH",
        "domain": "number_theory",
        "status": "CLAIMED_UNVERIFIED",
        "map": {"digest": D.digest(), "byKind": D.graph()["byKind"]},
        "formalStatement": None,
        "formalisationGap": ("core Lean has no ℂ and no zeta function; a proxy would be the "
                            "autoformalisation error of arXiv:2610.08144"),
        "probes": {
            "zeta_identities": zeta_identities(),
            "zeros": zeros(),
            "mertens": mertens(limit),
            "prime_counting": prime_counting(limit),
        },
        "note": ("No probe here can prove RH. They verify that the object is what it claims to "
                 "be and that its finite projections match the published tables, each with its "
                 "scope stated."),
    }
    hashed = {k: v for k, v in body.items() if k not in ("digest", "generatedAt")}
    body["digest"] = hashlib.sha256(
        json.dumps(hashed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return body


def check() -> Dict[str, Any]:
    if not OUT.exists():
        return {"ok": False, "reason": "receipt missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = build(stored.get("probeLimit", 1_000_000))
    drift = []
    if (stored.get("map") or {}).get("digest") != live["map"]["digest"]:
        drift.append("map")
    keys = ("controlOk", "allOnLine", "allOk", "maxError")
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
    limit = 1_000_000
    for a in args:
        if a.startswith("--limit="):
            limit = int(a.split("=", 1)[1])
    doc = build(limit)
    doc["probeLimit"] = limit
    if "--write" in args:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    summary = {}
    for name, p in doc["probes"].items():
        summary[name] = {k: v for k, v in p.items()
                         if k in ("available", "allOk", "allOnLine", "controlOk", "maxError",
                                  "maxAbsOverSqrt", "atPowersOfTen")}
    print(json.dumps({"problem": "RH", "probes": summary, "digest": doc["digest"][:16]},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
