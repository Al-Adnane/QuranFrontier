#!/usr/bin/env python3.14
"""H1: certified Cauchy-contour ball for the raw L'''(E,1) with a fully rigorous |Gamma| bound.

Defect addressed (g4_summary.md, "Not verified, or verified with a caveat"):
  G4 lower-bounded |Gamma| on the disk by taking the minimum of float cell endpoints and
  multiplying by 0.99 -- a judgement, not a pure Arb ball bound.

H1 replaces exactly that step. 1/Gamma is entire (Gamma has no zeros). Over each cell of a
grid covering the box [0.05,1.95] x [-0.95,0.95], which contains the closed disk |z-1|<=0.95,
this script computes a rigorous Arb enclosure of |1/Gamma| with acb.rgamma; the supremum over
the box is the union of the cell upper endpoints. Then min |Gamma| >= 1/sup|1/Gamma| and

    m_G = N^{0.025} (2pi)^{-1.95} / sup|1/Gamma|

is a machine-certified lower bound for |G(z)| = N^{z/2}(2pi)^{-z}|Gamma(z)| on the disk.
No float arithmetic, no 0.99 factor, no float fallback anywhere in this step. A cell whose
enclosure is not finite is quartered and retried (count recorded; expected 0).

Everything else (r, R, N_nodes, precision, tail target, AFE, trapezoid, aliasing, coefficient
checks) follows the G4 spec unchanged so the H1 ball is directly comparable with the G4 ball.

Independence: this file imports nothing from the existing tooling, does not modify any
existing file, and writes only to evidence/certified_lderiv/h1/h1_curve{idx}_N{conductor}.json.

Usage:  python3.14 certified_lderiv_h1.py <curve_index 0..3>
        python3.14 certified_lderiv_h1.py --selftest
        python3.14 certified_lderiv_h1.py --gamma-only        (timing/feasibility check, no receipt)
"""
import sys
import os
import json
import math
import time
import hashlib
import subprocess
import traceback

import flint
from flint import arb, acb, ctx

# ---- parameters: fixed here BEFORE any run; copied verbatim into every receipt ----
PARAMS = {
    "r": "0.3",
    "R": "0.95",
    "N_nodes": 260,
    "prec_bits": 288,
    "tail_target_exp": 72,
    "gamma_grid_cell": "0.02",
    "gamma_box": "[0.05,1.95] x [-0.95,0.95] (closed box containing the disk |z-1|<=0.95)",
    "gamma_bound_method": (
        "rigorous Arb enclosure of |1/Gamma| (acb.rgamma; 1/Gamma is entire) on each grid cell "
        "of the box, cell size 0.02; sup|1/Gamma| = union of cell upper endpoints; "
        "m_G = N^{0.025} (2pi)^{-1.95} / sup|1/Gamma|; no float factor, no 0.99 factor, "
        "no float fallback; non-finite cells quartered (depth 8, count recorded)"
    ),
    "M_R_method": (
        "M_R = (sum_n |a_n| sup_sigma[(cn)^-sigma Gamma(sigma,cn) + (cn)^(sigma-2) Gamma(2-sigma,cn)] "
        "+ T_Lambda) / m_G"
    ),
    "M_rule": "smallest M with (8/c) e^{-c(M+1)} / (1-e^{-c}) / m_G < 10^-tail_target_exp",
    "pass_criteria": (
        "H1 ball for Re L'''(1) excludes 0 AND overlaps the G4 ball from "
        "evidence/certified_lderiv/g4/receipt_curve{idx}_N{N}.json; auxiliary integrity: "
        "G1 point checks vs PARI lfun, coefficient checks vs PARI ellan, PARI lfun(L,1,3) contained"
    ),
}

CURVES = [
    {"idx": 0, "A": -16, "B": 1, "N": 65428,
     "g4_receipt": "evidence/certified_lderiv/g4/receipt_curve0_N65428.json"},
    {"idx": 1, "A": -13, "B": 4, "N": 66848,
     "g4_receipt": "evidence/certified_lderiv/g4/receipt_curve1_N66848.json"},
    {"idx": 2, "A": 14, "B": 1, "N": 88024,
     "g4_receipt": "evidence/certified_lderiv/g4/receipt_curve2_N88024.json"},
    {"idx": 3, "A": 19, "B": 16, "N": 274784,
     "g4_receipt": "evidence/certified_lderiv/g4/receipt_curve3_N274784.json"},
]

