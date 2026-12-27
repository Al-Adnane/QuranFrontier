"""Leading-coefficient probe for the BSD dossier (one small part).

For the bounded family y^2 = x^3 + a*x + b (integers a, b with |a|, |b| <= R, non-singular,
and the short model itself minimal) this evaluates the BSD leading-coefficient quotient

    #Sha_pred = L^(r)(E,1)/r! * #E(Q)_tors^2 / (Omega_E * Reg * prod_p c_p),  r = rank(E),

from
  * PARI/GP: L^(r)(E,1) (ellanalyticrank; checked to equal lfun(E,1,r), i.e. the raw
    derivative, so the division by r! is done here), the product of Tamagawa numbers
    (ellglobalred), the torsion order (elltors), the rank bounds and points (ellrank),
    the ellsaturation-saturated points (ellsaturation with bound 100) and the canonical
    height pairing (ellheight), whose determinant gives the regulator of those points;
  * Arb (python-flint): a rigorous enclosure of the real period
    Omega_E = integral over E(R) of |dx / (2y)|.

Under BSD, #Sha_pred is the order of the Tate-Shafarevich group when the saturated points
form a basis of E(Q)/tors. Saturation with bound 100 only rules out a remaining index
divisible by a prime less than 100 (it removes the index-3 sublattice seen on 389a1): a
non-integer rational square p^2/q^2 still signals a residual index divisible by q, and an
integer square does not prove the index is 1.

Honest scope: #Sha_pred is a prediction, not a computation of Sha; the L-values and
canonical heights are numerical; the family is finite. Nothing here is evidence for BSD and
the ledger status is unchanged.

Usage:
  python3.14 -m research.cqrf.problems.millennium.tooling.bsd_leading_coefficient [--write]
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

from flint import acb, arb, ctx

RADIUS = 10
EVIDENCE = Path(__file__).resolve().parents[1] / "evidence" / "bsd_evidence.json"
PREC = 192


# ---------------------------------------------------------------- family

def is_singular(a: int, b: int) -> bool:
    """y^2 = x^3 + a x + b is singular iff 4a^3 + 27b^2 == 0."""
    return 4 * a**3 + 27 * b**2 == 0


# ---------------------------------------------------------------- minimality (PARI/GP)

_MINIMALITY_CACHE: dict[tuple[int, int], int] = {}


def minimality_u(pairs: list[tuple[int, int]], timeout: int = 600) -> dict[tuple[int, int], int]:
    """Scaling u of y^2 = x^3 + a*x + b from PARI/GP ellglobalred, cached per pair.

    ellglobalred(E) returns [N, [u, r, s, t], ...] where u >= 1 is the scaling that carries
    the given model to a global minimal model. The short model is minimal iff u == 1.
    Pairs missing from _MINIMALITY_CACHE are queried in one batched gp process; a call
    whose pairs are all cached spawns nothing. Requires gp on PATH.
    """
    missing = list(dict.fromkeys(p for p in pairs if p not in _MINIMALITY_CACHE))
    if missing:
        lines = ["default(realprecision, 80);"]
        for a, b in missing:
            lines.append(
                "{my(E,g);"
                f"E=ellinit([0,0,0,{a},{b}]);g=ellglobalred(E);"
                f'printf("U\\t{a}\\t{b}\\t%d\\n",g[2][1]);}}'
            )
        with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
            f.write("\n".join(lines) + "\n")
            path = f.name
        proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True,
                              timeout=timeout)
        found: dict[tuple[int, int], int] = {}
        for line in proc.stdout.splitlines():
            parts = line.split("\t")
            if parts[0] == "U" and len(parts) == 4:
                found[(int(parts[1]), int(parts[2]))] = int(parts[3])
        absent = [pair for pair in missing if pair not in found]
        if absent:
            raise RuntimeError(
                f"gp returned no ellglobalred scaling for {len(absent)} of {len(missing)} "
                f"pairs (e.g. {absent[:5]}); stderr tail: {proc.stderr[-2000:]}")
        _MINIMALITY_CACHE.update(found)
    return {pair: _MINIMALITY_CACHE[pair] for pair in pairs}


def short_model_is_minimal(a: int, b: int) -> bool:
    """Is y^2 = x^3 + a*x + b globally minimal over Q?

    True iff PARI/GP ellglobalred(E)[2][1] == 1 for E = ellinit([0,0,0,a,b]) (requires
    gp on PATH; results are cached in _MINIMALITY_CACHE). This is true minimality over Q,
    not only the pure scaling test u^4 | a, u^6 | b: a general integral change of
    variables, translation in x and y included, can lower a model whose a, b are not
    divisible by u^4, u^6. For example (-11, 6) and (-16, 16) both have ellglobalred
    scaling u = 2, so their short models are not minimal even though the pure-scaling
    test accepts them. family() batches all queries for a box in one gp call.
    """
    return minimality_u([(a, b)])[(a, b)] == 1


is_minimal_model = short_model_is_minimal


def family(radius: int = RADIUS) -> list[tuple[int, int]]:
    """Non-singular coefficient pairs whose short model is minimal over Q."""
    candidates = [(a, b) for a in range(-radius, radius + 1)
                  for b in range(-radius, radius + 1) if not is_singular(a, b)]
    u = minimality_u(candidates)
    return [pair for pair in candidates if u[pair] == 1]


# ---------------------------------------------------------------- PARI/GP part

def build_gp_script(pairs: list[tuple[int, int]]) -> str:
    """One flat block per curve (no GP control flow; nested loops do not parse reliably).

    Each ROW carries: a, b, conductor, Tamagawa product, torsion order, r1, r2, analytic
    rank, L^(r)(E,1), regulator of the ellsaturation-saturated ellrank points. The
    precision is pinned so the recorded values are not at the GP default.
    """
    lines = ["default(realprecision, 80);"]
    for a, b in pairs:
        lines.append(
            "{my(E,g,T,rk,an,L,H,reg);"
            f"E=ellinit([0,0,0,{a},{b}]);"
            "g=ellglobalred(E);T=elltors(E);rk=ellrank(E);an=ellanalyticrank(E);"
            "L=rk[4];if(#L>0,L=ellsaturation(E,L,100));reg=1;"
            "if(#L>0,H=matrix(#L,#L,i,j,ellheight(E,L[i],L[j]));reg=matdet(H));"
            f'printf("ROW\\t{a}\\t{b}\\t%d\\t%d\\t%d\\t%d\\t%d\\t%d\\t%s\\t%s\\n",'
            'g[1],g[3],T[1],rk[1],rk[2],an[1],Str(an[2]),Str(reg));}'
        )
    return "\n".join(lines) + "\n"


def run_gp(script: str, expected: int, timeout: int = 2400) -> tuple[str, list[dict]]:
    """Run the script for `expected` curves; anything short of that is an error."""
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True,
                          timeout=timeout)
    version, rows = None, []
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if parts[0] == "ROW" and len(parts) == 11:
            _, a, b, cond, tam, tors, r1, r2, an, l_raw, reg = parts
            rows.append({
                "a": int(a), "b": int(b), "conductor": int(cond),
                "tamagawa_product": int(tam), "torsion_order": int(tors),
                "rank": int(r1), "rank_upper_bound": int(r2), "analytic_rank": int(an),
                "l_derivative_raw": l_raw, "regulator_of_returned_points": reg,
            })
    if len(rows) != expected:
        raise RuntimeError(f"gp returned {len(rows)} of {expected} rows; "
                           f"stderr tail: {proc.stderr[-2000:]}")
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write('printf("VER\\t%d.%d.%d\\n", version()[1], version()[2], version()[3]);')
        vpath = f.name
    ver = subprocess.run(["gp", "-q", vpath], capture_output=True, text=True, timeout=60)
    for line in ver.stdout.splitlines():
        if line.startswith("VER\t"):
            version = line.split("\t")[1]
    return version, rows


# ---------------------------------------------------------------- real period (Arb)

def _arb_exact(x: Fraction | int) -> arb:
    x = Fraction(x)
    return arb(x.numerator) / arb(x.denominator)


@contextmanager
def _working_precision():
    """Run a block at the working precision.

    python-flint's default context is 53 bits. Every operand here can be a tight
    enclosure and the arithmetic that still rounds it away: (1 - 1e-51) computed at 53
    bits comes back as 0.9999999999999998, which no1e-20 square test can accept. Any
    block that does arithmetic on these values runs inside this manager.
    """
    old = ctx.prec
    ctx.prec = PREC
    try:
        yield
    finally:
        ctx.prec = old


def _at_working_precision(func):
    """Decorator: run the whole call at the working precision (see _working_precision)."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        with _working_precision():
            return func(*args, **kwargs)
    return wrapper


