#!/usr/bin/env python3
"""test-1 input-sensitivity stress test: build gp scripts, run sequentially, collect logs.

Tasks:
  1. all 16 rank-3 curves: ellsaturation(table gens, 10^4 and 10^5) + fresh ellrank
  2. stratified ~100 rank-2 curves: ellsaturation(10^4) + fresh ellrank
  3. ~30 of the 722 phi'(0)_N=3 curves: fresh p=3 local recomputation (elllocalred on
     working + minimal models, ellglobalred u-scaling, isogeny construction)
All gp runs: /opt/homebrew/bin/gp -s 1000000000 -q, sequential, timeout 300 s/call.
"""
import json, os, subprocess, sys, time, random
from fractions import Fraction
from collections import Counter, defaultdict

BASE = "/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27"
SCRATCH = "/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/t1_sensitivity"
RUNS = os.path.join(SCRATCH, "runs")
os.makedirs(RUNS, exist_ok=True)
GP = "/opt/homebrew/bin/gp"

def v3(s):
    f = Fraction(s); n, d = f.numerator, f.denominator; e = 0
    while n % 3 == 0 and n: n //= 3; e += 1
    while d % 3 == 0: d //= 3; e -= 1
    return e

# ---------- load data ----------
fam = {}
for line in open(os.path.join(BASE, "family_list.tsv")):
    p = line.rstrip("\n").split("\t")
    if len(p) < 7: continue
    fam[p[0]] = {"model": p[1], "T": p[2], "rank": int(p[3]), "gens": p[4],
                 "rootno": p[5], "torsion": p[6]}
res = {}
for line in open(os.path.join(BASE, "results.jsonl")):
    r = json.loads(line)
    res[r["label"]] = r

rank3 = sorted(l for l in fam if fam[l]["rank"] == 3)
assert len(rank3) == 16, rank3

# ---------- task 2 sample design ----------
# strata: (S-size, cassels_ratio_exp) cells; secondary spread: conductor deciles.
# ratio-exp values occurring among rank-2 curves: {-3,-1,1,3} (0 and 2 occur only for rank 3).
r2 = [r for r in res.values() if r["rank"] == 2]
for r in r2:
    r["_N"] = int(r["conductors"].strip("[]").split(",")[0])
    r["_Ssize"] = len(r["S"])
    r["_rex"] = r["cassels_ratio_exp"]
cells = defaultdict(list)
for r in r2:
    cells[(r["_Ssize"], r["_rex"])].append(r)
TOTAL = 100
pop = {k: len(v) for k, v in cells.items()}
# largest-remainder allocation with min 1 per populated cell
alloc = {k: 1 for k in cells}
rem = TOTAL - len(cells)
weights = {k: pop[k] / sum(pop.values()) for k in cells}
extra = {k: rem * weights[k] for k in cells}
floors = {k: int(extra[k]) for k in cells}
for k, v in floors.items(): alloc[k] += v
left = TOTAL - sum(alloc.values())
fracs = sorted(cells, key=lambda k: -(extra[k] - floors[k]))
for k in fracs[:left]: alloc[k] += 1
assert sum(alloc.values()) == TOTAL

seed = 20261227
rng = random.Random(seed)
sample2 = []
design2 = {}
for k in sorted(cells):
    n = alloc[k]
    lst = sorted(cells[k], key=lambda r: (r["_N"], r["label"]))
    if n >= len(lst):
        picks = lst
    else:
        off = rng.randrange(len(lst))
        step = len(lst) / n
        picks = [lst[min(len(lst) - 1, int(off + i * step))] for i in range(n)]
        # dedupe preserving order
        seen = set(); picks2 = []
        for p in picks:
            if p["label"] not in seen:
                seen.add(p["label"]); picks2.append(p)
        while len(picks2) < n:  # fill if dedupe shrank
            c = lst[rng.randrange(len(lst))]
            if c["label"] not in seen:
                seen.add(c["label"]); picks2.append(c)
        picks = picks2
    sample2.extend(picks)
    dec = Counter()
    for p in picks:
        q = (p["_N"] - 1862) // ((499985 - 1862) // 10 + 1)
        dec[min(q, 9)] += 1
    design2[str(k)] = {"cell_size": pop[k], "allocated": n, "deciles": dict(sorted(dec.items())),
                       "labels": sorted(p["label"] for p in picks)}