ROOT = "/Users/mac/Desktop/QuranFrontier"
EVID = ROOT + "/research/cqrf/problems/millennium/evidence/certified_lderiv"
OUT = EVID + "/h1"
GP = "/opt/homebrew/bin/gp"
GP_PRE = "default(parisizemax,1000000000);\n"
GP_TIMEOUT = 300


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def receipt_path(idx):
    cur = CURVES[idx]
    return os.path.join(OUT, "h1_curve%d_N%d.json" % (idx, cur["N"]))


def pari_text(script):
    r = subprocess.run([GP, "-q"], input=GP_PRE + script, capture_output=True,
                       text=True, timeout=GP_TIMEOUT)
    if r.returncode != 0:
        raise RuntimeError("gp failed: " + r.stderr[:2000])
    return r.stdout


def pari_real_to_arb(s):
    return arb(s.strip().replace("E", "e"))


def _finite(v):
    s = str(v).lower()
    return ("nan" not in s) and ("inf" not in s)


def excludes_zero(x):
    lo = x.mid() - x.rad()
    hi = x.mid() + x.rad()
    return bool(lo > 0) or bool(hi < 0)


def contains(x, y):
    """True if the arb ball y lies inside arb ball x."""
    return bool((y.mid() - x.mid()).abs_upper() + y.rad() <= x.rad())


def overlaps(x, y):
    return bool((x.mid() - y.mid()).abs_upper() <= x.rad() + y.rad())


def contains_point(x, p):
    return bool(p.abs_upper() >= 0) and bool((x.mid() - p).abs_upper() <= x.rad())


_UNIT = arb("[0 +/- 1]")


def sym(y):
    """Symmetric interval [-y, y] for a nonnegative arb y."""
    return y * _UNIT


def selftest():
    ctx.prec = PARAMS["prec_bits"]
    ok1 = bool((acb(1).gamma_upper(acb(2)) - 2 * (-arb(1)).exp()).abs_upper() < arb("1e-60"))
    ok2 = contains_point(arb(1).union(arb(2)), arb("1.5"))
    ok3 = bool((arb.pi() * 2 - arb("6.2831853071795864769")).abs_upper() < arb("1e-15"))
    # 1/Gamma sanity: rgamma(1) = 1, rgamma(2) = 1, and 1/Gamma(1/2) = 1/sqrt(pi)
    ok4 = bool((acb(1).rgamma() - 1).abs_upper() < arb("1e-60"))
    ok5 = bool((acb(2).rgamma() - 1).abs_upper() < arb("1e-60"))
    ok6 = bool((acb(arb("0.5")).rgamma() - arb(1) / arb.pi().sqrt()).abs_upper() < arb("1e-60"))
    print("selftest gamma_upper:", ok1, "union:", ok2, "pi:", ok3,
          "rgamma(1):", ok4, "rgamma(2):", ok5, "rgamma(1/2)=1/sqrt(pi):", ok6, flush=True)
    assert ok1 and ok2 and ok3 and ok4 and ok5 and ok6
    return True


# --------------------------------------------------------------------------
# The H1 step: rigorous sup |1/Gamma| over the box covering the disk.
# --------------------------------------------------------------------------

def _cell_inv_gamma_upper(xc, yc, half, depth, counter):
    """Rigorous Arb upper enclosure of |1/Gamma| over the closed cell with centre (xc, yc)
    and half-width half (arb balls). 1/Gamma is entire, so the acb enclosure of the whole
    cell is rigorous. Non-finite enclosures are quartered and retried."""
    v = acb(xc + sym(half), yc + sym(half)).rgamma().abs_upper()
    if _finite(v):
        return v
    if depth == 0:
        raise RuntimeError("1/Gamma enclosure not finite at centre (%s, %s)" % (xc, yc))
    counter["quarterings"] += 1
    h2 = half / 2
    best = None
    for dx in (-1, 1):
        for dy in (-1, 1):
            w = _cell_inv_gamma_upper(xc + h2 * dx, yc + h2 * dy, h2, depth - 1, counter)
            best = w if best is None else best.union(w)
    return best