def _parse(value: str) -> arb:
    """Parse a decimal string at the working precision.

    python-flint's default context is 53 bits, so arb(<80-digit GP string>) silently keeps
    only 16 digits (radius 4.8e-17). Every value that arrives as text goes through here.
    """
    old = ctx.prec
    ctx.prec = PREC
    try:
        return arb(value)
    finally:
        ctx.prec = old


def _fmt(value: arb) -> str:
    """Format an arb at the working precision.

    str() at the 53-bit default rounds the midpoint and the radius together: an enclosure
    of 1.3e-57 is printed as [+/- 3.4e-15], which reads as an error five orders worse
    than it is. Evidence strings are produced here instead.
    """
    old = ctx.prec
    ctx.prec = PREC
    try:
        return str(value)
    finally:
        ctx.prec = old


def _bisect(lo: arb, hi: arb, sign) -> arb:
    """Bisect until Arb can no longer decide the sign of the polynomial (ball contains 0)."""
    s_lo = sign(lo)
    for _ in range(300):
        mid = (lo + hi) / 2
        s_mid = sign(mid)
        if s_mid == 0:
            break  # the root lies in [lo, hi] and the ball no longer separates it
        if s_mid == s_lo:
            lo = mid
        else:
            hi = mid
    return lo.union(hi)


