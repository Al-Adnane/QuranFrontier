#!/usr/bin/env python3.14
"""Step A3 driver: PARI oracle (scripts/oracle_worker.gp) over work/queue.tsv in batches of
BATCH curves on 6 gp workers, in queue order (arms interleaved T, U, T, U, ...).
Stopping rule (spec section 4): stop after the first batch at whose end there are >= 10
oracle positives with >= 3 unforced (|t| <= 3), or when the wall-clock deadline passes.
Oracle positive (PARI stage): status ok, Sha_an(E) and Sha_an(E') within 1e-10 of integers,
both perfect squares, and 3 | Sha_an(E) * Sha_an(E'). Sage/mwrank verification comes after.
BSD-CONDITIONAL throughout. Resumable (labels already in work/oracle/raw_*.tsv are skipped).
Usage: python3.14 run_oracle.py EVIDENCE_DIR DEADLINE_EPOCH [BATCH]"""
import subprocess, sys, time, math, shutil
from decimal import Decimal, getcontext
from pathlib import Path
getcontext().prec = 60
O = Path(sys.argv[1]).resolve(); DEADLINE = float(sys.argv[2]); BATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 600
W = 6; D = O / "work" / "oracle"; D.mkdir(parents=True, exist_ok=True)
log = open(O / "logs" / "oracle.log", "a")
def say(*a): print(time.strftime("%F %T"), *a, file=log, flush=True)
queue = [l.rstrip("\n").split("\t") for l in open(O / "work" / "queue.tsv")]
tq = {q[1]: int(q[7]) for q in queue}
def near_int(s):
    x = Decimal(s); n = int(x.to_integral_value()); return n, abs(x - n) < Decimal("1e-10")
def results():
    res = {}
    for f in D.glob("raw_*.tsv"):
        for l in open(f):
            if l.startswith("#"): continue
            p = l.rstrip("\n").split("\t"); res[p[0]] = p
    return res
def positive(p):
    if p[3] != "ok": return False
    a, oka = near_int(p[9]); b, okb = near_int(p[12])
    sq = lambda n: n > 0 and math.isqrt(n) ** 2 == n
    return oka and okb and sq(a) and sq(b) and (a * b) % 3 == 0
def status():
    res = results(); pos = [k for k, p in res.items() if positive(p)]
    unf = [k for k in pos if abs(tq[k]) <= 3]
    return res, pos, unf
res, pos, unf = status()
say(f"START queue={len(queue)} done={len(res)} positives={len(pos)} unforced={len(unf)} batch={BATCH}")
b = len(list(D.glob("raw_*_0.tsv")))
while True:
    # PART 2: part-1 stopping rule removed (owner-approved widening); every queue entry is evaluated.
    # Only guards: wall-clock deadline (8 h budget) and disk free space >= 2 GiB.
    if time.time() > DEADLINE:
        say(f"STOP deadline reached: positives={len(pos)} unforced={len(unf)}"); break
    if shutil.disk_usage("/Users/mac").free < 2 * 1024**3:
        say(f"STOP disk guard: free space < 2 GiB; positives={len(pos)}"); break
    todo = [q for q in queue if q[1] not in res][:BATCH]
    if not todo:
        say(f"STOP queue exhausted: positives={len(pos)} unforced={len(unf)}"); break
    procs = []
    for w in range(W):
        ch = todo[w::W]
        if not ch: continue
        pf = D / f"in_{b}_{w}.gp"
        pf.write_text("[" + ",".join(f'["{q[1]}",[{q[4]},{q[5]}],{q[8]}]' for q in ch) + "]")
        rf = D / f"run_{b}_{w}.gp"
        rf.write_text(f'INFILE="{pf}"; OUTFILE="{D}/raw_{b}_{w}.tsv";\nread("{O}/scripts/oracle_worker.gp");\n')
        procs.append(subprocess.Popen(["/opt/homebrew/bin/gp", "-q", "-s", "512M", "-D", "parisizemax=4G", str(rf)],
                                      stdout=open(D / f"stdout_{b}_{w}.txt", "w"), stderr=open(D / f"stderr_{b}_{w}.txt", "w")))
    codes = [p.wait() for p in procs]
    res, pos, unf = status()
    say(f"batch {b} n={len(todo)} codes={codes} done={len(res)} positives={len(pos)} unforced={len(unf)}")
    b += 1
say("FINISHED"); say("EXIT=0")
