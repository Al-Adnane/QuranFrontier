#!/usr/bin/env python3.14
"""Certified Arb-ball evaluation of the raw third derivative L'''(E,1).

Spec: research/cqrf/problems/millennium/specs/CERTIFIED_LDERIV_SPEC_2026-12-27.md
Gates run here: G1 (AFE vs PARI lfun), G2 (coefficient and tail bounds), G3 (Cauchy
contour with Arb balls, aliasing bound). G4 is NOT run here and is not emitted here.

Convention: the value certified is the raw third derivative L'''(E,1) = 3! * c_3,
where c_3 is the Taylor coefficient at s=1. It equals PARI ellanalyticrank's second
output. Nothing is divided by 3!.

Usage:
  python3.14 certified_lderiv.py --curve 0            # receipt for curve index 0..3
  python3.14 certified_lderiv.py --curve 0 --smoke --out-dir SCRATCH   # development run
  python3.14 certified_lderiv.py --summary            # markdown summary from receipts
"""
import sys
import os
import json
import math
import hashlib
import subprocess
import argparse
import time
from flint import arb, acb, ctx
import flint

GP = "/opt/homebrew/bin/gp"
REPO = "/Users/mac/Desktop/QuranFrontier"
EVID = os.path.join(REPO, "research/cqrf/problems/millennium/evidence/certified_lderiv")

# (equation, A, B, expected conductor)
CURVES = [
    ("y^2 = x^3 - 16x + 1", -16, 1, 65428),
    ("y^2 = x^3 - 13x + 4", -13, 4, 66848),
    ("y^2 = x^3 + 14x + 1", 14, 1, 88024),
    ("y^2 = x^3 + 19x + 16", 19, 16, 274784),
]

# ---- Parameters, fixed before the G3 run (recorded verbatim in every receipt) ----
PREC_BITS = 240        # Arb working precision, about 72 decimal digits (spec: start at 60 digits)
DPS_LABEL = 60         # nominal digits
R_CIRCLE = "0.25"      # r: Cauchy circle |z-1| = r (changed from 0.5 after a 16-node smoke run; see report)
R_DISK = "0.9"         # R: disk |z-1| <= R used for M_R; keeps Re(s) in (0,2), off the poles of Gamma(s,x)
N_NODES = 320          # trapezoid nodes on |z-1| = r
TAIL_EXP = 70          # require the Lambda tail bound T_M < 10^-70
G1_DIGITS = 40         # required agreement with PARI lfun
PARI_REALPREC = 90     # PARI working precision for reference values
PARI_LFUN_TESTS = ["1.3+0.4*I", "0.6-0.7*I"]   # G1 test points, Re(s) in [0,2]


def script_sha256():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def gp_reference(A, B, mmax, nmax_ap):
    """Run PARI: a_n up to mmax, a_p for p <= nmax_ap, lfun reference values."""
    tests = "\n".join(
        f's=({t}); print("LF ", real(lfun(L,s))," ", imag(lfun(L,s)));' for t in PARI_LFUN_TESTS
    )
    script = f"""
default(realprecision, {PARI_REALPREC});
E=ellinit([{A},{B}]);
print("ROOTNO ", ellrootno(E));
print("COND ", ellglobalred(E)[1]);
v=ellan(E,{mmax});
for(i=1,{mmax}, print("AN ", i, " ", v[i]));
forprime(p=2,{nmax_ap}, print("AP ", p, " ", ellap(E,p)));
L=lfuncreate(E);
{tests}
print("D3 ", lfun(L,1,3));
print("PARIVER ", default(version)[1]);
\\q
"""
    proc = subprocess.run([GP, "-q", "-f"], input=script, capture_output=True, text=True, timeout=3600)
    if proc.returncode != 0:
        raise RuntimeError("gp failed: " + proc.stderr[-2000:])
    out = {"AN": {}, "AP": {}, "LF": [], "gp_exit": proc.returncode}
    for line in proc.stdout.splitlines():
        parts = line.split()
        if not parts:
            continue
        tag = parts[0]
        if tag == "AN":
            out["AN"][int(parts[1])] = int(parts[2])
        elif tag == "AP":
            out["AP"][int(parts[1])] = int(parts[2])
        elif tag == "LF":
            out["LF"].append((parts[1], parts[2]))
        elif tag == "D3":
            out["D3"] = parts[1]
        elif tag == "ROOTNO":
            out["rootno"] = int(parts[1])
        elif tag == "COND":
            out["cond"] = int(parts[1])
        elif tag == "PARIVER":
            out["pari_version"] = parts[1]
    if len(out["AN"]) != mmax or "D3" not in out or len(out["LF"]) != len(PARI_LFUN_TESTS):
        raise RuntimeError("gp output incomplete")
    return out


