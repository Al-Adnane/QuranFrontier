#!/usr/bin/env python3.14
"""Bounded E_t family pilot for the proposed T=10^3 Weiss-Zou/growth sweep.

Family definition used here (matches the discriminant named in the v2 plan):
    E_t : y^2 = x^3 + t*x + 1,   disc(E_t) = -16*(4*t^3 + 27).
Range: -T <= t <= T, default T=1000.

What is actually computed: conductor, root number, torsion order, PARI ellrank
lower/upper bounds and s = rank Sha[2]/2Sha[4]. Full 3-Selmer dimensions are NOT
available in this environment (no Magma/3-descent engine); the output leaves
dim_sel_3 null rather than substituting a proxy. BSD remains OPEN.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research/cqrf/problems/millennium/evidence/weiss_zou_pilot_2026-12-27"
GP = "/opt/homebrew/bin/gp"


def run_gp(tmax: int):
    code = f"""
{{for(t=-{tmax},{tmax},
  E=ellinit([0,0,0,t,1]);
  N=ellglobalred(E)[1];
  w=ellrootno(E);
  to=elltors(E)[1];
  r=ellrank(E);
  write("{OUT}/e_t_raw.tsv", Str(t,"\\t",N,"\\t",w,"\\t",to,"\\t",r[1],"\\t",r[2],"\\t",r[3],"\\t",-16*(4*t^3+27)));
);}}
quit;
"""
    p = OUT / "run.gp"
    p.write_text(code)
    subprocess.run([GP, "-q", "-s", "512M", "-D", "parisizemax=4G", str(p)], check=True)


def main():
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / "e_t_raw.tsv").exists():
        (OUT / "e_t_raw.tsv").unlink()
    run_gp(T)
    rows = []
    for line in open(OUT / "e_t_raw.tsv"):
        if not line.strip():
            continue
        t, N, w, to, r1, r2, s, disc = line.rstrip("\n").split("\t")
        t, N, w, to, r1, r2, s, disc = map(int, (t, N, w, to, r1, r2, s, disc))
        rows.append({"t": t, "N": N, "root_number": w, "torsion": to,
                     "rank_lo": r1, "rank_hi": r2, "sha2_s": s, "disc": disc,
                     "dim_sel_3": None, "dim_sel_3_status": "not_computed_no_3descent_engine"})
    with open(OUT / "e_t.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    summary = {"T": T, "count": len(rows),
               "rank_lo_distribution": {}, "root_number_distribution": {},
               "sha2_s_distribution": {}, "rank_certified_count": 0,
               "delta_3": None,
               "delta_3_status": "NOT COMPUTED: full 3-Selmer required; no Magma/3-descent engine available",
               "root_strata": {}}
    from collections import Counter
    summary["rank_lo_distribution"] = dict(sorted(Counter(r["rank_lo"] for r in rows).items()))
    summary["root_number_distribution"] = dict(sorted(Counter(r["root_number"] for r in rows).items()))
    summary["sha2_s_distribution"] = dict(sorted(Counter(r["sha2_s"] for r in rows).items()))
    summary["rank_certified_count"] = sum(1 for r in rows if r["rank_lo"] == r["rank_hi"])
    # II-2 root-number strata on the computable observations
    for w in (-1, 1):
        sub = [r for r in rows if r["root_number"] == w]
        if sub:
            summary["root_strata"][str(w)] = {
                "count": len(sub),
                "rank_lo_distribution": dict(sorted(Counter(r["rank_lo"] for r in sub).items())),
                "sha2_s_distribution": dict(sorted(Counter(r["sha2_s"] for r in sub).items())),
            }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
