"""Bounded BSD rank survey (one small part of the BSD dossier).

Family: y^2 = x^3 + a*x + b for integer a, b in [-R, R], excluding singular
curves (discriminant Delta = -16*(4a^3 + 27b^2) = 0, i.e. 4a^3 + 27b^2 = 0).

For each non-singular curve, compute with PARI/GP:
  - conductor                 (ellglobalred)
  - algebraic rank bounds     (ellrank) -> [r1, r2, s, L] with r1 <= rank <= r2
  - analytic rank             (ellanalyticrank) -> [an, L], where an is the order of
                               vanishing of L(E, s) at s = 1 and L the first nonzero
                               derivative

What PARI/GP guarantees (its own documentation, gp 2.19.1):
  * ellrank: r1 <= rank(E) <= r2. The rank is determined only when r1 == r2.
  * ellanalyticrank: "To determine this order, it is assumed that any value less
    than eps is zero", with eps = 2^(-bitprecision/2) by default. The analytic rank
    is therefore a numerical determination, not a proof of non-vanishing.

Each curve is classified exactly from those integers:
  proven_equal          r1 == r2 == an
  consistent_unproven   r1 < r2 and r1 <= an <= r2   (rank not determined)
  contradiction         an < r1 or an > r2           (would refute the rank equality)

The number of pairwise non-isomorphic curves over Q is counted exactly from the
standard criterion for short Weierstrass curves: (a, b) ~ (c, d) over Q iff there is
u in Q* with c = u^4 * a and d = u^6 * b.

Honest scope: this is a FINITE family. It does NOT establish the Birch-Swinnerton-Dyer
conjecture (which must hold for every elliptic curve over Q), and it does not address
the full BSD leading-coefficient formula. Ledger status is unchanged.

Usage:
  python3.14 -m research.cqrf.problems.millennium.tooling.bsd_rank_survey [--write]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

RADIUS = 10  # a, b in [-RADIUS, RADIUS]
EVIDENCE = Path(__file__).resolve().parents[1] / "evidence" / "bsd_evidence.json"

PROVEN_EQUAL = "proven_equal"
CONSISTENT_UNPROVEN = "consistent_unproven"
CONTRADICTION = "contradiction"


def is_singular(a: int, b: int) -> bool:
    """y^2 = x^3 + a x + b is singular iff 4a^3 + 27b^2 == 0."""
    return 4 * a**3 + 27 * b**2 == 0


def classify(r1: int, r2: int, an: int) -> str:
    """Classify one curve from the integers PARI/GP returns (see module docstring)."""
    if an < r1 or an > r2:
        return CONTRADICTION
    if r1 == r2:
        return PROVEN_EQUAL
    return CONSISTENT_UNPROVEN


def _int_root(n: int, k: int) -> int | None:
    """Exact integer k-th root of n >= 0 (k >= 2), or None if n is not a k-th power."""
    if n == 0:
        return 0
    r = 1 << ((n.bit_length() + k - 1) // k)  # >= the true root
    while True:
        nr = ((k - 1) * r + n // r ** (k - 1)) // k
        if nr >= r:
            break
        r = nr
    while r**k > n:
        r -= 1
    while (r + 1) ** k <= n:
        r += 1
    return r if r**k == n else None


def rational_root(x: Fraction, k: int) -> Fraction | None:
    """The rational r with r**k == x, or None when no such rational exists. Exact."""
    if x == 0:
        return Fraction(0)
    if x < 0:
        if k % 2 == 0:
            return None
        r = rational_root(-x, k)
        return None if r is None else -r
    p, q = _int_root(x.numerator, k), _int_root(x.denominator, k)
    if p is None or q is None:
        return None
    return Fraction(p, q)


def j_invariant(a: int, b: int) -> Fraction:
    """j = 1728 * 4a^3 / (4a^3 + 27b^2) for a non-singular y^2 = x^3 + a x + b."""
    return Fraction(1728 * 4 * a**3, 4 * a**3 + 27 * b**2)


def q_isomorphic(a: int, b: int, c: int, d: int) -> bool:
    """Are the non-singular curves y^2 = x^3 + a x + b and y^2 = x^3 + c x + d
    isomorphic over Q?  Exact: needs u in Q* with c = u^4 a and d = u^6 b."""
    if a != 0:
        u = rational_root(Fraction(c, a), 4)
        return u is not None and u**6 * b == d
    if b != 0:
        return rational_root(Fraction(d, b), 6) is not None
    return False  # (0, 0) is singular and is excluded upstream


def isomorphism_class_count(pairs: list[tuple[int, int]]) -> int:
    """Number of Q-isomorphism classes among non-singular short Weierstrass pairs.

    Curves can only be isomorphic when their j-invariants agree, so the pairwise
    test runs inside j-groups only.
    """
    parent = list(range(len(pairs)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    by_j: dict[Fraction, list[int]] = {}
    for i, (a, b) in enumerate(pairs):
        by_j.setdefault(j_invariant(a, b), []).append(i)
    for members in by_j.values():
        for x in range(len(members)):
            for y in range(x + 1, len(members)):
                i, k = members[x], members[y]
                if find(i) != find(k) and q_isomorphic(*pairs[i], *pairs[k]):
                    parent[find(i)] = find(k)
    return len({find(i) for i in range(len(pairs))})


def family(radius: int = RADIUS) -> list[tuple[int, int]]:
    """All non-singular coefficient pairs (a, b) with a, b in [-radius, radius]."""
    return [(a, b) for a in range(-radius, radius + 1)
            for b in range(-radius, radius + 1) if not is_singular(a, b)]


def build_gp_script(pairs: list[tuple[int, int]]) -> str:
    """One flat block per curve. Nested `for` loops do not parse reliably in gp, so
    the script is generated with no GP control flow at all."""
    lines = [
        'printf("META\\t%d.%d.%d\\t%d\\n", version()[1], version()[2], version()[3], '
        "bitprecision(1.));"
    ]
    for a, b in pairs:
        lines.append(
            "{my(E,g,rk,an);"
            f"E=ellinit([0,0,0,{a},{b}]);"
            "g=ellglobalred(E);rk=ellrank(E);an=ellanalyticrank(E);"
            f'printf("ROW\\t{a}\\t{b}\\t%d\\t%d\\t%d\\t%d\\t%s\\n",'
            'g[1],rk[1],rk[2],an[1],Str(an[2]));}'
        )
    return "\n".join(lines) + "\n"


def run_gp(script: str, expected: int, timeout: int = 1200) -> tuple[str, int, list[dict]]:
    """Run the script for `expected` curves. Returns (gp version, bit precision, rows).

    A META line carries the version and bit precision; each ROW line carries
    a, b, conductor, r1, r2, analytic rank and the first nonzero derivative.
    Anything short of `expected` parsed rows is an error, never a silent partial survey.
    """
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True,
                          timeout=timeout)
    version, bits, rows = None, None, []
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if parts[0] == "META" and len(parts) == 3:
            version, bits = parts[1], int(parts[2])
        elif parts[0] == "ROW" and len(parts) == 8:
            _, a, b, cond, r1, r2, an, l_text = parts
            rows.append({
                "a": int(a), "b": int(b), "conductor": int(cond),
                "rank": int(r1), "rank_upper_bound": int(r2),
                "analytic_rank": int(an),
                "first_nonzero_derivative": float(l_text),
            })
    if version is None or len(rows) != expected:
        raise RuntimeError(
            f"gp returned {len(rows)} of {expected} rows (version {version!r}); "
            f"stderr tail: {proc.stderr[-2000:]}")
    return version, bits, rows


def survey(radius: int = RADIUS) -> dict:
    pairs = family(radius)
    version, bits, rows = run_gp(build_gp_script(pairs), expected=len(pairs))
    eps = 2.0 ** (-(bits or 128) / 2)
    for r in rows:
        r["rank_proven"] = r["rank"] == r["rank_upper_bound"]
        r["classification"] = classify(r["rank"], r["rank_upper_bound"], r["analytic_rank"])
        r["match"] = r["classification"] == PROVEN_EQUAL
    counts = {c: sum(1 for r in rows if r["classification"] == c)
              for c in (PROVEN_EQUAL, CONSISTENT_UNPROVEN, CONTRADICTION)}
    dist: dict[int, int] = {}
    for r in rows:
        dist[r["rank"]] = dist.get(r["rank"], 0) + 1
    smallest_l = min(abs(r["first_nonzero_derivative"]) for r in rows)
    n = len(rows)
    classes = isomorphism_class_count([(r["a"], r["b"]) for r in rows])
    singular = [(a, b) for a in range(-radius, radius + 1)
                for b in range(-radius, radius + 1) if is_singular(a, b)]
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "family": (f"y^2 = x^3 + a*x + b, a,b in [{-radius},{radius}], non-singular; "
                   f"singular pairs excluded: {singular}"),
        "coefficient_pairs": n,
        "isomorphism_classes_over_Q": classes,
        "gp_version": version,
        "gp_bitprecision": bits,
        "analytic_rank_threshold": eps,
        "method": (
            "PARI/GP ellglobalred (conductor); ellrank -> [r1,r2,s,L] with "
            "r1 <= rank(E) <= r2 (rank determined only when r1 == r2); "
            "ellanalyticrank -> [an, L]: order of vanishing of L(E,s) at s=1 and the "
            "first nonzero derivative, computed on the assumption that any L-value "
            "below the threshold is zero"),
        "rank_proven": sum(1 for r in rows if r["rank_proven"]),
        "total_curves": n,
        "proven_equal": counts[PROVEN_EQUAL],
        "consistent_unproven": counts[CONSISTENT_UNPROVEN],
        "contradictions": counts[CONTRADICTION],
        "agree": counts[PROVEN_EQUAL],
        "mismatch": counts[CONTRADICTION],
        "rank_distribution": {str(k): v for k, v in sorted(dist.items())},
        "smallest_first_nonzero_derivative": smallest_l,
        "smallest_derivative_over_threshold": smallest_l / eps,
        "unproven_curves": [r for r in rows if not r["rank_proven"]],
        "mismatch_curves": [r for r in rows if r["classification"] == CONTRADICTION],
        "curves": rows,
        "establishes": (
            f"For each of the {n} coefficient pairs, PARI/GP {version} returns "
            f"ellrank = [r1, r2] and ellanalyticrank = an. {counts[PROVEN_EQUAL]} curves "
            f"have r1 = r2 = an: the Mordell-Weil rank is determined by PARI/GP and "
            f"equals the order of vanishing of L(E,s) at s = 1 as returned by "
            f"ellanalyticrank. {counts[CONSISTENT_UNPROVEN]} are consistent with the "
            f"equality but have r1 < r2 (rank not determined). {counts[CONTRADICTION]} "
            f"contradict it. The {n} pairs give {classes} pairwise non-isomorphic "
            f"curves over Q (exact check)."),
        "doesNotEstablish": (
            "BSD. (1) ellanalyticrank takes any L-value below its threshold to be zero "
            f"(here 2^(-{bits}/2) = {eps:.3g}), so each analytic rank is a numerical "
            "determination, not a proof that the L-value is non-zero. (2) The family is "
            f"finite (|a|, |b| <= {radius}); it says nothing about any other curve. "
            "(3) Only the rank equality is compared; the full BSD leading-coefficient "
            "formula (Sha, regulator, Tamagawa numbers, real period, torsion) is not "
            "addressed. Ledger status is unchanged."),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="merge into the evidence file")
    ap.add_argument("--radius", type=int, default=RADIUS)
    args = ap.parse_args()
    result = survey(args.radius)
    summary = {k: v for k, v in result.items() if k not in ("curves", "unproven_curves",
                                                            "mismatch_curves")}
    if not args.write:
        print(json.dumps(summary, indent=2))
        return
    doc = json.loads(EVIDENCE.read_text()) if EVIDENCE.exists() else {}
    doc["bounded_rank_survey"] = result
    EVIDENCE.write_text(json.dumps(doc, indent=2) + "\n")
    print(f"wrote {EVIDENCE}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
