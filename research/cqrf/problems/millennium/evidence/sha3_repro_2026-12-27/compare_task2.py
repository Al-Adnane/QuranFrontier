"""Compare direct Sel^phi / Sel^phihat / excess with stored values (read only here)."""
import json, sys, glob
new, evid = sys.argv[1:3]
stored = {}
for f in glob.glob(evid + "/sha3_isogeny_descent_*.json"):
    d = json.load(open(f)); stored[d["label"]] = ("named", d)
for f, tag in ((evid + "/sha3_family_2026-12-27/results.jsonl", "family"),
               (evid + "/sha3_positive_rank_controls_2026-12-27/results.jsonl", "rank1_control")):
    for l in open(f):
        d = json.loads(l); stored.setdefault(d["label"], (tag, d))
rows, tally = [], {}
for l in open(new):
    r = json.loads(l); tag, s = stored[r["label"]]
    t = tally.setdefault(tag, {"n": 0, "phi_match": 0, "phihat_match": 0, "excess_match": 0,
                               "complete": 0, "errors": 0, "global_norm_cube_fail": 0})
    t["n"] += 1
    if "error" in r:
        t["errors"] += 1; rows.append((r["label"], tag, "ERROR", r["error"])); continue
    t["complete"] += r["complete"]
    t["global_norm_cube_fail"] += (r["global_alpha_norms_are_cubes"] is False)
    a = (r["dim_sel_phi_direct"], r["dim_sel_phihat_direct"], r["excess_direct"])
    b = (s["dim_sel_phi"], s["dim_sel_phihat"], s["excess"])
    t["phi_match"] += a[0] == b[0]; t["phihat_match"] += a[1] == b[1]; t["excess_match"] += a[2] == b[2]
    rows.append((r["label"], tag, a, b, r["complete"]))
mism = [x for x in rows if x[2] == "ERROR" or x[2] != x[3] or not x[4]]
print(json.dumps({"tally": tally, "mismatches_or_incomplete": mism}, indent=1))
with open(new.replace(".jsonl", "_table.tsv"), "w") as f:
    f.write("label\tgroup\tdirect(phi,phihat,excess)\tstored(phi,phihat,excess)\tcomplete\n")
    for x in rows:
        f.write("\t".join(map(str, x)) + "\n")
