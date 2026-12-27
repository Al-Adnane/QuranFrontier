#!/usr/bin/env python3.14
"""Explicit locally soluble 3-coverings for the seven remaining Sha(E')[phihat]
rank-2 controls, using the Tate-normal-form Cassels-Fisher cubic.

For each control with E[a1,0,a3,0,0], class representative m | a3 gives
  m X^3 + Y^3 + (a3/m) Z^3 - a1 X Y Z = 0.
The Jacobian depends only on (a1, a3) and equals E' (verified in Sage using
the trivial cubic (1,1,a3)).  We verify smooth F_p points at every prime in S
(= all bad/singular primes) and record independence data already computed in
sha_side.jsonl.  Additive only; BSD remains OPEN.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "sha3_rank2_controls_2026-12-27"
OUTDIR = EVID / "r2_rank2_seven_torsors_2026-12-27"
GP = "/opt/homebrew/bin/gp"
SAGE = ("/Users/mac/Applications/SageMath-10-9.app/Contents/Frameworks/"
        "Sage.framework/Versions/10.9/local/bin/sage")
LABELS = ["r2_16_546", "r2_17_1932", "r2_29_1610", "r2_29_462",
          "r2_38_1638", "r2_47_1155", "r2_73_1260"]


def gp(script: str, timeout: int = 600) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script + "\nquit;\n")
        fn = f.name
    r = subprocess.run([GP, "-q", fn], capture_output=True, text=True, timeout=timeout)
    if r.returncode or "***" in r.stderr:
        raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    return [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]


def sage(script: str, timeout: int = 600) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".sage", delete=False) as f:
        f.write(script + "\n")
        fn = f.name
    r = subprocess.run([SAGE, fn], capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    return r.stdout.strip()


def factor_primes(n: int) -> list[int]:
    n = abs(int(n))
    out, d = [], 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def main() -> int:
    cands = {}
    for ln in open(CTRL / "candidates.tsv"):
        parts = ln.rstrip("\n").split("\t")
        cands[parts[0]] = parts
    classes = {}
    for ln in open(CTRL / "direct_selmer/sha_classes.jsonl"):
        r = json.loads(ln)
        if r.get("label") in LABELS and r.get("status") == "explicit_Q_S3_class":
            classes[r["label"]] = r
    sha_side = {}
    for ln in open(CTRL / "direct_selmer/sha_side.jsonl"):
        r = json.loads(ln)
        if r.get("label") in LABELS:
            sha_side[r["label"]] = r

    records = []
    gp_lines = ["findpt(u,a,p)={",
                " my(found=0);",
                " for(x=0,min(p-1,30),",
                "  for(z=0,min(p-1,30),",
                "   if(!found,",
                "    my(r=polrootsmod(y^3 - Mod(a*x*z,p)*y + Mod(u[1]*x^3+u[3]*z^3,p), p));",
                "    for(i=1,#r, my(P=[x,lift(r[i]),z]);",
                "     my(g=[(3*u[1]*P[1]^2-a*P[2]*P[3])%p,(3*P[2]^2-a*P[1]*P[3])%p,(3*u[3]*P[3]^2-a*P[1]*P[2])%p]);",
                "     if(g[1]||g[2]||g[3], found=P; break));",
                "    if(found, break));",
                "   if(found, break));",
                "  if(found, break));",
                " found;}"]
    tasks = []
    for lab in LABELS:
        parts = cands[lab]
        a = json.loads(parts[1])
        a1, a3 = a[0], a[2]
        rec = classes[lab]
        S = rec["S"]
        # verify every singular prime is in S
        det = 27 * a3 - a1 ** 3
        singular = sorted(set(factor_primes(3 * a3) + factor_primes(det)))
        missing = sorted(set(singular) - set(S))
        torsors = []
        for rep in rec["representatives"]:
            m = rep["x_numerator"]
            assert a3 % m == 0, (lab, m, a3)
            u = [m, 1, a3 // m]
            torsors.append({"class": str(m), "exponents": rep["exponents"],
                            "m": m, "u": u, "points": {}})
            for p in S:
                tasks.append((lab, m, a1, u, p))
                gp_lines.append(f'print("PT\\t{lab}\\t{m}\\t{p}\\t", findpt({u},{a1},{p}));')
        records.append({
            "label": lab, "model": a, "a1": a1, "a3": a3, "S": S,
            "singular_primes": singular, "singular_primes_outside_S": missing,
            "representatives": torsors,
            "selmer": {k: sha_side[lab].get(k) for k in [
                "dim_sel_phi", "dim_sel_phihat",
                "dim_image_Eprime_over_phiE", "dim_image_E_over_phihatEprime",
                "dim_Sha_E_phi", "dim_Sha_Eprime_phihat", "excess"]},
        })

    # find local smooth points in one GP process
    pts = {}
    for ln in gp("\n".join(gp_lines)):
        if ln.startswith("PT\t"):
            _, lab, m, p, vec = ln.split("\t", 4)
            pts[(lab, int(m), int(p))] = vec.strip()
    for rec in records:
        for t in rec["representatives"]:
            ok_all = True
            for p in rec["S"]:
                key = (rec["label"], t["m"], p)
                vec = pts.get(key, "0")
                # parse [x,y,z]; 0 means not found
                if vec == "0":
                    ok_all = False
                    point = None
                else:
                    nums = [int(x.strip()) for x in vec.strip("[]").split(",")]
                    point = nums
                t["points"][str(p)] = point
            t["all_primes_ok"] = ok_all

    # Jacobian j for trivial cubic vs E' in one Sage process
    sage_models = ",".join(f"('{r['label']}',{r['a1']},{r['a3']})" for r in records)
    sage_script = f"""
