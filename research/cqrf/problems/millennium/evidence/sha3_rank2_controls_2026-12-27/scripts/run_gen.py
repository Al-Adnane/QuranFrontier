#!/usr/bin/env python3.14
"""Step A1 driver: run gen_worker.gp on the shuffled box in 6 parallel gp workers.
Resumable: pairs already recorded in work/gen/out_*.tsv are skipped.
Usage: python3.14 run_gen.py EVIDENCE_DIR [--workers 6]"""
import subprocess, sys, time
from pathlib import Path
O = Path(sys.argv[1]).resolve(); W = int(sys.argv[3]) if len(sys.argv) > 3 else 6
G = O / "work" / "gen"; G.mkdir(parents=True, exist_ok=True)
order = [tuple(map(int, l.split("\t")[1:3])) for l in open(O / "work" / "order.tsv")]
done = set()
for f in G.glob("out_*.tsv"):
    for l in open(f):
        if l and not l.startswith("#"):
            p = l.split("\t"); done.add((int(p[0]), int(p[1])))
todo = [p for p in order if p not in done]
log = open(O / "logs" / "gen.log", "a")
print(time.strftime("%F %T"), f"START pairs={len(order)} done={len(done)} todo={len(todo)} workers={W}", file=log, flush=True)
procs = []
for w in range(W):
    chunk = todo[w::W]
    pf = G / f"pairs_{w}.gp"
    pf.write_text("[" + ",".join(f"[{a},{b}]" for a, b in chunk) + "]")
    rf = G / f"run_{w}.gp"
    rf.write_text(f'INFILE="{pf}"; OUTFILE="{G}/out_{w}.tsv";\nread("{O}/scripts/gen_worker.gp");\n')
    procs.append(subprocess.Popen(["/opt/homebrew/bin/gp", "-q", "-s", "512M", "-D", "parisizemax=4G", str(rf)],
                                  stdout=open(G / f"stdout_{w}.txt", "a"), stderr=open(G / f"stderr_{w}.txt", "a")))
codes = [p.wait() for p in procs]
print(time.strftime("%F %T"), f"FINISHED codes={codes}", file=log, flush=True)
print(f"EXIT={max(codes)}", file=log, flush=True)