def real_root_enclosures(a: int, b: int) -> list[arb]:
    """Rigorous enclosures, ascending, of the real roots of x^3 + a x + b.

    A grid scan with Arb sign tests brackets every root (a sign is only accepted when the
    ball does not contain zero) and each bracket is bisected. The scan repeats with half
    the step until the number of roots found equals the number of distinct real roots the
    discriminant forces: D = -4a^3 - 27b^2 > 0 gives three, D < 0 gives one, and D = 0 is
    the singular case excluded from the family. No floating-point root finder is used.
    """
    old = ctx.prec
    ctx.prec = 256
    try:
        A, B = _arb_exact(a), _arb_exact(b)
        bound = max(abs(a), abs(b), 1) + 1
        expected = 3 if -4 * a**3 - 27 * b**2 > 0 else 1

        def sign(x: arb) -> int:
            v = x * x * x + A * x + B
            if v > 0:
                return 1
            if v < 0:
                return -1
            return 0  # exact zero, or the ball straddles zero

        step = Fraction(1, 4)
        for _ in range(60):
            found: list[arb] = []
            prev_x, prev_s = _arb_exact(-bound), sign(_arb_exact(-bound))
            n = int(2 * bound / step)
            for i in range(1, n + 1):
                x = _arb_exact(Fraction(-bound) + step * i)
                s = sign(x)
                if s == 0:
                    found.append(x if prev_s == 0 else _bisect(prev_x, x, sign))
                elif prev_s != 0 and s != prev_s:
                    found.append(_bisect(prev_x, x, sign))
                prev_x, prev_s = x, s
            if len(found) == expected:
                return sorted(found, key=lambda r: float(r))
            step /= 2
        raise RuntimeError(f"root scan for x^3+{a}x+{b} never matched the discriminant "
                           f"count {expected}")
    finally:
        ctx.prec = old


def _integrate(f, lo, hi) -> arb:
    """Rigorous integral of f between real limits; f must be complex-analytic (acb -> acb).

    The callback has to honour the imaginary part of its argument: acb_calc_integrate
    estimates its own error from the analytic continuation, and a callback that returns
    f(Re z) makes that estimate collapse -- the result is then exactly (b - a) * f(mid),
    wrong by about one percent and still reported with a tight radius. rel_tol is pinned
    as well, so the enclosure is not left to a library default.
    """
    def g(z, analytic):
        return f(z)
    return acb.integral(g, lo, hi, rel_tol=arb("1e-40"), abs_tol=arb("1e-40")).real


