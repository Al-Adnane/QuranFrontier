#!/usr/bin/env python3
"""Cassels-Fisher torsor equations, Jacobian identification and local solubility points
for the five phi-hat-side rank-2 controls.

For each class representative m (from out/phi_hat_selmer.jsonl) the plane cubic is
    m X^3 + Y^3 + (a3/m) Z^3 - a1 X Y Z = 0          (u = (m, 1, a3/m))
(the exact family validated in r2_rank2_seven_torsors_2026-12-27).

Checks per torsor (all exact, all logged):
  * Aronhold invariants of the cubic (cubic_invariants.py, validated in
    sha3_torsor_r2_124_239_2026-12-27) -> c4, c6, j of the cubic;
  * Sage: j of E' = E/<T> (isogeny with rational kernel), j of the trivial cubic
    (1,1,a3) with flex (1:-1:0); cubic j must equal E' j;
  * discriminant of the cubic, factored in gp; every prime of disc is searched for an
    explicit smooth F_p point (x-scan at z=1..25 in gp), and every reported point is
    re-verified here in Python against F and grad F (independent re-evaluation);
  * disc primes outside S are flagged (expected: none; then Hasse-Weil + Hensel covers
    every prime outside S, as in the seven-torsor record);
  * real place: a real root of F(0,1,t) (odd-degree real cubic always has one).

Additive, machine-bounded; BSD remains OPEN; no Sha finiteness / #Sha claims.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
LOGS = HERE.parent / "logs"
ROOT = Path("/Users/mac/Desktop/QuranFrontier")
CODE124 = (ROOT / "research/cqrf/problems/millennium/evidence/"
           "sha3_torsor_r2_124_239_2026-12-27/code")
sys.path.insert(0, str(CODE124))
from cubic_invariants import c4c6, disc  # noqa: E402
from localsol import search as p_adic_search  # noqa: E402
from localsol import ev as ls_ev  # noqa: E402
from localsol import val as ls_val  # noqa: E402

GP = "/opt/homebrew/bin/gp"
SAGE = ("/Users/mac/Applications/SageMath-10-9.app/Contents/Frameworks/"
        "Sage.framework/Versions/10.9/local/bin/sage")
LABELS = ["r2_20_910", "r2_50_780", "r2_25_1740", "r2_52_1980", "r2_24_1365"]

MONS = [(3, 0, 0), (2, 1, 0), (2, 0, 1), (1, 2, 0), (1, 1, 1), (1, 0, 2),
        (0, 3, 0), (0, 2, 1), (0, 1, 2), (0, 0, 3)]


def gp(script: str, timeout: int = 300) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script + "\nquit;\n")
        fn = f.name
    r = subprocess.run([GP, "-q", "-s", "1000000000", fn], capture_output=True,
                       text=True, timeout=timeout)
    if r.returncode or "***" in r.stderr:
        raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    return [ln for ln in r.stdout.splitlines() if ln.strip()]


def sage(script: str, timeout: int = 900) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".sage", delete=False) as f:
        f.write(script)
        fn = f.name
    r = subprocess.run([SAGE, fn], capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:] or r.stdout[-2000:])
    return r.stdout


def torsor_dict(a1: int, a3: int, m: int) -> dict:
    d = {}

    def add(e, c):
        d[tuple(e)] = d.get(tuple(e), F(0)) + F(c)

    add((3, 0, 0), m)
    add((0, 3, 0), 1)
    add((0, 0, 3), F(a3, m))
    add((1, 1, 1), -a1)
    return {k: v for k, v in d.items() if v}


def eval_F(fd: dict, P) -> int:
    return sum(int(c) * P[0] ** e[0] * P[1] ** e[1] * P[2] ** e[2]
               for e, c in fd.items())


def grad_F(fd: dict, P) -> tuple:
    g = []
    for i in range(3):
        s = 0
        for e, c in fd.items():
            if e[i] == 0:
                continue
            t = int(c) * e[i]
            for mm in range(3):
                ee = e[mm] - (1 if mm == i else 0)
                if ee:
                    t *= P[mm] ** ee
            s += t
        g.append(s)
    return tuple(g)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    sel = json.loads((OUT / "phi_hat_selmer.jsonl").read_text())
    recs = {r["label"]: r for r in sel["records"]}
    assert [r["label"] for r in sel["records"]] == LABELS

    tasks = []
    for lab in LABELS:
        r = recs[lab]
        a1, a3 = r["model"][0], r["model"][2]
        for rep in r["representatives"]:
            m = rep["x_numerator"]
            assert a3 % m == 0, (lab, m, a3)
            fd = torsor_dict(a1, a3, m)
            assert fd[(3, 0, 0)] == m and fd[(0, 3, 0)] == 1
            assert fd[(0, 0, 3)] == F(a3, m) and fd[(1, 1, 1)] == -a1
            c4, c6 = c4c6(fd)
            D = disc(fd)
            assert D.denominator == 1, (lab, m, D)
            assert c4.denominator == 1 and c6.denominator == 1, (lab, m, c4, c6)
            tasks.append({"label": lab, "m": m, "a1": a1, "a3": a3, "fd": fd,
                          "c4": c4, "c6": c6, "disc": int(D)})

    # ---- stage A (gp): factor all discriminants -----------------------------
    alines = ['print("GPVER\\t", version());']
    for t in tasks:
        alines.append(f'print("DISC\\t{t["label"]}\\t{t["m"]}\\t", factor(abs({t["disc"]}))[,1]~);')
    out_a = gp("\n".join(alines))
    (LOGS / "phi_hat_torsors_stageA_disc.log").write_text("\n".join(out_a) + "\n")
    disc_primes = {}
    for ln in out_a:
        if ln.startswith("DISC\t"):
            _, lab, m, vec = ln.split("\t", 3)
            primes = [int(x) for x in vec.strip("[]~").replace(" ", "").split(",") if x]
            disc_primes[(lab, int(m))] = primes
    assert len(disc_primes) == len(tasks), (len(disc_primes), len(tasks))

    # ---- stage B (gp): explicit smooth F_p points at S u disc primes --------
    glines = ["findpt(u,a,p)={",
              " my(found=0);",
              " for(z=0,min(p-1,25),",
              "  for(x=0,p-1,",
              "   if(!found,",
              "    my(r=polrootsmod(y^3 - Mod(a*x*z,p)*y + Mod(u[1]*x^3+u[3]*z^3,p), p));",
              "    for(i=1,#r, my(P=[x,lift(r[i]),z]);",
              "     my(g=[(3*u[1]*P[1]^2-a*P[2]*P[3])%p,(3*P[2]^2-a*P[1]*P[3])%p,(3*u[3]*P[3]^2-a*P[1]*P[2])%p]);",
              "     if(g[1]||g[2]||g[3], found=P; break));",
              "    if(found, break));",
              "   if(found, break));",
              "  if(found, break));",
              " found;}"]
    pts_at = {}
    for t in tasks:
        lab, m, a1, a3 = t["label"], t["m"], t["a1"], t["a3"]
        primes = sorted(set(recs[lab]["S"]) | set(disc_primes[(lab, m)]))
        pts_at[(lab, m)] = primes
        u = [m, 1, a3 // m]
        for p in primes:
            glines.append(f'print("PT\\t{lab}\\t{m}\\t{p}\\t", findpt({u},{a1},{p}));')
    out_b = gp("\n".join(glines))
    (LOGS / "phi_hat_torsors_stageB_points.log").write_text("\n".join(out_b) + "\n")
    found = {}
    for ln in out_b:
        if ln.startswith("PT\t"):
            _, lab, m, p, vec = ln.split("\t", 4)
            found[(lab, int(m), int(p))] = vec.strip()

    # ---- stage C (Sage): E' and trivial-cubic Jacobians ---------------------
    models = ",".join(f"('{t['label']}',{t['a1']},{t['a3']})" for t in tasks)
    sage_script = f"""