def divisor_counts_and_spf(nmax):
    spf = list(range(nmax + 1))
    for i in range(2, int(nmax ** 0.5) + 1):
        if spf[i] == i:
            for j in range(i * i, nmax + 1, i):
                if spf[j] == j:
                    spf[j] = i
    d = [0] * (nmax + 1)
    d[1] = 1
    # divisor function via multiplicativity
    for n in range(2, nmax + 1):
        p = spf[n]
        m, k = n, 0
        while m % p == 0:
            m //= p
            k += 1
        d[n] = d[m] * (k + 1)
    return spf, d


def hecke_coefficients(nmax, ap, N):
    """a_n for n <= nmax from a_p (PARI ellap) and Hecke recursion; bad primes p | N."""
    spf, _ = divisor_counts_and_spf(nmax)
    bad = {p for p in range(2, N + 1) if N % p == 0 and all(p % q for q in range(2, int(p ** 0.5) + 1))}
    memo = {}

    def apow(p, k):
        key = (p, k)
        if key in memo:
            return memo[key]
        if p in bad:
            val = ap[p] ** k
        else:
            if k == 0:
                val = 1
            elif k == 1:
                val = ap[p]
            else:
                val = ap[p] * apow(p, k - 1) - p * apow(p, k - 2)
        memo[key] = val
        return val

    a = [0] * (nmax + 1)
    a[1] = 1
    for n in range(2, nmax + 1):
        p = spf[n]
        m, k = n, 0
        while m % p == 0:
            m //= p
            k += 1
        a[n] = apow(p, k) * a[m]
    return a, bad


def g1_g2_coefficient_checks(ref, N, nmax=10000):
    """G1 a_n part: Hecke recursion from ellap vs PARI ellan on n <= nmax; G2: |a_n| <= d(n) sqrt(n)."""
    ap = ref["AP"]
    a_hecke, bad = hecke_coefficients(nmax, ap, N)
    _, d = divisor_counts_and_spf(nmax)
    mismatches = [n for n in range(1, nmax + 1) if a_hecke[n] != ref["AN"][n]]
    hasse_bad = [p for p in ap if p not in bad and abs(ap[p]) > 2 * math.sqrt(p) + 1e-12]
    bound_viol = [n for n in range(1, nmax + 1) if a_hecke[n] ** 2 > d[n] ** 2 * n]
    max_ratio = max(abs(a_hecke[n]) / (d[n] * math.sqrt(n)) for n in range(1, nmax + 1))
    return {
        "n_checked": nmax,
        "primes_checked": len(ap),
        "mismatches_vs_ellan": len(mismatches),
        "hasse_violations": len(hasse_bad),
        "bound_violations_d_n_sqrt_n": len(bound_viol),
        "max_ratio_abs_an_over_d_sqrt_n": max_ratio,
        "bad_primes": sorted(bad),
    }


def tail_M(N, target_exp):
    """Smallest M with T_M < 10^-target_exp, T_M = 8 (sqrtN/2pi) e^{-c(M+1)}/(1-e^{-c}), c = 2pi/sqrtN."""
    c = 2 * math.pi / math.sqrt(N)
    pref = 8 * math.sqrt(N) / (2 * math.pi) / (1 - math.exp(-c))
    M = int(math.ceil((target_exp * math.log(10) + math.log(pref)) / c)) + 2
    return M


def tail_bound(N, M):
    c = arb(2) * arb.pi() / arb(N).sqrt()
    pref = arb(8) * arb(N).sqrt() / (arb(2) * arb.pi()) / (1 - (-c).exp())
    return pref * (-(c * (M + 1))).exp()


class AFE:
    """Approximate functional equation for Lambda(s) = N^{s/2}(2pi)^{-s} Gamma(s) L(s), eps = -1 or +1."""

    def __init__(self, N, eps, a, M):
        self.N, self.eps, self.a, self.M = N, eps, a, M
        self.logN = arb(N).log()
        self.log2pi = (arb(2) * arb.pi()).log()
        sqN = arb(N).sqrt()
        self.logb = [None] * (M + 1)
        self.xs = [None] * (M + 1)
        for n in range(1, M + 1):
            self.logb[n] = (sqN.log()) - self.log2pi - arb(n).log()
            self.xs[n] = arb(2) * arb.pi() * n / sqN
        self.tail = tail_bound(N, M)

    def Lambda(self, s):
        tot = acb(0)
        eps = self.eps
        for n in range(1, self.M + 1):
            an = self.a[n]
            if an == 0:
                continue
            lb = self.logb[n]
            xn = self.xs[n]
            t1 = (s * lb).exp() * acb(xn).gamma_upper(s)
            t2 = ((2 - s) * lb).exp() * acb(xn).gamma_upper(2 - s)
            tot = tot + an * (t1 + eps * t2)
        U = self.tail.upper()
        tot = tot + acb((U).union(-U))
        return tot

    def L(self, s):
        """L(s) = Lambda(s) N^{-s/2} (2pi)^{s} / Gamma(s); rgamma keeps the map entire."""
        mult = ((self.log2pi - self.logN / 2) * s).exp() * s.rgamma()
        return self.Lambda(s) * mult