def _i_from_root_to_infinity(e: arb, a: arb) -> arb:
    """integral from e to infinity of dx / sqrt(x^3 + a x + b), where e is a real root.

    With x = e + t^2 the integrand is 2 / sqrt(t^4 + 3 e t^2 + 3 e^2 + a); the tail
    t in [1, infinity) is mapped to u = 1/t in (0, 1]. The argument of the square root is
    strictly positive on both ranges: it equals (x - e2)(x - e3) with x >= e.
    """
    c = 3 * e * e + a

    def head(t):  # acb
        return acb(2) / (t**4 + 3 * e * t * t + c).sqrt()

    def tail(u):  # acb
        return acb(2) / (1 + 3 * e * u * u + c * u**4).sqrt()

    return _integrate(head, 0, 1) + _integrate(tail, 0, 1)


def real_period(a: Fraction | int, b: Fraction | int) -> tuple[arb, dict]:
    """Omega_E = integral over E(R) of |dx / (2y)| for y^2 = x^3 + a x + b (minimal model).

    One real component (Delta < 0, a single real root x0): Omega = int_{x0}^inf dx/sqrt(Q).
    Two components (Delta > 0, roots e1 > e2 > e3): the identity component contributes
    int_{e1}^inf dx/sqrt(Q); the other contributes int_{e3}^{e2} dx/sqrt(Q), computed here
    directly with x = m - d cos(theta) so that both endpoint singularities cancel.

    real_root_enclosures returns the roots ascending, so they are unpacked explicitly:
    e3 < e2 < e1.
    """
    old = ctx.prec
    ctx.prec = PREC
    try:
        A = _arb_exact(a)
        roots = real_root_enclosures(a, b)
        detail = {"components": len(roots) - 1 if len(roots) == 3 else 1}
        if len(roots) == 1:
            return _i_from_root_to_infinity(roots[0], A), detail
        e3, e2, e1 = roots[0], roots[1], roots[2]
        m, d = (e2 + e3) / 2, (e2 - e3) / 2
        pi = arb.pi()

        def other(theta):  # acb
            return acb(1) / (e1 - m + d * theta.cos()).sqrt()

        identity = _i_from_root_to_infinity(e1, A)
        second = _integrate(other, 0, pi)
        detail["identity_component"] = float(identity)
        detail["other_component"] = float(second)
        return identity + second, detail
    finally:
        ctx.prec = old


# ---------------------------------------------------------------- quotient

@_at_working_precision
def rational_square(x: arb, max_q: int = 200, rel_tol: str = "1e-20"):
    """(p, q) with |x - (p/q)^2| <= rel_tol * x and q <= max_q, else None. Exact-ball test."""
    if not (x > 0):
        return None
    s = float(x.sqrt())
    tol = _parse(rel_tol) * x
    for q in range(1, max_q + 1):
        p = round(s * q)
        if p <= 0:
            continue
        g = math.gcd(p, q)
        pp, qq = p // g, q // g
        cand = (arb(pp) / arb(qq)) ** 2
        diff = abs(x - cand)
        if diff <= tol:
            return pp, qq
    return None


@_at_working_precision
def leading_coefficient(row: dict, omega: arb, period_detail: dict) -> dict:
    """Fill in the BSD leading-coefficient quotient for one curve."""
    L = _parse(row["l_derivative_raw"])
    reg = _parse(row["regulator_of_returned_points"])
    r, t, c = row["rank"], row["torsion_order"], row["tamagawa_product"]
    quot = (L / math.factorial(r)) * (t * t) / (omega * reg * c)
    out = dict(row)
    out["l_derivative_over_factorial"] = float(L / math.factorial(r))
    out["real_period"] = float(omega)
    out["real_period_enclosure"] = _fmt(omega)
    out["real_period_components"] = period_detail["components"]
    out["sha_predicted"] = float(quot)
    out["sha_predicted_enclosure"] = _fmt(quot)
    sq = rational_square(quot)
    out["sha_predicted_sqrt"] = f"{sq[0]}/{sq[1]}" if sq else None
    out["sha_is_rational_square"] = sq is not None
    out["sha_is_integer_square"] = bool(sq and sq[1] == 1)
    if sq:
        cand = (arb(sq[0]) / arb(sq[1])) ** 2
        out["square_relative_deviation"] = float(abs(quot - cand) / quot)
    else:
        out["square_relative_deviation"] = None
    return out


# ---------------------------------------------------------------- period validation

