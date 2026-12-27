#!/usr/bin/env python3.14
"""Excess-0 curves of the family: Sel^phihat consists of classes coming from points, so the Cassels-Tate matrix must be 0.
Selmer basis is recomputed from the descent tool (read-only import); gp gets only (A1,A3,S,basis)."""
import sys, json, subprocess, os, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/tooling")
import sha3_isogeny_descent as D
from fractions import Fraction
from itertools import product
HERE = os.path.dirname(os.path.abspath(__file__))
FAM = "/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/results.jsonl"
rows = {json.loads(l)["label"]: json.loads(l) for l in open(FAM)}
def selmer_basis(res):
    S = res["S"]; loc = res["local"]
    cols = {p: [D.rational_class(p, Fraction(q)) for q in S] for p in S}
    images = {p: set(map(tuple, loc[str(p)]["image_classes"])) for p in S}
    adm = []
    for e in product(range(3), repeat=len(S)):
        ok = True
        for p in S:
            h = D.hdim(p)
            vec = tuple(sum(e[j]*cols[p][j][i] for j in range(len(S))) % 3 for i in range(h))
            if vec not in images[p]: ok = False; break
        if ok: adm.append(e)
    # greedy F_3 basis
    basis = []; span = {tuple([0]*len(S))}
    for e in adm:
        if e in span: continue
        basis.append(e)
        new = set(span)
        for m in (1,2):
            for x in span: new.add(tuple((x[i]+m*e[i]) % 3 for i in range(len(S))))
        span = new
    assert len(span) == len(adm), (len(span), len(adm))
    ints = []
    for e in basis:
        v = 1
        for p, k in zip(S, e): v *= p**k
        ints.append(v)
    return ints
def run_label(label, tmo=1500):
    r = rows[label]
    res = D.run(label, a0=r["a"], T=r["T"])
    ET = res["tate_model_E"]; A1, A3 = ET[0], ET[2]
    basis = selmer_basis(res)
    gp = f"""
default(parisizemax,"3G");
read("ct_setup.gp");
A1={A1};A3={A3};Sp={res['S']};al={basis};
ct_init(A1,A3,1,1); ct_galois();
bs=vector(#al,i,ct_lift(al[i])[2]);
r=ct_global(A1,A3,al,bs,Sp,0,1,1,0);
print("MATRIX ",r[1]);
print("RANK ",matrank(r[1]*Mod(1,3)));
quit;
"""
    fn = f"/tmp/_fam_{label}.gp"; open(fn, "w").write(gp)
    t = time.time()
    try:
        out = subprocess.run(["gp", "-q", fn], cwd=HERE, capture_output=True, text=True, timeout=tmo)
        txt = out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        txt = "TIMEOUT"
    return {"label": label, "rank": res["rank"], "dim_sel_phihat": res["dim_sel_phihat"], "dim_sel_phi": res["dim_sel_phi"], "excess": res["excess"], "A1": A1, "A3": A3, "S": res["S"], "basis": basis, "seconds": round(time.time()-t,1), "gp_output": [l for l in txt.splitlines() if l.strip() and 'zshenv' not in l and 'Warning' not in l]}
if __name__ == "__main__":
    for lab in sys.argv[1:]:
        try:
            print(json.dumps(run_label(lab)), flush=True)
        except Exception as ex:
            print(json.dumps({"label": lab, "error": repr(ex)[:300]}), flush=True)