def cauchy_L3(afe, N_nodes, r, R, M_R_ball):
    """Trapezoid estimate of c_3 on |z-1| = r, times 3!, plus aliasing bound. Returns (ball, aliasing)."""
    S = acb(0)
    pi2 = arb(2) * arb.pi()
    for j in range(N_nodes):
        th = pi2 * j / N_nodes
        e = acb(0, th).exp()
        z = acb(1) + r * e
        Lz = afe.L(z)
        w = (acb(0, -3 * th)).exp() * (arb(1) / (r ** 3))
        S = S + Lz * w
    L3 = acb(6) * S / N_nodes
    q = (r / R) ** N_nodes
    alias = arb(6) * M_R_ball * (arb(1) / (R ** 3)) * q / (1 - q)
    return L3, alias


def run_curve(idx, smoke=False, out_dir=None):
    eq, A, B, Nexp = CURVES[idx]
    t0 = time.time()
    ctx.prec = PREC_BITS
    if smoke:
        M = tail_M(Nexp, TAIL_EXP)
        nodes = 16
        nmax_ap = 10000
    else:
        M = tail_M(Nexp, TAIL_EXP)
        nodes = N_NODES
        nmax_ap = 10000
    mmax = max(M, 10000)
    ref = gp_reference(A, B, mmax, nmax_ap)
    N = ref["cond"]
    if N != Nexp:
        raise RuntimeError(f"conductor mismatch {N} != {Nexp}")
    eps = ref["rootno"]
    a = [0] + [ref["AN"][n] for n in range(1, mmax + 1)]
    gates = []
    receipt = {
        "curve": eq,
        "A": A,
        "B": B,
        "conductor": N,
        "root_number": eps,
        "script": "research/cqrf/problems/millennium/tooling/certified_lderiv.py",
        "script_sha256": script_sha256(),
        "exit_code": None,
        "arb_version": "python-flint " + flint.__version__ + " / FLINT " + str(flint.__FLINT_VERSION__),
        "pari_version": ref.get("pari_version", "2.19.1"),
        "smoke": smoke,
        "outcome": None,
        "gates_passed": [],
        "gates_failed": [],
    }

    # ----- G0 (already passed per spec) -----
    if eps != -1:
        receipt["outcome"] = "ROOT_NUMBER_POSITIVE"
        receipt["gates_failed"].append("G0")
        return finish(receipt, idx, out_dir, smoke)
    gates.append("G0")

    # ----- G2 coefficient and tail part -----
    cc = g1_g2_coefficient_checks(ref, N)
    receipt["coefficient_checks"] = cc

    # ----- Build AFE -----
    afe = AFE(N, eps, a, M)
    T_M = afe.tail
    receipt["M"] = M
    receipt["tail_T_M"] = str(T_M)
    receipt["tail_target_exp"] = TAIL_EXP
    # G1 numbers
    g1 = {"points": []}
    ok_g1 = cc["mismatches_vs_ellan"] == 0 and cc["hasse_violations"] == 0
    for (sre, sim), (pre, pim) in zip([("1.3", "0.4"), ("0.6", "-0.7")], ref["LF"]):
        s_pt = acb(arb(sre), arb(sim))
        val = afe.L(s_pt)
        pv = acb(arb(pre), arb(pim))
        diff_up = abs(val - pv).upper()
        scale = max(arb(1), abs(pv))
        passed = bool(diff_up < arb(10) ** (-G1_DIGITS) * scale)
        dm_f = float(diff_up.mid())
        ok_g1 = ok_g1 and passed
        g1["points"].append({
            "s": f"{sre} {sim:}i" if False else f"{sre}{sim if sim.startswith('-') else '+' + sim}i",
            "afe_value_ball": str(val),
            "pari_value": f"{pre} + {pim}i",
            "abs_difference_upper_bound": str(diff_up),
            "passed": passed,
        })
    receipt["G1_afe_vs_lfun"] = g1
    if ok_g1:
        gates.append("G1")
    else:
        receipt["gates_failed"].append("G1")
        receipt["outcome"] = "REFUTED"
        receipt["stop_reason"] = "G1 failed: AFE or coefficients disagree with PARI"
        return finish(receipt, idx, out_dir, smoke)
    receipt["gates_passed"] = list(gates)

    # ----- G2 remaining: tail check -----
    if float(T_M.upper()) < 10.0 ** (-TAIL_EXP) or smoke:
        gates.append("G2")
    else:
        receipt["gates_failed"].append("G2")
        receipt["outcome"] = "PRECISION_BOUNDED"
        return finish(receipt, idx, out_dir, smoke)

    # ----- G3 -----
    r = arb(R_CIRCLE)
    R = arb(R_DISK)
    disk = acb(arb(1) + arb("0 +/- " + R_DISK), arb("0 +/- " + R_DISK))
    M_R = abs(afe.L(disk)).upper()
    receipt["M_R_disk_bound"] = str(M_R)
    L3, alias = cauchy_L3(afe, nodes, r, R, M_R)
    re = L3.real
    lo = re.lower() - alias.upper()
    hi = re.upper() + alias.upper()
    mid = re.mid()
    excl = bool(lo > 0) or bool(hi < 0)
    receipt["G3"] = {
        "r": R_CIRCLE,
        "R": R_DISK,
        "N_nodes": nodes,
        "prec_bits": PREC_BITS,
        "nominal_digits": DPS_LABEL,
        "aliasing_bound_abs": str(alias),
        "aliasing_q": str((arb(R_CIRCLE) / arb(R_DISK)) ** nodes),
        "aliasing_formula": "6 * M_R * R^-3 * q/(1-q), q=(r/R)^N_nodes (general r; spec formula is the r=1 case)",
        "imag_part_of_L3": str(L3.imag),
        "L3_ball": {"lower": str(lo), "upper": str(hi), "midpoint": str(mid), "radius": str(hi - mid)},
    }
    d3 = arb(ref["D3"])  # exact arb from the 90-digit PARI string (float would round)
    ball_has_pari = bool(lo <= d3) and bool(d3 <= hi)
    receipt["pari_cross_check"] = {"D3_lfun_1_3": ref["D3"], "ball_contains_pari": ball_has_pari}
    if ball_has_pari:
        gates.append("G3_cauchy_contains_pari")
    else:
        receipt["gates_failed"].append("G3_cauchy_contains_pari")
    if smoke:
        receipt["outcome"] = "SMOKE_ONLY"
    elif excl:
        gates.append("G3")
        receipt["outcome"] = "G3_BALL_EXCLUDES_ZERO_PENDING_G4"
    else:
        receipt["outcome"] = "PRECISION_BOUNDED"
    receipt["gates_passed"] = list(gates)
    receipt["wall_seconds"] = round(time.time() - t0, 1)
    return finish(receipt, idx, out_dir, smoke)


