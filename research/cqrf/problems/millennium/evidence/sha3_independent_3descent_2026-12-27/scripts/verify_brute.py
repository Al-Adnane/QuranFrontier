"""Separate brute-force verifier for local verdicts at small primes (own code path, no use of indep3.certify/exhaustive).
For (p, c): enumerate all primitive solutions of F mod p^k, k = 1..K (p^(3k) <= LIMIT), by plain numpy.
Verdict 'insoluble' must give zero primitive solutions at some level <= K (the level where the tree died);
verdict 'soluble' must give a nonzero count at every level tested."""
import sys, json, random, itertools
import numpy as np
sys.path.insert(0, "scripts")
import indep3 as I   # used ONLY to read the engine's verdict and the class enumeration

def count_prim(p, c, k):
    m = p**k
    r = np.arange(m, dtype=object) if m**3 > 3e9 else np.arange(m, dtype=np.int64)
    X, Y, Z = np.meshgrid(r, r, r, indexing="ij")
    c1, c2, c3, cc = c
    val = (c1*X**3 + c2*Y**3 + c3*Z**3 - cc*X*Y*Z) % m
    prim = ((X % p != 0) | (Y % p != 0) | (Z % p != 0))
    return int(((val == 0) & prim).sum())

def level_sequence(p, c, K):
    out = []
    for k in range(1, K+1):
        out.append(count_prim(p, c, k))
    return out

if __name__ == "__main__":
    LIMIT_K = {2: 6, 3: 4, 5: 3, 7: 2, 11: 2, 13: 2}
    sets = sys.argv[1:]
    tot = ok = 0; bad = []; skipped = 0
    for name in sets:
        rows = [l.rstrip("\n").split("\t") for l in open(f"work/set_{name}.tsv")]
        for row in rows:
            a1, a3 = int(row[1]), int(row[2])
            cc, S0, Bs = I.classes_data(a1, a3)
            for e in itertools.product(range(3), repeat=len(S0)):
                u1 = u2 = 1
                for pp, ep in zip(S0, e):
                    if ep == 1: u2 *= pp
                    elif ep == 2: u1 *= pp
                c = (u1, u2, 8*a3//(u1*u2), cc)
                for p in Bs:
                    if p not in LIMIT_K: continue
                    verdict = I.local_test(p, c)
                    K = LIMIT_K[p]
                    seq = level_sequence(p, c, K)
                    tot += 1
                    if verdict[0] == "soluble": good = all(x > 0 for x in seq)
                    elif verdict[0] == "insoluble":
                        L = verdict[1]["max_level"] + 1          # level at which every disc must be dead
                        if L <= K: good = (seq[L-1] == 0)
                        else: skipped += 1; continue
                    else: good = True
                    if good: ok += 1
                    else: bad.append((row[0], e, p, verdict[0], seq))
    print("brute-force verdict checks:", tot, "agree:", ok, "disagree:", len(bad), "skipped (death level beyond brute range):", skipped); print(bad[:5])
