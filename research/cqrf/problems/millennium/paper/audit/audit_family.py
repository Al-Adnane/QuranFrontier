#!/usr/bin/env python3.14
"""Recompute every family-level number of paper/sha3_family_note.tex from the primary files.

Read-only. Prints one line per check: KEY <tab> value. Run from anywhere:
    python3.14 -I paper/audit/audit_family.py > paper/audit/audit_family.out
"""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

M = Path(__file__).resolve().parents[2]
FAM = M / "evidence/sha3_family_2026-12-27"
CTRL = M / "evidence/sha3_positive_rank_controls_2026-12-27"
REPRO = M / "evidence/sha3_repro_2026-12-27"


def out(k, v):
    print(f"{k}\t{v}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


R = [json.loads(l) for l in open(FAM / "results.jsonl") if l.strip()]
labels = [r["label"] for r in R]
out("records", len(R))
out("distinct_labels", len(set(labels)))
out("errors", sum(1 for r in R if "error" in r))
out("rank_dist", dict(Counter(r["rank"] for r in R)))


def cls(lab):
    return re.match(r"(\d+[a-z]+)", lab).group(1)


def cond(lab):
    return int(re.match(r"(\d+)", lab).group(1))


out("isogeny_classes", len({cls(l) for l in labels}))
out("torsion_dist", dict(Counter(r["torsion"] for r in R)))
out("excess_dist", dict(Counter(r["excess"] for r in R)))
splits = Counter((r["rank"], r["dim_sel_phi"], r["dim_sel_phihat"]) for r in R)
out("splits_(rank,phi,phihat)", dict(sorted(splits.items())))
out("root_number_by_rank", dict(Counter((r["rank"], r["root_number"]) for r in R)))
cs = [cond(l) for l in labels]
out("conductor_min_max", (min(cs), max(cs)))
out("max_S_size", max(len(r["S"]) for r in R))
out("S_size_dist", dict(sorted(Counter(len(r["S"]) for r in R).items())))
out("seconds_sum", round(sum(r["seconds"] for r in R), 1))
out("parity_ok_all", all(r["parity_ok"] for r in R))
out("rank_parity_ok_all", all(r["rank_parity_ok"] for r in R))
out("spans_ok_all", all(r["spans_ok"] for r in R))
span_eq = all(v["sampled_span_size"] == 3 ** v["dim_alpha_formula"] for r in R for v in r["local"].values())
out("every_local_span_eq_3^formula", span_eq)
out("u_E_values", dict(Counter(r["u"]["E"] for r in R)))
out("u_Ep_values(phi'(0)_N)", dict(Counter(r["u"]["Ep"] for r in R)))
# phi'(0)_N = u_Ep/u_E
out("phi0N_values", dict(Counter(int(r["u"]["Ep"]) // int(r["u"]["E"]) for r in R)))
# 3 in S always
out("3_in_every_S", all(3 in r["S"] for r in R))
# inverted Cassels ratio: excess_inv = (dim_phihat - c) + dim_phihat - (r+1) where c = cassels exp
inv = []
for r in R:
    c = r["dim_sel_phi"] - r["dim_sel_phihat"]
    phi_inv = r["dim_sel_phihat"] - c
    ex = phi_inv + r["dim_sel_phihat"] - (r["rank"] + 1)
    inv.append(ex)
out("inverted_ratio_negative_excess", sum(1 for e in inv if e < 0))
out("inverted_ratio_excess_dist", dict(sorted(Counter(inv).items())))
out("cassels_ratio_exp_eq_phi_minus_phihat", all(r["cassels_ratio_exp"] == r["dim_sel_phi"] - r["dim_sel_phihat"] for r in R))

# Miller range
small = sorted([l for l in labels if cond(l) < 5000], key=lambda s: (cond(s), s))
out("N<5000_curves", (len(small), small))
out("N<5000_classes", len({cls(l) for l in small}))
out("N>=5000_curves", sum(1 for l in labels if cond(l) >= 5000))
r3_small = [r["label"] for r in R if r["rank"] == 3 and cond(r["label"]) < 5000]
out("rank3_with_N<5000", r3_small)

# local types at 3
def kod(c):
    if c == 1:
        return "I0"
    if c in (2, 3, 4):
        return {2: "II", 3: "III", 4: "IV"}[c]
    if c > 4:
        return f"I{c-4}"
    if c in (-1,):
        return "I0*"
    if c in (-2, -3, -4):
        return {-2: "II*", -3: "III*", -4: "IV*"}[c]
    return f"I{-c-4}*"


types = {}
for r in R:
    v3 = 0
    N = cond(r["label"])
    while N % 3 == 0:
        N //= 3
        v3 += 1
    l3 = r["local3"]
    key = (v3, kod(l3["kodaira_E"]), kod(l3["kodaira_Ep"]), l3["c_E"], l3["c_Ep"])
    types.setdefault(key, Counter())[(l3["dim_alpha_formula"], int(r["u"]["Ep"]))] += 1
out("n_local_types", len(types))
out("d3_constant_within_type", all(len({d for d, _ in c}) == 1 for c in types.values()))
for k in sorted(types, key=lambda k: (k[0], -sum(types[k].values()))):
    out("type", f"{k} n={sum(types[k].values())} (d3,phi0N)={dict(types[k])}")

# named curves and rank-3 table
byl = {r["label"]: r for r in R}
for lab in ["1862a1", "201042o1", "308691b1"]:
    r = byl[lab]
    out("named", f"{lab} a={r['a']} T={r['T']} r={r['rank']} S={r['S']} split=({r['dim_sel_phi']},{r['dim_sel_phihat']}) u={r['u']} local3={r['local3']} tors={r['torsion']}")
out("named_1862a1_local", json.dumps(byl["1862a1"]["local"], sort_keys=True))
for r in sorted([r for r in R if r["rank"] == 3], key=lambda r: cond(r["label"])):
    out("rank3", f"{r['label']} a={r['a']} T={r['T']} S={r['S']} split=({r['dim_sel_phi']},{r['dim_sel_phihat']}) tors={r['torsion']} excess={r['excess']} w={r['root_number']}")

# p = 3 check and rank check
p3 = json.load(open(FAM / "p3_check/p3_comparison.json"))
out("p3_check", {k: p3[k] for k in ("curves", "n_tamagawa_mismatch", "n_scaling_mismatch", "n_dim_mismatch", "phi0_neron_values")})
s3 = json.load(open(FAM / "p3_check/sage_p3.json"))
out("sage_p3_records", len(s3) if isinstance(s3, (list, dict)) else type(s3))
rc = json.load(open(FAM / "rank_check/rank_check_result.json"))
out("rank_check", rc)
# recount the rank-check raw chunk outputs: label r1 r2 s ?
rows = []
for f in sorted((FAM / "rank_check").glob("chunk_*.out")):
    for l in open(f):
        p = l.split()
        if len(p) == 4:
            rows.append(p)
out("rank_chunk_rows", len(rows))
tab = {r["label"]: r["rank"] for r in R}
ok = sum(1 for lab, a, b, s in rows if int(a) == int(b) == tab.get(lab))
out("rank_chunk_r1=r2=table", ok)
out("rank_chunk_s_dist", dict(Counter(s for *_, s in rows)))
out("rank_chunk_labels_eq_family", set(r[0] for r in rows) == set(labels))

# allbigsha comparison
ab = json.load(open(FAM / "allbigsha_comparison.json"))
out("allbigsha", {k: ab[k] for k in ("entries", "family_classes", "rank_distribution", "rank_ge2_sha_values",
                                     "entries_in_family_classes_any_rank", "rank_ge2_with_3_dividing_sha")})
out("allbigsha_source_files", len(ab["source_files"]))
out("allbigsha_rank_sum", sum(ab["rank_distribution"].values()))
out("allbigsha_rank_ge2_entries_count", len(ab["rank_ge2_entries"]))
out("allbigsha_rank_ge2_sha_set", sorted({e["sha"] for e in ab["rank_ge2_entries"]}))
fam_classes = {cls(l) for l in labels}
out("allbigsha_rank_ge2_classes_in_family", [e["label"] for e in ab["rank_ge2_entries"] if e["class"] in fam_classes])

# rank-1 controls
C = [json.loads(l) for l in open(CTRL / "results.jsonl") if l.strip()]
out("ctrl1_records", len(C))
out("ctrl1_excess", dict(Counter(c["excess"] for c in C)))
out("ctrl1_rank", dict(Counter(c["rank"] for c in C)))
out("ctrl1_torsion", dict(Counter(c["torsion"] for c in C)))
out("ctrl1_parity_spans", (all(c["parity_ok"] for c in C), all(c["spans_ok"] for c in C)))
g = {}
for c in C:
    g.setdefault((c["dim_sel_phi"], c["dim_sel_phihat"]), []).append(c["label"])
for k, v in sorted(g.items()):
    out("ctrl1_split", f"{k} n={len(v)} {sorted(v, key=lambda s: (cond(s), s))}")
lab_tsv = [l.split("\t") for l in open(CTRL / "control_labels.tsv") if l.strip()]
out("ctrl1_labels_tsv", (len(lab_tsv), dict(Counter(x[1].strip() for x in lab_tsv))))
out("ctrl1_max_conductor", max(cond(c["label"]) for c in C))

# rank-0 named controls
for f in sorted((M / "evidence").glob("sha3_isogeny_descent_ctrl_*.json")):
    d = json.load(open(f))
    out("ctrl0", f"{d['label']} split=({d['dim_sel_phi']},{d['dim_sel_phihat']}) excess={d['excess']} rank={d['rank']} u={d['minimal_scaling_u']} tors={d['torsion']} tate={d.get('tate_model_E')}")
for f in ["sha3_isogeny_descent_1862a1_E5.json", "sha3_isogeny_descent_201042o1.json", "sha3_isogeny_descent_308691b1.json"]:
    d = json.load(open(M / "evidence" / f))
    out("namedjson", f"{f} split=({d['dim_sel_phi']},{d['dim_sel_phihat']}) excess={d['excess']} tate={d.get('tate_model_E')} Ep={d.get('isogenous_Ep')} basis={d.get('selmer_phihat_basis_exponents_over_S')} S={d['S']} u={d['minimal_scaling_u']}")

# repro sample: how many family curves got the direct Sel^phi check
t2 = [json.loads(l) for l in open(REPRO / "task2_results.jsonl") if l.strip()]
t2labels = [x.get("label") for x in t2]
fam_set = set(labels)
fam_direct = {l.replace("_E5", "") for l in t2labels if l and l.replace("_E5", "") in fam_set}
out("repro_task2_records", len(t2))
out("repro_task2_family_curves_distinct", len(fam_direct))
out("repro_task2_named_in_family", sorted(l for l in fam_direct if l in ("1862a1", "201042o1", "308691b1")))
t1 = [l.strip() for l in open(REPRO / "task1_labels.txt") if l.strip()]
s200 = [l for l in t1 if l in fam_set]
out("repro_task1_family_sample", len(s200))
out("named_in_200_sample", [l for l in ("1862a1", "201042o1", "308691b1") if l in s200])
out("family_minus_directly_checked", len(fam_set) - len(fam_direct))
out("repro_task2_comparison", json.load(open(REPRO / "task2_comparison.json")))
out("repro_task1_comparison", json.load(open(REPRO / "task1_comparison.json")))

# hashes
out("sha_descent", sha(M / "tooling/sha3_isogeny_descent.py"))
out("sha_runner", sha(M / "tooling/sha3_family_run.py"))
out("sha_results", sha(FAM / "results.jsonl"))
out("sha_ctrl_vs_family_scripts", "see CONTROLS_RESULT.md / SHA256SUMS")
out("ctrl_SHA256SUMS", (CTRL / "SHA256SUMS").read_text().strip().replace("\n", " | "))

# 3-adic unit cubes mod 9
out("unit_cubes_mod_9", sorted({pow(u, 3, 9) for u in range(9) if u % 3}))
out("1/7_mod_9", pow(7, -1, 9))
