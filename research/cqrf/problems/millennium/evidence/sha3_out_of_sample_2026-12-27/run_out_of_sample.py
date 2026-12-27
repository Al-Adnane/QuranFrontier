#!/usr/bin/env python3.14
"""D-T1 out-of-sample calibration of the 3-isogeny descent (archived, reproducible).

Inputs : curves.tsv, written by build_list.gp (PARI elldata, N <= 2500, rank <= 1, 3 | #tors).
Code   : frozen_tool/sha3_isogeny_descent.py = byte-identical copy of the committed
         tooling/sha3_isogeny_descent.py at commit 3d4280cd (HEAD 0ea6d00a; sha256 6d8b48e0...).
         Another session was editing the live tooling file during this work, so the frozen
         copy is the default. Set DT1_TOOL=live to import tooling/ instead.
         Called unchanged through run(label, a, T, given) with the elldata rank and
         generators (family mode), as the review's runcal.py did.
Output : results.jsonl (one record per curve, in input order), run_log.json.

Comparison with analytic Sha (PARI lfun/ellbsd, columns shaE/shaEp of curves.tsv):
  v = v_3(Sha_an).  The descent excess is dim Sha(E)[phi] + dim Sha(E')[phihat].
  From 0 -> Sha(E)[phi] -> Sha(E)[3] -> Sha(E')[phihat] and its mirror,
      max(d(E), d(E')) <= excess <= d(E) + d(E'),   d(X) = dim_F3 Sha(X)[3].
  If Sha_an is the true order and v <= 2, then d = v (Cassels-Tate: order 9 means (Z/3)^2).
  Checks per curve:
    C1 excess == 0  <=>  3 does not divide Sha_an(E) * Sha_an(E')
    C2 (when v_E, v_E' <= 2) max(v_E, v_E') <= excess <= v_E + v_E'
    C3 excess is even
    C4 every local span meets the Schaefer size, no error
  These are consistency checks against analytic Sha, conditional on BSD for the 3-part.
  They do not prove anything about BSD, which stays OPEN.

Usage: python3.14 run_out_of_sample.py [--workers 8]
"""
from __future__ import annotations

import argparse
import hashlib
import os
import json
import platform
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = HERE.parents[1]
TOOL_DIR = (M / "tooling") if os.environ.get("DT1_TOOL") == "live" else (HERE / "frozen_tool")
TOOL = TOOL_DIR / "sha3_isogeny_descent.py"
sys.path.insert(0, str(TOOL_DIR))
import sha3_isogeny_descent as D  # noqa: E402

KEEP = ("excess", "dim_sel_phihat", "dim_sel_phi", "r_plus_1", "all_local_spans_meet_formula",
        "cassels_ratio_exp", "isogenous_Ep", "minimal_scaling_u", "S", "conclusion", "digest")


def v3(n: int) -> int:
    k = 0
    while n % 3 == 0:
        n //= 3
        k += 1
    return k


def parse(line: str) -> dict:
    f = line.rstrip("\n").split("\t")
    return {"label": f[0], "a": json.loads(f[1]), "T": json.loads(f[2]), "rank": int(f[3]),
            "gens": f[4], "Ep_label": f[5], "Ep_a": json.loads(f[6]), "Ep_rank": int(f[7]),
            "sha_an_E": int(f[9]), "sha_an_Ep": int(f[10]),
            "sha_round_err_E": float(f[11].replace(" ", "")),
            "sha_round_err_Ep": float(f[12].replace(" ", ""))}


def work(args):
    idx, c = args
    rec = dict(c)
    rec["index"] = idx
    t0 = time.time()
    try:
        res = D.run(c["label"], c["a"], c["T"], {"rank": c["rank"], "gens": c["gens"]})
        rec.update({k: res[k] for k in KEEP})
    except Exception as ex:  # recorded, never hidden
        rec["error"] = repr(ex)[:500]
    rec["seconds"] = round(time.time() - t0, 3)
    vE, vP = v3(c["sha_an_E"]), v3(c["sha_an_Ep"])
    rec["v3_sha_an_E"], rec["v3_sha_an_Ep"] = vE, vP
    if "error" not in rec:
        ex = rec["excess"]
        c1 = (ex == 0) == (vE == 0 and vP == 0)
        c2 = (max(vE, vP) <= ex <= vE + vP) if (vE <= 2 and vP <= 2) else None
        c3 = ex % 2 == 0
        c4 = bool(rec["all_local_spans_meet_formula"])
        rec["checks"] = {"C1_zero_iff_no_3": c1, "C2_bounds": c2, "C3_even": c3, "C4_spans": c4}
        rec["match"] = c1 and (c2 is not False) and c3 and c4
    else:
        rec["match"] = False
    return rec


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    curves = [parse(l) for l in (HERE / "curves.tsv").read_text().splitlines() if l.strip()]
    tool_hash0 = sha256(TOOL)
    gp_ver = subprocess.run([D.GP, "-q"], input="print(version());quit;", capture_output=True,
                            text=True).stdout.strip()
    git_head = subprocess.run(["git", "-C", str(M), "rev-parse", "HEAD"], capture_output=True,
                              text=True).stdout.strip()
    committed = subprocess.run(["git", "-C", str(M), "show",
                                "HEAD:research/cqrf/problems/millennium/tooling/sha3_isogeny_descent.py"],
                               capture_output=True).stdout
    committed_hash = hashlib.sha256(committed).hexdigest()
    t0 = time.time()
    with Pool(a.workers) as pool:
        recs = pool.map(work, list(enumerate(curves)), chunksize=4)
    wall = time.time() - t0
    tool_hash1 = sha256(TOOL)
    with open(HERE / "results.jsonl", "w") as f:
        for r in recs:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    log = {
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
        "wall_seconds": round(wall, 1), "workers": a.workers,
        "sum_curve_seconds": round(sum(r["seconds"] for r in recs), 1),
        "n_curves": len(recs),
        "python": sys.version.split()[0], "platform": platform.platform(),
        "pari_gp": gp_ver, "gp_path": D.GP, "descent_schema": D.SCHEMA,
        "descent_tool": str(TOOL.relative_to(M)), "descent_module_file": D.__file__, "descent_tool_sha256_start": tool_hash0,
        "descent_tool_sha256_end": tool_hash1, "git_head": git_head,
        "committed_tool_sha256_at_HEAD": committed_hash,
        "descent_tool_equals_committed": tool_hash0 == committed_hash == tool_hash1,
        "curves_tsv_sha256": sha256(HERE / "curves.tsv"),
    }
    (HERE / "run_log.json").write_text(json.dumps(log, indent=1))
    print(json.dumps(log, indent=1))
    return 0 if tool_hash0 == tool_hash1 else 3


if __name__ == "__main__":
    sys.exit(main())
