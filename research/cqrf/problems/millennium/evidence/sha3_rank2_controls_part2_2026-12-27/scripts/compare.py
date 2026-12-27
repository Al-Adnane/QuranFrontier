#!/usr/bin/env python3.14
"""Step C: join results.jsonl (descent, blind) to oracle.jsonl and write comparison.json.
Classes (spec section 5), with e = excess and s = v3(Sha_an(E)) + v3(Sha_an(E')) (BSD-conditional):
  detection_success: verified control (s > 0) with e > 0
  MISS:              verified control (s > 0) with e = 0   <- counts against the descent
  false_positive:    e > 0 with oracle negative (s = 0)
  true_negative:     e = 0 with oracle negative
  oracle_positive_unverified / oracle_unresolved / descent_error: reported, not counted."""
import json, sys, hashlib
from collections import Counter
from pathlib import Path
O = Path(sys.argv[1]).resolve()
orc = {json.loads(l)["label"]: json.loads(l) for l in open(O / "oracle.jsonl")}
res = {json.loads(l)["label"]: json.loads(l) for l in open(O / "results.jsonl")}
cand = [l.split("\t")[0] for l in open(O / "candidates.tsv") if l.strip()]
rows, cls = [], Counter()
for k in cand:
    o, r = orc[k], res.get(k)
    row = {"label": k, "N": o["N"], "t": o["t"], "forced": o["forced"], "oracle": o["oracle"],
           "s": o.get("s"), "sha_an_E": o.get("sha_an_E"), "sha_an_Ep": o.get("sha_an_Ep")}
    if r is None or "error" in r:
        row["descent"] = "missing" if r is None else "error: " + r["error"]; c = "descent_error"
    else:
        e = r["excess"]
        row.update({"excess": e, "dim_sel_phi": r["dim_sel_phi"], "dim_sel_phihat": r["dim_sel_phihat"],
                    "cassels_ratio_exp": r["cassels_ratio_exp"], "t_matches_cassels_ratio": r["cassels_ratio_exp"] == o["t"],
                    "parity_ok": r["parity_ok"], "rank_parity_ok": r["rank_parity_ok"], "spans_ok": r["spans_ok"],
                    "conductor_matches": int(json.loads(r["conductors"])[0]) == o["N"]})
        if o["oracle"].startswith("control_"):
            c = "detection_success" if e > 0 else "MISS"
            row["excess_equals_s"] = e == o["s"]
        elif o["oracle"] == "negative":
            c = "false_positive" if e > 0 else "true_negative"
        elif o["oracle"] == "positive_unverified":
            c = "oracle_positive_unverified"
        else:
            c = "oracle_unresolved"
        if o["forced"] and e == 0 and c != "descent_error":
            row["note"] = "forced (|t|>3) but excess 0: impossible by the Cassels formula; check"
    row["class"] = c; cls[c] += 1; rows.append(row)
ok = [r for r in rows if "excess" in r]
summary = {"candidates": len(cand), "results_rows": len(res), "every_candidate_has_row": all(k in res for k in cand),
           "classes": dict(cls),
           "by_class_and_forced": dict(Counter(f"{r['class']}|{'forced' if r['forced'] else 'unforced'}" for r in rows)),
           "parity_ok_all": all(r["parity_ok"] for r in ok), "rank_parity_ok_all": all(r["rank_parity_ok"] for r in ok),
           "spans_ok_all": all(r["spans_ok"] for r in ok), "t_matches_all": all(r["t_matches_cassels_ratio"] for r in ok),
           "conductor_matches_all": all(r["conductor_matches"] for r in ok),
           "excess_distribution": dict(sorted(Counter(r["excess"] for r in ok).items())),
           "controls_excess_vs_s": dict(Counter(f"e={r['excess']},s={r['s']}" for r in rows if r["oracle"].startswith("control_") and "excess" in r)),
           "oracle_sha256": hashlib.sha256((O / "oracle.jsonl").read_bytes()).hexdigest(),
           "results_sha256": hashlib.sha256((O / "results.jsonl").read_bytes()).hexdigest(),
           "bsd_status": "OPEN; the oracle (analytic Sha) is BSD-conditional"}
(O / "comparison.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
print(json.dumps(summary, indent=1))
