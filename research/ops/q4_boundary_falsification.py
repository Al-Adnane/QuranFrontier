#!/usr/bin/env python3.14
"""Boundary falsification test: evaluate the analytic-Sha oracle on all rank-2
candidate curves in the generation queue with 500,000 <= N <= 1,000,000 that were
not already evaluated in the rank-2 controls run.

Additive: writes only into evidence/q4_boundary_falsification_2026-12-27/;
never modifies the frozen rank-2 oracle files. BSD remains OPEN; oracle is
BSD-conditional and this is a bounded falsification test, not a theorem.
"""
from __future__ import annotations

import json
import math
import subprocess
from decimal import Decimal, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "sha3_rank2_controls_2026-12-27"
OUT = EVID / "q4_boundary_falsification_2026-12-27"
getcontext().prec = 80


def positive(p):
    if p[3] != "ok":
        return False
    def near(s):
        x = Decimal(s); n = int(x.to_integral_value())
        return n, abs(x - n) < Decimal("1e-10")
    a, oka = near(p[9]); b, okb = near(p[12])
    sq = lambda n: n > 0 and math.isqrt(n) ** 2 == n
    return oka and okb and sq(a) and sq(b) and (a * b) % 3 == 0


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    queue = {}
    for l in open(CTRL / "work/queue.tsv"):
        q = l.rstrip("\n").split("\t")
        if 500000 <= int(q[6]) <= 1000000:
            queue[q[1]] = q
    existing = {}
    for f in (CTRL / "work/oracle").glob("raw_*.tsv"):
        for l in open(f):
            if l.startswith("#"):
                continue
            p = l.rstrip("\n").split("\t")
            if p[0] in queue:
                existing[p[0]] = p
    todo = [q for lab, q in queue.items() if lab not in existing]
    print(f"queue_in_range={len(queue)} already_oracle={len(existing)} todo={len(todo)}")
    procs = []
    for w in range(6):
        ch = todo[w::6]
        if not ch:
            continue
        inf = OUT / f"in_{w}.gp"
        inf.write_text("[" + ",".join(f'["{q[1]}",[{q[4]},{q[5]}],{q[8]}]' for q in ch) + "]")
        rf = OUT / f"run_{w}.gp"
        rf.write_text(f'INFILE="{inf}"; OUTFILE="{OUT}/raw_{w}.tsv";\nread("{CTRL}/scripts/oracle_worker.gp");\n')
        procs.append(subprocess.Popen(["/opt/homebrew/bin/gp", "-q", "-s", "512M", "-D", "parisizemax=4G", str(rf)],
                                      stdout=open(OUT / f"out_{w}.txt", "w"), stderr=open(OUT / f"err_{w}.txt", "w")))
    for p in procs:
        p.wait()
    allrows = dict(existing)
    for w in range(6):
        f = OUT / f"raw_{w}.tsv"
        if f.exists():
            for l in open(f):
                if not l.startswith("#") and l.strip():
                    p = l.rstrip("\n").split("\t")
                    allrows[p[0]] = p
    positives = []
    classes = {"ok": 0, "other": 0, "positive": 0, "nonintegral": 0}
    rows = []
    for lab, p in sorted(allrows.items()):
        cls = "nonintegral"
        if p[3] == "ok":
            classes["ok"] += 1
            if positive(p):
                cls = "positive"; classes["positive"] += 1; positives.append(lab)
            else:
                # distinguish unresolved nonintegral/square from negative
                try:
                    x = Decimal(p[9]); y = Decimal(p[12])
                    ix = int(x.to_integral_value()); iy = int(y.to_integral_value())
                    if abs(x - ix) < Decimal("1e-10") and abs(y - iy) < Decimal("1e-10") and \
                       math.isqrt(ix) ** 2 == ix and math.isqrt(iy) ** 2 == iy:
                        cls = "negative"
                    else:
                        classes["nonintegral"] += 1
                except Exception:
                    classes["nonintegral"] += 1
        else:
            classes["other"] += 1
        rows.append({"label": lab, "N": int(p[4]), "status": p[3], "class": cls,
                     "shaE": p[9], "shaEp": p[12]})
    (OUT / "rows.jsonl").write_text("\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n")
    summary = {"range": [500000, 1000000], "queue_count": len(queue),
               "oracle_count": len(allrows), "missing": len(queue) - len(allrows),
               "classes": classes, "positives": positives,
               "note": "generation-box sample only, not exhaustive over all curves in the interval; oracle BSD-conditional; falsification test only"}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