@_at_working_precision
def period_validation() -> list[dict]:
    """Two independent checks of the real-period convention, both computable here.

    1. y^2 = x^3 - x (conductor 32, two real components): the classical identity
       Omega = 2 * pi / AGM(1, sqrt2), computed with mpmath from the AGM definition.
       Nothing about BSD enters this reference.
    2. y^2 = x^3 + 1 (conductor 36, rank 0): BSD is a theorem in rank 0 (Kolyvagin,
       from Gross-Zagier) and Cassels' theorem makes #Sha a perfect square whenever it
       is finite, so L(E,1) * #tors^2 / (Omega * prod c_p) must be the square of a
       rational. The reference value comes from PARI/GP and the period from Arb; a
       period one percent wrong destroys the square, which is how the first version of
       this instrument failed.

    Deviations are recorded rather than asserted; the ledger status is unaffected.
    """
    cases = [
        {"curve": "y^2 = x^3 - x", "a": -1, "b": 0, "conductor": 32,
         "check": "classical identity 2*pi/AGM(1,sqrt2), no BSD used"},
        {"curve": "y^2 = x^3 + 1", "a": 0, "b": 1, "conductor": 36,
         "check": ("rank-0 BSD is a theorem (Kolyvagin) and Cassels makes a finite #Sha "
                   "a square, so the quotient must be a square of a rational")},
    ]
    import mpmath
    mpmath.mp.dps = 60

    def _agm(x, y):
        for _ in range(200):
            if x == y:
                break
            x, y = (x + y) / 2, mpmath.sqrt(x * y)
        return x

    out = []
    for case in cases:
        a, b = case["a"], case["b"]
        omega, detail = real_period(a, b)
        version, rows = run_gp(build_gp_script([(a, b)]), expected=1, timeout=300)
        row = rows[0]
        L = _parse(row["l_derivative_raw"])
        r, t, c = row["rank"], row["torsion_order"], row["tamagawa_product"]
        rec = dict(case)
        rec.update({
            "components": detail["components"],
            "real_period_arb": _fmt(omega),
            "gp_version": version,
            "rank": r, "torsion_order": t, "tamagawa_product": c,
            "l_value": row["l_derivative_raw"],
        })
        if case["conductor"] == 32:
            ref = _parse(mpmath.nstr(2 * mpmath.pi / _agm(mpmath.mpf(1), mpmath.sqrt(2)), 50))
            dev = abs(omega - ref) / ref
            rec["reference_value"] = _fmt(ref)
            rec["relative_deviation"] = float(dev)
            rec["check_passed"] = bool(dev < arb("1e-40"))
        else:
            if r != 0:
                raise RuntimeError(f"anchor curve y^2 = x^3 + 1 came back of rank {r}, "
                                   "so the rank-0 statement does not apply to it")
            quot = L * t * t / (omega * c)
            sq = rational_square(quot)
            rec["quotient"] = float(quot)
            rec["quotient_is_rational_square"] = sq is not None
            rec["quotient_sqrt"] = f"{sq[0]}/{sq[1]}" if sq else None
            rec["quotient_relative_deviation_from_1"] = float(abs(quot - 1) / quot)
            rec["check_passed"] = bool(sq is not None)
        out.append(rec)
    return out


# ---------------------------------------------------------------- regulator diagnosis

def _gp_text(script: str, timeout: int = 900) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True, timeout=timeout)
    return proc.stdout


