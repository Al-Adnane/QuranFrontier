"""Compare rerun JSONL with stored JSONL on every shared field except 'seconds'."""
import json, sys
new, fam, ctrl = sys.argv[1:4]
stored = {}
for f, tag in ((fam, "family"), (ctrl, "controls")):
    for l in open(f):
        r = json.loads(l); stored[r["label"]] = (tag, r)
counts = {"family": [0, 0], "controls": [0, 0]}; mism = []; errs = []; nfields = 0
for l in open(new):
    r = json.loads(l)
    if "error" in r: errs.append((r["label"], r["error"]))
    tag, s = stored[r["label"]]
    keys = (set(r) | set(s)) - {"seconds"}
    bad = [k for k in sorted(keys) if r.get(k, "<missing>") != s.get(k, "<missing>")]
    nfields += len(keys)
    counts[tag][0] += 1
    if bad: mism.append((r["label"], bad, {k: (r.get(k), s.get(k)) for k in bad}))
    else: counts[tag][1] += 1
print(json.dumps({"compared": counts, "fields_compared_total": nfields, "errors": errs,
                  "mismatches": mism}, indent=1))
