#!/usr/bin/env python3.14
"""H1: G4 Cauchy-contour ball for the raw L'''(E,1) with a rigorous |Gamma| lower bound.

Copied from research/cqrf/problems/millennium/tooling/certified_lderiv_g4.py (no import of it).
The ONLY change from G4 is the lower bound on |Gamma| over the disk:
  G4:  min over cells of the Arb lower endpoint of |Gamma|, times a float factor 0.99.
  H1:  Arb enclosure of |1/Gamma| (acb.rgamma, an entire function) over each cell; the bound
       sup|1/Gamma| is the largest upper endpoint over all cells (union of cell enclosures),
       and m_G = 1 / sup|1/Gamma|.  No float arithmetic, no 0.99 factor.
A cell whose rgamma enclosure is not finite is quartered and retried (quartering count recorded).

Usage:  python3.14 h1_gamma_rigorous.py 0
"""
import sys
import os
import re
import json
import math
import time
import hashlib
import subprocess

import flint
from flint import arb, acb, ctx

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/mac/Desktop/QuranFrontier"
EVID = ROOT + "/research/cqrf/problems/millennium/evidence/certified_lderiv"
OUT = EVID + "/h1_fixedM/curve0_N65428"
GP = "/opt/homebrew/bin/gp"

# ---- parameters: identical to G4 (r, R, N_nodes, prec, tail). Loaded from the params file and checked. ----
PARAMS = {
    "r": "0.3",
    "R": "0.95",
    "N_nodes": 260,
    "prec_bits": 288,
    "tail_target_exp": 72,
    "disk_for_M_R_and_G": "closed disk |z-1|<=R; box [0.05,1.95]x[-0.95,0.95] (cell size 0.02) covers it; |1/Gamma| enclosed per cell with acb.rgamma (rigorous, no 0.99 factor)",
    "M_R_method": "M_R = (sum_n |a_n| sup_sigma[(cn)^-sigma Gamma(sigma,cn) + (cn)^(sigma-2) Gamma(2-sigma,cn)] + T_Lambda) / m_G",
    "M_rule": "smallest M with (8/c) e^{-c(M+1)} / (1-e^{-c}) / m_G < 10^-tail_target_exp",
}