def build_diagnosis_script(curves: list[dict]) -> str:
    """One flat block per curve whose quotient is not an integer square.

    Each block lists the points ellrank returned with their heights, searches the integral
    points with |x| <= 20000 for the non-torsion point Q of smallest height, compares 3Q
    against every returned point as an exact coordinate match (not a height comparison),
    and re-evaluates the determinant of the height matrix with Q substituted for each
    returned point it triples. GP prints one DIA line per curve, one CAN line when such a
    Q exists, one RET line per returned point and one REG line.
    """
    lines = ["default(realprecision, 80);"]
    for c in curves:
        a, b = c["a"], c["b"]
        lines.append(
            "{my(E,RP,pts,i,h,hh,Q,T,N,B,M,rr,rc,found,x,y2);"
            f"E=ellinit([0,0,0,{a},{b}]);"
            "RP=ellrank(E)[4];pts=[];Q=[0,0];found=0;h=1e100;"
            f"for(x=-20000,20000,y2=x^3+({a})*x+({b});"
            "if(y2>0&&sqrtint(y2)^2==y2,pts=concat(pts,[[x,sqrtint(y2)]])));"
            "for(i=1,#pts,hh=ellheight(E,pts[i]);"
            "if(hh>1e-20,if(hh<h,h=hh;Q=pts[i];found=1)));"
            f'printf("DIA\\t{a}\\t{b}\\t%d\\n",#RP);'
            "if(found==1&&#RP>0,"
            "T=elladd(E,elladd(E,Q,Q),Q);N=ellneg(E,T);"
            f'printf("CAN\\t%d\\t%d\\t%s\\n",Q[1],Q[2],Str(h));'
            "for(i=1,#RP,"
            f'printf("RET\\t%d\\t%d\\t%d\\t%s\\t%d\\t%d\\t%s\\n",i,RP[i][1],RP[i][2],'
            "Str(ellheight(E,RP[i])),"
            "(T[1]==RP[i][1]&&T[2]==RP[i][2]),"
            "(N[1]==RP[i][1]&&N[2]==RP[i][2]),"
            "Str(ellheight(E,RP[i])/h)));"
            "B=vector(#RP,i,if(T[1]==RP[i][1]&&T[2]==RP[i][2],Q,"
            "if(N[1]==RP[i][1]&&N[2]==RP[i][2],Q,RP[i])));"
            "M=matrix(#B,#B,i,j,ellheight(E,B[i],B[j]));rc=matdet(M);"
            "M=matrix(#RP,#RP,i,j,ellheight(E,RP[i],RP[j]));rr=matdet(M);"
            f'printf("REG\\t%s\\t%s\\n",Str(rr),Str(rc)));'
            "}"
        )
    return "\n".join(lines) + "\n"


def _diagnosis_lines(text: str) -> dict[tuple[int, int], dict]:
    recs: dict[tuple[int, int], dict] = {}
    key = None
    for line in text.splitlines():
        p = line.split("\t")
        if p[0] == "DIA" and len(p) == 4:
            key = (int(p[1]), int(p[2]))
            recs[key] = {"n_returned": int(p[3]), "returned": [],
                         "diagnosed_point": None, "diagnosed_point_height": None,
                         "regulator_returned": None, "regulator_diagnosed": None}
        elif key is None:
            continue
        elif p[0] == "CAN" and len(p) == 4:
            recs[key]["diagnosed_point"] = [int(p[1]), int(p[2])]
            recs[key]["diagnosed_point_height"] = p[3]
        elif p[0] == "RET" and len(p) == 8:
            recs[key]["returned"].append({
                "index": int(p[1]), "point": [int(p[2]), int(p[3])], "height": p[4],
                "three_q_equals_point": p[5] == "1",
                "three_q_equals_negated_point": p[6] == "1",
                "height_over_diagnosed_point": p[7],
            })
        elif p[0] == "REG" and len(p) == 3:
            recs[key]["regulator_returned"] = p[1]
            recs[key]["regulator_diagnosed"] = p[2]
    return recs


