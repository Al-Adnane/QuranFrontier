#!/usr/bin/env python3.14
"""Run the Z/3-nonsplit Cassels-Tate pairing on the rank-2 controls with Sel^phihat dim 4 (Sha(E')[phihat] = (Z/3)^2 predicted).
Inputs are read from the stored direct_selmer folder (read-only). Nothing about the expected answer is passed to gp."""
import json, subprocess, sys, re, time, os
from fractions import Fraction
BASE = "/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer"
HERE = os.path.dirname(os.path.abspath(__file__))
ctl = {}
for ln in open(f"{BASE}/controls.tsv"):
    f = ln.rstrip("\n").split("\t")
    ctl[f[0]] = json.loads(f[1])
def cube_free_int(q: Fraction, S):
    out = 1
    for p in S:
        n, d, v = q.numerator, q.denominator, 0
        while n % p == 0: n //= p; v += 1
        while d % p == 0: d //= p; v -= 1
        out *= p ** (v % 3)
    return out
def run_label(label, tmo=1800):
    rec = [json.loads(l) for l in open(f"{BASE}/sha_classes.jsonl")]
    rec = [r for r in rec if r["label"] == label and "representatives" in r][0]
    S = rec["S"]
    img = [cube_free_int(Fraction(x), S) for x in rec["image_y_classes"]]
    reps = [r["x_numerator"] for r in rec["representatives"]]
    A1, _, A3, _, _ = ctl[label]
    basis = reps + img
    gp = f"""
default(parisizemax,"3G");
read("ct_setup.gp");
A1={A1};A3={A3};Sp={S};al={basis};
ct_init(A1,A3,1,1); ct_galois();
bs=vector(#al,i,ct_lift(al[i])[2]);
print("HCHECK ",vector(#al,i,ct_Hcheck(al[i],bs[i])));
r=ct_global(A1,A3,al,bs,Sp,0,1,1,0);
print("MATRIX ",r[1]);
print("EXTRA_PRIMES ",r[3]);
print("RANK ",matrank(r[1]*Mod(1,3)));
nr={len(reps)};
print("SHA_BLOCK ",matrix(nr,nr,i,j,r[1][i,j]));
print("SHA_BLOCK_RANK ",matrank(matrix(nr,nr,i,j,r[1][i,j])*Mod(1,3)));
print("IMAGE_ROWS_ZERO ",vector(#al-nr,k,r[1][nr+k,]==0*r[1][nr+k,]));
print("IMAGE_COLS_ZERO ",vector(#al-nr,k,r[1][,nr+k]==0*r[1][,nr+k]));
quit;
"""
    open(f"/tmp/_ct_{label}.gp","w").write(gp)
    t=time.time()
    try:
        out = subprocess.run(["gp","-q",f"/tmp/_ct_{label}.gp"],cwd=HERE,capture_output=True,text=True,timeout=tmo)
        txt = out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        txt = "TIMEOUT"
    return {"label":label,"A1":A1,"A3":A3,"S":S,"basis":basis,"n_sha_classes":len(reps),"seconds":round(time.time()-t,1),"gp_output":[l for l in txt.splitlines() if l.strip() and 'zshenv' not in l and 'Warning' not in l]}
if __name__=="__main__":
    for lab in sys.argv[1:]:
        print(json.dumps(run_label(lab)), flush=True)
