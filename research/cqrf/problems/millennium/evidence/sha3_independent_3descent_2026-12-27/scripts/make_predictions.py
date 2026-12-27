"""Builds the input sets and the expected values BEFORE the engine is run on them.
Expected values come only from stored project results (sets A, B) or from the Cohen-Pazuki lemma (set D)."""
import json, glob, random, sys
sys.path.insert(0,"scripts")
import tate
EV="/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/"
out={}
# ---- set A: 17 rank-2 controls (Tate form already), expected = stored direct dim_sel_phihat
A=[]
for folder in ("sha3_rank2_controls_2026-12-27","sha3_rank2_part2_direct_2026-12-27"):
    res={}
    for l in open(EV+folder+"/direct_selmer/results.jsonl"):
        r=json.loads(l); res[r["label"]]=r
    for l in open(EV+folder+"/direct_selmer/controls.tsv"):
        p=l.rstrip("\n").split("\t")
        if p[0] not in res: continue
        a=json.loads(p[1]); assert a[1]==0 and a[3]==0 and a[4]==0
        A.append({"label":p[0],"a1":a[0],"a3":a[2],"expected":res[p[0]]["dim_sel_phihat_direct"],
                  "source":"stored direct Selmer ("+folder+")","gens":p[4]})
assert len(A)==17, len(A)
# ---- set B: 300 curves of the family, seed fixed
fam=[l.rstrip("\n").split("\t") for l in open(EV+"sha3_direct_family_2026-12-27/direct_family_input.tsv")]
st={}
import glob
for f in sorted(glob.glob(EV+"sha3_direct_family_2026-12-27/chunk_*_out.jsonl")):
    for l in open(f):
        r=json.loads(l); st[r["label"]]=r
rng=random.Random(20261227)
pick=rng.sample(fam,300)
B=[]
for p in pick:
    a=json.loads(p[1]); T=json.loads(p[2])
    a1,a3,_=tate.to_tate(a,T)
    B.append({"label":p[0],"a1":a1,"a3":a3,"expected":st[p[0]]["dim_sel_phihat_direct"],
              "source":"stored family direct Selmer","gens":None})
# ---- set D: published
def isprime(n):
    return n>1 and all(n%d for d in range(2,int(n**.5)+1))
D=[{"label":"24060f1","a1":2,"a3":30,"expected":3,"source":"van Beek-Fisher Example 4.2 (<2,3,5>)","gens":None}]
for k in (1,2,4):
    for p in range(5,200):
        if not isprime(p): continue
        els = (k!=4) and (p%3==2 or pow(2,(p-1)//3,p)==1) and ((k*p)%9 not in (4,5))
        D.append({"label":f"E_{k}_{p}","a1":0,"a3":2*k*p,"expected":1+(1 if els else 0),
                  "source":"Cohen-Pazuki Lemma 7.1 / Cor 7.2","gens":None})
for name,S in (("A",A),("B",B),("D",D)):
    with open(f"work/set_{name}.tsv","w") as fo:
        for r in S:
            fo.write("\t".join(str(r[k]) if r[k] is not None else "" for k in ("label","a1","a3","expected","source","gens"))+"\n")
    print(name,len(S))
import collections
print("B expected dist",collections.Counter(r["expected"] for r in B))
print("D expected dist",collections.Counter(r["expected"] for r in D))
print("A expected dist",collections.Counter(r["expected"] for r in A))