@_at_working_precision
def regulator_diagnosis(fractional: list[dict]) -> dict:
    """Exhibit a basis for the curves whose quotient is not an integer square.

    doesNotEstablish (2) says the points ellrank returns are not guaranteed to be a basis
    of E(Q)/tors. This runs only on the curves where that shows up. It searches for a
    non-torsion point Q of smaller height, checks 3Q against the returned points as an
    exact coordinate equality, and re-evaluates the quotient with Q substituted. A
    quotient that becomes an integer square shows the returned points spanned a proper
    sublattice. It does not show Q generates E(Q)/tors: a further index-3 enlargement
    would produce a quotient of 9, which is a square too.
    """
    if not fractional:
        return {"curves": 0, "records": [], "became_integer_squares": 0,
                "note": "no quotient in this survey was a non-integer square"}
    raw = _diagnosis_lines(_gp_text(build_diagnosis_script(fractional)))
    records, became, tripled = [], 0, 0
    for c in fractional:
        d = raw.get((c["a"], c["b"]))
        if d is None or d["regulator_diagnosed"] is None:
            records.append({"a": c["a"], "b": c["b"], "conductor": c["conductor"],
                            "rank": c["rank"], "diagnosed": False,
                            "reason": "gp found no non-torsion integral point to compare"})
            continue
        L = _parse(c["l_derivative_raw"])
        omega = _parse(c["real_period_enclosure"])
        r, t, cc = c["rank"], c["torsion_order"], c["tamagawa_product"]
        reg_new = _parse(d["regulator_diagnosed"])
        quot = (L / math.factorial(r)) * (t * t) / (omega * reg_new * cc)
        sq = rational_square(quot)
        triples = [p for p in d["returned"]
                   if p["three_q_equals_point"] or p["three_q_equals_negated_point"]]
        reg_ret = _parse(d["regulator_returned"])
        ratio = reg_ret / reg_new
        rec = {
            "a": c["a"], "b": c["b"], "conductor": c["conductor"], "rank": c["rank"],
            "diagnosed": True,
            "returned_points": d["returned"],
            "diagnosed_point": d["diagnosed_point"],
            "diagnosed_point_height": d["diagnosed_point_height"],
            "returned_point_triples_to_diagnosed_point": len(triples) > 0,
            "regulator_of_returned_points": c["regulator_of_returned_points"],
            "regulator_of_diagnosed_basis": d["regulator_diagnosed"],
            "regulator_ratio_returned_over_diagnosed": _fmt(ratio),
            "quotient_with_returned_basis": c["sha_predicted"],
            "quotient_with_diagnosed_basis": float(quot),
            "quotient_with_diagnosed_basis_enclosure": _fmt(quot),
            "quotient_is_rational_square": sq is not None,
            "quotient_is_integer_square": bool(sq and sq[1] == 1),
            "quotient_sqrt": f"{sq[0]}/{sq[1]}" if sq else None,
        }
        records.append(rec)
        if sq and sq[1] == 1:
            became += 1
        if triples:
            tripled += 1
    return {
        "curves": len(fractional),
        "search": ("for each curve, the integral points with |x| <= 20000, keeping the "
                   "non-torsion point of smallest canonical height as Q"),
        "records": records,
        "became_integer_squares": became,
        "returned_point_equals_three_q": tripled,
        "establishes": (
            f"On {became} of the {len(fractional)} curves the quotient becomes an integer "
            f"square once the returned points are replaced by a basis containing Q. On "
            f"{tripled} of them 3Q equals a returned point as an exact coordinate "
            "equality, so on those the returned points span a sublattice of index exactly "
            "3 in the direction of Q."),
        "doesNotEstablish": (
            "That Q generates E(Q)/tors: a further index-3 enlargement would give a "
            "quotient of 9, also an integer square, so this cannot exclude a larger "
            "index. On any curve where 3Q does not equal a returned point the height "
            "ratio alone is not a group-theoretic statement. It also does not establish "
            "#Sha, which is still not computed, and the ledger status is unchanged."),
    }


# ---------------------------------------------------------------- survey

