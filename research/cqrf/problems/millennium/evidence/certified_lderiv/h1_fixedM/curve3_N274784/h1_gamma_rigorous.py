#!/usr/bin/env python3.14
"""G4 independent reproduction of the certified Cauchy-contour ball for the raw L'''(E,1).

Written independently of certified_lderiv.py (the G1-G3 builder); that module is not imported.
Usage:  python3.14 certified_lderiv_g4.py <curve_index 0..3>
        python3.14 certified_lderiv_g4.py --selftest

Conventions (same as the spec, section 3 G1-G3):
  Lambda(s) = N^{s/2} (2pi)^{-s} Gamma(s) L(s)
  Lambda(s) = sum_n a_n [ (cn)^{-s} Gamma(s,cn) + eps (cn)^{s-2} Gamma(2-s,cn) ],  c = 2pi/sqrt(N)
  L'''(1) = 3! * c_3,  c_3 = (1/2 pi i) oint L(z)/(z-1)^4 dz  over |z-1| = r.
  Trapezoid with N_nodes nodes: c3~ = (1/N_nodes) sum_j L(z_j) r^{-3} e^{-3 i theta_j}.
  Aliasing (general r): |c3~ - c3| <= M_R R^{-3} q/(1-q), q = (r/R)^{N_nodes}, so |L'''-6 c3~| <= 6 M_R R^{-3} q/(1-q).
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

# ---- parameters: fixed here BEFORE any run; copied verbatim into every receipt ----
PARAMS = {
    "r": "0.3",
    "R": "0.95",
    "N_nodes": 260,
    "prec_bits": 288,
    "tail_target_exp": 72,
    "disk_for_M_R_and_G": "closed disk |z-1|<=R; |G| lower bound from |G|=N^{s/2}(2pi)^{-s}|Gamma| with sigma in [1-R,1+R] and a grid cover of Gamma on [0.05,1.95]x[-0.95,0.95] (cell size 0.02, indeterminate cells quartered)",
    "M_R_method": "M_R = (sum_n |a_n| sup_sigma[(cn)^-sigma Gamma(sigma,cn) + (cn)^(sigma-2) Gamma(2-sigma,cn)] + T_Lambda) / m_G",
    "M_rule": "smallest M with (8/c) e^{-c(M+1)} / (1-e^{-c}) / m_G < 10^-tail_target_exp",
}

CURVES = [
    {"idx": 0, "A": -16, "B": 1, "N": 65428, "agent1": "receipt_curve0_N65428.json"},
    {"idx": 1, "A": -13, "B": 4, "N": 66848, "agent1": "receipt_curve1_N66848.json"},
    {"idx": 2, "A": 14, "B": 1, "N": 88024, "agent1": "receipt_curve2_N88024.json"},
    {"idx": 3, "A": 19, "B": 16, "N": 274784, "agent1": "receipt_curve3_N274784.json"},
]

ROOT = "/Users/mac/Desktop/QuranFrontier"
EVID = ROOT + "/research/cqrf/problems/millennium/evidence/certified_lderiv"
OUT_G4 = EVID + "/g4"
OUT = EVID + "/h1_fixedM/curve3_N274784"  # H1 fixed-M output (receipt.json); the G4 ball is read from OUT_G4
PARAMS_FILE = OUT + "/h1_params_fixedM.json"
GP = "/opt/homebrew/bin/gp"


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
    print("selftest gamma_upper:", ok1, "union:", ok2, "pi:", ok3)
    assert ok1 and ok2 and ok3
    return True


def contains_point(x, p):
    return bool(p.abs_upper() >= 0) and bool((x.mid() - p).abs_upper() <= x.rad())


_UNIT = arb("[0 +/- 1]")


def sym(y):
    """Interval [-y, y] for a nonnegative arb y (built as y * [0 +/- 1]; arb.union is not used)."""
    return y * _UNIT


QUARTERINGS = [0]


def _cell_inv_gamma_upper(xc, yc, half, depth):
    """Rigorous Arb enclosure of sup over the cell of |1/Gamma(z)|: |1/Gamma| is entire (1/Gamma has no
    poles; Gamma has no zeros), so Arb's enclosure of (1/Gamma) on the cell ball bounds it from above.
    Returns an arb ball U with U >= |1/Gamma| on the whole cell. If the enclosure is not finite,
    the cell is quartered and each quarter is bounded (quarterings are counted)."""
    inv = acb(1) / acb(xc + sym(half), yc + sym(half)).gamma()
    u = inv.abs_upper()
    if bool(u.is_finite()):
        return u
    if depth == 0:
        raise RuntimeError("1/Gamma enclosure not finite at cell centre (%s, %s)" % (xc, yc))
    QUARTERINGS[0] += 1
    h2 = half / 2
    us = [_cell_inv_gamma_upper(xc + h2 * dx, yc + h2 * dy, h2, depth - 1) for dx in (-1, 1) for dy in (-1, 1)]
    best_mid = us[0].mid()
    rad_sum = arb(0)
    for v in us:
        if bool(v.mid() > best_mid):
            best_mid = v.mid()
        rad_sum = rad_sum + v.rad()
    # upper bound for the four quarter bounds: largest midpoint + sum of radii
    return best_mid + rad_sum


def max_inv_gamma_upper_over_disk_cover(h_str="0.02"):
    """Rigorous upper bound U >= |1/Gamma(z)| over the box [0.05,1.95] x [-0.95,0.95] (which contains the
    closed disk |z-1|<=0.95), by covering the box with grid cells (acb balls). Each cell contributes an
    arb upper bound; U = (largest cell midpoint) + (sum of cell radii) is an upper bound for all of them.
    Then |Gamma(z)| >= 1/U on the box. No 0.99 factor and no float endpoint is used."""
    ctx.prec = PARAMS["prec_bits"]
    h = arb(h_str)
    half = h / 2
    K = int(round(1.9 / float(h_str)))
    best_mid = None
    rad_sum = arb(0)
    for i in range(K):
        xc = arb("0.05") + h * i + half
        for j in range(K):
            yc = arb("-0.95") + h * j + half
            u = _cell_inv_gamma_upper(xc, yc, half, 8)
            if best_mid is None or bool(u.mid() > best_mid):
                best_mid = u.mid()
            rad_sum = rad_sum + u.rad()
    U = best_mid + rad_sum
    assert bool(U > 0) and bool(U.is_finite()), "1/Gamma upper bound not finite/positive"
    return U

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


SMOKE = False


def main(idx):
    t0 = time.time()
    cur = CURVES[idx]
    A, B, N = cur["A"], cur["B"], cur["N"]
    ctx.prec = PARAMS["prec_bits"]
    selftest()

    r = arb(PARAMS["r"])
    R = arb(PARAMS["R"])
    Nn = 4 if SMOKE else PARAMS["N_nodes"]
    tail_exp = PARAMS["tail_target_exp"]

    ln2pi = (arb.pi() * 2).log()
    lnN = arb(N).log()
    c = arb.pi() * 2 / arb(N).sqrt()

    def G(z):  # N^{z/2} (2pi)^{-z} Gamma(z)   (used at points only)
        return (z * lnN / 2).exp() * (-(z * ln2pi)).exp() * z.gamma()

    # |G(z)| = N^{sigma/2} (2pi)^{-sigma} |Gamma(z)| exactly, sigma = Re z.
    # Disk |z-1|<=R lies in sigma in [1-R, 1+R] = [0.05, 1.95]: lower bound from the modulus formula.
    # Lower bound of |Gamma| over the disk: min over a grid of small cells (cells avoid Re z <= 0).
    inv_gam_U = max_inv_gamma_upper_over_disk_cover()
    gam_lo_ball = arb(1) / inv_gam_U   # |Gamma| >= 1/U on the box (rigorous, no 0.99 factor)
    m_G = gam_lo_ball * (lnN * arb("0.025")).exp() * (-(ln2pi * arb("1.95"))).exp()
    assert bool(m_G > 0), "no positive lower bound for |G| on the disk"

    def T_lam(M):
        return arb(8) / c * (-(c * (M + 1))).exp() / (1 - (-c).exp())

    target = arb(10) ** (-tail_exp)
    M = int(json.load(open(PARAMS_FILE))["M"])  # FIXED from params file; not recomputed
    assert M == 15106, M
    T_L = T_lam(M) / m_G
    tail_ok = bool((T_L.upper() < target))
    print("curve", idx, "N", N, "M", M, "T_L upper", T_L.upper(), flush=True)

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
    # |Lambda_M(z)| <= sum_n |a_n| [ sup_sigma (cn)^{-sigma} Gamma(sigma,cn) + sup_sigma (cn)^{sigma-2} Gamma(2-sigma,cn) ],
    # sup over sigma in [1-R, 1+R] (real interval), using |Gamma(z,x)| <= Gamma(Re z, x) for x>0.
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

    # ---- overlap with agent-1 ball ----
    rec1 = json.load(open(os.path.join(EVID, cur["agent1"])))
    g3 = rec1["G3"]
    mid1 = re.search(r"\[(\S+) \+/-", g3["L3_ball"]["midpoint"]).group(1)
    mid1_unc = re.search(r"\+/- (\S+)\]", g3["L3_ball"]["midpoint"]).group(1)
    rad1 = re.search(r"\[(\S+) \+/-", g3["L3_ball"]["radius"]).group(1)
    # agent-1 enclosure: midpoint +/- (stated radius + stated midpoint uncertainty)
    ag1_half = arb(rad1) + arb(mid1_unc)
    ag1_ball = arb(mid1) + sym(ag1_half)
    ag1_lo_str = str(ag1_ball.mid() - ag1_ball.rad())
    ag1_hi_str = str(ag1_ball.mid() + ag1_ball.rad())

    ov = overlaps(rb, ag1_ball)
    mine_excl = excludes_zero(rb)
    ag1_excl = excludes_zero(ag1_ball)

    # ---- overlap with the G4 ball (pass criterion of H1) ----
    g4_rec = json.load(open(os.path.join(OUT_G4, "receipt_curve3_N274784.json")))
    g4_ball = arb(g4_rec["ball"]["as_ball"])
    ov_g4 = overlaps(rb, g4_ball)
    g4_excl = excludes_zero(g4_ball)

    pv_L3 = pl["lfun_1_3"][0]
    pari_contained = contains(rb, pv_L3)

    # ---- outcome (H1_PASS only if ball excludes zero and overlaps G4; no tuning) ----
    if not all(x["ball_contains_pari"] for x in g1) or mism or d_viol or hasse_viol or not pari_contained:
        outcome = "H1_FAIL"
        reason = "coefficient/AFE/PARI check failed"
    elif not tail_ok:
        outcome = "H1_FAIL"
        reason = "tail bound T_L(M=15106)/m_G = %s is not below 1e-72 (M fixed, not raised)" % str(T_L.upper())
    elif mine_excl and ov_g4:
        outcome = "H1_PASS"
        reason = "ball excludes zero and overlaps G4 ball"
    elif not mine_excl:
        outcome = "H1_FAIL"
        reason = "ball contains zero (precision or bound too weak)"
    else:
        outcome = "H1_FAIL"
        reason = "ball excludes zero but does not overlap G4 ball"

    wall = time.time() - t0

    cur_str = "y^2 = x^3 %s %dx %s %d" % ("+" if A >= 0 else "-", abs(A), "+" if B >= 0 else "-", abs(B))
    rec = {
        "gate": "H1",
        "h1_reason": reason,
        "g4_ball_as_ball": str(g4_ball),
        "overlap_with_g4_ball": ov_g4,
        "g4_ball_excludes_zero": g4_excl,
        "gamma_bound_method": "rigorous Arb: 1/Gamma(acb cell ball).abs_upper() over each 0.02 cell of [0.05,1.95]x[-0.95,0.95]; U = max cell midpoint + sum of cell radii; |Gamma| >= 1/U; no 0.99 factor",
        "inv_gamma_upper_U": str(inv_gam_U),
        "gamma_lower_bound_on_box": str(gam_lo_ball),
        "quartering_count": QUARTERINGS[0],
        "cell_size": "0.02",
        "cells_K_per_axis": int(round(1.9 / 0.02)),
        "curve": cur_str,
        "A": A,
        "B": B,
        "conductor": N,
        "root_number_pari": eps,
        "script": "research/cqrf/problems/millennium/evidence/certified_lderiv/h1_fixedM/curve3_N274784/h1_gamma_rigorous.py",
        "params_file": "research/cqrf/problems/millennium/evidence/certified_lderiv/h1_fixedM/curve3_N274784/h1_params_fixedM.json",
        "params_file_sha256": sha256_file(PARAMS_FILE),
        "tail_ok_below_1e_minus_72": tail_ok,
        "tail_target": "1e-72",
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "exit_code": "PATCHED_AFTER_RUN",
        "library_versions": {
            "python": sys.version.split()[0],
            "python_flint": flint.__version__,
            "pari": pver,
        },
        "parameters_fixed_before_run": dict(PARAMS, M=M, T_L_upper=str(T_L.upper()), m_G_lower=str(m_G)),
        "overlap_with_g4": ov_g4,
        "excludes_zero": mine_excl,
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
        "agent1_ball": {
            "source": "research/cqrf/problems/millennium/evidence/certified_lderiv/" + cur["agent1"],
            "midpoint": mid1,
            "midpoint_uncertainty": mid1_unc,
            "radius": rad1,
            "lower_endpoint": ag1_lo_str,
            "upper_endpoint": ag1_hi_str,
            "agent1_ball_excludes_zero": ag1_excl,
        },
        "overlap_with_agent1": ov,
        "pari_cross_check": {
            "lfun_1_3": str(pl["lfun_1_3"][0]),
            "ball_contains_pari": pari_contained,
            "pari_raw": pl["raw"][0],
        },
        "outcome": outcome,
        "CERTIFIED_NONVANISHING": "not emitted by G4; the owner decides after reading both receipts",
        "wall_seconds": round(wall, 1),
    }
    if SMOKE:
        print("SMOKE RUN: receipt not written", flush=True)
        return 0
    os.makedirs(OUT, exist_ok=True)
    fname = "receipt.json"
    with open(os.path.join(OUT, fname), "w") as fh:
        json.dump(rec, fh, indent=2)
    print("outcome", outcome, "overlap_g4", ov_g4, "excludes", mine_excl, "quarterings", QUARTERINGS[0], "wall", round(wall, 1), flush=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        selftest()
        sys.exit(0)
    SMOKE = len(sys.argv) > 2 and sys.argv[2] == "--smoke"
    sys.exit(main(int(sys.argv[1])))
