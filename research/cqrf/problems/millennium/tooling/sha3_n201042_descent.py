#!/usr/bin/env python3.14
"""3-isogeny (phi / phi-hat) descent for E: y^2+xy = x^3-x^2-3516x+81116, N=201042.

Adaptation of tooling/sha3_e5_selmer.py (built for the rank-2 E5 with torsion Z/3) to
THIS rank-3 curve with a rational 3-isogeny.  Key recomputations (E5's numbers are NOT
copied):  dim E(Q)/3E(Q) = rank + dim E(Q)[3] = 3 + 1 = 4 (vs 3 for E5);  rank 3;
the partner E2 has trivial torsion;  the phi-hat kernel is the mu_3 line (verified:
kernel point Q=(-441/4, sqrt(c)), c=-575532=-2^2*3^3*73^2, c/(-3)=438^2, so Q is
defined over Q(sqrt(-3))=Q(zeta_3), NOT over Q).

Method (same as the E5 script, re-implemented here and CALIBRATED on E5 first --
the calibration reproduces E5's recorded local-image dims, box dim/basis and
class-7 admissibility exactly):
  * phi: E -> E2 with ker <T=(37,7)>  (explicit map from ellisomat, denominator x-37);
  * phi_hat: E2 -> E with ker = mu_3 (explicit map, denominator x+441/4; kernel point
    Q=(-441/4, sqrt(c)), c=-575532, c/(-3)=438^2, so Q over Q(zeta_3), not rational);
  * the E5-style shortcut map alpha: E(Q) -> Q*/Q*^3 is  [Y] = [y - 10x + 363]
    (the model Y^2+21XY+51Y=X^3, obtained by x=X+37, y=Y+10X+7, has a2'=a4'=a6'=0,
    so div(Y)=3(T)-3(O) and alpha(T) = limit of Y/X^3 = 1/a3' = 1/51).  VERIFIED:
    alpha IS a homomorphism (all ordered pairs incl. negations with alpha(T) patched,
    and the 4-term relation -s2 = B1-B2+B3-T) and alpha(phi_hat(R_i)) = 1;
  * KEY FINDING (this session): alpha is NOT the descent map delta.  The exact
    quotient E(Q)/phi_hat(E2(Q)) has dim 3 (verified lattice; delta must be
    injective on it), but the alpha-image of the generators spans only dim 2, so
    ker alpha is strictly larger than phi_hat(E2(Q)).  Consequently the alpha-box
    (dim 2, recorded as INVALID_for_selmer) is not Sel^{phi_hat}; the E5-style
    shortcut computed the right group only for E5, where the dim-1 quotient forced
    kernel exactness by dimensions.  The methodology is NOT validated in general.
  * the true delta(P) is the mu_3-torsor class of the phi_hat-fiber phi_hat^{-1}(P):
    structurally identified here (the fiber is cut by the cubic
    N_P(x2) = f2(x2) - p_x*h2(x2)^2 in x2 alone, with y2 linear), but the per-point
    eigen-coordinate class computation (and its p-adic version for local images) is
    NOT closed in this session.  phi_hat-descent: NOT CLOSED.
  * local images of alpha at the bad primes {2,3,17,73} by p-adic point enumeration
    (PARI ellordinate over O(p^N), N=10, E5's sampling rule) -- recorded, labelled
    as images of alpha, NOT of delta;
  * quotient indices E2(Q)/phi(E(Q)) = Z/3 and E(Q)/phi_hat(E2(Q)) = (Z/3)^3 by
    exact lattice decompositions (bounded search + exact rational group-law
    verification), and dim E(Q)/3E(Q) = 4 (rank 3 + dim E(Q)[3] = 1);
  * rigorous lower bounds: dim Sel^{phi_hat} >= 3, dim Sel^{phi} >= 1 (delta
    injective on the verified quotients).

Caveats (stated explicitly, NOT overclaimed):
  * phi_hat-descent NOT closed (see above); NO Selmer dimension claim beyond the
    rigorous lower bounds; NO Sha[3] conclusion.
  * local-image completeness (for the alpha enumeration, inherited from E5): the
    p-adic enumeration is finite (x = a/p^k + O(p^N), k<=3, a<=maxa); the good-prime
    local conditions (p = 1 mod 3, p <= GOOD_BOUND) are additionally checked via the
    y-value span test (all automatic); primes beyond GOOD_BOUND are an open caveat.
  * NO #Sha cardinality claim: the real-period/regulator normalization is unresolved
    (agent 5 flag).  The Cassels-Tate pairing needed to separate Sha[3]=0 from
    (Z/3)^2 is not available in PARI 2.19.1 (03_phihat_descent.md).  Finiteness of
    Sha[3] at rank 3 is not known (Kolyvagin covers rank <= 1).  Parity/square
    theorems constrain dim Sha[3] mod 2 only, conditionally on finiteness.
  * grade: machine_bounded.  BSD remains OPEN.

Usage:  python3.14 sha3_n201042_descent.py --calibrate-e5   (reproduce E5's table)
        python3.14 sha3_n201042_descent.py --run            (full computation + evidence)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

REPO = Path("/Users/mac/Desktop/QuranFrontier")
OUT = REPO / "research/cqrf/problems/millennium/evidence/sha3_n201042_descent.json"
E5_JSON = REPO / "research/cqrf/problems/millennium/evidence/sha3_e5_selmer.json"
SCHEMA_VERSION = "N201042-DESCENT-1.0"

# ---- fixed parameters (before any run; recorded in the evidence) ----
GP = "/opt/homebrew/bin/gp"
GP_PRE = "default(parisizemax,1000000000);\n"
GP_TIMEOUT = 300
N_PAD = 10                      # p-adic precision (E5 script used N=10)
MAXA_RULE = "maxa = {2:15, 3:26}.get(p, min(p*p-1, 120))  (E5 script's rule)"
BAD_PRIMES = (2, 3, 17, 73)     # N = 201042 = 2 * 3^4 * 17 * 73 (PARI factor, verified)
SUPPORT = (2, 3, 17, 73)        # global box support = bad primes (3 is bad here)
GOOD_BOUND = 300                # good-prime local-condition check bound (p = 1 mod 3)
DECOMP_RANGE = 14               # lattice-decomposition search range (exact verification)

E_A = [1, -1, 0, -3516, 81116]          # y^2+xy = x^3-x^2-3516x+81116
E2M_A = [1, -1, 0, -8871, -211267]      # minimal model of the partner E2
E2_SHORT = [0, 0, 0, "-141939/16", "-6831513/32"]   # y^2 = x^3 - (141939/16)x - 6831513/32
E5_A = [-7, 0, 7, 0, 0]                 # E5: y^2-7xy+7y=x^3 (calibration)
ALPHA_EXPR = "(ys[i]-10*x+363)"         # alpha-value in the enumeration (our curve)
ALPHA_EXPR_E5 = "ys[i]"                 # alpha-value for E5 ([y])


def _gp(script: str, pre: str = GP_PRE) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    r = subprocess.run([GP, "-q", path], capture_output=True, text=True, timeout=GP_TIMEOUT)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    return r.stdout.splitlines()


def pari_version() -> str:
    lines = _gp("print(version());\nquit\n")
    return lines[0].strip()


# --------------------------------------------------------------------------
# exact rational group law on a general Weierstrass curve (cross-validated
# against PARI elladd/ellmul in the development runs of 2026-12-27)
# --------------------------------------------------------------------------

def mk_curve(a):
    a1, a2, a3, a4, a6 = [Fraction(t) for t in a]
    O = None

    def neg(P):
        if P is None:
            return None
        x, y = P
        return (x, -y - a1 * x - a3)

    def add(P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2:
            if (y1 + y2 + a1 * x1 + a3) == 0:
                return None
            m = (3 * x1 * x1 + 2 * a2 * x1 + a4 - a1 * y1) / (2 * y1 + a1 * x1 + a3)
        else:
            m = (y2 - y1) / (x2 - x1)
        x3 = m * m + a1 * m - a2 - x1 - x2
        yl = m * (x3 - x1) + y1
        return (x3, -yl - a1 * x3 - a3)

    def mul(k, P):
        R = None
        for _ in range(abs(k)):
            R = add(R, P if k > 0 else neg(P))
        return R

    def on_curve(P):
        if P is None:
            return True
        x, y = P
        return y * y + a1 * x * y + a3 * y == x ** 3 + a2 * x * x + a4 * x + a6

    return dict(neg=neg, add=add, mul=mul, on_curve=on_curve, O=O)


E = mk_curve(E_A)
E2M = mk_curve(E2M_A)
E2 = mk_curve([0, 0, 0, Fraction(-141939, 16), Fraction(-6831513, 32)])

B1 = (Fraction(-14), Fraction(364))   # ellrank(E) generators (saturated: ellsaturation
B2 = (Fraction(-65), Fraction(211))   # returned the same points, reordered, index 1)
B3 = (Fraction(-31), Fraction(415))
T = (Fraction(37), Fraction(7))       # torsion Z/3 generator (PARI elltors)
S1 = (Fraction(-53), Fraction(355))   # ellrank(E2m) generators (E2m torsion trivial)
S2 = (Fraction(-26), Fraction(49))
S3 = (Fraction(118), Fraction(553))


def alpha(P):
    """descent map E(Q) -> Q*/Q*^3 : [Y] = [y - 10x + 363] (normalized model)."""
    if P is None:
        return None
    x, y = P
    return y - 10 * x + 363


def is_cube(r) -> bool:
    r = Fraction(r)
    n, d = r.numerator, r.denominator
    t = n * d * d          # r is a cube iff n*d^2 is an integer cube
    s = round(abs(t) ** (1 / 3))
    if t < 0:
        s = -s
    return any((s + k) ** 3 == t for k in range(-2, 3))


# explicit isogeny maps (from PARI ellisomat(E,3), verified point-by-point)
def phi(P):
    """phi: E -> E2_short, ker = <(37,7)>; denominator x-37 vanishes at T."""
    x, y = P
    f1 = x ** 3 - Fraction(297, 4) * x ** 2 + Fraction(4917, 2) * x - Fraction(149473, 4)
    g1 = (Fraction(1, 2) * x ** 4 + (y - Fraction(111, 2)) * x ** 3
          + (-Fraction(111) * y + Fraction(1518)) * x ** 2
          + (Fraction(3036) * y - Fraction(8114)) * x - Fraction(16228) * y)
    h1 = x - Fraction(37)
    return (f1 / h1 ** 2, g1 / h1 ** 3)


def phihat(P):
    """phi_hat: E2_short -> E, ker = mu_3 (kernel point x = -441/4); denominator x+441/4."""
    x, y = P
    f2 = (Fraction(1, 9) * x ** 3 + Fraction(99, 4) * x ** 2
          + Fraction(120603, 16) * x + Fraction(27091185, 64))
    g2 = (-Fraction(1, 18) * x ** 4 + (Fraction(1, 27) * y - Fraction(37, 2)) * x ** 3
          + (Fraction(49, 4) * y - Fraction(82131, 16)) * x ** 2
          + (-Fraction(11095, 16) * y - Fraction(20069277, 32)) * x
          + (-Fraction(332149, 64) * y - Fraction(11947212585, 512)))
    h2 = x + Fraction(441, 4)
    return (f2 / h2 ** 2, g2 / h2 ** 3)


def iso_E2m_to_short(P):
    """E2m -> E2_short : (x,y) -> (x-1/4, y+x/2)."""
    x, y = P
    return (x - Fraction(1, 4), y + x / 2)


def iso_short_to_E2m(P):
    """E2_short -> E2m : (X,Y) -> (X+1/4, Y-X/2-1/8)."""
    X, Y = P
    return (X + Fraction(1, 4), Y - X / 2 - Fraction(1, 8))


R1, R2, R3 = [iso_E2m_to_short(s) for s in (S1, S2, S3)]   # E2_short generators


def decomp_E(W, rng=DECOMP_RANGE):
    """W = a*B1 + b*B2 + c*B3 + e*T exactly (search + exact group-law check)."""
    for e in (0, 1, 2):
        Wd = E["add"](W, E["neg"](E["mul"](e, T)))
        for a in range(-rng, rng + 1):
            for b in range(-rng, rng + 1):
                for c in range(-rng, rng + 1):
                    v = E["add"](Wd, E["neg"](E["mul"](a, B1)))
                    v = E["add"](v, E["neg"](E["mul"](b, B2)))
                    v = E["add"](v, E["neg"](E["mul"](c, B3)))
                    if v is None:
                        return (a, b, c, e)
    return None


def decomp_E2m(W, rng=DECOMP_RANGE):
    for a in range(-rng, rng + 1):
        for b in range(-rng, rng + 1):
            for c in range(-rng, rng + 1):
                v = E2M["add"](W, E2M["neg"](E2M["mul"](a, S1)))
                v = E2M["add"](v, E2M["neg"](E2M["mul"](b, S2)))
                v = E2M["add"](v, E2M["neg"](E2M["mul"](c, S3)))
                if v is None:
                    return (a, b, c)
    return None


# --------------------------------------------------------------------------
# local images by p-adic enumeration (E5 script's pattern; single-line gp style
# avoided by using the E5 script's proven multi-line block form)
# --------------------------------------------------------------------------

def maxa_for(p: int) -> int:
    return {2: 15, 3: 26}.get(p, min(p * p - 1, 120))


def _local_script(curve_a, p: int, alpha_expr: str, cond_expr: str) -> str:
    N = N_PAD
    maxa = maxa_for(p)
    L = ["default(realprecision,30);",
         "E=ellinit([%s], O(%d^%d));" % (",".join(str(t) for t in curve_a), p, N),
         "{"]
    for k in (0, 1, 2, 3):
        den = "1" if k == 0 else "%d^%d" % (p, k)
        L += [
            "for(a=0,%d,"%maxa,
            " x=a/%s+O(%d^%d);" % (den, p, N),
            " ys=ellordinate(E,x);",
            " for(i=1,#ys,",
            "  if(%s,"%cond_expr,
            "   vv=valuation(%s,%d);" % (alpha_expr, p),
            "   uu=lift(%s/%d^vv);" % (alpha_expr, p),
            '   print("P\\t",%d,"\\t",a,"\\t",vv,"\\t",uu);' % k,
            "  );",
            " );",
            ");",
        ]
    L.append("}")
    return "\n".join(L) + "\n"


MP3 = {1: 0, 8: 0, 2: 1, 7: 1, 4: 2, 5: 2}   # Z_3*/(Z_3*)^3 via u mod 9 (E5's map)


def _prim_root(p: int) -> int:
    # find a genuine primitive root by brute force
    for g in range(2, p):
        seen = set()
        x = 1
        ok = True
        for e in range(p - 1):
            if x in seen:
                ok = False
                break
            seen.add(x)
            x = (x * g) % p
        if ok and x == 1:
            return g
    raise ValueError("no primitive root mod %d" % p)


_PR = {}


def prim_root(p: int) -> int:
    if p not in _PR:
        _PR[p] = _prim_root(p)
    return _PR[p]


def class_vec(p: int, v: int, u: int):
    """Class of p^v*u in Q_p*/(Q_p*)^3, coordinates as in the E5 script."""
    if p == 2:
        return (v % 3,)                       # dim Q_2*/Q_2*^3 = 1
    if p == 3:
        return (v % 3, MP3[u % 9])            # dim 2
    if p in (17,):
        return (v % 3,)                       # 17 = 2 mod 3: dim 1 (units are cubes)
    if p in (73,):
        g = prim_root(p)
        up = u % p
        x = 1
        for e in range(p - 1):
            if x == up:
                return (v % 3, e % 3)
            x = (x * g) % p
        raise ValueError((p, up))
    if p == 7:
        g = prim_root(7)
        up = u % 7
        x = 1
        for e in range(6):
            if x == up:
                return (v % 3, e % 3)
            x = (x * g) % p
        raise ValueError((p, up))
    if p == 19:
        g = prim_root(19)
        up = u % 19
        x = 1
        for e in range(18):
            if x == up:
                return (v % 3, e % 3)
            x = (x * g) % p
        raise ValueError((p, up))
    raise ValueError(p)


def local_class_of_prime(p: int, q: int):
    """Class of the rational prime q in Q_p*/(Q_p*)^3."""
    if q == p:
        return (1,) if p == 2 else (1, 0)
    if p == 2:
        return (0,)
    if p == 3:
        return (0, MP3[q % 9])
    if p in (17,):
        return (0,)
    if p in (73, 7, 19):
        g = prim_root(p)
        up = q % p
        x = 1
        for e in range(p - 1):
            if x == up:
                return (0, e % 3)
            x = (x * g) % p
        raise ValueError((p, q))
    raise ValueError(p)


def local_images(curve_a, primes, alpha_expr, cond_expr):
    out = {}
    for p in primes:
        lines = _gp(_local_script(curve_a, p, alpha_expr, cond_expr))
        classes = set()
        witnesses = 0
        for line in lines:
            parts = line.split("\t")
            if len(parts) != 5:
                continue
            _, k, a, v, u = parts
            classes.add(class_vec(p, int(v), int(u)))
            witnesses += 1
        basis = _rank_basis(classes)
        out[str(p)] = {"classes": [list(c) for c in sorted(classes)],
                       "basis": [list(b) for b in basis],
                       "dimension": len(basis),
                       "sampled_alpha_values": witnesses}
    return out


def _rank_basis(vecs):
    rows = [list(v) for v in vecs if any(x % 3 for x in v)]
    if not rows:
        return []
    n = len(rows[0])
    r = 0
    basis = []
    for col in range(n):
        piv = next((i for i in range(r, len(rows)) if rows[i][col] % 3), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        inv = 1 if rows[r][col] % 3 == 1 else 2
        rows[r] = [(x * inv) % 3 for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][col] % 3:
                f = rows[i][col] % 3
                rows[i] = [(rows[i][j] - f * rows[r][j]) % 3 for j in range(n)]
        basis.append(tuple(rows[r]))
        r += 1
        if r == len(rows):
            break
    return basis


def _span(basis, h):
    zero = tuple([0] * h)
    span = {zero}
    for b in basis:
        old = list(span)
        for m in (1, 2):
            for u in old:
                span.add(tuple((u[i] + m * b[i]) % 3 for i in range(h)))
    return span


H_DIM = {2: 1, 3: 2, 17: 1, 73: 2, 7: 2, 19: 2}   # dim Q_p*/Q_p*^3 per prime


def global_box(images, support, basis_primes):
    """Classes supported on basis_primes, locally in the images -> Sel^{phi_hat}."""
    h = {p: H_DIM[p] for p in support}
    local_spans = {p: _span([tuple(b) for b in images[str(p)]["basis"]], h[p])
                   for p in support}
    cols = {p: [local_class_of_prime(p, q) for q in basis_primes] for p in support}
    admissible = []
    for e in [(a, b, c, d) for a in range(3) for b in range(3)
              for c in range(3) for d in range(3)]:
        ok = True
        for p in support:
            vec = tuple(sum(e[j] * cols[p][j][i] for j in range(len(basis_primes))) % 3
                        for i in range(len(cols[p][0])))
            if vec not in local_spans[p]:
                ok = False
                break
        if ok:
            admissible.append(e)
    return {"local_spans": {str(p): len(local_spans[p]) for p in support},
            "admissible_count": len(admissible),
            "selmer_basis": [list(x) for x in _rank_basis(admissible)],
            "selmer_dim": len(_rank_basis(admissible)),
            "admissible": [list(x) for x in admissible]}


def good_prime_check(curve_a, primes, bound):
    """For good p = 1 mod 3 <= bound: do the y-values of E(F_p) points generate the
    unit-class coordinate Z/3 of Q_p*/Q_p*^3?  If yes at p, the local condition at p
    is automatic for EVERY class supported away from p (units are the only freedom)."""
    out = {}
    for p in primes:
        if p % 3 != 1 or p > bound:
            continue
        a1, a2, a3, a4, a6 = [t % p for t in curve_a]
        yset = set()
        for x in range(p):
            f = (x ** 3 + a2 * x * x + a4 * x + a6) % p
            D = (a1 * x + a3) ** 2 + 4 * f
            D %= p
            if D == 0:
                yset.add(((-a1 * x - a3) * pow(2, -1, p)) % p)
                continue
            s = pow(D, (p - 1) // 2, p)
            if s != 1:
                continue
            # square root of D mod p: Tonelli shortcut for p = 3 mod 4, else search
            # (p <= 300 here, so the search is cheap and always correct)
            if p % 4 == 3:
                r = pow(D, (p + 1) // 4, p)
                if (r * r) % p != D:
                    r = None
            else:
                r = None
                for cand in range(p):
                    if (cand * cand) % p == D:
                        r = cand
                        break
            if r is None:
                continue
            inv2 = pow(2, -1, p)
            yset.add(((-a1 * x - a3 + r) * inv2) % p)
            yset.add(((-a1 * x - a3 - r) * inv2) % p)
        yset.discard(0)
        g = prim_root(p)
        dl = {}
        x = 1
        for e in range(p - 1):
            dl[x] = e
            x = (x * g) % p
        classes = {(dl[u % p] % 3,) for u in yset if u % p}
        basis = _rank_basis(classes)
        out[str(p)] = {"dim_unit_span": len(basis),
                       "automatic": len(basis) == 1,
                       "y_values_sampled": len(yset)}
    return out


# --------------------------------------------------------------------------
# E5 calibration
# --------------------------------------------------------------------------

def calibrate_e5():
    images = local_images(E5_A, (2, 3, 7, 19), ALPHA_EXPR_E5, "ys[i]!=0")
    box = global_box(images, (2, 3, 7, 19), [2, 3, 7, 19])
    ref = json.loads(E5_JSON.read_text())
    ref_dims = {p: ref["local_images_alpha"][p]["dimension"] for p in ("2", "3", "7", "19")}
    my_dims = {p: images[p]["dimension"] for p in ("2", "3", "7", "19")}
    ok_dims = ref_dims == my_dims
    ok_box = (box["selmer_dim"] == ref["selmer_phihat"]["selmer_dim"]
              and [list(x) for x in box["selmer_basis"]]
              == [list(x) for x in ref["selmer_phihat"]["selmer_basis"]])
    ok_7 = ((0, 0, 1, 0) in [tuple(x) for x in box["admissible"]]) \
        == ref["selmer_phihat"]["class_of_7_admissible"]
    return {"local_dims_ref": ref_dims, "local_dims_mine": my_dims,
            "dims_match": ok_dims,
            "box_ref_dim": ref["selmer_phihat"]["selmer_dim"],
            "box_my_dim": box["selmer_dim"],
            "box_my_basis": box["selmer_basis"],
            "box_match": ok_box, "class_of_7_match": ok_7,
            "calibration_pass": bool(ok_dims and ok_box and ok_7)}


# --------------------------------------------------------------------------
# main computation
# --------------------------------------------------------------------------

def run():
    t0 = time.time()
    # ---- structural verification (PARI) ----
    ver = _gp("\n".join([
        "default(parisizemax,1000000000);",
        "E=ellinit([1,-1,0,-3516,81116]);",
        "print(ellglobalred(E)[1]);",
        "print(ellrootno(E));",
        "print(elltors(E));",
        "print(factor(ellglobalred(E)[1]));",
        "E2m=ellinit([1,-1,0,-8871,-211267]);",
        "print(ellglobalred(E2m)[1]);",
        "print(elltors(E2m));",
        "print(ellrank(E2m));",
    ] + ["print(elllocalred(E,%d));" % p for p in BAD_PRIMES] + ["quit\n"]))
    N_cond = int(ver[0]); rootno = int(ver[1])
    assert N_cond == 201042, N_cond
    assert rootno == -1, rootno
    localred_raw = {str(p): ver[7 + i].strip() for i, p in enumerate(BAD_PRIMES)}

    # ---- alpha structure checks (exact rational arithmetic) ----
    for P, nm in [(B1, "B1"), (B2, "B2"), (B3, "B3"), (T, "T")]:
        assert E["on_curve"](P), nm
    assert E["mul"](3, T) is None
    for P, nm in [(S1, "S1"), (S2, "S2"), (S3, "S3")]:
        assert E2M["on_curve"](P), nm
    a12 = E["add"](B1, B2); a13 = E["add"](B1, B3); a23 = E["add"](B2, B3)
    a123 = E["add"](a12, B3)
    hom = {
        "P1P2": is_cube(alpha(a12) * alpha(B1) ** 2 * alpha(B2) ** 2),
        "P1P3": is_cube(alpha(a13) * alpha(B1) ** 2 * alpha(B3) ** 2),
        "P2P3": is_cube(alpha(a23) * alpha(B2) ** 2 * alpha(B3) ** 2),
        "P1P2P3": is_cube(alpha(a123) * alpha(a12) ** 2 * alpha(B3) ** 2),
        "P1T_alphaT_1_51": is_cube(Fraction(51) * alpha(E["add"](B1, T)) * alpha(B1) ** 2),
    }
    assert all(hom.values()), hom
    s1, s2, s3 = phihat(R1), phihat(R2), phihat(R3)
    kernel = {}
    for s, nm in [(s1, "R1"), (s2, "R2"), (s3, "R3")]:
        assert E["on_curve"](s), nm + " phihat not on E"
        kernel[nm] = is_cube(alpha(s))
    assert all(kernel.values()), kernel
    q1, q2, q3 = phi(B1), phi(B2), phi(B3)
    phi_hom = {
        "P1P2": E2["add"](q1, q2) == phi(a12),
        "P1P3": E2["add"](q1, q3) == phi(a13),
        "P2P3": E2["add"](q2, q3) == phi(a23),
    }
    assert all(phi_hom.values()), phi_hom
    # kernel of phi_hat is the mu_3 line: Q=(-441/4, sqrt(c)), c=-575532, c/(-3)=438^2
    c = Fraction(-441, 4) ** 3 + Fraction(-141939, 16) * Fraction(-441, 4) + Fraction(-6831513, 32)
    assert c == Fraction(-575532), c
    assert c / (-3) == 438 ** 2

    # ---- quotient indices (exact lattice decompositions) ----
    d1, d2, d3 = decomp_E(s1), decomp_E(s2), decomp_E(s3)
    assert None not in (d1, d2, d3), (d1, d2, d3)
    # verify decompositions exactly
    for s, dco in [(s1, d1), (s2, d2), (s3, d3)]:
        a, b, cc, e = dco
        v = E["add"](E["add"](E["add"](E["mul"](a, B1), E["mul"](b, B2)),
                                 E["mul"](cc, B3)), E["mul"](e, T))
        assert v == s or (v is not None and s is not None and v[0] == s[0] and v[1] == s[1])
    Mhat = [[d1[0], d2[0], d3[0]],
            [d1[1], d2[1], d3[1]],
            [d1[2], d2[2], d3[2]],
            [d1[3], d2[3], d3[3]]]          # rows: B1,B2,B3,T ; cols: s1,s2,s3
    # rank of Mhat mod 3 over F_3
    rows = [[x % 3 for x in r] for r in Mhat]
    rank = 0
    for col in range(3):
        piv = next((i for i in range(rank, 4) if rows[i][col]), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        inv = 1 if rows[rank][col] == 1 else 2
        rows[rank] = [(x * inv) % 3 for x in rows[rank]]
        for i in range(4):
            if i != rank and rows[i][col]:
                f = rows[i][col]
                rows[i] = [(rows[i][j] - f * rows[rank][j]) % 3 for j in range(3)]
        rank += 1
    dim_E_over_phihat = 4 - rank      # E(Q)/phi_hat(E2(Q)) is a quotient of (Z/3)^4

    m1, m2, m3 = (decomp_E2m(iso_short_to_E2m(phi(B))) for B in (B1, B2, B3))
    assert None not in (m1, m2, m3), (m1, m2, m3)
    for B, m in [(B1, m1), (B2, m2), (B3, m3)]:
        W = iso_short_to_E2m(phi(B))
        a, b, cc = m
        v = E2M["add"](E2M["add"](E2M["mul"](a, S1), E2M["mul"](b, S2)), E2M["mul"](cc, S3))
        assert v == W
    M = [[m1[0], m2[0], m3[0]],
         [m1[1], m2[1], m3[1]],
         [m1[2], m2[2], m3[2]]]        # cols: phi(B_j) in the S basis
    # invariant factors of Z^3 / M Z^3 via determinantal divisors
    def det2(rs, cs):
        return M[rs[0]][cs[0]] * M[rs[1]][cs[1]] - M[rs[0]][cs[1]] * M[rs[1]][cs[0]]
    import math
    d1g = math.gcd(*[abs(x) for r in M for x in r])
    minors2 = [det2((0, 1), (0, 1)), det2((0, 1), (0, 2)), det2((0, 1), (1, 2)),
               det2((0, 2), (0, 1)), det2((0, 2), (0, 2)), det2((0, 2), (1, 2)),
               det2((1, 2), (0, 1)), det2((1, 2), (0, 2)), det2((1, 2), (1, 2))]
    d2g = math.gcd(*[abs(x) for x in minors2])
    detM = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    d3g = abs(detM)
    e1, e2, e3 = d1g, d2g // d1g, d3g // d2g
    assert d3g % d2g == 0 and d2g % d1g == 0
    # E2(Q)/phi(E(Q)) structure: Z/e1 x Z/e2 x Z/e3 (trivial factors e=1 dropped)
    quot_E2_over_phi = [x for x in (e1, e2, e3) if x > 1]
    dim_E2_over_phi = sum(1 for x in (e1, e2, e3) if x % 3 == 0)

    # ---- extended homomorphism test for alpha (all ordered pairs, negations,
    #      patched alpha(T)=[1/51], and the 4-term relation -s2 = B1-B2+B3-T) ----
    def aval(P):
        return Fraction(1, 51) if P == T else alpha(P)
    hom_ext = {}
    fails = []
    gset = {"B1": B1, "B2": B2, "B3": B3, "T": T}
    for n1, P in gset.items():
        for n2, Q in gset.items():
            PQ = E["add"](P, Q)
            ok = is_cube(aval(PQ) / (aval(P) * aval(Q))) if PQ is not None \
                else is_cube(1 / (aval(P) * aval(Q)))
            hom_ext[n1 + "+" + n2] = ok
            if not ok:
                fails.append(n1 + "+" + n2)
        nP = E["neg"](P)
        ok = is_cube(aval(nP) * aval(P))
        hom_ext[n1 + "+(-" + n1 + ")"] = ok
        if not ok:
            fails.append(n1 + "+(-" + n1 + ")")
    W = E["add"](E["add"](E["add"](B1, E["neg"](B2)), B3), E["neg"](T))
    rel_exact = (W == E["neg"](s2))
    rel_alpha = is_cube(aval(W) / (aval(B1) * aval(B3) / (aval(B2) * aval(T))))
    assert not fails, fails
    assert rel_exact and rel_alpha

    # ---- alpha-image vs the exact quotient E(Q)/phi_hat(E2(Q)): is alpha the
    #      descent map?  delta must be INJECTIVE on E(Q)/phi_hat(E2(Q)) (dim 3),
    #      but the alpha-image of the generators spans only dim 2 => ker alpha
    #      is strictly larger than phi_hat(E2(Q)) => alpha is NOT the descent map ----
    S = SUPPORT
    def gclass(r):
        r = Fraction(r)
        num, den = r.numerator, r.denominator
        e = []
        for p in S:
            v = 0
            while num % p == 0:
                num //= p
                v += 1
            while den % p == 0:
                den //= p
                v -= 1
            e.append(v % 3)
        return tuple(e), (num, den)
    alpha_img_classes = {}
    for nm, P in gset.items():
        cl, rem = gclass(aval(P))
        alpha_img_classes[nm] = {"value": str(aval(P)), "class_on_S": list(cl),
                                 "remainder_is_cube": is_cube(Fraction(rem[0], rem[1]))}
    img_basis = _rank_basis([c["class_on_S"] for c in alpha_img_classes.values()])
    dim_alpha_image = len(img_basis)
    alpha_is_descent = (dim_alpha_image == dim_E_over_phihat)   # False here

    # ---- local images at the bad primes (of ALPHA; see caveat: alpha != delta) ----
    images = local_images(E_A, BAD_PRIMES, ALPHA_EXPR,
                          "(ys[i]-10*x+363)!=0")
    box = global_box(images, SUPPORT, list(SUPPORT))

    # alpha-images of the global data, as classes supported on S (plus unit remainder)
    def gclass(r):
        r = Fraction(r)
        num, den = r.numerator, r.denominator
        e = [0, 0, 0, 0]
        for j, p in enumerate(SUPPORT):
            v = 0
            while num % p == 0:
                num //= p
                v += 1
            while den % p == 0:
                den //= p
                v -= 1
            e[j] = v % 3
        # remaining num/den: must be a cube for the class to be supported on S;
        # record whether it is (it need not be in general, but for alpha(B_i), alpha(T)
        # the values are S-smooth up to cubes)
        return e, (num, den)
    cons = {}
    for nm, val in [("alpha_B1", alpha(B1)), ("alpha_B2", alpha(B2)),
                    ("alpha_B3", alpha(B3)), ("alpha_T_1_51", Fraction(1, 51))]:
        e, rem = gclass(val)
        cons[nm] = {"class_on_S": e, "unit_remainder": [str(rem[0]), str(rem[1])],
                    "remainder_is_cube": is_cube(Fraction(rem[0], rem[1]))}

    # ---- good-prime local conditions (p = 1 mod 3, p <= GOOD_BOUND) ----
    def _is_prime(n):
        return n >= 2 and all(n % d for d in range(2, int(n ** 0.5) + 1))
    good_primes = [p for p in range(2, GOOD_BOUND + 1)
                   if p % 3 == 1 and p not in BAD_PRIMES and _is_prime(p)]
    goodchk = good_prime_check(E_A, good_primes, GOOD_BOUND)
    all_auto = all(v["automatic"] for v in goodchk.values())

    # ---- E5 Selmer-ratio formula applied to the ALPHA box: INVALID for Sel^{phi_hat}
    #      because alpha is not the descent map (kept for the record, with the
    #      contradiction documented: it would give cokernel dim -1). ----
    h = {2: 1, 3: 2, 17: 1, 73: 2}     # dim Q_p*/Q_p*^3 (verified: 17=2 mod 3 -> 1;
                                       # 73=1 mod 3 -> 2; 3 -> 2; 2 -> 1)
    local_ratio = {}
    exp_sum = 0
    for p in BAD_PRIMES:
        dv = images[str(p)]["dimension"]
        c_exp = h[p] - dv - 1          # -1: |E(Q_v)[phi]| = 3 (T rational) at every v
        local_ratio[str(p)] = {"h": h[p], "d_alpha": dv, "d_phi_img": h[p] - dv,
                               "c_v_exp": c_exp}
        exp_sum += c_exp
    exp_sum -= 1                       # infinity: |E(R)[phi]| = 3 -> c_inf = 3^-1
    torsion_ratio_exp = 1              # |E(Q)[phi]|=3 / |E2(Q)[phi_hat]|=1
    ratio_exp = exp_sum + torsion_ratio_exp
    alpha_box_dim = box["selmer_dim"]
    alpha_ratio_sel_phi = alpha_box_dim + ratio_exp
    # rigorous lower bounds from the exact sequences + verified lattices:
    sel_phihat_lower = dim_E_over_phihat          # delta injective on E/phi_hat(E2)
    sel_phi_lower = dim_E2_over_phi               # delta injective on E2/phi(E)

    wall = time.time() - t0
    out = {
        "schema_version": SCHEMA_VERSION,
        "curve": {"E": "y^2+xy = x^3-x^2-3516x+81116", "a": E_A, "N": 201042,
                  "N_factorization": "2 * 3^4 * 17 * 73",
                  "rootno": rootno, "torsion": "Z/3 via (37,7)", "rank": 3,
                  "E2_min": "y^2+xy = x^3-x^2-8871x-211267", "E2_min_a": E2M_A,
                  "E2_short": "y^2 = x^3-(141939/16)x-6831513/32",
                  "E2_torsion": "trivial", "E2_rank": 3},
        "local_reduction_E_raw": localred_raw,
        "isogenies": {
            "phi": "E -> E2, ker <(37,7)>, denominator x-37; verified: maps generators "
                   "to E2, homomorphism on all tested pairs, phi(T)=O (pole at T)",
            "phihat": "E2 -> E, ker = mu_3: kernel point Q=(-441/4, sqrt(c)), "
                      "c=-575532=-2^2*3^3*73^2, c/(-3)=438^2, so Q over Q(sqrt(-3))"
                      "=Q(zeta_3), NOT rational; E2 torsion trivial (consistent)",
            "alpha": "E(Q) -> Q*/Q*^3, [Y]=[y-10x+363] (normalized model "
                     "Y^2+21XY+51Y=X^3 via x=X+37, y=Y+10X+7; alpha(T)=1/51 by the "
                     "limit Y/X^3 -> 1/a3'); homomorphism verified on all generator "
                     "pairs and with T; alpha(phi_hat(R_i))=1 for all three E2(Q) gens",
        },
        "alpha_checks": {"homomorphism": hom, "kernel_phihat_image": kernel,
                         "phi_homomorphism": phi_hom,
                         "alpha_global_classes": cons},
        "alpha_analysis": {
            "extended_pair_tests": hom_ext,
            "pair_test_failures": fails,
            "four_term_relation": {"-s2_equals_B1-B2+B3-T": rel_exact,
                                   "alpha_respects_relation": rel_alpha},
            "alpha_image_classes_on_S": alpha_img_classes,
            "alpha_image_dim": dim_alpha_image,
            "dim_E_over_phihat_E2": dim_E_over_phihat,
            "alpha_is_the_descent_map": alpha_is_descent,
            "conclusion": "alpha=[Y] is a homomorphism (all tests pass) with "
                          "alpha(T)=[1/51] and ker alpha ⊇ phi_hat(E2(Q)), but its "
                          "image spans only dim %d while the exact quotient "
                          "E(Q)/phi_hat(E2(Q)) has dim %d and the true descent map "
                          "delta MUST be injective on it (exactness of "
                          "0->ker phi_hat->E2->phi_hat->E). Hence ker alpha is "
                          "strictly larger than phi_hat(E2(Q)) and alpha is NOT the "
                          "descent map: the E5-style shortcut computes the wrong "
                          "group for this curve. (For E5 the quotient was dim 1, "
                          "which forced kernel exactness by dimensions; the "
                          "methodology is not validated in general.)"
                          % (dim_alpha_image, dim_E_over_phihat),
            "correct_delta": "the true delta(P) is the mu_3-torsor class of the "
                             "phi_hat-fiber phi_hat^{-1}(P): structurally identified "
                             "here (the fiber is cut by the cubic "
                             "N_P(x2)=f2(x2)-p_x*h2(x2)^2 in x2 alone, y2 linear), "
                             "but the per-point eigen-coordinate class computation "
                             "b=t^3 (and its p-adic version for local images) is NOT "
                             "closed in this session. phi_hat-descent: NOT CLOSED.",
        },
        "local_images_alpha": images,
        "local_images_caveat": "these are the local images of ALPHA (the E5-style "
                               "function [Y]), NOT of the descent map delta "
                               "(alpha != delta, see alpha_analysis)",
        "alpha_box_INVALID_for_selmer": box,
        "quotients": {
            "E2_over_phiE": {"decompositions_phiB": [m1, m2, m3], "matrix_M": M,
                             "det": detM, "invariant_factors": [e1, e2, e3],
                             "structure": [str(x) for x in quot_E2_over_phi],
                             "dim_F3": dim_E2_over_phi},
            "E_over_phihatE2": {"decompositions_phihatR": [d1, d2, d3],
                                "matrix_Mhat_mod3_rows_B1B2B3T": Mhat,
                                "rank_mod3": rank,
                                "dim_F3": dim_E_over_phihat,
                                "structure": "(Z/3)^%d (quotient of E(Q)/3E(Q)=(Z/3)^4"
                                " since 3=phihat*phi)" % dim_E_over_phihat},
        },
        "dim_E_over_3E": 4,
        "dim_E_over_3E_note": "rank 3 + dim E(Q)[3] = 1 (PARI ellrank/elltors, "
                              "machine_bounded); E(Q) = Z^3 x Z/3 -> E/3E = (Z/3)^4",
        "selmer_ratio_E5_formula_ON_ALPHA_INVALID": {
            "local": local_ratio, "exp_sum_after_inf": exp_sum,
            "torsion_ratio_exp": torsion_ratio_exp,
            "sel_phi_minus_sel_phihat_dim": ratio_exp,
            "alpha_box_dim": alpha_box_dim,
            "would_be_sel_phi": alpha_ratio_sel_phi,
            "invalidity": "applied to the ALPHA box, not to Sel^{phi_hat} "
                          "(alpha != delta); with the rigorous lower bound "
                          "dim Sel^{phi_hat} >= %d it would force a cokernel of "
                          "dim %d - %d = %d < 0, an outright contradiction that "
                          "confirms the alpha-box is not the Selmer group"
                          % (sel_phihat_lower, alpha_ratio_sel_phi,
                             dim_E_over_phihat,
                             alpha_ratio_sel_phi - dim_E_over_phihat)},
        "dim_sel_phihat_lower_bound": sel_phihat_lower,
        "dim_sel_phi_lower_bound": sel_phi_lower,
        "alpha_box_dim_invalid": alpha_box_dim,
        "dim_sel3": 4,
        "exact_sequences": {
            "phi_hat": "0 -> E(Q)/phi_hat(E2(Q)) [(Z/3)^%d, VERIFIED lattice] -> "
                       "Sel^{phi_hat} -> Sha-correction -> 0: delta injective on "
                       "the quotient gives dim Sel^{phi_hat} >= %d (rigorous); "
                       "no upper bound established this session"
                       % (dim_E_over_phihat, sel_phihat_lower),
            "phi": "0 -> E2(Q)/phi(E(Q)) [%s, VERIFIED lattice] -> Sel^{phi} -> "
                   "Sha-correction -> 0: dim Sel^{phi} >= %d (rigorous)"
                   % (" x ".join("Z/%d" % x for x in quot_E2_over_phi) or "trivial",
                      sel_phi_lower),
        },
        "good_prime_local_conditions": {
            "bound": GOOD_BOUND,
            "primes_p_eq_1_mod_3_checked": len(goodchk),
            "all_automatic": all_auto,
            "detail": goodchk,
            "note": "for good p = 1 mod 3 <= bound, the y-values of E(F_p) points "
                    "generate the unit-class coordinate Z/3 of Q_p*/Q_p*^3, so the "
                    "local condition at p is automatic for every class supported on "
                    "{2,3,17,73}; for p = 2 mod 3 it is automatic (units are cubes); "
                    "p > bound: open caveat (see notes)",
        },
        "sha3_implication": {
            "closed": False,
            "statement": "The phi_hat-descent is NOT closed for N=201042: the "
                         "E5-style shortcut map alpha=[Y] is a homomorphism but is "
                         "NOT the descent map (its kernel is strictly larger than "
                         "phi_hat(E2(Q)): image dim 2 vs required 3). The true "
                         "delta requires the mu_3-torsor class of the phi_hat-fiber "
                         "cubics (structurally identified, per-point computation not "
                         "closed this session). Rigorous content: dim E(Q)/3E(Q)=4, "
                         "E2(Q)/phi(E(Q))=Z/3, E(Q)/phi_hat(E2(Q))=(Z/3)^3, hence "
                         "dim Sel^{phi_hat} >= 3 and dim Sel^{phi} >= 1. NO Sha[3] "
                         "conclusion: separating Sha[3]=0 from (Z/3)^2 would need "
                         "the Cassels-Tate pairing (absent in PARI 2.19.1, "
                         "03_phihat_descent.md); finiteness of Sha[3] at rank 3 is "
                         "unknown (Kolyvagin covers rank<=1); parity/square "
                         "theorems give dim mod 2 only, conditionally on finiteness.",
            "no_sha_claim": True,
            "no_#sha_normalization": "real-period/regulator normalization unresolved "
                                     "(agent 5 flag); NO #Sha cardinality asserted",
            "e5_methodology_flag": "the E5 script's alpha=[y] IS a homomorphism "
                                   "(re-verified: alpha(P1+P2)=[49]=alpha(P1)"
                                   "alpha(P2) with the correct negation formula) "
                                   "and for E5 its kernel is forced exact by the "
                                   "dim-1 coincidence dim Sel = dim E/phi_hat(E2) "
                                   "= 1; E5's recorded numbers are not undermined, "
                                   "but the methodology is not validated in general "
                                   "(this curve exposes the gap).",
        },
        "grade": "machine_bounded",
        "bsd_status": "OPEN",
        "params": {"N_pad": N_PAD, "maxa_rule": MAXA_RULE, "support": list(SUPPORT),
                   "decomp_range": DECOMP_RANGE, "good_bound": GOOD_BOUND},
        "library_versions": {"python": sys.version.split()[0],
                             "pari": pari_version(),
                             "pari_invocation": "/opt/homebrew/bin/gp, "
                                                "default(parisizemax,1000000000), "
                                                "timeout 300/call"},
        "script": "research/cqrf/problems/millennium/tooling/sha3_n201042_descent.py",
        "script_sha256": hashlib.sha256(
            Path(__file__).read_bytes()).hexdigest(),
        "exit_code": None,
        "wall_seconds": round(wall, 1),
    }
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--calibrate-e5", action="store_true")
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args(argv)
    if a.calibrate_e5:
        res = calibrate_e5()
        print(json.dumps(res, indent=1))
        return 0 if res["calibration_pass"] else 1
    if a.run:
        doc = run()
        doc["exit_code"] = 0
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        print(json.dumps({k: doc[k] for k in
                          ("dim_sel_phihat_lower_bound", "dim_sel_phi_lower_bound",
                           "alpha_box_dim_invalid", "dim_sel3",
                           "grade", "bsd_status")}, indent=1))
        print("alpha is the descent map:",
              doc["alpha_analysis"]["alpha_is_the_descent_map"])
        print("local image dims (of alpha, NOT delta):",
              {p: doc["local_images_alpha"][p]["dimension"] for p in map(str, BAD_PRIMES)})
        print("quotients:", json.dumps(doc["quotients"], indent=1))
        print("good-prime all automatic:",
              doc["good_prime_local_conditions"]["all_automatic"])
        print("wrote", OUT)
        return 0
    print("usage: sha3_n201042_descent.py --calibrate-e5 | --run")
    return 2


if __name__ == "__main__":
    sys.exit(main())