#!/usr/bin/env python3.14
"""Step A2: filter counts, rank certification (ellrank lower = upper = 2), dedupe by
isomorphism class (j-invariant + minimal model), and the two arms (spec 3.1), fixed before
any Sha is computed. Writes work/filter_counts.json, work/certified.tsv, work/excluded_rank.tsv,
work/duplicates.tsv, work/queue.tsv and PREREGISTRATION.md (hashed in logs/)."""
import json, random, subprocess, sys, hashlib, time
from collections import Counter
from pathlib import Path
O = Path(sys.argv[1]).resolve(); G = O / "work" / "gen"
order = {}
for l in open(O / "work" / "order.tsv"):
    i, a, b = l.split("\t"); order[(int(a), int(b))] = int(i)
rows, done_flags = {}, 0
for f in sorted(G.glob("out_*.tsv")):
    for l in open(f):
        l = l.rstrip("\n")
        if l == "#DONE":
            done_flags += 1; continue
        p = l.split("\t"); key = (int(p[0]), int(p[1]))
        assert key not in rows, ("duplicate row", key)
        rows[key] = p
assert done_flags == 6, done_flags
assert set(rows) == set(order), (len(rows), len(order))
st = Counter(p[2] for p in rows.values())
kept = [p for p in rows.values() if p[2] == "kept"]
cert, excl = [], []
for p in kept:
    lo, hi = int(p[5]), int(p[6])
    (cert if lo == hi == 2 else excl).append(p)
lab = lambda p: f"r2_{p[0]}_{p[1]}"
cert.sort(key=lambda p: order[(int(p[0]), int(p[1]))])
# dedupe
mm_in = O / "work" / "mm_in.gp"; mm_out = O / "work" / "mm_out.tsv"
if mm_out.exists(): mm_out.unlink()
mm_in.write_text("[" + ",".join(f'["{lab(p)}",{p[0]},{p[1]}]' for p in cert) + "]")
run = O / "work" / "mm_run.gp"
run.write_text(f'INFILE="{mm_in}"; OUTFILE="{mm_out}";\nread("{O}/scripts/minmodel.gp");\n')
subprocess.run(["/opt/homebrew/bin/gp", "-q", "-s", "512M", str(run)], check=True)
mm = {}
for l in open(mm_out):
    k, j, m = l.rstrip("\n").split("\t"); mm[k] = (j, m)
seen, uniq, dups = {}, [], []
for p in cert:
    key = mm[lab(p)]
    if key in seen: dups.append((lab(p), seen[key], key[1]))
    else: seen[key] = lab(p); uniq.append(p)
# arms
T = sorted([p for p in uniq if abs(int(p[9])) >= 3], key=lambda p: (-abs(int(p[9])), order[(int(p[0]), int(p[1]))]))
U = list(uniq); random.Random(20261228).shuffle(U)
queue, q = [], set()
for i in range(max(len(T), len(U))):
    for arm, L in (("T", T), ("U", U)):
        if i < len(L) and lab(L[i]) not in q:
            q.add(lab(L[i])); queue.append((arm, i, L[i]))
W = O / "work"
with open(W / "queue.tsv", "w") as f:
    for n, (arm, i, p) in enumerate(queue):
        f.write(f"{n}\t{lab(p)}\t{arm}\t{i}\t{p[0]}\t{p[1]}\t{p[3]}\t{p[9]}\t{p[8]}\n")
with open(W / "certified.tsv", "w") as f:
    for p in uniq: f.write("\t".join([lab(p)] + p) + "\n")
with open(W / "excluded_rank.tsv", "w") as f:
    f.write("label\ta1\ta3\tN\trank_lo\trank_hi\ts2\tt\n")
    for p in excl: f.write(f"{lab(p)}\t{p[0]}\t{p[1]}\t{p[3]}\t{p[5]}\t{p[6]}\t{p[7]}\t{p[9]}\n")
with open(W / "duplicates.tsv", "w") as f:
    f.write("label\tsame_class_as\tminimal_model\n")
    for d in dups: f.write("\t".join(d) + "\n")
rlt2 = [p for p in rows.values() if p[2] == "rank_lt2"]
counts = {"box": "0<=a1<=200, 1<=a3<=2000, 500000<=N<=1e8", "pairs": len(rows),
          "status": dict(st),
          "rank_lt2_with_upper_ge2_unresolved": sum(1 for p in rlt2 if int(p[6]) >= 2),
          "kept_rank_lower_ge2": len(kept), "excluded_rank_not_certified": len(excl),
          "excluded_rank_breakdown": dict(Counter(f"[{p[5]},{p[6]}]" for p in excl)),
          "certified_rank2": len(cert), "duplicates_removed": len(dups), "unique_certified": len(uniq),
          "t_distribution": dict(sorted(Counter(int(p[9]) for p in uniq).items())),
          "arm_T_size(|t|>=3)": len(T), "arm_T_forced(|t|>=5)": sum(1 for p in T if abs(int(p[9])) >= 5),
          "arm_U_permutation_size": len(U), "queue_length": len(queue)}
(W / "filter_counts.json").write_text(json.dumps(counts, indent=1))
print(json.dumps(counts, indent=1))