def sup_abs_inv_gamma_over_box():
    """Rigorous upper bound for |1/Gamma| over the box [0.05,1.95] x [-0.95,0.95].
    Returns (arb ball enclosing the sup, counter dict)."""
    ctx.prec = PARAMS["prec_bits"]
    h = arb(PARAMS["gamma_grid_cell"])
    half = h / 2
    K = int(round(1.9 / float(PARAMS["gamma_grid_cell"])))  # 95 cells per axis
    counter = {"quarterings": 0, "cells": 0}
    U = None
    for i in range(K):
        xc = arb("0.05") + h * i + half
        for j in range(K):
            yc = arb("-0.95") + h * j + half
            v = _cell_inv_gamma_upper(xc, yc, half, 8, counter)
            counter["cells"] += 1
            U = v if U is None else U.union(v)
    assert U is not None and _finite(U), "sup |1/Gamma| not finite"
    assert float(U.mid()) > 0.5, "sup |1/Gamma| not positive (guard; enclosure itself is the proof)"
    return U.upper(), counter


def gamma_lower_bounds_all_curves():
    """--gamma-only feasibility check: the box cover is curve-independent except for N^{0.025}."""
    ctx.prec = PARAMS["prec_bits"]
    t0 = time.time()
    U, counter = sup_abs_inv_gamma_over_box()
    ln2pi = (arb.pi() * 2).log()
    fac = (-(ln2pi * arb("1.95"))).exp()  # (2pi)^{-1.95}
    print("cover time %.1fs cells %d quarterings %d" % (time.time() - t0, counter["cells"],
                                                        counter["quarterings"]))
    print("sup|1/Gamma| =", U)
    print("inf|Gamma| >= 1/sup =", arb(1) / U)
    for cur in CURVES:
        N = cur["N"]
        m_G = (arb(1) / U) * (arb(N).log() * arb("0.025")).exp() * fac
        print("curve", cur["idx"], "N", N, "m_G >=", m_G)


# --------------------------------------------------------------------------
# PARI data and coefficients (same integrity structure as the G4 spec)
# --------------------------------------------------------------------------