CURVE = {"idx": 0, "A": -16, "B": 1, "N": 65428, "agent1": "receipt_curve0_N65428.json"}
G4_RECEIPT = EVID + "/g4/receipt_curve0_N65428.json"
PARAMS_FILE = OUT + "/h1_params.json"
RECEIPT_FILE = OUT + "/receipt.json"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def pari_text(script, timeout=3000):
    r = subprocess.run([GP, "-q"], input=script, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError("gp failed: " + r.stderr[:2000])
    return r.stdout


def pari_real_to_arb(s):
    s = s.strip().replace("E", "e")
    return arb(s)


def excludes_zero(x):
    lo = x.mid() - x.rad()
    hi = x.mid() + x.rad()
    return bool(lo > 0) or bool(hi < 0)


def contains(x, y):
    """True if the arb ball y lies inside arb ball x."""
    return bool((y.mid() - x.mid()).abs_upper() + y.rad() <= x.rad())


def overlaps(x, y):
    return bool((x.mid() - y.mid()).abs_upper() <= x.rad() + y.rad())


def selftest():
    ctx.prec = PARAMS["prec_bits"]
    g = acb(1).gamma_upper(acb(2))  # Gamma(s=2, x=1) = 2/e
    ok1 = bool((g.real - 2 * (-arb(1)).exp()).abs_upper() < arb("1e-60"))
    u = arb(1).union(arb(2))
    ok2 = contains_point(u, arb("1.5"))
    z = arb.pi() * 2
    ok3 = bool((z - arb("6.2831853071795864769")).abs_upper() < arb("1e-15"))
    # rgamma sanity: 1/Gamma(1) = 1 and 1/Gamma(2) = 1
    ok4 = bool((acb(1).rgamma().real - 1).abs_upper() < arb("1e-60"))
    print("selftest gamma_upper:", ok1, "union:", ok2, "pi:", ok3, "rgamma:", ok4, flush=True)
    assert ok1 and ok2 and ok3 and ok4
    return True


def contains_point(x, p):
    return bool(p.abs_upper() >= 0) and bool((x.mid() - p).abs_upper() <= x.rad())


_UNIT = arb("[0 +/- 1]")


def sym(y):
    """Interval [-y, y] for a nonnegative arb y (built as y * [0 +/- 1]; arb.union is not used)."""
    return y * _UNIT


def _finite(v):
    s = str(v).lower()
    return ("nan" not in s) and ("inf" not in s)


def _cell_rgamma_upper(xc, yc, half, depth, counter):
    """Arb upper enclosure of |1/Gamma| over the closed cell centre (xc, yc), half-width half.
    rgamma is entire, so this is a rigorous enclosure of the image of the whole cell. If the
    enclosure is not finite, the cell is quartered and each quarter is retried."""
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
            w = _cell_rgamma_upper(xc + h2 * dx, yc + h2 * dy, h2, depth - 1, counter)
            best = w if best is None else best.union(w)
    return best


def sup_abs_inv_gamma_over_box(h_str="0.02"):
    """Rigorous upper bound for |1/Gamma(z)| over the box [0.05,1.95] x [-0.95,0.95] (cover of the
    closed disk |z-1|<=0.95). Returns (arb upper bound, counter dict)."""
    ctx.prec = PARAMS["prec_bits"]
    h = arb(h_str)
    half = h / 2
    K = int(round(1.9 / float(h_str)))
    counter = {"quarterings": 0, "cells": 0}
    U = None
    for i in range(K):
        xc = arb("0.05") + h * i + half
        for j in range(K):
            yc = arb("-0.95") + h * j + half
            v = _cell_rgamma_upper(xc, yc, half, 8, counter).upper()
            counter["cells"] += 1
            U = v if U is None else U.union(v)
    assert U is not None and _finite(U), "sup |1/Gamma| not finite"
    return U.upper(), counter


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
    """a_p = p + 1 - #E(F_p) = -sum_x legendre(x^3+Ax+B), for good p (naive count, independent of PARI)."""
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
    """Coefficients a_1..a_M: good primes from point counts, bad primes from PARI, Hecke multiplicativity."""
    ap = {}
    for p in range(2, M + 1):
        if spf[p] == p:  # prime
            if N % p == 0:
                ap[p] = pari_an[p - 1]
            else:
                ap[p] = a_good(A, B, p)
    a = [0] * (M + 1)
    a[1] = 1

    def ppow(p, k):
        if N % p == 0:
            return ap[p] ** k
        prev2, prev1 = 1, ap[p]  # a_{p^0}, a_{p^1}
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


def load_and_check_params():
    with open(PARAMS_FILE) as fh:
        pf = json.load(fh)
    for k in ("r", "R", "N_nodes", "prec_bits", "tail_target_exp"):
        assert pf[k] == PARAMS[k], "params file disagrees with script on %s" % k
    assert pf["M"] == 7314 and isinstance(pf["M"], int), "M must be 7314 (fixed)"
    assert pf["A"] == CURVE["A"] and pf["B"] == CURVE["B"] and pf["N"] == CURVE["N"]
    return pf


def main():
    t0 = time.time()
    pf = load_and_check_params()
    cur = CURVE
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

    def G(z):  # N^{z/2} (2pi)^{-z} Gamma(z)   (used at points only)
        return (z * lnN / 2).exp() * (-(z * ln2pi)).exp() * z.gamma()

    # |G(z)| = N^{sigma/2} (2pi)^{-sigma} |Gamma(z)| exactly, sigma = Re z.
    # Disk |z-1|<=R lies in sigma in [1-R, 1+R] = [0.05, 1.95].
    # H1: rigorous upper bound for |1/Gamma| over the box, so inf |Gamma| >= 1/sup|1/Gamma|.
    sup_inv_gamma, gcount = sup_abs_inv_gamma_over_box()
    gam_lo = arb(1) / sup_inv_gamma
    m_G = gam_lo * (lnN * arb("0.025")).exp() * (-(ln2pi * arb("1.95"))).exp()
    assert bool(m_G > 0), "no positive lower bound for |G| on the disk"
    print("sup|1/Gamma| over box:", sup_inv_gamma.upper(), "quarterings:", gcount, flush=True)

    def T_lam(M):
        return arb(8) / c * (-(c * (M + 1))).exp() / (1 - (-c).exp())

    target = arb(10) ** (-tail_exp)
    M = pf["M"]  # FIXED from params file (7314); not recomputed from the tail rule
    T_L = T_lam(M) / m_G
    tail_ok = bool(T_L.upper() < target)
    print("tail bound at fixed M", M, ":", T_L.upper(), "target:", target, "tail_ok:", tail_ok, flush=True)
    print("curve", cur["idx"], "N", N, "M", M, "T_L upper", T_L.upper(), flush=True)

    pver, cond, eps_pari, pari_an = pari_data(A, B, M)
    assert cond == N, "conductor mismatch with PARI"
    eps = eps_pari
    spf = factor_sieve(M)
    a, ap = build_an(A, B, N, M, pari_an, spf)

    # ---- coefficient checks (own point counts vs PARI ellan, Deligne/Hasse bound, d(n)sqrt(n)) ----
    mism = [n for n in range(1, M + 1) if a[n] != pari_an[n - 1]]
    d_viol = []
    for n in range(1, M + 1):
        if abs(a[n]) > divisor_count(n, spf) * math.sqrt(n) + 1e-9:
            d_viol.append(n)
    hasse_viol = [p for p in ap if abs(ap[p]) > 2 * math.sqrt(p) + 1e-9]
    print("coeff mismatches vs PARI:", len(mism), "d(n)sqrt(n) violations:", len(d_viol), "Hasse violations:", len(hasse_viol), flush=True)

    # ---- AFE for Lambda and L on arbitrary (ball) s ----
    cnb = [None] + [acb(c * n) for n in range(1, M + 1)]
    lxb = [None] + [(c * n).log() for n in range(1, M + 1)]
    ev = eps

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
            P2 = ((z - 2) * lx).exp()        # (cn)^{-(2-z)}
            G2 = cn.gamma_upper(2 - z)       # Gamma(2-z, cn)
            tot += an * (P1 * G1 + ev * P2 * G2)
        return tot

    Tu = T_lam(M).upper()
    Tsym = sym(Tu)
    Eb = acb(Tsym, Tsym)

    def Lval(z):
        return (Lam(z) + Eb) / G(z)

    # ---- G1-style check against PARI lfun at two points (ball must contain PARI value) ----
    pl = pari_lfun(A, B)
    g1 = []
    for key, s in (("lfun_s1", acb(arb("1.3"), arb("0.4"))), ("lfun_s2", acb(arb("0.6"), arb("-0.7")))):
        v = Lval(s)
        pv = acb(pl[key][0], pl[key][1])
        diff = (v - pv)
        g1.append({
            "s": key,
            "afe_ball_real": str(v.real),
            "afe_ball_imag": str(v.imag),
            "pari_real": str(pl[key][0]),
            "pari_imag": str(pl[key][1]),
            "ball_contains_pari": bool(contains(v.real, pl[key][0]) and contains(v.imag, pl[key][1])),
            "abs_diff_upper": str(diff.abs_upper()),
        })
    g1_pass = all(x["ball_contains_pari"] for x in g1)
    print("G1 check passed:", g1_pass, flush=True)

    # ---- M_R: rigorous upper bound for |L| on the closed disk |z-1|<=R ----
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
    assert "nan" not in str(MR).lower() and "inf" not in str(MR).lower(), "M_R is not finite"
    print("M_R bound", MR, flush=True)

    # ---- trapezoid on |z-1|=r ----
    rm3 = r ** (-3)
    csum = acb(0)
    for j in range(Nn):
        th = arb.pi() * 2 * j / Nn
        zj = acb(1) + r * acb(0, th).exp()
        v = Lval(zj)
        w = acb(0, -3 * th).exp()
        csum += v * w * rm3
    c3t = csum / Nn
    L3 = 6 * c3t

    q = (r / R) ** Nn
    alias = 6 * MR * (R ** (-3)) * q / (1 - q)
    Asym = sym(alias)
    L3final = L3 + acb(Asym, Asym)
    rb = L3final.real
    print("L3 real ball:", rb, flush=True)

    # ---- overlap with G4 ball ----
    rec4 = json.load(open(G4_RECEIPT))
    g4_ball = rec4["ball"]
    # G4 'as_ball' is the full ball "[mid +/- rad]" for the real part of L'''(1)
    g4_mid_s, g4_rad_s = g4_ball["as_ball"].strip("[]").split(" +/- ")
    g4_mid = arb(g4_mid_s)
    g4_rad = arb(g4_rad_s)
    g4_ball_arb = g4_mid + sym(g4_rad)
    ov = overlaps(rb, g4_ball_arb)
    mine_excl = excludes_zero(rb)
    g4_excl = excludes_zero(g4_ball_arb)

    pv_L3 = pl["lfun_1_3"][0]
    pari_contained = contains(rb, pv_L3)

    # ---- outcome ----
    checks_ok = g1_pass and not mism and not d_viol and not hasse_viol and pari_contained and tail_ok
    if checks_ok and mine_excl and ov:
        h1_outcome = "H1_PASS"
    else:
        h1_outcome = "H1_FAIL"

    wall = time.time() - t0
    cur_str = "y^2 = x^3 %s %dx %s %d" % ("+" if A >= 0 else "-", abs(A), "+" if B >= 0 else "-", abs(B))
    rec = {
        "task": "H1",
        "gate": "H1 (rigorous |Gamma| bound replacing G4's 0.99 float factor)",
        "curve": cur_str,
        "A": A,
        "B": B,
        "conductor": N,
        "root_number_pari": eps,
        "script": "research/cqrf/problems/millennium/evidence/certified_lderiv/h1_fixedM/curve0_N65428/h1_gamma_rigorous.py",
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "params_file": "research/cqrf/problems/millennium/evidence/certified_lderiv/h1_fixedM/curve0_N65428/h1_params.json",
        "params_file_sha256": sha256_file(PARAMS_FILE),
        "exit_code": 0,
        "exit_code_note": "value returned by the script's main(); the process exit status is in the run log",
        "library_versions": {
            "python": sys.version.split()[0],
            "python_flint": flint.__version__,
            "pari": pver,
        },
        "parameters": dict(PARAMS, M=M, N_nodes=Nn, prec_bits=PARAMS["prec_bits"], tail_target_exp=tail_exp,
                           params_file_pre_run=pf),
        "gamma_bound": {
            "method": "rigorous Arb enclosure of |1/Gamma| (acb.rgamma, entire) on each cell of the grid covering box [0.05,1.95]x[-0.95,0.95], cell size 0.02, union of cell upper bounds; m_G = 1/sup|1/Gamma|; no 0.99 factor; cells with non-finite enclosure quartered (depth 8)",
            "sup_abs_inv_gamma_upper": str(sup_inv_gamma.upper()),
            "inf_abs_gamma_lower": str(gam_lo),
            "cells": gcount["cells"],
            "quarterings": gcount["quarterings"],
            "m_G_lower": str(m_G),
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
        "tail_T_L_upper": str(T_L.upper()),
        "tail_target": "1e-%d" % tail_exp,
        "tail_ok": tail_ok,
        "M_fixed": M,
        "ball": {
            "real_part_lower": str(rb.mid() - rb.rad()),
            "real_part_upper": str(rb.mid() + rb.rad()),
            "midpoint": str(rb.mid()),
            "radius": str(rb.rad()),
            "as_ball": str(rb),
        },
        "ball_excludes_zero": mine_excl,
        "g4_ball": {
            "source": "research/cqrf/problems/millennium/evidence/certified_lderiv/g4/receipt_curve0_N65428.json",
            "midpoint": str(g4_mid),
            "radius": str(g4_rad),
            "lower_endpoint": str(g4_ball_arb.mid() - g4_ball_arb.rad()),
            "upper_endpoint": str(g4_ball_arb.mid() + g4_ball_arb.rad()),
            "g4_ball_excludes_zero": g4_excl,
        },
        "overlap_with_g4": ov,
        "pari_cross_check": {
            "lfun_1_3": str(pl["lfun_1_3"][0]),
            "ball_contains_pari": pari_contained,
            "pari_raw": pl["raw"][0],
        },
        "h1_outcome": h1_outcome,
        "CERTIFIED_NONVANISHING": "not emitted by H1; the owner decides after reading the receipts",
        "wall_seconds": round(wall, 1),
    }
    os.makedirs(OUT, exist_ok=True)
    with open(RECEIPT_FILE, "w") as fh:
        json.dump(rec, fh, indent=2)
    print("H1 outcome", h1_outcome, "overlap", ov, "excludes", mine_excl, "wall", round(wall, 1), flush=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        selftest()
        sys.exit(0)
    assert len(sys.argv) == 2 and sys.argv[1] == "0", "usage: h1_gamma_rigorous.py 0"
    sys.exit(main())