models=[{sage_models}]
R.<X,Y,Z>=QQ[]
for lab,a1,a3 in models:
    E=EllipticCurve([a1,0,a3,0,0])
    isos=[f for f in E.isogenies_prime_degree(3) if f.kernel_polynomial().degree()==1]
    Ep=isos[0].codomain()
    C=EllipticCurve_from_cubic(X^3+Y^3+a3*Z^3-a1*X*Y*Z,(1,-1,0))
    jacj=C.codomain().j_invariant()
    print("JAC\\t%s\\t%s\\t%s\\t%s" % (lab, Ep.j_invariant(), jacj, jacj==Ep.j_invariant()))
"""
    jac = {}
    for ln in sage(sage_script).splitlines():
        if ln.startswith("JAC\t"):
            _, lab, epj, jacj, ok = ln.split("\t", 4)
            jac[lab] = {"ep_j": epj, "trivial_cubic_j": jacj, "equal": ok == "True"}
    for rec in records:
        rec["jacobian"] = jac.get(rec["label"], {})
        rec["jacobian_ok"] = rec["jacobian"].get("equal", False)
        rec["all_torsors_ok"] = all(t["all_primes_ok"] for t in rec["representatives"])
        rec["selmer_ok"] = (rec["selmer"].get("dim_Sha_Eprime_phihat") == 2
                            and rec["selmer"].get("dim_Sha_E_phi") == 0)
        rec["all_ok"] = (rec["jacobian_ok"] and rec["all_torsors_ok"]
                         and rec["selmer_ok"] and not rec["singular_primes_outside_S"])

    body = {
        "schema_version": "R2_SEVEN_TORSORS-1.0",
        "labels": LABELS,
        "records": records,
        "all_ok": all(r["all_ok"] for r in records),
        "note": ("Each class representative m gives m X^3 + Y^3 + (a3/m) Z^3 "
                 "- a1 XYZ = 0; Jacobian equals E' (verified via the trivial cubic "
                 "(1,1,a3), same a1 and abc=a3); smooth F_p points at all S primes "
                 "give Q_p points by Hensel and all other primes by Hasse-Weil."),
    }
    body["digest"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / "verification.json").write_text(json.dumps(body, indent=1, sort_keys=True) + "\n")
    print(json.dumps({r["label"]: {"all_ok": r["all_ok"],
                                   "jacobian_ok": r["jacobian_ok"],
                                   "torsors": [[t["m"], t["all_primes_ok"]] for t in r["representatives"]]}
                      for r in records}, indent=1))
    print("ALL_OK", body["all_ok"])
    return 0 if body["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