@_at_working_precision
def survey(radius: int = RADIUS) -> dict:
    pairs = family(radius)
    version, rows = run_gp(build_gp_script(pairs), expected=len(pairs))
    curves, comp_gap = [], 0.0
    for row in rows:
        omega, detail = real_period(row["a"], row["b"])
        if detail["components"] == 2:
            gap = abs(detail["identity_component"] - detail["other_component"])
            comp_gap = max(comp_gap, gap / detail["identity_component"])
        curves.append(leading_coefficient(row, omega, detail))

    integer_squares = [c for c in curves if c["sha_is_integer_square"]]
    fractional = [c for c in curves if c["sha_is_rational_square"] and not c["sha_is_integer_square"]]
    non_squares = [c for c in curves if not c["sha_is_rational_square"]]
    values: dict[str, int] = {}
    for c in integer_squares:
        values[c["sha_predicted_sqrt"]] = values.get(c["sha_predicted_sqrt"], 0) + 1
    by_rank: dict[str, dict] = {}
    for c in curves:
        d = by_rank.setdefault(str(c["rank"]), {"curves": 0, "integer_square": 0,
                                                "fractional_square": 0, "not_a_square": 0})
        d["curves"] += 1
        d["integer_square" if c["sha_is_integer_square"] else
          "fractional_square" if c["sha_is_rational_square"] else "not_a_square"] += 1
    max_dev = max((c["square_relative_deviation"] for c in curves
                   if c["square_relative_deviation"] is not None), default=None)
    diagnosis = regulator_diagnosis(fractional)
    skipped = (radius * 2 + 1) ** 2 - len(pairs)
    n = len(curves)
    short = lambda cs: [{k: c[k] for k in ("a", "b", "conductor", "rank", "sha_predicted",
                                           "sha_predicted_sqrt")} for c in cs]  # noqa: E731
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "family": (f"y^2 = x^3 + a*x + b, a,b in [{-radius},{radius}], non-singular, "
                   f"short model minimal ({skipped} singular or non-minimal pairs excluded)"),
        "gp_version": version,
        "gp_realprecision_decimal_digits": 80,
        "curve_count": n,
        "curves": curves,
        "period_validation": period_validation(),
        "regulator_diagnosis": diagnosis,
        "method": (
            "PARI/GP ellanalyticrank (L^(r)(E,1), equal to lfun(E,1,r)), ellglobalred "
            "(product of Tamagawa numbers), elltors (torsion order), ellrank (rank bounds "
            "and points), ellsaturation(E, L, 100) (saturation of the ellrank points before "
            "the height pairing), ellheight (canonical height pairing; determinant = "
            "regulator of the saturated points); Arb (python-flint acb.integral) for the "
            "real period Omega_E = integral over E(R) of |dx/(2y)|; #Sha_pred = "
            "L^(r)(E,1)/r! * #tors^2 / (Omega_E * Reg * prod c_p)"),
        "integer_square": len(integer_squares),
        "integer_square_values": dict(sorted(values.items())),
        "fractional_square": len(fractional),
        "fractional_square_curves": short(fractional),
        "not_a_square": len(non_squares),
        "not_a_square_curves": short(non_squares),
        "by_rank": by_rank,
        "max_square_relative_deviation": max_dev,
        "max_relative_gap_between_real_components": comp_gap,
        "establishes": (
            f"For each of the {n} curves the BSD leading-coefficient quotient was evaluated "
            f"from PARI/GP {version} values and a rigorous Arb enclosure of the real period. "
            f"{len(integer_squares) + len(fractional)} quotients are squares of rationals: "
            f"{len(integer_squares)} are integer squares ({values}) and "
            f"{len(fractional)} are non-integer squares. {len(non_squares)} are not "
            f"squares of rationals with denominator at most 200. "
            f"regulator_diagnosis exhibits a point Q with 3Q equal to a returned point on "
            f"{diagnosis.get('became_integer_squares', 0)} of the "
            f"{len(fractional)} non-integer squares, which makes those quotients integer "
            "squares."),
        "doesNotEstablish": (
            "BSD. (1) #Sha_pred is a prediction under the conjecture: the order of the "
            "Tate-Shafarevich group is not computed. (2) For rank >= 1 the regulator is "
            "that of the ellrank points after ellsaturation with bound 100, which rules "
            "out remaining index divisible by a prime less than 100 but is not a proof "
            "that the saturated points form a basis of E(Q)/tors: a non-integer square "
            "p^2/q^2 signals a residual index divisible by q, and an integer square does "
            "not prove the index is 1. regulator_diagnosis (when a non-integer square "
            "remains) exhibits index 3 in one direction on the affected curves but cannot "
            "exclude a further index 3, which would leave a square quotient. (3) The "
            "L-values are numerical (ellanalyticrank treats values below 2^(-133) at the "
            "pinned precision as zero) and the canonical heights are numerical. (4) The "
            "family is finite. Ledger status is unchanged."),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="merge into the evidence file")
    ap.add_argument("--radius", type=int, default=RADIUS)
    ap.add_argument("--section", default=None, help="evidence key (default by radius)")
    args = ap.parse_args()
    result = survey(args.radius)
    section = args.section or ("leading_coefficient_survey" if args.radius == RADIUS
                               else f"leading_coefficient_survey_r{args.radius}")
    summary = {k: v for k, v in result.items() if k != "curves"}
    if not args.write:
        print(json.dumps(summary, indent=2))
        return
    doc = json.loads(EVIDENCE.read_text()) if EVIDENCE.exists() else {}
    doc[section] = result
    EVIDENCE.write_text(json.dumps(doc, indent=2) + "\n")
    print(f"wrote {EVIDENCE} [{section}]")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
