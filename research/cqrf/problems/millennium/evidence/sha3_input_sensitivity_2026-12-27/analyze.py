#!/usr/bin/env python3
"""Parse gp logs from runs/, compare to stored family data, build the sensitivity audit."""
import json, os, re, sys
from fractions import Fraction
from collections import defaultdict

BASE = "/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27"
SCRATCH = "/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/t1_sensitivity"
RUNS = os.path.join(SCRATCH, "runs")

def v3(s):
    f = Fraction(s); n, d = f.numerator, f.denominator; e = 0
    while n % 3 == 0 and n: n //= 3; e += 1
    while d % 3 == 0: d //= 3; e -= 1
    return e

def parse_log(path):
    d = {}
    for line in open(path):
        if line.startswith("#"): continue
        if "\t" in line:
            k, v = line.split("\t", 1)
            d[k.strip()] = v.strip()
    return d

def parse_pts(s):
    """'[[34, -14], [31, 19]]' -> {(34,-14),(31,19)}"""
    s = s.strip()
    if not s.startswith("["): return None
    out = set()
    for m in re.finditer(r"\[\s*(-?\d+)\s*,\s*(-?\d+)\s*\]", s):
        out.add((int(m.group(1)), int(m.group(2))))
    return out

def parse_vec(s):
    """'[3, 3, 0]' -> [3,3,0]; '[[2, 3, 0, 2], ...]' handled separately"""
    return [int(x) for x in re.findall(r"-?\d+", s)]

def parse_nested(s):
    """'[2, -6, [1, 0, 0, 0], 4]' -> ['2','-6','[1, 0, 0, 0]','4'] (top-level split)"""
    s = s.strip()
    assert s[0] == "[" and s[-1] == "]", s
    inner = s[1:-1]
    parts = []; depth = 0; cur = ""
    for ch in inner:
        if ch == "[": depth += 1; cur += ch
        elif ch == "]": depth -= 1; cur += ch
        elif ch == "," and depth == 0: parts.append(cur.strip()); cur = ""
        else: cur += ch
    if cur.strip(): parts.append(cur.strip())
    return parts

fam = {}
for line in open(os.path.join(BASE, "family_list.tsv")):
    p = line.rstrip("\n").split("\t")
    if len(p) < 7: continue
    fam[p[0]] = {"model": p[1], "T": p[2], "rank": int(p[3]), "gens": p[4],
                 "rootno": p[5], "torsion": p[6]}
res = {}
for line in open(os.path.join(BASE, "results.jsonl")):
    r = json.loads(line)
    res[r["label"]] = r

def analyze_rank(prefix, bounds):
    rows = []
    for fn in sorted(os.listdir(RUNS)):
        if not fn.startswith(prefix + "_") or not fn.endswith(".log"): continue
        lab = fn[len(prefix) + 1:-4]
        d = parse_log(os.path.join(RUNS, fn))
        if "LABEL" not in d: continue
        gin = parse_pts(fam[lab]["gens"])
        row = {"label": lab, "rank_table": fam[lab]["rank"], "gens_in": sorted(gin) if gin else None}
        for b in bounds:
            key = "SAT%d" % b
            if key in d:
                out = parse_pts(d[key])
                same = (out == gin)
                row[key] = {"returned": sorted(out) if out else None, "same_as_input": same}
        if "RANK" in d:
            rv = parse_vec(d["RANK"])
            row["ellrank"] = {"lower": rv[0], "upper": rv[1], "s": rv[2] if len(rv) > 2 else None}
        rows.append(row)
    return rows

def analyze_p3():
    rows = []
    for fn in sorted(os.listdir(RUNS)):
        if not fn.startswith("p3_") or not fn.endswith(".log"): continue
        lab = fn[3:-4]
        d = parse_log(os.path.join(RUNS, fn))
        if "LABEL" not in d: continue
        st = res[lab]
        l3 = st["local3"]
        loc3 = st["local"].get("3", {})
        row = {"label": lab, "rank": st["rank"]}
        # torsion check
        row["ON"] = d.get("ON"); row["ORD"] = d.get("ORD")
        # conductors
        if "N" in d:
            nv = parse_vec(d["N"]); row["N"] = nv
            row["conductor_match"] = (nv[0] == nv[1] == nv[2])
        # u scaling
        uE = d.get("UE"); uP = d.get("UP")
        row["u_recomputed"] = {"E": uE, "Ep": uP}
        row["u_stored"] = st["u"]
        row["u_match"] = (uE == st["u"]["E"] and uP == st["u"]["Ep"])
        # local at 3 (working model): elllocalred returns [f,kod,change,c]
        if "LOC3_E" in d:
            ev = parse_nested(d["LOC3_E"]); row["kod_E"] = int(ev[1]); row["c_E"] = int(ev[3])
        if "LOC3_EP" in d:
            ev = parse_nested(d["LOC3_EP"]); row["kod_Ep"] = int(ev[1]); row["c_Ep"] = int(ev[3])
        # minimal model
        if "LOC3_E_MIN" in d:
            ev = parse_nested(d["LOC3_E_MIN"]); row["c_E_min"] = int(ev[3]); row["kod_E_min"] = int(ev[1])
        if "LOC3_EP_MIN" in d:
            ev = parse_nested(d["LOC3_EP_MIN"]); row["c_Ep_min"] = int(ev[3]); row["kod_Ep_min"] = int(ev[1])
        if "UE_MIN" in d: row["uE_min"] = d["UE_MIN"]
        if "UP_MIN" in d: row["uP_min"] = d["UP_MIN"]
        # stored
        row["c_E_stored"] = l3["c_E"]; row["c_Ep_stored"] = l3["c_Ep"]
        row["kod_E_stored"] = l3["kodaira_E"]; row["kod_Ep_stored"] = l3["kodaira_Ep"]
        row["dim_stored"] = l3["dim_alpha_formula"]
        row["span_stored"] = l3["sampled_span_size"]
        # recompute dim = v3(cE) - v3(cEp) + 1 + v3(uE) - v3(uEp)
        if "c_E" in row and "c_Ep" in row and uE is not None and uP is not None:
            dim = v3(str(row["c_E"])) - v3(str(row["c_Ep"])) + 1 + v3(uE) - v3(uP)
            row["dim_recomputed"] = dim
            row["dim_match"] = (dim == l3["dim_alpha_formula"])
            row["span_recomputed"] = 3 ** dim
            row["span_match"] = (3 ** dim == l3["sampled_span_size"])
            # local["3"] cross
            if loc3:
                row["loc3_c_E_match"] = (loc3.get("c_E") == row["c_E"])
                row["loc3_c_Ep_match"] = (loc3.get("c_Ep") == row["c_Ep"])
                row["loc3_dim_match"] = (loc3.get("dim_alpha_formula") == dim)
        # subset membership: v3(uEp)-v3(uE) == 1
        if uE is not None and uP is not None:
            row["phi0N_is_3"] = (v3(uP) - v3(uE) == 1)
        rows.append(row)
    return rows