assert len(sample2) == TOTAL, len(sample2)

# ---------- task 3 sample design ----------
p3 = [r for r in res.values() if v3(r["u"]["Ep"]) - v3(r["u"]["E"]) == 1]
assert len(p3) == 722, len(p3)
for r in p3:
    r["_N"] = int(r["conductors"].strip("[]").split(",")[0])
    r["_Ssize"] = len(r["S"])
    r["_rex"] = r["cassels_ratio_exp"]
cells3 = defaultdict(list)
for r in p3:
    cells3[(r["_Ssize"], r["_rex"])].append(r)
TOTAL3 = 30
pop3 = {k: len(v) for k, v in cells3.items()}
alloc3 = {k: 1 for k in cells3}
rem3 = TOTAL3 - len(cells3)
w3 = {k: pop3[k] / sum(pop3.values()) for k in cells3}
ex3 = {k: rem3 * w3[k] for k in cells3}
fl3 = {k: int(ex3[k]) for k in cells3}
for k, v in fl3.items(): alloc3[k] += v
left3 = TOTAL3 - sum(alloc3.values())
for k in sorted(cells3, key=lambda k: -(ex3[k] - fl3[k]))[:left3]: alloc3[k] += 1
assert sum(alloc3.values()) == TOTAL3
rng3 = random.Random(seed)
sample3 = []
design3 = {}
for k in sorted(cells3):
    n = alloc3[k]
    lst = sorted(cells3[k], key=lambda r: (r["_N"], r["label"]))
    if n >= len(lst):
        picks = lst
    else:
        off = rng3.randrange(len(lst))
        step = len(lst) / n
        picks = [lst[min(len(lst) - 1, int(off + i * step))] for i in range(n)]
        seen = set(); picks2 = []
        for p in picks:
            if p["label"] not in seen:
                seen.add(p["label"]); picks2.append(p)
        while len(picks2) < n:
            c = lst[rng3.randrange(len(lst))]
            if c["label"] not in seen:
                seen.add(c["label"]); picks2.append(c)
        picks = picks2
    sample3.extend(picks)
    design3[str(k)] = {"cell_size": pop3[k], "allocated": n,
                       "labels": sorted(p["label"] for p in picks)}
assert len(sample3) == TOTAL3

# ensure the rank-3 phi'(0)_N=3 curve 240426e2 is included (named inclusion)
if "240426e2" not in [p["label"] for p in sample3]:
    sample3.append(next(r for r in p3 if r["label"] == "240426e2"))
    design3["named"] = "240426e2 (rank-3, phi'(0)_N=3) added; total %d" % len(sample3)

# ---------- gp script templates ----------
def script_rank(lab, a, gens, bound_list):
    s = "default(parisizemax,1000000000);\n"
    s += "E=ellinit(%s);\nG=%s;\n" % (a, gens)
    s += 'print("LABEL\\t%s");\n' % lab
    for b in bound_list:
        s += 'print("SAT%d\\t", ellsaturation(E,G,%d));\n' % (b, b)
    s += 'r=ellrank(E,12); print("RANK\\t",r[1]," ",r[2]," ",r[3]);\n'
    return s

