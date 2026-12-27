#!/usr/bin/env python3.14
"""Count the D-T1 results and compare them, curve by curve, with the review's scratch run.

Reads results.jsonl (this run), review_scratch_copy/cal_results.jsonl (the review's run,
copied unmodified from the session scratchpad) and, if present, sage_crosscheck.json.
Writes summary.json.
"""
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
recs = [json.loads(l) for l in (HERE / "results.jsonl").read_text().splitlines() if l.strip()]
ok = [r for r in recs if "error" not in r]
s = {
    "n_curves": len(recs),
    "n_rank0": sum(r["rank"] == 0 for r in recs),
    "n_rank1": sum(r["rank"] == 1 for r in recs),
    "n_errors": len(recs) - len(ok),
    "errors": [[r["label"], r["error"]] for r in recs if "error" in r],
    "n_all_spans_meet_formula": sum(bool(r["all_local_spans_meet_formula"]) for r in ok),
    "excess_counts": dict(sorted(Counter(r["excess"] for r in ok).items())),
    "n_match_all_checks": sum(r["match"] for r in recs),
    "check_failures": {k: [r["label"] for r in ok if r["checks"][k] is False]
                       for k in ("C1_zero_iff_no_3", "C2_bounds", "C3_even", "C4_spans")},
    "C2_not_applicable": [r["label"] for r in ok if r["checks"]["C2_bounds"] is None],
}
ex0 = [r for r in ok if r["excess"] == 0]
s["excess0_shaE_values"] = dict(Counter(r["sha_an_E"] for r in ex0))
s["excess0_shaEp_values"] = dict(Counter(r["sha_an_Ep"] for r in ex0))
s["excess0_by_rank"] = dict(Counter(r["rank"] for r in ex0))
pos = [r for r in ok if r["excess"] > 0]
s["excess_pos_by_rank"] = dict(Counter(r["rank"] for r in pos))
s["excess_pos_by_(shaE,shaEp)"] = {f"{k[0]},{k[1]}": v for k, v in
                                   Counter((r["sha_an_E"], r["sha_an_Ep"]) for r in pos).items()}
s["excess_pos_by_(shaE,shaEp,dim_sel_phihat,dim_sel_phi)"] = {
    ",".join(map(str, k)): v for k, v in
    Counter((r["sha_an_E"], r["sha_an_Ep"], r["dim_sel_phihat"], r["dim_sel_phi"]) for r in pos).items()}
s["sha_E_is_9"] = sorted(r["label"] for r in pos if r["sha_an_E"] % 3 == 0)
s["sha_E4_Ep36"] = sorted(r["label"] for r in pos if r["sha_an_E"] == 4 and r["sha_an_Ep"] == 36)
s["max_sha_round_err"] = max(max(r["sha_round_err_E"], r["sha_round_err_Ep"]) for r in recs)

# curve-by-curve comparison with the review's scratch run
rev = {}
p = HERE / "review_scratch_copy" / "cal_results.jsonl"
for l in p.read_text().splitlines():
    if l.strip():
        d = json.loads(l)
        rev[d["label"]] = d
mine = {r["label"]: r for r in recs}
diff = []
for lab in sorted(set(rev) | set(mine)):
    a, b = rev.get(lab), mine.get(lab)
    if a is None or b is None:
        diff.append([lab, "missing in " + ("review" if a is None else "this run")])
        continue
    for k in ("excess", "dim_sel_phihat", "dim_sel_phi", "cassels_ratio_exp",
              "all_local_spans_meet_formula", "isogenous_Ep"):
        if a.get(k) != b.get(k):
            diff.append([lab, k, a.get(k), b.get(k)])
    if a["sha_an"] != b["sha_an_E"]:
        diff.append([lab, "sha_an_E", a["sha_an"], b["sha_an_E"]])
s["review_run_n"] = len(rev)
s["review_vs_this_run_differences"] = diff

sc = HERE / "sage_crosscheck.json"
if sc.exists() and sc.stat().st_size:
    d = json.loads(sc.read_text())
    s["sage"] = {k: d[k] for k in ("sage_version", "cremona_db", "n_sage_list", "n_pari_list",
                                   "same_label_set", "same_order", "only_in_sage", "only_in_pari",
                                   "n_compared", "mismatches", "seconds")}
(HERE / "summary.json").write_text(json.dumps(s, indent=1))
print(json.dumps(s, indent=1))
