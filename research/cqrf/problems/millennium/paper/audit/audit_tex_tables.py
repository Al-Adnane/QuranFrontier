#!/usr/bin/env python3.14
"""Parse the tables of paper/sha3_family_note.tex and compare every cell with the primary files.

Tables: tab:three (line 74-76), tab:splits (194-199), tab:rank3 (223-238), tab:rank0 (261-266),
Appendix C local types (371-411), and the 28 rank-1 control labels (line 285).
Prints MATCH / MISMATCH per row with the tex line number.
"""
import json
import re
from collections import Counter
from pathlib import Path

M = Path(__file__).resolve().parents[2]
TEX = (M / "paper/sha3_family_note.tex").read_text().split("\n")
FAM = M / "evidence/sha3_family_2026-12-27"
R = {json.loads(l)["label"]: json.loads(l) for l in open(FAM / "results.jsonl")}
C1 = {json.loads(l)["label"]: json.loads(l) for l in open(M / "evidence/sha3_positive_rank_controls_2026-12-27/results.jsonl")}
n_ok = n_bad = 0


def rep(line, what, ok, detail=""):
    global n_ok, n_bad
    n_ok += ok
    n_bad += not ok
    print(f"L{line}\t{'MATCH' if ok else 'MISMATCH'}\t{what}\t{detail}")


def ints(s):
    return [int(x) for x in re.findall(r"-?\d+", s)]


# Table 1 (tab:three) and Table 3 (tab:rank3)
for i, l in enumerate(TEX, 1):
    m = re.match(r"^(\d+[a-z]+\d+) & \$\[([-\d,]+)\]\$ & \$\(([-\d]+),([-\d]+)\)\$ & (.*)\\\\$", l.strip())
    if not m or m.group(1) not in R:
        continue
    lab = m.group(1)
    r = R[lab]
    a = ints(m.group(2))
    T = [int(m.group(3)), int(m.group(4))]
    rest = [x.strip() for x in m.group(5).split("&")]
    ok = a == r["a"] and T == r["T"]
    det = f"a={a} T={T}"
    if len(rest) == 4:  # Table 1: r & S & (phi,phihat) & r+1
        rk = int(rest[0])
        S = ints(rest[1])
        sp = ints(rest[2])
        rp1 = int(rest[3])
        ok = ok and rk == r["rank"] and S == r["S"] and sp == [r["dim_sel_phi"], r["dim_sel_phihat"]] and rp1 == r["rank"] + 1
        det += f" r={rk} S={S} split={sp} r+1={rp1}"
    else:  # Table 3: S & split
        S = ints(rest[0])
        sp = ints(rest[1])
        ok = ok and S == r["S"] and sp == [r["dim_sel_phi"], r["dim_sel_phihat"]] and r["rank"] == 3
        det += f" S={S} split={sp}"
    rep(i, f"row {lab}", ok, det + f" | RES a={r['a']} T={r['T']} S={r['S']} split=({r['dim_sel_phi']},{r['dim_sel_phihat']}) r={r['rank']}")

# number of rows in Table 3 = all rank-3 curves?
rank3_tex = set()
for i in range(217, 243):
    m = re.match(r"^(\d+[a-z]+\d+) &", TEX[i - 1].strip())
    if m:
        rank3_tex.add(m.group(1))
rank3_res = {l for l, r in R.items() if r["rank"] == 3}
rep(216, "Table 3 lists exactly the rank-3 curves of RES", rank3_tex == rank3_res, f"tex {len(rank3_tex)} res {len(rank3_res)}")

# Table 2 (tab:splits)
cnt = Counter((r["rank"], r["dim_sel_phi"], r["dim_sel_phihat"]) for r in R.values())
for i, l in enumerate(TEX, 1):
    m = re.match(r"^(\d) & \$\((\d),(\d)\)\$ & (\d+) & (\d)\\\\$", l.strip())
    if m:
        k = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        rep(i, f"split rank {k[0]} ({k[1]},{k[2]})", cnt[k] == int(m.group(4)) and int(m.group(5)) == 0,
            f"tex {m.group(4)} RES {cnt[k]}")

# Appendix C
KOD = {"I_0": 1, "II": 2, "III": 3, "IV": 4, "II^*": -2, "III^*": -3, "IV^*": -4}


def kcode(s):
    s = s.replace("\\mathrm", "").replace("{", "").replace("}", "").replace("$", "").strip()
    if s in KOD:
        return KOD[s]
    m = re.match(r"I_(\d+)(\^\*)?$", s)
    n = int(m.group(1))
    if m.group(2):
        return -1 if n == 0 else -4 - n
    return 1 if n == 0 else 4 + n


types = Counter()
d3 = {}
for r in R.values():
    N = int(re.match(r"\d+", r["label"]).group(0))
    v = 0
    while N % 3 == 0:
        N //= 3
        v += 1
    l3 = r["local3"]
    k = (v, l3["kodaira_E"], l3["kodaira_Ep"], l3["c_E"], l3["c_Ep"])
    types[k] += 1
    d3.setdefault(k, set()).add(l3["dim_alpha_formula"])
seen = set()
for i in range(371, 412):
    l = TEX[i - 1].strip()
    parts = [p.strip() for p in l.rstrip("\\").split("&")]
    if len(parts) != 7:
        continue
    k = (int(parts[0]), kcode(parts[1]), kcode(parts[2]), int(parts[3]), int(parts[4]))
    seen.add(k)
    ok = types.get(k) == int(parts[5]) and d3.get(k) == {int(parts[6])}
    rep(i, f"type {k}", ok, f"tex n={parts[5]} d3={parts[6]} | RES n={types.get(k)} d3={d3.get(k)}")
rep(363, "Appendix C rows = all types in RES", seen == set(types), f"tex {len(seen)} res {len(types)}")

# Table 4 rank-0 controls
for i, l in enumerate(TEX, 1):
    m = re.match(r"^(\d+[a-z]+\d+) & \$\((\d),(\d)\)\$ & (\d) & ", l.strip())
    if m and m.group(1) not in R:
        f = M / f"evidence/sha3_isogeny_descent_ctrl_{m.group(1)}.json"
        d = json.load(open(f))
        ok = [d["dim_sel_phi"], d["dim_sel_phihat"], d["excess"]] == [int(m.group(2)), int(m.group(3)), int(m.group(4))]
        rep(i, f"ctrl0 {m.group(1)}", ok, f"tex ({m.group(2)},{m.group(3)}) ex {m.group(4)} | json ({d['dim_sel_phi']},{d['dim_sel_phihat']}) ex {d['excess']}")

# line 285: 28 rank-1 labels with split groups
l285 = TEX[284]
a, b = l285.split("(split $(4,0)$)")
g40 = re.findall(r"\d+[a-z]+\d+", a)
g31 = re.findall(r"\d+[a-z]+\d+", b)
res40 = sorted(l for l, c in C1.items() if (c["dim_sel_phi"], c["dim_sel_phihat"]) == (4, 0))
res31 = sorted(l for l, c in C1.items() if (c["dim_sel_phi"], c["dim_sel_phihat"]) == (3, 1))
rep(285, "17 labels split (4,0)", sorted(g40) == res40 and len(g40) == 17, f"tex {len(g40)}")
rep(285, "11 labels split (3,1)", sorted(g31) == res31 and len(g31) == 11, f"tex {len(g31)}")
three = ["296478o3", "344043j3", "395343g3"]
rep(281, "3 generator cases are among the (3,1) group", all(x in res31 for x in three))
print(f"TOTAL\tMATCH {n_ok}\tMISMATCH {n_bad}")