def factor_sieve(M):
    spf = list(range(M + 1))
    i = 2
    while i * i <= M:
        if spf[i] == i:
            for j in range(i * i, M + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


def a_good(A, B, p):
    """a_p = p + 1 - #E(F_p) = -sum_x legendre(x^3+Ax+B), for good p (own count, independent of PARI)."""
    h = (p - 1) // 2
    s = 0
    for x in range(p):
        f = (x * x * x + A * x + B) % p
        if f:
            s += 1 if pow(f, h, p) == 1 else -1
    return -s


def pari_data(A, B, M):
    script = (
        "E=ellinit([%d,%d]);\n"
        "print(version());\n"
        "print(ellglobalred(E)[1]);\n"
        "print(ellrootno(E));\n"
        "v=ellan(E,%d);\n"
        "print(v);\n"
        "quit\n" % (A, B, M)
    )
    out = pari_text(script).strip().split("\n")
    pver = out[0].strip()
    cond = int(out[1].strip())
    eps = int(out[2].strip())
    vec = out[3].strip().strip("[]")
    an = [int(x) for x in vec.split(",")]
    assert len(an) == M, (len(an), M)
    return pver, cond, eps, an


def pari_lfun(A, B):
    script = (
        "default(realprecision,120);\n"
        "E=ellinit([%d,%d]);\n"
        "L=lfuncreate(E);\n"
        "v=lfun(L,1,3); print(real(v)); print(imag(v));\n"
        "w=lfun(L,1.3+0.4*I); print(real(w)); print(imag(w));\n"
        "x=lfun(L,0.6-0.7*I); print(real(x)); print(imag(x));\n"
        "quit\n" % (A, B)
    )
    lines = [l.strip() for l in pari_text(script).strip().split("\n") if l.strip()]
    vals = [pari_real_to_arb(l) for l in lines[:6]]
    return {
        "lfun_1_3": (vals[0], vals[1]),
        "lfun_s1": (vals[2], vals[3]),
        "lfun_s2": (vals[4], vals[5]),
        "raw": lines[:6],
    }


def build_an(A, B, N, M, pari_an, spf):
    """a_1..a_M: good primes from own point counts, bad primes from PARI, Hecke multiplicativity."""
    ap = {}
    for p in range(2, M + 1):
        if spf[p] == p:
            ap[p] = pari_an[p - 1] if N % p == 0 else a_good(A, B, p)
    a = [0] * (M + 1)
    a[1] = 1

    def ppow(p, k):
        if N % p == 0:
            return ap[p] ** k
        prev2, prev1 = 1, ap[p]
        if k == 0:
            return 1
        for _ in range(2, k + 1):
            prev2, prev1 = prev1, ap[p] * prev1 - p * prev2
        return prev1

    for n in range(2, M + 1):
        m = n
        val = 1
        while m > 1:
            p = spf[m]
            k = 0
            while m % p == 0:
                m //= p
                k += 1
            val *= ppow(p, k)
        a[n] = val
    return a, ap


def divisor_count(n, spf):
    d = 1
    m = n
    while m > 1:
        p = spf[m]
        k = 0
        while m % p == 0:
            m //= p
            k += 1
        d *= (k + 1)
    return d


# --------------------------------------------------------------------------
# Main computation for one curve
# --------------------------------------------------------------------------

def main(idx):
    t0 = time.time()
    cur = CURVES[idx]
    A, B, N = cur["A"], cur["B"], cur["N"]
    ctx.prec = PARAMS["prec_bits"]
    selftest()

    r = arb(PARAMS["r"])
    R = arb(PARAMS["R"])
    Nn = PARAMS["N_nodes"]
    tail_exp = PARAMS["tail_target_exp"]

    ln2pi = (arb.pi() * 2).log()
    lnN = arb(N).log()
    c = arb.pi() * 2 / arb(N).sqrt()

    def G(z):  # N^{z/2} (2pi)^{-z} Gamma(z), used at points only
        return (z * lnN / 2).exp() * (-(z * ln2pi)).exp() * z.gamma()

    # ---- H1 step: rigorous lower bound for |G| on the disk |z-1| <= R ----
    # |G(z)| = N^{sigma/2} (2pi)^{-sigma} |Gamma(z)| with sigma = Re z in [0.05, 1.95] on the disk.
    sup_inv_gamma, gcount = sup_abs_inv_gamma_over_box()
    inv_gamma_lo = arb(1) / sup_inv_gamma          # rigorous lower bound for |Gamma| on the box
    m_G = inv_gamma_lo * (lnN * arb("0.025")).exp() * (-(ln2pi * arb("1.95"))).exp()
    assert bool(m_G > 0), "no positive lower bound for |G| on the disk"
    print("sup|1/Gamma| =", sup_inv_gamma, "cells", gcount["cells"],
          "quarterings", gcount["quarterings"], flush=True)
    print("m_G >=", m_G, flush=True)

    def T_lam(M):
        return arb(8) / c * (-(c * (M + 1))).exp() / (1 - (-c).exp())

    target = arb(10) ** (-tail_exp)
    M = 100
    while not bool((T_lam(M) / m_G).upper() < target):
        M += 1
    T_L = T_lam(M) / m_G
    print("M", M, "T_L upper", T_L.upper(), flush=True)

    pver, cond, eps_pari, pari_an = pari_data(A, B, M)
    assert cond == N, "conductor mismatch with PARI"
    eps = eps_pari
    spf = factor_sieve(M)
    a, ap = build_an(A, B, N, M, pari_an, spf)

    # ---- coefficient checks (own counts vs PARI ellan; Hasse; d(n) sqrt(n)) ----
    mism = [n for n in range(1, M + 1) if a[n] != pari_an[n - 1]]
    d_viol = [n for n in range(1, M + 1)
              if abs(a[n]) > divisor_count(n, spf) * math.sqrt(n) + 1e-9]
    hasse_viol = [p for p in ap if abs(ap[p]) > 2 * math.sqrt(p) + 1e-9]
    print("coeff mismatches:", len(mism), "d(n)sqrt(n) violations:", len(d_viol),
          "Hasse violations:", len(hasse_viol), flush=True)

    # ---- AFE for Lambda and L on arbitrary (ball) s ----
    cnb = [None] + [acb(c * n) for n in range(1, M + 1)]
    lxb = [None] + [(c * n).log() for n in range(1, M + 1)]

    def Lam(z):
        tot = acb(0)
        for n in range(1, M + 1):
            an = a[n]
            if an == 0:
                continue
            cn = cnb[n]
            lx = lxb[n]
            P1 = (-(z * lx)).exp()
            G1 = cn.gamma_upper(z)           # Gamma(z, cn)
            P2 = ((z - 2) * lx).exp()        # (cn)^{z-2}
            G2 = cn.gamma_upper(2 - z)       # Gamma(2-z, cn)
            tot += an * (P1 * G1 + eps * P2 * G2)
        return tot

    Tu = T_lam(M).upper()
    Tsym = sym(Tu)
    Eb = acb(Tsym, Tsym)                     # tail of the AFE, symmetric ball

    def Lval(z):
        return (Lam(z) + Eb) / G(z)

    # ---- G1-style check against PARI lfun at two points ----
    pl = pari_lfun(A, B)
    g1 = []
    for key, s in (("lfun_s1", acb(arb("1.3"), arb("0.4"))),
                   ("lfun_s2", acb(arb("0.6"), arb("-0.7")))):
        v = Lval(s)
        pv = acb(pl[key][0], pl[key][1])
        g1.append({
            "s": key,
            "afe_ball_real": str(v.real),
            "afe_ball_imag": str(v.imag),
            "pari_real": str(pl[key][0]),
            "pari_imag": str(pl[key][1]),
            "ball_contains_pari": bool(contains(v.real, pl[key][0]) and contains(v.imag, pl[key][1])),
            "abs_diff_upper": str((v - pv).abs_upper()),
        })
    g1_pass = all(x["ball_contains_pari"] for x in g1)
    print("G1 check passed:", g1_pass, flush=True)

    # ---- M_R: rigorous upper bound for |L| on the closed disk ----
    sig = arb(1) + sym(R)
    BL = arb(0)
    for n in range(1, M + 1):
        an = a[n]
        if an == 0:
            continue
        cn = cnb[n]
        lx = lxb[n]
        t1 = (-(sig * lx)).exp() * acb(cn).gamma_upper(acb(sig))
        t2 = ((sig - 2) * lx).exp() * acb(cn).gamma_upper(acb(2 - sig))
        BL += abs(an) * (t1.abs_upper() + t2.abs_upper())
    MR = (BL + T_lam(M).upper()) / m_G
    assert _finite(MR), "M_R is not finite"
    print("M_R bound", MR, flush=True)

    # ---- trapezoid on |z-1| = r ----
    rm3 = r ** (-3)
    csum = acb(0)
    for j in range(Nn):
        th = arb.pi() * 2 * j / Nn
        zj = acb(1) + r * acb(0, th).exp()
        csum += Lval(zj) * acb(0, -3 * th).exp() * rm3
    L3 = 6 * csum / Nn

    q = (r / R) ** Nn
    alias = 6 * MR * (R ** (-3)) * q / (1 - q)
    Asym = sym(alias)
    L3final = L3 + acb(Asym, Asym)
    rb = L3final.real
    print("L3 real ball:", rb, flush=True)

    # ---- comparison with the G4 ball ----
    g4path = os.path.join(EVID, os.path.relpath(cur["g4_receipt"], "evidence/certified_lderiv"))
    rec4 = json.load(open(g4path))
    g4_mid_s, g4_rad_s = rec4["ball"]["as_ball"].strip("[]").split(" +/- ")
    g4_mid = arb(g4_mid_s)
    g4_rad = arb(g4_rad_s)
    g4_ball = g4_mid + sym(g4_rad)

    ov = overlaps(rb, g4_ball)
    mine_excl = excludes_zero(rb)
    g4_excl = excludes_zero(g4_ball)
    pari_contained = contains(rb, pl["lfun_1_3"][0])

    # centre distance vs summed radii (overlap margin evidence)
    dist = (rb.mid() - g4_ball.mid()).abs_upper()
    radsum = rb.rad() + g4_ball.rad()

    checks_ok = bool(g1_pass and not mism and not d_viol and not hasse_viol and pari_contained)
    outcome = "H1_PASS" if (checks_ok and mine_excl and ov) else "H1_FAIL"

    wall = time.time() - t0
    cur_str = "y^2 = x^3 %s %dx %s %d" % ("+" if A >= 0 else "-", abs(A),
                                           "+" if B >= 0 else "-", abs(B))
    rec = {
        "task": "H1",
        "gate": "H1 (rigorous Arb |Gamma| lower bound replacing G4's 0.99 float factor)",
        "curve": cur_str,
        "A": A,
        "B": B,
        "conductor": N,
        "root_number_pari": eps,
        "script": "research/cqrf/problems/millennium/tooling/certified_lderiv_h1.py",
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "exit_code": 0,
        "exit_code_note": "receipt written on the success path; process exits 0 after writing; "
                          "a failure path writes outcome H1_FAIL with the traceback and exits 1",
        "library_versions": {
            "python": sys.version.split()[0],
            "python_flint": flint.__version__,
            "pari": pver,
        },
        "parameters_fixed_before_run": dict(PARAMS, M=M),
        "gamma_bound": {
            "method": PARAMS["gamma_bound_method"],
            "sup_abs_inv_gamma": str(sup_inv_gamma),
            "inf_abs_gamma_lower": str(inv_gamma_lo),
            "cells": gcount["cells"],
            "quarterings": gcount["quarterings"],
            "m_G_lower": str(m_G),
            "float_factor_used": False,
        },
        "convention": "raw L'''(E,1) (not divided by 3!); PARI lfun(L,1,3) is the raw third derivative",
        "coefficient_checks": {
            "n_checked": M,
            "mismatches_vs_pari_ellan": len(mism),
            "d_n_sqrt_n_violations": len(d_viol),
            "hasse_violations_good_and_bad_primes": len(hasse_viol),
            "bad_primes_from_pari": [p for p in ap if N % p == 0],
        },
        "G1_afe_vs_pari_lfun": g1,
        "G1_pass": g1_pass,
        "M_R_box_bound": str(MR),
        "aliasing_q": str(q),
        "aliasing_bound": str(alias),
        "aliasing_formula": "6 * M_R * R^-3 * q/(1-q), q=(r/R)^N_nodes",
        "tail_T_L_upper": str(T_L.upper()),
        "ball": {
            "real_part_lower": str(rb.mid() - rb.rad()),
            "real_part_upper": str(rb.mid() + rb.rad()),
            "midpoint": str(rb.mid()),
            "radius": str(rb.rad()),
            "as_ball": str(rb),
            "imag_part": str(L3final.imag),
        },
        "ball_excludes_zero": mine_excl,
        "g4_ball": {
            "source": "research/cqrf/problems/millennium/" + cur["g4_receipt"],
            "as_ball": rec4["ball"]["as_ball"],
            "midpoint": str(g4_mid),
            "radius": str(g4_rad),
            "lower_endpoint": str(g4_ball.mid() - g4_ball.rad()),
            "upper_endpoint": str(g4_ball.mid() + g4_ball.rad()),
            "g4_ball_excludes_zero": g4_excl,
        },
        "overlap_with_g4": ov,
        "overlap_margin": {"centre_distance_upper": str(dist), "radius_sum": str(radsum)},
        "pari_cross_check": {
            "lfun_1_3": str(pl["lfun_1_3"][0]),
            "ball_contains_pari": pari_contained,
            "pari_raw": pl["raw"][0],
        },
        "h1_outcome": outcome,
        "pass_criteria_met": {"excludes_zero": mine_excl, "overlap_with_g4": ov},
        "CERTIFIED_NONVANISHING": "not emitted by H1; the owner decides after reading the receipts",
        "wall_seconds": round(wall, 1),
    }
    os.makedirs(OUT, exist_ok=True)
    with open(receipt_path(idx), "w") as fh:
        json.dump(rec, fh, indent=2)
    print("H1 outcome", outcome, "excludes", mine_excl, "overlap", ov,
          "wall", round(wall, 1), flush=True)
    return 0


def write_failure_receipt(idx, err):
    try:
        cur = CURVES[idx]
        rec = {
            "task": "H1",
            "gate": "H1 (rigorous Arb |Gamma| lower bound replacing G4's 0.99 float factor)",
            "curve_index": idx,
            "A": cur["A"], "B": cur["B"], "conductor": cur["N"],
            "script": "research/cqrf/problems/millennium/tooling/certified_lderiv_h1.py",
            "script_sha256": sha256_file(os.path.abspath(__file__)),
            "exit_code": 1,
            "library_versions": {"python": sys.version.split()[0], "python_flint": flint.__version__},
            "parameters_fixed_before_run": dict(PARAMS),
            "h1_outcome": "H1_FAIL",
            "error": err,
        }
        os.makedirs(OUT, exist_ok=True)
        with open(receipt_path(idx), "w") as fh:
            json.dump(rec, fh, indent=2)
    except Exception:
        pass


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--selftest":
        selftest()
        sys.exit(0)
    if len(sys.argv) >= 2 and sys.argv[1] == "--gamma-only":
        gamma_lower_bounds_all_curves()
        sys.exit(0)
    if len(sys.argv) != 2:
        print("usage: certified_lderiv_h1.py <0..3 | --selftest | --gamma-only>")
        sys.exit(2)
    idx = int(sys.argv[1])
    assert 0 <= idx <= 3
    try:
        rc = main(idx)
    except BaseException:
        write_failure_receipt(idx, traceback.format_exc())
        raise
    sys.exit(rc)