#!/usr/bin/env python3.14
"""Run sel_phi_direct on the 239-curve control set with N parallel workers.

Usage: python3.14 run_one.py <script-path> <label> <workers> [input-tsv]
Writes <label>.chunks/chunk_i.tsv and <label>.outchunks/chunk_i.jsonl,
then <label>.jsonl (concatenated, sorted by input order), <label>.launch.log.
"""
import json, subprocess, sys, time
from pathlib import Path

def main():
    script = Path(sys.argv[1]).resolve()
    label = sys.argv[2]
    workers = int(sys.argv[3])
    inp = Path(sys.argv[4]) if len(sys.argv) > 4 else Path(__file__).parent.parent / "inputs" / "control_set_239.tsv"
    ev = Path(__file__).resolve().parents[1]
    ev_run = ev / "run"
    ev_run.mkdir(parents=True, exist_ok=True)
    inp_rows = [l.strip("\n") for l in open(inp) if l.strip()]
    chunks = [inp_rows[i::workers] for i in range(workers)]
    ch_dir = ev_run / f"{label}.chunks"
    out_dir = ev_run / f"{label}.outchunks"
    ch_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    procs = []
    for w, chunk in enumerate(chunks):
        ct = ch_dir / f"chunk_{w}.tsv"
        ct.write_text("\n".join(chunk) + "\n", encoding="utf-8")
        out = out_dir / f"chunk_{w}.jsonl"
        for old in (out,):
            if old.exists(): old.unlink()
        logfile = open(ev_run / f"{label}.chunk{w}.log", "w")
        t0 = time.time()
        cmd = [sys.executable, str(script), str(ct), str(out)]
        procs.append((subprocess.Popen(cmd, stdout=logfile, stderr=subprocess.STDOUT), out, wt := t0, cmd))
    t_start = time.time()
    codes = []
    for (p, out, wt, cmd) in procs:
        codes.append(p.wait())
    t_end = time.time()
    recs = {}
    for (_, out, _, _) in procs:
        if out.exists():
            for line in open(out):
                if line.strip():
                    r = json.loads(line)
                    if r["label"] not in recs:
                        recs[r["label"]] = r
    # order by input order
    order = [l.split("\t", 1)[0] for l in inp_rows]
    out_jsonl = ev / f"{label}.jsonl"
    if out_jsonl.exists(): out_jsonl.unlink()
    with open(out_jsonl, "w") as f:
        for lab in order:
            if lab in recs:
                f.write(json.dumps(recs[lab], sort_keys=True) + "\n")
    print(f"label={label} workers={workers} expected={len(order)} got={len(recs)} exits={codes} wall={t_end-t_start:.1f}s")
    print(f"output={out_jsonl}")
    # per-chunk logs exist; also print missing/error counts
    missing = [lab for lab in order if lab not in recs]
    errs = [(lab, recs[lab].get("error")) for lab in order if lab in recs and "error" in recs[lab]]
    print(f"missing={len(missing)} errors={len(errs)}")
    if missing: print("MISSING:", missing)
    for lab, e in errs[:20]: print("ERR:", lab, e)

if __name__ == "__main__":
    main()
