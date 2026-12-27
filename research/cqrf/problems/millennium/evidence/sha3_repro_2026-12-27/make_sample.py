"""Seeded sample of 200 family labels (seed 20261227) plus all 28 rank-1 controls."""
import random, sys
fam, ctrl, out = sys.argv[1:4]
lines = [l for l in open(fam) if l.strip()]
idx = sorted(random.Random(20261227).sample(range(len(lines)), 200))
with open(out, "w") as f:
    for i in idx:
        f.write(lines[i])
    for l in open(ctrl):
        if l.strip():
            f.write(l)
