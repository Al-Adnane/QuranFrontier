"""Stage-2 expected values (dim Sel^phi(E)), fixed BEFORE stage2.py is run on any set."""
import json, glob
EV="/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/"
def isprime(n): return n>1 and all(n%d for d in range(2,int(n**.5)+1))
# D2: published
D2=[("24060f1",2,30,0,"van Beek-Fisher Example 4.2: Sel^phi(E)={1}")]
for k in (1,2,4):
    for p in range(5,200):
        if isprime(p) and p%3==2:
            D2.append((f"E_{k}_{p}",0,2*k*p,1 if (k==4 and p%9==8) else 0,"Cohen-Pazuki Lemma 7.3, p=2 mod 3"))
# A, B, F: stored dim_sel_phi_direct
st={}
for f in glob.glob(EV+"sha3_direct_family_2026-12-27/chunk_*_out.jsonl"):
    for l in open(f):
        r=json.loads(l); st[r["label"]]=r["dim_sel_phi_direct"]
for folder in ("sha3_rank2_controls_2026-12-27","sha3_rank2_part2_direct_2026-12-27"):
    for l in open(EV+folder+"/direct_selmer/results.jsonl"):
        r=json.loads(l); st[r["label"]]=r["dim_sel_phi_direct"]
def conv(name,newname):
    rows=[l.rstrip("\n").split("\t") for l in open(f"work/set_{name}.tsv")]
    with open(f"work/set2_{newname}.tsv","w") as f:
        for r in rows:
            f.write("\t".join([r[0],r[1],r[2],str(st[r[0]]),"stored first implementation (dim_sel_phi_direct)",r[5] if len(r)>5 else ""])+"\n")
    return len(rows)
with open("work/set2_D.tsv","w") as f:
    for lab,a1,a3,e,src in D2: f.write("\t".join(map(str,(lab,a1,a3,e,src,"")))+"\n")
print("D2",len(D2),"A",conv("A","A"),"B",conv("B","B"),"F",conv("F","F"))
import collections
print(collections.Counter(r[3] for r in D2), collections.Counter(st[r.split('\t')[0]] for r in open("work/set_F.tsv")))
