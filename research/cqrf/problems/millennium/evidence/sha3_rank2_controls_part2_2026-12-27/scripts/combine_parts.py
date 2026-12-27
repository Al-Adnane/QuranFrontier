#!/usr/bin/env python3.14
"""Combine part 1 and part 2 comparison.json (read-only on part 1). Writes combined_comparison.json."""
import json, sys
from collections import Counter
from pathlib import Path
P2 = Path(sys.argv[1]).resolve(); P1 = Path(sys.argv[2]).resolve()
def load(p): return json.load(open(p / "comparison.json"))
parts = {"part1": load(P1), "part2": load(P2)}
def tab(rows):
    cls = Counter(r["class"] for r in rows)
    ok = [r for r in rows if "excess" in r]
    ctr = [r for r in rows if r["oracle"].startswith("control_")]
    return {"curves": len(rows), "classes": dict(cls),
            "by_class_and_forced": dict(Counter(f"{r['class']}|{'forced' if r['forced'] else 'unforced'}" for r in rows)),
            "excess_distribution": dict(sorted(Counter(r["excess"] for r in ok).items())),
            "oracle_distribution": dict(Counter(r["oracle"] for r in rows)),
            "controls_excess_vs_s": dict(Counter(f"e={r['excess']},s={r['s']}" for r in ctr if "excess" in r)),
            "parity_ok_all": all(r["parity_ok"] for r in ok), "rank_parity_ok_all": all(r["rank_parity_ok"] for r in ok),
            "spans_ok_all": all(r["spans_ok"] for r in ok), "t_matches_all": all(r["t_matches_cassels_ratio"] for r in ok),
            "conductor_matches_all": all(r["conductor_matches"] for r in ok),
            "MISS": [r["label"] for r in rows if r["class"] == "MISS"],
            "false_positive": [r["label"] for r in rows if r["class"] == "false_positive"],
            "descent_error": [r["label"] for r in rows if r["class"] == "descent_error"],
            "oracle_positive_unverified": [r["label"] for r in rows if r["class"] == "oracle_positive_unverified"],
            "oracle_unresolved": dict(Counter(r["oracle"] for r in rows if r["class"] == "oracle_unresolved")),
            "controls": sorted((r["label"], r["t"], "forced" if r["forced"] else "unforced", r["s"], r.get("excess"),
                                r.get("dim_sel_phi"), r.get("dim_sel_phihat")) for r in ctr)}
out = {k: tab(v["rows"]) for k, v in parts.items()}
labs = [r["label"] for v in parts.values() for r in v["rows"]]
allrows = parts["part1"]["rows"] + parts["part2"]["rows"]
out["combined"] = tab(allrows); out["combined"]["labels_unique"] = len(set(labs)) == len(labs)
out["bsd_status"] = "OPEN; the oracle (analytic Sha) is BSD-conditional"
(P2 / "combined_comparison.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
