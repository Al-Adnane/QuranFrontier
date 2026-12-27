#!/usr/bin/env python3.14
"""Summarise evidence/sha3_family_2026-12-27/results.jsonl (from sha3_family_run.py)."""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict

KOD = {1: "I0", 2: "II", 3: "III", 4: "IV", -1: "I0*", -2: "II*", -3: "III*", -4: "IV*"}


def kod(k: int) -> str:
    if k in KOD:
        return KOD[k]
    return f"I{k-4}" if k > 4 else f"I{-k-4}*"


def v3(n: int) -> int:
    v = 0
    while n % 3 == 0:
        n //= 3; v += 1
    return v


def main(path: str) -> None:
    R = [json.loads(l) for l in open(path)]
    ok = [r for r in R if "error" not in r]
    err = [r for r in R if "error" in r]
    print(f"records {len(R)}; completed {len(ok)}; errors {len(err)}")
    for r in err[:20]:
        print("  ERROR", r["label"], r["error"][:160])
    print("rank distribution:", dict(Counter(r["rank"] for r in ok)))
    print("excess distribution:", dict(Counter(r["excess"] for r in ok)))
    print("excess by rank:", {k: dict(v) for k, v in
                              {rk: Counter(r["excess"] for r in ok if r["rank"] == rk)
                               for rk in sorted({r["rank"] for r in ok})}.items()})
    print("parity_ok false:", [r["label"] for r in ok if not r["parity_ok"]][:30],
          "count", sum(not r["parity_ok"] for r in ok))
    print("rank parity vs root number false:", sum(not r["rank_parity_ok"] for r in ok))
    print("spans_ok false:", [r["label"] for r in ok if not r["spans_ok"]][:30],
          "count", sum(not r["spans_ok"] for r in ok))
    print("(dim Sel^phi, dim Sel^phihat) by rank:")
    for rk in sorted({r["rank"] for r in ok}):
        print("  rank", rk, dict(Counter((r["dim_sel_phi"], r["dim_sel_phihat"]) for r in ok if r["rank"] == rk)))
    # local picture at 3
    tab = defaultdict(lambda: Counter())
    for r in ok:
        N = r["conductors"]
        Nint = int(N.strip("[]").split(",")[0])
        l3 = r["local3"]
        key = (v3(Nint), kod(l3["kodaira_E"]), kod(l3["kodaira_Ep"]), l3["c_E"], l3["c_Ep"])
        tab[key][l3["dim_alpha_formula"]] += 1
    print("local picture at 3: (v3(N), Kodaira E, Kodaira E', c3(E), c3(E')) -> {dim alpha image at 3: count}")
    for key in sorted(tab, key=lambda k: (k[0], -sum(tab[k].values()))):
        print("  ", key, dict(tab[key]))
    deterministic = all(len(c) == 1 for c in tab.values())
    print("dim alpha at 3 determined by (v3(N), Kodaira E, Kodaira E', c3 pair):", deterministic)
    pos = [r for r in ok if r["excess"] != 0]
    print("nonzero excess:", len(pos))
    for r in pos:
        print("  ", r["label"], "rank", r["rank"], "excess", r["excess"], "Sel", (r["dim_sel_phi"], r["dim_sel_phihat"]),
              "local3", r["local3"])


if __name__ == "__main__":
    main(sys.argv[1])