models=[{models}]
R.<X,Y,Z>=QQ[]
for lab,a1,a3 in models:
    E=EllipticCurve([a1,0,a3,0,0])
    isos=[f for f in E.isogenies_prime_degree(3) if f.kernel_polynomial().degree()==1]
    assert len(isos)==1, (lab, len(isos))
    Ep=isos[0].codomain()
    C=EllipticCurve_from_cubic(X^3+Y^3+a3*Z^3-a1*X*Y*Z,(1,-1,0))
    print("JAC\\t%s\\t%s\\t%s\\t%s\\t%s\\t%s\\t%s\\t%s" % (lab, Ep.j_invariant(),
        C.codomain().j_invariant(), C.codomain().j_invariant()==Ep.j_invariant(),
        E.j_invariant(), C.codomain().j_invariant()==E.j_invariant(),
        Ep.c4(), Ep.c6()))
"""
    out_c = sage(sage_script)
    (LOGS / "phi_hat_torsors_stageC_jacobian.log").write_text(out_c)
    jac = {}
    for ln in out_c.splitlines():
        if ln.startswith("JAC\t"):
            parts = ln.split("\t")
            jac[parts[1]] = {"ep_j": parts[2], "trivial_j": parts[3],
                             "trivial_equals_ep": parts[4] == "True",
                             "e_j": parts[5], "trivial_equals_e": parts[6] == "True",
                             "ep_c4": parts[7], "ep_c6": parts[8]}
    assert set(jac) == set(LABELS), set(LABELS) - set(jac)

    # ---- assemble, verify every point in Python ----------------------------
    records = []
    for lab in LABELS:
        r = recs[lab]
        treps = [t for t in tasks if t["label"] == lab]
        reps_out = []
        all_ok = True
        for t in treps:
            m, fd = t["m"], t["fd"]
            c4, c6, D = t["c4"], t["c6"], t["disc"]
            j_cubic = c4 ** 3 / D
            ep_j = F(jac[lab]["ep_j"])
            ep_c4 = F(jac[lab]["ep_c4"])
            ep_c6 = F(jac[lab]["ep_c6"])
            j_ok = j_cubic == ep_j
            c4c6_ok = (c4 == ep_c4 and c6 == ep_c6)
            # independent re-check: trivial cubic invariants vs stored Sage j
            fd_triv = torsor_dict(t["a1"], t["a3"], 1)
            tc4, tc6 = c4c6(fd_triv)
            td = disc(fd_triv)
            triv_ok = (tc4 ** 3 / td) == ep_j and jac[lab]["trivial_equals_ep"]
            points = {}
            verified = {}
            methods = {}
            hensel = {}
            for p in pts_at[(lab, m)]:
                vec = found.get((lab, m, p), "0")
                if vec != "0":
                    P = [int(x) for x in vec.strip("[]").split(",")]
                    fv = eval_F(fd, P) % p
                    gv = tuple(x % p for x in grad_F(fd, P))
                    ok = (fv == 0 and any(gv))
                    points[str(p)] = P
                    verified[str(p)] = ok
                    methods[str(p)] = "smooth_Fp_point+Hensel"
                    if not ok:
                        all_ok = False
                    continue
                # no smooth F_p point: the reduction is singular at p (e.g. r2_24_1365
                # at p = 3, where a1 = 24 = 0 and a3 = 1365 = 0 mod 3 and F is a cube
                # mod 3). Fall back to the exhaustive p-adic residue tree with the
                # multivariable Hensel criterion (localsol.py, the validated tool from
                # sha3_torsor_r2_124_239_2026-12-27; empty frontier would PROVE
                # insolubility and fail this record).
                fd_int = {e: int(c) for e, c in fd.items()}
                res = p_adic_search(fd_int, p)
                st = res.get("status")
                P = res.get("point")
                if st == "soluble" and P is not None:
                    P = [int(x) for x in P]
                    fv = ls_ev(fd_int, P)
                    vg = min(ls_val(g, p) for g in grad_F(fd_int, P))
                    vF = ls_val(fv, p)
                    ok = (vF > 2 * vg)
                    points[str(p)] = P
                    verified[str(p)] = ok
                    methods[str(p)] = "p_adic_tree+Hensel"
                    hensel[str(p)] = {"v_F": None if vF >= 10 ** 9 else vF,
                                      "v_grad": None if vg >= 10 ** 9 else vg,
                                      "criterion_v_F_gt_2v_grad": ok,
                                      "F_value": fv}
                    if not ok:
                        all_ok = False
                else:
                    points[str(p)] = None
                    verified[str(p)] = False
                    methods[str(p)] = f"p_adic_tree:{st}"
                    all_ok = False
            outside = sorted(set(disc_primes[(lab, m)]) - set(r["S"]))
            if outside:
                all_ok = False
            # real place: real root of F(0,1,t)
            coeffs = [int(fd.get((0, 0, 3), 0)), int(fd.get((0, 1, 2), 0)),
                      int(fd.get((0, 2, 1), 0)), int(fd.get((0, 3, 0), 0))]
            rts = np.roots(coeffs)
            real = [float(x.real) for x in rts if abs(x.imag) < 1e-9]
            assert real, (lab, m, coeffs)
            resid = abs(sum(coeffs[i] * real[0] ** (3 - i) for i in range(4)))
            rep_ok = j_ok and triv_ok and all(verified.values()) and not outside
            all_ok = all_ok and rep_ok
            reps_out.append({
                "class": str(m),
                "u": [m, 1, t["a3"] // m],
                "monomial_order": [list(e) for e in MONS],
                "coefficients": [int(fd.get(e, 0)) for e in MONS],
                "disc": D,
                "disc_primes": disc_primes[(lab, m)],
                "disc_primes_outside_S": outside,
                "jacobian": {
                    "cubic_c4": str(c4), "cubic_c6": str(c6), "cubic_j": str(j_cubic),
                    "ep_j": jac[lab]["ep_j"], "trivial_j": jac[lab]["trivial_j"],
                    "cubic_j_equals_ep": j_ok,
                    "cubic_c4c6_equals_ep": c4c6_ok,
                    "trivial_cubic_j_equals_ep": triv_ok,
                    "e_j": jac[lab]["e_j"],
                },
                "points": points,
                "points_verified_in_python": verified,
                "point_methods": methods,
                "hensel_data": hensel,
                "real_root_of_F(0,1,t)": real[0],
                "real_root_residual": resid,
                "all_ok": rep_ok,
            })
            print(lab, "m=", m, "j==Ep:", j_ok, "c4c6==Ep:", c4c6_ok,
                  "triv:", triv_ok, "points:", {k: verified[k] for k in sorted(verified, key=int)},
                  "disc_outside_S:", outside, "real:", real[0])
        records.append({
            "label": lab, "model": r["model"], "S": r["S"],
            "torsion": r["torsion"], "rank": r["rank"],
            "representatives": reps_out,
            "all_ok": all_ok,
            "bad_primes_note": ("primes dividing the discriminant of each torsor are "
                                "explicitly given points; every other prime has smooth "
                                "reduction, hence an F_p point (Hasse-Weil: # >= (sqrt(p)-1)^2 > 0) "
                                "and a Q_p point by Hensel."),
        })

    body = {"schema_version": "R2_EIGHT_TORSORS-PHIHAT-TORSOR-1.0",
            "labels": LABELS, "records": records,
            "all_ok": all(r["all_ok"] for r in records),
            "note": ("m X^3 + Y^3 + (a3/m) Z^3 - a1 XYZ = 0 for each quotient-basis "
                     "representative m; Jacobian = E' verified by exact j-invariant "
                     "comparison (and c4,c6 recorded); explicit smooth F_p points at "
                     "every prime of S and of disc, each re-verified in Python.")}
    body["digest"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    (OUT / "phi_hat_torsors.jsonl").write_text(
        json.dumps(body, indent=1, sort_keys=True) + "\n")
    print("ALL_OK", body["all_ok"])
    return 0 if body["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