def mismatches(rows):
    mm = []
    for r in rows:
        bad = []
        if r.get("ON") != "1" or r.get("ORD") != "3": bad.append("torsion")
        if r.get("conductor_match") is False: bad.append("conductor")
        if r.get("u_match") is False: bad.append("u")
        if r.get("c_E_stored") is not None and r.get("c_E") != r["c_E_stored"]: bad.append("c_E")
        if r.get("c_Ep_stored") is not None and r.get("c_Ep") != r["c_Ep_stored"]: bad.append("c_Ep")
        if r.get("kod_E_stored") is not None and r.get("kod_E") != r["kod_E_stored"]: bad.append("kod_E")
        if r.get("kod_Ep_stored") is not None and r.get("kod_Ep") != r["kod_Ep_stored"]: bad.append("kod_Ep")
        if r.get("dim_match") is False: bad.append("dim")
        if r.get("span_match") is False: bad.append("span")
        if r.get("phi0N_is_3") is False: bad.append("phi0N")
        if r.get("c_E_min") is not None and r.get("c_E") is not None and r["c_E_min"] != r["c_E"]: bad.append("c_E_min!=c_E")
        if r.get("c_Ep_min") is not None and r.get("c_Ep") is not None and r["c_Ep_min"] != r["c_Ep"]: bad.append("c_Ep_min!=c_Ep")
        if r.get("kod_E_min") is not None and r.get("kod_E") is not None and r["kod_E_min"] != r["kod_E"]: bad.append("kod_E_min!=kod_E")
        if r.get("kod_Ep_min") is not None and r.get("kod_Ep") is not None and r["kod_Ep_min"] != r["kod_Ep"]: bad.append("kod_Ep_min!=kod_Ep")
        if bad: mm.append((r["label"], bad))
    return mm

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    out = {}
    if mode in ("all", "rank3"):
        out["rank3"] = analyze_rank("rank3", [10000, 100000])
    if mode in ("all", "rank2"):
        out["rank2"] = analyze_rank("rank2", [10000])
    if mode in ("all", "p3"):
        out["p3"] = analyze_p3()
        out["p3_mismatches"] = mismatches(out["p3"])
    json.dump(out, open(os.path.join(SCRATCH, "analysis_%s.json" % mode), "w"), indent=1, default=str)
    # summary
    if "rank3" in out:
        r3 = out["rank3"]
        print("RANK3: %d curves" % len(r3))
        for r in r3:
            s10 = r.get("SAT10000", {}); s100 = r.get("SAT100000", {})
            er = r.get("ellrank", {})
            print("  %s rank_tbl=%s sat10k_same=%s sat100k_same=%s ellrank=%s" % (
                r["label"], r["rank_table"], s10.get("same_as_input"), s100.get("same_as_input"),
                [er.get("lower"), er.get("upper"), er.get("s")]))
    if "rank2" in out:
        r2 = out["rank2"]
        nsame = sum(1 for r in r2 if r.get("SAT10000", {}).get("same_as_input"))
        print("RANK2: %d curves, sat10k same-as-input: %d, changed: %d" % (len(r2), nsame, len(r2) - nsame))
        rankok = sum(1 for r in r2 if r.get("ellrank", {}).get("lower") == r.get("ellrank", {}).get("upper") == 2)
        print("  ellrank lower==upper==2: %d / %d" % (rankok, len(r2)))
        for r in r2:
            if not r.get("SAT10000", {}).get("same_as_input", True):
                print("  CHANGED:", r["label"], r.get("SAT10000"))
            er = r.get("ellrank", {})
            if er.get("lower") != 2 or er.get("upper") != 2:
                print("  RANK-ODD:", r["label"], er)
    if "p3" in out:
        print("P3: %d curves, mismatches: %d" % (len(out["p3"]), len(out["p3_mismatches"])))
        for lab, bad in out["p3_mismatches"]:
            print("  MISMATCH", lab, bad)