def script_p3(lab, a, T):
    s = "default(parisizemax,1000000000);\n"
    s += "E0=ellinit(%s); T=%s;\n" % (a, T)
    s += 'print("LABEL\\t%s");\n' % lab
    s += 'print("ON\\t", ellisoncurve(E0,T));\nprint("ORD\\t", ellorder(E0,T));\n'
    s += "E1=ellchangecurve(E0,[1,T[1],0,T[2]]);\n"
    s += "s=E1.a4/E1.a3; E2=ellchangecurve(E1,[1,0,s,0]);\n"
    s += "d=denominator(E2.a1)*denominator(E2.a3); E3=ellchangecurve(E2,[1/d,0,0,0]);\n"
    s += "E=ellinit([E3.a1,0,E3.a3,0,0]);\n"
    s += 'print("ET\\t",[E.a1,E.a2,E.a3,E.a4,E.a6]);\n'
    s += "iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]);\n"
    s += 'print("EP\\t",[Ep.a1,Ep.a2,Ep.a3,Ep.a4,Ep.a6]);\n'
    s += "g0=ellglobalred(E0); gE=ellglobalred(E); gP=ellglobalred(Ep);\n"
    s += 'print("N\\t",[g0[1],gE[1],gP[1]]);\n'
    s += 'print("UE\\t",gE[2][1]); print("UP\\t",gP[2][1]);\n'
    s += "a1=elllocalred(E,3); b1=elllocalred(Ep,3);\n"
    s += 'print("LOC3_E\\t",a1); print("LOC3_EP\\t",b1);\n'
    s += "Em=ellminimalmodel(E,&vE); Epm=ellminimalmodel(Ep,&vP);\n"
    s += "am=elllocalred(Em,3); bm=elllocalred(Epm,3);\n"
    s += 'print("LOC3_E_MIN\\t",am); print("LOC3_EP_MIN\\t",bm);\n'
    s += 'print("UE_MIN\\t",vE[1]); print("UP_MIN\\t",vP[1]);\n'
    return s

def parse(logpath):
    d = {}
    for line in open(logpath):
        if "\t" not in line: continue
        k, v = line.split("\t", 1)
        d[k.strip()] = v.strip()
    return d

def run_one(name, script, timeout=300):
    sp = os.path.join(RUNS, name + ".gp")
    lp = os.path.join(RUNS, name + ".log")
    open(sp, "w").write(script)
    t0 = time.time()
    with open(lp, "w") as f:
        f.write("# start %s\n" % time.strftime("%Y-%m-%dT%H:%M:%S%z"))
        f.flush()
        try:
            p = subprocess.run([GP, "-s", "1000000000", "-q", sp], stdout=f,
                               stderr=subprocess.STDOUT, timeout=timeout)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            rc = "TIMEOUT"
        f.write("# end %s rc=%s elapsed=%.1f\n" % (time.strftime("%Y-%m-%dT%H:%M:%S%z"), rc, time.time() - t0))
    return lp, rc, time.time() - t0

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    jobs = []
    if mode in ("all", "rank3"):
        for lab in rank3:
            jobs.append(("rank3_%s" % lab, script_rank(lab, fam[lab]["model"], fam[lab]["gens"], [10000, 100000])))
    if mode in ("all", "rank2"):
        for r in sample2:
            lab = r["label"]
            jobs.append(("rank2_%s" % lab, script_rank(lab, fam[lab]["model"], fam[lab]["gens"], [10000])))
    if mode in ("all", "p3"):
        for r in sample3:
            lab = r["label"]
            jobs.append(("p3_%s" % lab, script_p3(lab, fam[lab]["model"], fam[lab]["T"])))
    print("jobs:", len(jobs), flush=True)
    out = {}
    for i, (name, script) in enumerate(jobs):
        lp, rc, el = run_one(name, script)
        out[name] = {"rc": rc, "elapsed": el, "log": lp}
        print("[%d/%d] %s rc=%s %.1fs" % (i + 1, len(jobs), name, rc, el), flush=True)
        json.dump(out, open(os.path.join(SCRATCH, "run_status_%s.json" % mode), "w"), indent=1)
    print("DONE", mode, flush=True)

if __name__ == "__main__":
    main()