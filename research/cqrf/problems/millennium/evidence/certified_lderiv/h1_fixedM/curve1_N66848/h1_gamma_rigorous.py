#!/usr/bin/env python3.14
"""H1: G4 Cauchy-contour ball for the raw L'''(E,1), with a RIGOROUS lower bound on |Gamma|.

Copied from certified_lderiv_g4.py (research/cqrf/problems/millennium/tooling). The only change:
the 0.99 float-endpoint factor on the minimum of |Gamma| is replaced by an Arb bound on |1/Gamma|
over each grid cell (1/Gamma is entire, Arb acb.rgamma), so that |Gamma| >= 1/sup|1/Gamma| is
rigorous. Parameters are read from h1_params.json (written before the first run).

Usage:  python3.14 h1_gamma_rigorous.py 1

FIXED-M variant (h1_fixedM): M is taken from h1_params.json ("M": 7394) and is not recomputed.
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
PARAMS_PATH = os.path.join(HERE, "h1_params.json")
with open(PARAMS_PATH) as _fh:
    PARAMS = json.load(_fh)

CURVES = [
    {"idx": 0, "A": -16, "B": 1, "N": 65428, "agent1": "receipt_curve0_N65428.json"},
    {"idx": 1, "A": -13, "B": 4, "N": 66848, "agent1": "receipt_curve1_N66848.json"},
    {"idx": 2, "A": 14, "B": 1, "N": 88024, "agent1": "receipt_curve2_N88024.json"},
    {"idx": 3, "A": 19, "B": 16, "N": 274784, "agent1": "receipt_curve3_N274784.json"},
]

ROOT = "/Users/mac/Desktop/QuranFrontier"
EVID = ROOT + "/research/cqrf/problems/millennium/evidence/certified_lderiv"
OUT = HERE
GP = "/opt/homebrew/bin/gp"
G4_RECEIPT = EVID + "/g4/receipt_curve1_N66848.json"

QUARTER_COUNT = [0]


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
    # rgamma selftest: 1/Gamma(1) = 1, 1/Gamma(2) = 1
    rg = acb(1).rgamma()
    ok4 = bool((rg.real - 1).abs_upper() < arb("1e-60"))
    print("selftest gamma_upper:", ok1, "union:", ok2, "pi:", ok3, "rgamma:", ok4)
    assert ok1 and ok2 and ok3 and ok4
    return True


def contains_point(x, p):
    return bool(p.abs_upper() >= 0) and bool((x.mid() - p).abs_upper() <= x.rad())


_UNIT = arb("[0 +/- 1]")


def sym(y):
    """Interval [-y, y] for a nonnegative arb y (built as y * [0 +/- 1])."""
    return y * _UNIT


def _cell_rgamma_sup(xc, yc, half, depth):
    """Upper bound of |1/Gamma| over the cell (centre xc+i yc, half-width half), as an arb with zero radius.
    1/Gamma is entire, so the Arb enclosure of acb.rgamma over the cell box is a valid enclosure of
    1/Gamma on the whole cell. If the enclosure is not finite, the cell is quartered and retried."""
    v = acb(xc + sym(half), yc + sym(half)).rgamma()
    u = v.abs_upper()
    ub = u.upper()
    if bool(ub.is_finite()) and bool(ub.rad() == 0) and bool(ub > 0):
        return ub
    if depth == 0:
        raise RuntimeError("1/Gamma enclosure not finite at cell centre (%s, %s)" % (xc, yc))
    QUARTER_COUNT[0] += 1
    h2 = half / 2
    best = None
    for dx in (-1, 1):
        for dy in (-1, 1):
            w = _cell_rgamma_sup(xc + h2 * dx, yc + h2 * dy, h2, depth - 1)
            best = w if best is None or bool(w > best) else best
    return best


def sup_rgamma_over_box(h_str):
    """Rigorous upper bound (arb, zero radius) for sup of |1/Gamma| over the box
    [0.05,1.95] x [-0.95,0.95], as the max over an arb cell cover of the per-cell upper bounds."""
    ctx.prec = PARAMS["prec_bits"]
    h = arb(h_str)
    half = h / 2
    K = int(round(1.9 / float(h_str)))
    assert abs(K * float(h_str) - 1.9) < 1e-12, "cell grid does not tile the box exactly"
    best = None
    for i in range(K):
        xc = arb("0.05") + h * i + half
        for j in range(K):
            yc = arb("-0.95") + h * j + half
            w = _cell_rgamma_sup(xc, yc, half, PARAMS["quarter_max_depth"])
            if best is None or bool(w > best):
                best = w
    assert best is not None and bool(best > 0)
    return best, K * K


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
        if spf[p] == p:
            if N % p == 0:
                ap[p] = pari_an[p - 1]
            else:
                ap[p] = a_good(A, B, p)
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


def main(idx):
    t0 = time.time()
    cur = CURVES[idx]
    A, B, N = cur["A"], cur["B"], cur["N"]
    assert A == PARAMS["curve"]["A"] and B == PARAMS["curve"]["B"] and N == PARAMS["curve"]["N"]
    ctx.prec = PARAMS["prec_bits"]
    selftest()

    r = arb(PARAMS["r"])
    R = arb(PARAMS["R"])
    Nn = PARAMS["N_nodes"]
    tail_exp = PARAMS["tail_target_exp"]

    ln2pi = (arb.pi() * 2).log()
    lnN = arb(N).log()
    c = arb.pi() * 2 / arb(N).sqrt()

    def G(z):
        return (z * lnN / 2).exp() * (-(z * ln2pi)).exp() * z.gamma()

    # ---- RIGOROUS |Gamma| lower bound on the box (replaces G4's 0.99 * float minimum) ----
    sup_rg, n_cells = sup_rgamma_over_box(PARAMS["cell_size"])
    quarters_gamma = QUARTER_COUNT[0]
    gam_lo = arb(1) / sup_rg  # |Gamma(z)| >= gam_lo on the box
    m_G = gam_lo * (lnN * arb("0.025")).exp() * (-(ln2pi * arb("1.95"))).exp()
    assert bool(m_G > 0), "no positive lower bound for |G| on the disk"
    print("sup |1/Gamma| upper:", sup_rg.str(20) if hasattr(sup_rg, "str") else str(sup_rg)[:60],
          "cells:", n_cells, "quarterings:", quarters_gamma, flush=True)

    def T_lam(M):
        return arb(8) / c * (-(c * (M + 1))).exp() / (1 - (-c).exp())

    target = arb(10) ** (-tail_exp)
    # FIXED-M variant: M is read from the params file and NOT recomputed from the tail rule.
    M = int(PARAMS["M"])
    T_L = T_lam(M) / m_G
    tail_ok = bool(T_L.upper() < target)
    print("curve", idx, "N", N, "M", M, "(fixed) T_L upper", T_L.upper(), "tail_ok", tail_ok, flush=True)

    pver, cond, eps_pari, pari_an = pari_data(A, B, M)
    assert cond == N, "conductor mismatch with PARI"
    eps = eps_pari
    spf = factor_sieve(M)
    a, ap = build_an(A, B, N, M, pari_an, spf)

    mism = [n for n in range(1, M + 1) if a[n] != pari_an[n - 1]]
    d_viol = []
    for n in range(1, M + 1):
        if abs(a[n]) > divisor_count(n, spf) * math.sqrt(n) + 1e-9:
            d_viol.append(n)
    hasse_viol = [p for p in ap if abs(ap[p]) > 2 * math.sqrt(p) + 1e-9]
    print("coeff mismatches vs PARI:", len(mism), "d(n)sqrt(n) violations:", len(d_viol), "Hasse violations:", len(hasse_viol), flush=True)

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
            G1 = cn.gamma_upper(z)
            P2 = ((z - 2) * lx).exp()
            G2 = cn.gamma_upper(2 - z)
            tot += an * (P1 * G1 + ev * P2 * G2)
        return tot

    Tu = T_lam(M).upper()
    Tsym = sym(Tu)
    Eb = acb(Tsym, Tsym)

    def Lval(z):
        return (Lam(z) + Eb) / G(z)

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

    # ---- overlap with the G4 ball (G4 receipt) and with the agent-1 ball ----
    g4 = json.load(open(G4_RECEIPT))
    g4_ball_s = g4["ball"]["as_ball"]
    g4_mid = re.search(r"\[(\S+) \+/-", g4_ball_s).group(1)
    g4_rad = re.search(r"\+/- (\S+)\]", g4_ball_s).group(1)
    g4_ball = arb(g4_mid) + sym(arb(g4_rad))
    ov_g4 = overlaps(rb, g4_ball)

    rec1 = json.load(open(os.path.join(EVID, cur["agent1"])))
    g3 = rec1["G3"]
    mid1 = re.search(r"\[(\S+) \+/-", g3["L3_ball"]["midpoint"]).group(1)
    mid1_unc = re.search(r"\+/- (\S+)\]", g3["L3_ball"]["midpoint"]).group(1)
    rad1 = re.search(r"\[(\S+) \+/-", g3["L3_ball"]["radius"]).group(1)
    ag1_half = arb(rad1) + arb(mid1_unc)
    ag1_ball = arb(mid1) + sym(ag1_half)
    ov_ag1 = overlaps(rb, ag1_ball)

    mine_excl = excludes_zero(rb)
    ag1_excl = excludes_zero(ag1_ball)
    g4_excl = excludes_zero(g4_ball)

    pv_L3 = pl["lfun_1_3"][0]
    pari_contained = contains(rb, pv_L3)

    if not all(x["ball_contains_pari"] for x in g1) or mism or d_viol or hasse_viol:
        outcome = "REFUTED"
    elif not pari_contained:
        outcome = "REFUTED"
    elif not tail_ok:
        outcome = "H1_FAIL"
    elif not mine_excl:
        outcome = "H1_FAIL"
    elif ov_g4 and mine_excl and g4_excl:
        outcome = "H1_PASS"
    elif not ov_g4:
        outcome = "H1_FAIL_NO_OVERLAP_WITH_G4"
    else:
        outcome = "H1_FAIL"

    wall = time.time() - t0
    cur_str = "y^2 = x^3 - 13x + 4"
    with open(__file__, "rb") as fh:
        script_sha = hashlib.sha256(fh.read()).hexdigest()
    rec = {
        "gate": "H1",
        "variant": "fixedM",
        "curve": cur_str,
        "A": A,
        "B": B,
        "conductor": N,
        "root_number_pari": eps,
        "script": "research/cqrf/problems/millennium/evidence/certified_lderiv/h1_fixedM/curve1_N66848/h1_gamma_rigorous.py",
        "script_sha256": script_sha,
        "params_file": "research/cqrf/problems/millennium/evidence/certified_lderiv/h1_fixedM/curve1_N66848/h1_params.json",
        "M_fixed_from_params": M,
        "tail_check": {"T_L_upper": str(T_L.upper()), "target": "1e-%d" % tail_exp, "passes": tail_ok},
        "params_file_sha256": sha256_file(PARAMS_PATH),
        "exit_code": "PATCHED_AFTER_RUN",
        "library_versions": {
            "python": sys.version.split()[0],
            "python_flint": flint.__version__,
            "pari": pver,
        },
        "parameters_fixed_before_run": dict(PARAMS, T_L_upper=str(T_L.upper()), m_G_lower=str(m_G)),
        "gamma_bound": {
            "method": "Arb acb.rgamma (1/Gamma entire) on each cell of the 95x95 cover of [0.05,1.95]x[-0.95,0.95]; per-cell abs_upper; max = sup|1/Gamma| upper bound; |Gamma| >= 1/sup",
            "sup_one_over_gamma_upper": str(sup_rg),
            "min_abs_gamma_lower": str(gam_lo),
            "cells": n_cells,
            "quarterings": quarters_gamma,
            "m_G_lower": str(m_G),
            "replaces": "G4 0.99 * float minimum of cell lower endpoints",
        },
        "quartering_count_total": QUARTER_COUNT[0],
        "convention": "raw L'''(E,1) (not divided by 3!)",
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
        "tail_passes_1e_minus_72": tail_ok,
        "ball": {
            "real_part_lower": str(rb.mid() - rb.rad()),
            "real_part_upper": str(rb.mid() + rb.rad()),
            "midpoint": str(rb.mid()),
            "radius": str(rb.rad()),
            "as_ball": str(rb),
            "imag_part": str(L3final.imag),
        },
        "ball_excludes_zero": mine_excl,
        "g4_ball_reference": {
            "source": "research/cqrf/problems/millennium/evidence/certified_lderiv/g4/receipt_curve1_N66848.json",
            "as_ball": g4_ball_s,
            "excludes_zero": g4_excl,
        },
        "overlap_with_g4": ov_g4,
        "agent1_ball": {
            "source": "research/cqrf/problems/millennium/evidence/certified_lderiv/" + cur["agent1"],
            "as_ball": str(ag1_ball),
            "excludes_zero": ag1_excl,
        },
        "overlap_with_agent1": ov_ag1,
        "pari_cross_check": {
            "lfun_1_3": str(pl["lfun_1_3"][0]),
            "ball_contains_pari": pari_contained,
            "pari_raw": pl["raw"][0],
        },
        "H1_outcome": outcome,
        "wall_seconds": round(wall, 1),
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "receipt.json"), "w") as fh:
        json.dump(rec, fh, indent=2)
    print("outcome", outcome, "overlap_g4", ov_g4, "overlap_agent1", ov_ag1, "excludes", mine_excl,
          "quarterings", QUARTER_COUNT[0], "wall", round(wall, 1), flush=True)
    return 0 if outcome == "H1_PASS" else 2


if __name__ == "__main__":
    selftest()
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 1))
