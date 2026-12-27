#!/usr/bin/env python3.14
"""Write the box (0 <= a1 <= 200, 1 <= a3 <= 2000), shuffled with a fixed seed, as K chunk files.
Spec section 3.1. Processing order is a fixed-seed shuffle so that a run stopped by the
budget covers an unbiased random subset of the box."""
import random, sys
from pathlib import Path
A, B, SEED = 200, 2000, 20261227
out = Path(sys.argv[1]); k = int(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
pairs = [(a1, a3) for a1 in range(0, A + 1) for a3 in range(1, B + 1)]
random.Random(SEED).shuffle(pairs)
(out / "order.tsv").write_text("".join(f"{i}\t{a}\t{b}\n" for i, (a, b) in enumerate(pairs)))
print(len(pairs))
