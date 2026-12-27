#!/usr/bin/env python3.14
"""Family run of the 3-isogeny descent (tooling/sha3_isogeny_descent.py) over every curve
in Cremona's tables (PARI elldata, conductor < 500000) with rank >= 2 and a rational
point of order 3. Rank and generators are taken from the tables (mwrank provenance).

Per curve it records the descent result plus three checks:
  * p-parity: root number w(E) must equal (-1)^(local Cassels exponent)
    (Dokchitser-Dokchitser isogeny parity; a test of every local factor computed);
  * local spans: sampled image span equals the Schaefer-formula size at every prime;
  * local picture at 3 (Kodaira types, Tamagawa numbers, scaling, image dimension).

Usage: python3.14 sha3_family_run.py LIST.tsv OUT.jsonl [--workers 6]
Resumable: labels already in OUT.jsonl are skipped.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sha3_isogeny_descent as D  # noqa: E402


def parse(line: str):
    lab, a, T, r, gens, w, tors = [x.strip() for x in line.rstrip("\n").split("\t")]
    return {"label": lab, "a": json.loads(a), "T": json.loads(T), "rank": int(r),
            "gens": gens, "root_number": int(w), "torsion": tors}


def work(c: dict) -> dict:
    t0 = time.time()
    rec = {"label": c["label"], "a": c["a"], "T": c["T"], "rank": c["rank"],
           "root_number": c["root_number"], "torsion": c["torsion"]}
    try:
        r = D.run(c["label"], c["a"], c["T"], {"rank": c["rank"], "gens": c["gens"]})
        le = r["local_cassels_exp"]
        rec.update({
            "S": r["S"], "dim_sel_phihat": r["dim_sel_phihat"], "dim_sel_phi": r["dim_sel_phi"],
            "excess": r["excess"], "cassels_ratio_exp": r["cassels_ratio_exp"],
            "local_cassels_exp": le, "parity_ok": (-1) ** (le % 2) == c["root_number"],
            "rank_parity_ok": (-1) ** (c["rank"] % 2) == c["root_number"],
            "spans_ok": r["all_local_spans_meet_formula"],
            "u": r["minimal_scaling_u"], "conductors": r["conductors"],
            "local3": {k: r["local"]["3"][k] for k in ("kodaira_E", "c_E", "kodaira_Ep", "c_Ep",
                                                        "dim_alpha_formula", "sampled_span_size")},
            "local": {p: {k: v[k] for k in ("c_E", "c_Ep", "mu3_in_Qp", "dim_alpha_formula",
                                             "sampled_span_size")} for p, v in r["local"].items()},
            "conclusion": r["conclusion"], "digest": r["digest"],
        })
    except Exception as ex:  # recorded, never hidden
        rec["error"] = f"{type(ex).__name__}: {str(ex)[:400]}"
        rec["trace"] = traceback.format_exc()[-800:]
    rec["seconds"] = round(time.time() - t0, 2)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("list")
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    curves = [parse(l) for l in open(a.list) if l.strip()]
    done = set()
    out = Path(a.out)
    if out.exists():
        for l in open(out):
            try:
                done.add(json.loads(l)["label"])
            except Exception:
                pass
    todo = [c for c in curves if c["label"] not in done]
    if a.limit:
        todo = todo[: a.limit]
    print(f"{len(curves)} curves, {len(done)} done, {len(todo)} to run", flush=True)
    with open(out, "a") as f, Pool(a.workers) as pool:
        for i, rec in enumerate(pool.imap_unordered(work, todo, chunksize=2), 1):
            f.write(json.dumps(rec, sort_keys=True) + "\n")
            f.flush()
            if i % 100 == 0:
                print(f"{i}/{len(todo)}", flush=True)
    print("FINISHED", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