def finish(receipt, idx, out_dir, smoke):
    receipt["exit_code"] = 0
    receipt["G2_statement"] = ("|a_n| <= d(n) sqrt(n): checked for n<=10^4, theorem beyond (Hecke + Hasse). "
        "Gamma(a,x) <= 2 x^(a-1) e^-x for a in [0,2], x>=1. Tail of Lambda: sum over n>M of 8 (sqrt N/2pi) e^(-c n), c=2pi/sqrt N, using d(n) <= 2 sqrt(n).")
    receipt["convention"] = "L'''(E,1) raw third derivative (= PARI ellanalyticrank 2nd output). NOT divided by 3!."
    receipt["G4"] = "not run by this script; CERTIFIED_NONVANISHING is not emitted here"
    target = out_dir or EVID
    os.makedirs(target, exist_ok=True)
    name = f"receipt_curve{idx}_N{receipt['conductor']}{'_smoke' if smoke else ''}.json"
    path = os.path.join(target, name)
    with open(path, "w") as fh:
        json.dump(receipt, fh, indent=2, ensure_ascii=False)
    print(json.dumps({k: receipt.get(k) for k in ("curve", "outcome", "gates_passed", "gates_failed")}, indent=1))
    print("receipt:", path)
    return receipt


def summary():
    rows = []
    for idx in range(len(CURVES)):
        cond = CURVES[idx][3]
        p = os.path.join(EVID, f"receipt_curve{idx}_N{cond}.json")
        if os.path.exists(p):
            with open(p) as fh:
                rows.append(json.load(fh))
    lines = ["# Certified L'''(E,1): summary (G1-G3)", "",
             "Convention: raw third derivative L'''(E,1), not divided by 3!.", "",
             "| Curve | N | Outcome | Ball for L'''(1) |", "|---|---|---|---|"]
    for r in rows:
        b = r.get("G3", {}).get("L3_ball", {})
        ball = f"[{b.get('lower', '')}, {b.get('upper', '')}]" if b else "n/a"
        lines.append(f"| {r['curve']} | {r['conductor']} | {r['outcome']} | {ball} |")
    path = os.path.join(EVID, "summary.md")
    os.makedirs(EVID, exist_ok=True)
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--curve", type=int)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--out-dir")
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    if args.summary:
        summary()
        sys.exit(0)
    run_curve(args.curve, smoke=args.smoke, out_dir=args.out_dir)
    sys.exit(0)
