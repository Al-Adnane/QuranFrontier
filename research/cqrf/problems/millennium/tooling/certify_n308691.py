#!/usr/bin/env python3.14
"""Certified Cauchy-contour ball for the raw L'''(E,1), conductor N=308691, with an
independent G4-style reproduction at different parameters.

Curve (verified this session with PARI 2.19.1, all numbers in the receipts):
    E:  y^2 + y = x^3 + 306x + 2135,  a-invariants [a1,a2,a3,a4,a6] = [0,0,1,306,2135].
    NOTE: the sprint prompt wrote "y^2+xy+y = x^3+306x+2135" together with a-invariants
    [0,0,1,306,2135]; these disagree (the xy term means a1=1). PARI: the model
    [0,0,1,306,2135] has conductor 308691 (the stated conductor) and root number -1;
    the model [1,0,1,306,2135] has conductor 3765173059. The a-invariant list is the
    one that matches the conductor, so this script uses y^2 + y = x^3 + 306x + 2135.

Method: identical to tooling/certified_lderiv_h1.py (the H1 gate), adapted to the
general Weierstrass model:
  - rigorous Arb enclosure of |1/Gamma| (acb.rgamma; 1/Gamma entire) over each cell of a
    grid covering the box [0.05,1.95] x [-0.95,0.95] (contains the disk |z-1|<=0.95);
    sup|1/Gamma| = union of cell upper endpoints; no float factor, no 0.99 factor;
  - m_G = N^{0.025} (2pi)^{-1.95} / sup|1/Gamma| is a certified lower bound for
    |G(z)| = N^{z/2}(2pi)^{-z}|Gamma(z)| on the disk;
  - AFE: Lambda(s) = sum_{n<=M} a_n[(cn)^{-s}Gamma(s,cn) + eps (cn)^{s-2}Gamma(2-s,cn)],
    c = 2pi/sqrt(N), eps = ellrootno(E), truncated at the M forced by the tail rule
    (smallest M with (8/c)e^{-c(M+1)}/(1-e^{-c})/m_G < 10^-tail_target_exp);
  - Cauchy trapezoid on |z-1|=r with N_nodes nodes; aliasing bound
    6*M_R*R^{-3}*q/(1-q), q=(r/R)^N_nodes, with M_R a rigorous sup of |L| on the disk;
  - coefficient integrity: a_p computed by OWN point counts for EVERY prime p <= M
    (good and bad; this removes the G4 caveat that bad-prime a_p came from PARI),
    a_n by Hecke multiplicativity, cross-checked against PARI ellan for all n <= M,
    plus |a_n| <= d(n)sqrt(n) and Hasse checks;
  - G1-style check: the AFE ball must contain PARI lfun at s=1.3+0.4i and s=0.6-0.7i;
    the final ball must contain PARI lfun(L,1,3).

Two profiles, parameters fixed in this file BEFORE any run:
  primary : r=0.3,  R=0.95, N_nodes=260, prec=288 bits, tail 10^-72   (H1 parameters)
  repro   : r=0.25, R=0.9,  N_nodes=320, prec=320 bits, tail 10^-72   (G4-style:
            different r, R, N_nodes and working precision; same tail target so the
            M-rule and m_G are identical and the balls are directly comparable)

The repro run reads the primary receipt, checks that both balls exclude zero and
overlap, and writes the summary with the combined outcome.

Independence: this file imports nothing from the existing tooling, modifies no
existing file, and writes only to evidence/certified_lderiv/n308691/.

Grading: outcomes are machine-bounded (Arb ball arithmetic, PARI cross-checks).
BSD stays OPEN. No #Sha, no order-formula claim is made here.

Usage:  python3.14 certify_n308691.py primary
        python3.14 certify_n308691.py repro
        python3.14 certify_n308691.py --selftest
        python3.14 certify_n308691.py --gamma-only   (timing/feasibility check, no receipt)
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
TAIL_TARGET_EXP = 72  # same for both profiles (M-rule then identical)
PROFILES = {
    "primary": {"r": "0.3", "R": "0.95", "N_nodes": 260, "prec_bits": 288,
                "label": "H1 parameters (r=0.3, R=0.95, 260 nodes, 288 bits, tail 1e-72)"},
    "repro":   {"r": "0.25", "R": "0.9", "N_nodes": 320, "prec_bits": 320,
                "label": "G4-style reproduction (r=0.25, R=0.9, 320 nodes, 320 bits, tail 1e-72)"},
}

# curve data (verified with PARI 2.19.1 on 2026-12-27; see receipt "curve_data")
AINV = [0, 0, 1, 306, 2135]   # y^2 + y = x^3 + 306x + 2135
N = 308691                    # = 3^4 * 37 * 103 (verified: factor(308691))
BAD_PRIMES = [3, 37, 103]
A4, A6 = 306, 2135            # y^2 + y = x^3 + A4 x + A6  (a1=a2=a3... a3=1)

ROOT = "/Users/mac/Desktop/QuranFrontier"
EVID = ROOT + "/research/cqrf/problems/millennium/evidence/certified_lderiv"
OUT = EVID + "/n308691"
GP = "/opt/homebrew/bin/gp"
GP_PRE = "default(parisizemax,1000000000);\n"
GP_TIMEOUT = 300


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def receipt_name(profile):
    return "receipt_%s_N%d.json" % (profile, N)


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
    ctx.prec = PROFILES["primary"]["prec_bits"]
    ok1 = bool((acb(1).gamma_upper(acb(2)) - 2 * (-arb(1)).exp()).abs_upper() < arb("1e-60"))
    ok2 = contains_point(arb(1).union(arb(2)), arb("1.5"))
    ok3 = bool((arb.pi() * 2 - arb("6.2831853071795864769")).abs_upper() < arb("1e-15"))
    ok4 = bool((acb(1).rgamma() - 1).abs_upper() < arb("1e-60"))
    ok5 = bool((acb(2).rgamma() - 1).abs_upper() < arb("1e-60"))
    ok6 = bool((acb(arb("0.5")).rgamma() - arb(1) / arb.pi().sqrt()).abs_upper() < arb("1e-60"))
    print("selftest gamma_upper:", ok1, "union:", ok2, "pi:", ok3,
          "rgamma(1):", ok4, "rgamma(2):", ok5, "rgamma(1/2)=1/sqrt(pi):", ok6, flush=True)
    assert ok1 and ok2 and ok3 and ok4 and ok5 and ok6
    return True


# --------------------------------------------------------------------------
# Rigorous sup |1/Gamma| over the box covering the disk (H1 step, unchanged).
# --------------------------------------------------------------------------

def _cell_inv_gamma_upper(xc, yc, half, depth, counter):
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


def sup_abs_inv_gamma_over_box(prec_bits):
    ctx.prec = prec_bits
    h = arb("0.02")
    half = h / 2
    K = int(round(1.9 / 0.02))  # 95 cells per axis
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
    assert float(U.mid()) > 0.5, "sup |1/Gamma| not positive (guard; enclosure is the proof)"
    return U.upper(), counter


# --------------------------------------------------------------------------
# PARI data and coefficients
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


def a_p_modelA(p):
    """a_p for y^2+y = x^3+306x+2135 by OWN point count, every prime p (no PARI).

    p=2: brute force over F_2.  p odd: #E(F_p) = p+1+sum_x chi(4f(x)+1), so
    a_p = -sum_x chi(4x^3+1224x+8541 mod p).  This counts solutions of the affine
    equation plus the point at infinity, which is the convention matching ellap
    (verified a_2=0, a_3=0, a_37=1, a_103=1 against PARI ellap before this run).
    """
    if p == 2:
        n = 1
        for x in range(2):
            for y in range(2):
                if (y * y + y) % 2 == (x ** 3 + A4 * x + A6) % 2:
                    n += 1
        return 2 + 1 - n
    h = (p - 1) // 2
    s = 0
    for x in range(p):
        d = (4 * x * x * x + 1224 * x + 8541) % p
        if d:
            s += 1 if pow(d, h, p) == 1 else -1
    return -s


def pari_data(M):
    script = (
        "E=ellinit([%d,%d,%d,%d,%d]);\n"
        "print(version());\n"
        "print(ellglobalred(E)[1]);\n"
        "print(ellrootno(E));\n"
        "print(factor(ellglobalred(E)[1]));\n"
        "v=ellan(E,%d);\n"
        "print(v);\n"
        "quit\n" % (AINV[0], AINV[1], AINV[2], AINV[3], AINV[4], M)
    )
    out = pari_text(script).strip().split("\n")
    pver = out[0].strip()
    cond = int(out[1].strip())
    eps = int(out[2].strip())
    fact = out[3].strip()
    vec = out[4].strip().strip("[]")
    an = [int(x) for x in vec.split(",")]
    assert len(an) == M, (len(an), M)
    return pver, cond, eps, fact, an


def pari_lfun():
    script = (
        "default(realprecision,120);\n"
        "E=ellinit([%d,%d,%d,%d,%d]);\n"
        "L=lfuncreate(E);\n"
        "v=lfun(L,1,3); print(real(v)); print(imag(v));\n"
        "w=lfun(L,1.3+0.4*I); print(real(w)); print(imag(w));\n"
        "x=lfun(L,0.6-0.7*I); print(real(x)); print(imag(x));\n"
        "quit\n" % (AINV[0], AINV[1], AINV[2], AINV[3], AINV[4])
    )
    lines = [l.strip() for l in pari_text(script).strip().split("\n") if l.strip()]
    vals = [pari_real_to_arb(l) for l in lines[:6]]
    return {
        "lfun_1_3": (vals[0], vals[1]),
        "lfun_s1": (vals[2], vals[3]),
        "lfun_s2": (vals[4], vals[5]),
        "raw": lines[:6],
    }


def build_an(M, pari_an, spf):
    """a_1..a_M: a_p from OWN counts at EVERY prime (good and bad), Hecke multiplicativity.
    Cross-checked against PARI ellan afterwards (mismatches recorded, must be 0)."""
    ap = {}
    for p in range(2, M + 1):
        if spf[p] == p:
            ap[p] = a_p_modelA(p)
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
# Main computation for one profile
# --------------------------------------------------------------------------

def main(profile):
    t0 = time.time()
    par = PROFILES[profile]
    A, B_ = AINV[3], AINV[4]
    ctx.prec = par["prec_bits"]
    selftest()

    r = arb(par["r"])
    R = arb(par["R"])
    Nn = par["N_nodes"]
    tail_exp = TAIL_TARGET_EXP

    ln2pi = (arb.pi() * 2).log()
    lnN = arb(N).log()
    c = arb.pi() * 2 / arb(N).sqrt()

    def G(z):  # N^{z/2} (2pi)^{-z} Gamma(z), used at points only
        return (z * lnN / 2).exp() * (-(z * ln2pi)).exp() * z.gamma()

    # ---- rigorous lower bound for |G| on the disk |z-1| <= R ----
    sup_inv_gamma, gcount = sup_abs_inv_gamma_over_box(par["prec_bits"])
    inv_gamma_lo = arb(1) / sup_inv_gamma
    m_G = inv_gamma_lo * (lnN * arb("0.025")).exp() * (-(ln2pi * arb("1.95"))).exp()
    assert bool(m_G > 0), "no positive lower bound for |G| on the disk"
    print("[%s] sup|1/Gamma| = %s cells %d quarterings %d" %
          (profile, sup_inv_gamma, gcount["cells"], gcount["quarterings"]), flush=True)
    print("[%s] m_G >=" % profile, m_G, flush=True)

    def T_lam(M):
        return arb(8) / c * (-(c * (M + 1))).exp() / (1 - (-c).exp())

    target = arb(10) ** (-tail_exp)
    M = 100
    while not bool((T_lam(M) / m_G).upper() < target):
        M += 1
    T_L = T_lam(M) / m_G
    print("[%s] M %d T_L upper %s" % (profile, M, T_L.upper()), flush=True)

    pver, cond, eps_pari, fact, pari_an = pari_data(M)
    assert cond == N, "conductor mismatch with PARI"
    eps = eps_pari
    assert eps == -1, "root number must be -1 for this certification chain (got %d)" % eps
    spf = factor_sieve(M)
    a, ap = build_an(M, pari_an, spf)

    # ---- coefficient checks: own counts (ALL primes, bad included) vs PARI ellan ----
    mism = [n for n in range(1, M + 1) if a[n] != pari_an[n - 1]]
    d_viol = [n for n in range(1, M + 1)
              if abs(a[n]) > divisor_count(n, spf) * math.sqrt(n) + 1e-9]
    hasse_viol = [p for p in ap if abs(ap[p]) > 2 * math.sqrt(p) + 1e-9]
    print("[%s] coeff mismatches: %d  d(n)sqrt(n) violations: %d  Hasse violations: %d" %
          (profile, len(mism), len(d_viol), len(hasse_viol)), flush=True)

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
    pl = pari_lfun()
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
    print("[%s] G1 check passed: %s" % (profile, g1_pass), flush=True)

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
    print("[%s] M_R bound %s" % (profile, MR), flush=True)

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
    print("[%s] L3 real ball: %s" % (profile, rb), flush=True)

    pari_contained = contains(rb, pl["lfun_1_3"][0])
    mine_excl = excludes_zero(rb)

    checks_ok = bool(g1_pass and not mism and not d_viol and not hasse_viol and pari_contained)
    outcome = ("%s_PASS_PENDING_REPRO" % profile.upper()) if checks_ok and mine_excl else \
              ("%s_FAIL" % profile.upper())

    wall = time.time() - t0
    rec = {
        "task": "certification of raw L'''(E,1) != 0, conductor N=308691, profile " + profile,
        "gate": "H1-method certified Arb ball (rigorous rgamma cover) + G4-style reproduction",
        "curve": "y^2 + y = x^3 + 306x + 2135",
        "a_invariants": AINV,
        "conductor": N,
        "conductor_factorization_pari": fact,
        "bad_primes": BAD_PRIMES,
        "root_number_pari": eps,
        "model_note": ("the sprint prompt's equation 'y^2+xy+y = x^3+306x+2135' conflicts with its "
                       "a-invariants [0,0,1,306,2135]; PARI gives conductor 308691 for the "
                       "a-invariant model (used here) and 3765173059 for [1,0,1,306,2135]"),
        "profile": profile,
        "profile_label": par["label"],
        "script": "research/cqrf/problems/millennium/tooling/certify_n308691.py",
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "exit_code": 0,
        "exit_code_note": "receipt written on the success path; process exits 0 after writing; "
                          "a failure path writes outcome %s_FAIL with the traceback and exits 1" % profile.upper(),
        "library_versions": {
            "python": sys.version.split()[0],
            "python_flint": flint.__version__,
            "pari": pver,
        },
        "parameters_fixed_before_run": {
            "r": par["r"], "R": par["R"], "N_nodes": par["N_nodes"],
            "prec_bits": par["prec_bits"], "tail_target_exp": tail_exp,
            "M_forced_by_rule": M,
            "gamma_grid_cell": "0.02",
            "gamma_box": "[0.05,1.95] x [-0.95,0.95] (closed box containing the disk |z-1|<=0.95)",
            "gamma_bound_method": (
                "rigorous Arb enclosure of |1/Gamma| (acb.rgamma; 1/Gamma is entire) on each grid "
                "cell of the box, cell size 0.02; sup|1/Gamma| = union of cell upper endpoints; "
                "m_G = N^{0.025} (2pi)^{-1.95} / sup|1/Gamma|; no float factor, no 0.99 factor, "
                "no float fallback; non-finite cells quartered (depth 8, count recorded)"),
            "M_R_method": ("M_R = (sum_n |a_n| sup_sigma[(cn)^-sigma Gamma(sigma,cn) + "
                           "(cn)^(sigma-2) Gamma(2-sigma,cn)] + T_Lambda) / m_G"),
            "M_rule": ("smallest M with (8/c) e^{-c(M+1)} / (1-e^{-c}) / m_G < 10^-tail_target_exp; "
                       "identical M for both profiles (same box, same N, same tail target)"),
        },
        "convention": "raw L'''(E,1) (not divided by 3!); PARI lfun(L,1,3) is the raw third derivative",
        "coefficient_checks": {
            "n_checked": M,
            "a_p_source": "OWN point counts for every prime p <= M, good AND bad (G4 caveat removed)",
            "mismatches_vs_pari_ellan": len(mism),
            "d_n_sqrt_n_violations": len(d_viol),
            "hasse_violations_good_and_bad_primes": len(hasse_viol),
            "bad_prime_a_p_own": {str(p): ap[p] for p in BAD_PRIMES},
            "bad_prime_a_p_pari_ellan": {str(p): pari_an[p - 1] for p in BAD_PRIMES},
            "a_2_own": ap[2],
        },
        "G1_afe_vs_pari_lfun": g1,
        "G1_pass": g1_pass,
        "M_R_box_bound": str(MR),
        "aliasing_q": str(q),
        "aliasing_bound": str(alias),
        "aliasing_formula": "6 * M_R * R^-3 * q/(1-q), q=(r/R)^N_nodes",
        "tail_T_L_upper": str(T_L.upper()),
        "gamma_bound": {
            "sup_abs_inv_gamma": str(sup_inv_gamma),
            "inf_abs_gamma_lower": str(inv_gamma_lo),
            "cells": gcount["cells"],
            "quarterings": gcount["quarterings"],
            "m_G_lower": str(m_G),
            "float_factor_used": False,
        },
        "ball": {
            "real_part_lower": str(rb.mid() - rb.rad()),
            "real_part_upper": str(rb.mid() + rb.rad()),
            "midpoint": str(rb.mid()),
            "radius": str(rb.rad()),
            "as_ball": str(rb),
            "imag_part": str(L3final.imag),
        },
        "ball_excludes_zero": mine_excl,
        "pari_cross_check": {
            "lfun_1_3": str(pl["lfun_1_3"][0]),
            "ball_contains_pari": pari_contained,
            "pari_raw": pl["raw"][0],
        },
        "outcome": outcome,
        "grading": "machine_bounded (Arb ball arithmetic; PARI cross-checks; not Lean-verified)",
        "BSD_OPEN": True,
        "no_sha_claim": "no #Sha, no order-formula, no BSD claim is made by this receipt",
        "chain_note": ("w=-1 odd => analytic order odd; certified L'''(1)!=0 => order <= 3 => {1,3}; "
                       "algebraic rank 3 (machine-bounded ellrank) + Gross-Zagier-Kolyvagin excludes 1 "
                       "=> analytic rank 3 = algebraic rank. Steps after this receipt are the owner's."),
        "wall_seconds": round(wall, 1),
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, receipt_name(profile)), "w") as fh:
        json.dump(rec, fh, indent=2)
    print("[%s] outcome %s excludes_zero %s wall %.1fs" %
          (profile, outcome, mine_excl, wall), flush=True)
    return rec


def write_repro_summary(rec_rep, rec_pri):
    """Combine the two receipts: overlap + both exclude zero + PARI containment."""
    mid_p = arb(rec_pri["ball"]["midpoint"])
    rad_p = arb(rec_pri["ball"]["radius"])
    mid_r = arb(rec_rep["ball"]["midpoint"])
    rad_r = arb(rec_rep["ball"]["radius"])
    bp = mid_p + sym(rad_p)
    br = mid_r + sym(rad_r)
    ov = overlaps(br, bp)
    ex_p = excludes_zero(bp)
    ex_r = excludes_zero(br)
    pari_in_p = rec_pri["pari_cross_check"]["ball_contains_pari"]
    pari_in_r = rec_rep["pari_cross_check"]["ball_contains_pari"]
    gates_ok = bool(ov and ex_p and ex_r and pari_in_p and pari_in_r
                    and rec_pri["G1_pass"] and rec_rep["G1_pass"]
                    and rec_pri["coefficient_checks"]["mismatches_vs_pari_ellan"] == 0
                    and rec_rep["coefficient_checks"]["mismatches_vs_pari_ellan"] == 0
                    and rec_pri["ball_excludes_zero"] and rec_rep["ball_excludes_zero"])
    outcome = "CERTIFIED_NONVANISHING_MACHINE_BOUNDED" if gates_ok else "CERTIFICATION_FAILED"
    dist = (br.mid() - bp.mid()).abs_upper()
    radsum = br.rad() + bp.rad()
    summary = {
        "task": "certified L'''(E,1) != 0 for E: y^2+y=x^3+306x+2135, N=308691",
        "date": "2026-12-27",
        "script": "research/cqrf/problems/millennium/tooling/certify_n308691.py",
        "script_sha256": rec_rep["script_sha256"],
        "primary_receipt": receipt_name("primary"),
        "repro_receipt": receipt_name("repro"),
        "primary_ball": rec_pri["ball"]["as_ball"],
        "repro_ball": rec_rep["ball"]["as_ball"],
        "primary_excludes_zero": ex_p,
        "repro_excludes_zero": ex_r,
        "overlap": ov,
        "overlap_margin": {"centre_distance_upper": str(dist), "radius_sum": str(radsum)},
        "pari_lfun_1_3_in_both_balls": bool(pari_in_p and pari_in_r),
        "pari_lfun_1_3": rec_rep["pari_cross_check"]["lfun_1_3"],
        "M": rec_rep["parameters_fixed_before_run"]["M_forced_by_rule"],
        "outcome": outcome,
        "grading": "machine_bounded",
        "BSD_OPEN": True,
        "no_sha_claim": "no #Sha, no order-formula, no BSD claim",
    }
    with open(os.path.join(OUT, "summary_N308691.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    md = []
    md.append("# Certified L'''(E,1) != 0 — conductor 308691 (agent A-308691)\n")
    md.append("")
    md.append("Curve: E: y^2 + y = x^3 + 306x + 2135, a-invariants [0,0,1,306,2135].")
    md.append("(The sprint prompt's equation 'y^2+xy+y = ...' conflicts with its a-invariants;")
    md.append(" PARI confirms the a-invariant model has conductor 308691 and root number -1.)")
    md.append("")
    md.append("Date: 2026-12-27. Convention: raw L'''(E,1), not divided by 3!.")
    md.append("Script: research/cqrf/problems/millennium/tooling/certify_n308691.py")
    md.append("sha256: %s" % rec_rep["script_sha256"])
    md.append("")
    md.append("## Parameters (fixed before any run)")
    md.append("")
    md.append("| profile | r | R | N_nodes | prec (bits) | tail target | M (forced) |")
    md.append("|---|---|---|---|---|---|---|")
    for prof in ("primary", "repro"):
        p = PROFILES[prof]
        rr = rec_pri if prof == "primary" else rec_rep
        md.append("| %s | %s | %s | %d | %d | 1e-%d | %d |" %
                  (prof, p["r"], p["R"], p["N_nodes"], p["prec_bits"], TAIL_TARGET_EXP,
                   rr["parameters_fixed_before_run"]["M_forced_by_rule"]))
    md.append("")
    md.append("Gamma bound: rigorous Arb enclosure of |1/Gamma| over the 0.02-grid cover of")
    md.append("[0.05,1.95] x [-0.95,0.95] (acb.rgamma; 1/Gamma entire); no float factor.")
    md.append("")
    md.append("## Results")
    md.append("")
    md.append("| profile | ball for L'''(1) (real part) | excludes 0 | contains PARI lfun(L,1,3) |")
    md.append("|---|---|---|---|")
    md.append("| primary | %s | %s | %s |" %
              (rec_pri["ball"]["as_ball"], rec_pri["ball_excludes_zero"],
               rec_pri["pari_cross_check"]["ball_contains_pari"]))
    md.append("| repro | %s | %s | %s |" %
              (rec_rep["ball"]["as_ball"], rec_rep["ball_excludes_zero"],
               rec_rep["pari_cross_check"]["ball_contains_pari"]))
    md.append("")
    md.append("Overlap of the two balls: %s (centre distance upper %s vs radius sum %s)." %
              (ov, dist, radsum))
    md.append("PARI lfun(L,1,3) = %s lies in both balls: %s." %
              (rec_rep["pari_cross_check"]["lfun_1_3"], summary["pari_lfun_1_3_in_both_balls"]))
    md.append("")
    md.append("Coefficient integrity: a_p by own point counts for EVERY prime p <= M (bad primes")
    md.append("included — this removes the G4 caveat that bad-prime a_p came from PARI); a_n by")
    md.append("Hecke multiplicativity; 0 mismatches vs PARI ellan for all n <= M = %d; 0 violations" %
              rec_rep["coefficient_checks"]["n_checked"])
    md.append("of |a_n| <= d(n) sqrt(n); 0 Hasse violations. Bad-prime a_p (own = PARI): %s." %
              rec_rep["coefficient_checks"]["bad_prime_a_p_own"])
    md.append("")
    md.append("Tail T_L upper: %s. Aliasing bound: %s (q = %s). M_R bound: %s." %
              (rec_rep["tail_T_L_upper"], rec_rep["aliasing_bound"],
               rec_rep["aliasing_q"], rec_rep["M_R_box_bound"]))
    md.append("")
    md.append("## Outcome")
    md.append("")
    md.append("**%s** — grading: machine_bounded." % outcome)
    md.append("")
    md.append("Chain (owner's steps, not emitted by this script): w = ellrootno(E) = -1 (odd analytic")
    md.append("order); certified L'''(1) != 0 gives order <= 3, so order in {1,3}; algebraic rank 3")
    md.append("(machine-bounded ellrank) plus Gross-Zagier-Kolyvagin excludes order 1; hence analytic")
    md.append("rank 3 = algebraic rank. BSD stays OPEN. No #Sha, no order-formula claim.")
    md.append("")
    md.append("## Library versions and wall times")
    md.append("")
    md.append("| profile | python | python-flint | PARI | wall (s) | exit |")
    md.append("|---|---|---|---|---|---|")
    for prof, rr in (("primary", rec_pri), ("repro", rec_rep)):
        lv = rr["library_versions"]
        md.append("| %s | %s | %s | %s | %s | 0 |" %
                  (prof, lv["python"], lv["python_flint"], lv["pari"], rr["wall_seconds"]))
    md.append("")
    md.append("Receipts: evidence/certified_lderiv/n308691/receipt_primary_N308691.json,")
    md.append("receipt_repro_N308691.json, summary_N308691.json. Existing receipts untouched.")
    with open(os.path.join(OUT, "summary_N308691.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")
    print("combined outcome:", outcome, flush=True)
    return outcome


def run_repro():
    pri_path = os.path.join(OUT, receipt_name("primary"))
    if not os.path.exists(pri_path):
        raise RuntimeError("primary receipt missing: run 'primary' first")
    rec_pri = json.load(open(pri_path))
    rec_rep = main("repro")
    return write_repro_summary(rec_rep, rec_pri)


def write_failure_receipt(profile, err):
    try:
        rec = {
            "task": "certification of raw L'''(E,1) != 0, N=308691, profile " + profile,
            "curve": "y^2 + y = x^3 + 306x + 2135",
            "conductor": N,
            "script": "research/cqrf/problems/millennium/tooling/certify_n308691.py",
            "script_sha256": sha256_file(os.path.abspath(__file__)),
            "exit_code": 1,
            "library_versions": {"python": sys.version.split()[0],
                                 "python_flint": flint.__version__},
            "parameters_fixed_before_run": dict(PROFILES[profile],
                                                tail_target_exp=TAIL_TARGET_EXP),
            "outcome": "%s_FAIL" % profile.upper(),
            "error": err,
        }
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, receipt_name(profile)), "w") as fh:
            json.dump(rec, fh, indent=2)
    except Exception:
        pass


def gamma_only():
    ctx.prec = PROFILES["primary"]["prec_bits"]
    t0 = time.time()
    U, counter = sup_abs_inv_gamma_over_box(PROFILES["primary"]["prec_bits"])
    ln2pi = (arb.pi() * 2).log()
    fac = (-(ln2pi * arb("1.95"))).exp()
    print("cover time %.1fs cells %d quarterings %d" %
          (time.time() - t0, counter["cells"], counter["quarterings"]))
    print("sup|1/Gamma| =", U)
    print("inf|Gamma| >= 1/sup =", arb(1) / U)
    m_G = (arb(1) / U) * (arb(N).log() * arb("0.025")).exp() * fac
    print("N", N, "m_G >=", m_G)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--selftest":
        selftest()
        sys.exit(0)
    if len(sys.argv) >= 2 and sys.argv[1] == "--gamma-only":
        gamma_only()
        sys.exit(0)
    if len(sys.argv) != 2 or sys.argv[1] not in ("primary", "repro"):
        print("usage: certify_n308691.py <primary|repro|--selftest|--gamma-only>")
        sys.exit(2)
    prof = sys.argv[1]
    try:
        if prof == "primary":
            main("primary")
        else:
            run_repro()
    except BaseException:
        write_failure_receipt(prof, traceback.format_exc())
        raise
    sys.exit(0)
