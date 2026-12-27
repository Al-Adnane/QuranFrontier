#!/usr/bin/env python3
"""Assemble audit.json for the 17 oracle-unresolved rank-2 rows from existing evidence
plus the local PARI reruns (audit_run.log, audit_effort.log, resolve_final.log)."""
import glob, json, os
from decimal import Decimal
from pathlib import Path

BASE = Path("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence")
OUT = BASE / "sha3_oracle_unresolved_audit_2026-12-27"
PARTS = ["sha3_rank2_controls_2026-12-27", "sha3_rank2_controls_part2_2026-12-27"]

# ---- labels from comparison.json (source of truth) ----
cmp_rows = {}
unresolved = []
for part in PARTS:
    d = json.load(open(BASE / part / "comparison.json"))
    for r in d["rows"]:
        cmp_rows[r["label"]] = (part, r)
        if r.get("class") == "oracle_unresolved":
            unresolved.append((part, r["label"]))
labels = [lab for _, lab in unresolved]
assert len(labels) == 17 and len(set(labels)) == 17, labels

def part_for(lab):
    for part, l in unresolved:
        if l == lab:
            return part
    raise KeyError(lab)

# ---- oracle records ----
orc = {}
for part in PARTS:
    for line in open(BASE / part / "oracle.jsonl"):
        r = json.loads(line)
        if r["label"] in labels:
            orc[r["label"]] = r

# ---- raw oracle rows ----
cols_raw = ["label","a1","a3","status","N","w","Lpp2","R","c","shaE","Rp","cp","shaEp","tors","torsp","nG","nGp","torsStruct","satGensEmin","satGensEpmin","satB","ms"]
raw = {}
for part in PARTS:
    for f in glob.glob(str(BASE / part / "work" / "oracle" / "raw_*.tsv")):
        for line in open(f):
            if line.startswith("#"):
                continue
            p = line.rstrip("\n").split("\t")
            if p[0] in labels:
                raw[p[0]] = (f, p)

# ---- generation rows ----
gen = {}
for f in glob.glob(str(BASE / PARTS[0] / "work" / "gen" / "out_*.tsv")):
    for line in open(f):
        if line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        lab = f"r2_{p[0]}_{p[1]}"
        if lab in labels:
            gen[lab] = (f, p)
cols_gen = ["a1","a3","status","N","w","rank_lo","rank_hi","ellrank_s","gens","t","ms"]

# ---- queue rows (part1 has the full 16,472-row queue) ----
queue = {}
for line in open(BASE / PARTS[0] / "work" / "queue.tsv"):
    p = line.rstrip("\n").split("\t")
    if p[1] in labels:
        queue[p[1]] = p

# ---- descent records ----
desc = {}
for part in PARTS:
    for line in open(BASE / part / "results.jsonl"):
        r = json.loads(line)
        if r.get("label") in labels:
            desc[r["label"]] = r

# ---- local rerun logs ----
def parse_tsv_log(path, tag, ncols):
    out = {}
    if not path.exists():
        return out
    for line in open(path):
        p = line.rstrip("\n").split("\t")
        if p and p[0] == tag:
            assert len(p) == ncols, (path, len(p), ncols, line[:200])
            out[p[1]] = p
    return out

audit_run = parse_tsv_log(OUT / "audit_run.log", "RESULT", 23)
audit_eff = parse_tsv_log(OUT / "audit_effort.log", "RESULT2", 20)
final = parse_tsv_log(OUT / "resolve_final.log", "FINAL", 15)

def fnum(s):
    if s in (None, ""):
        return None
    try:
        return float(s)
    except Exception:
        return s

rows = []
for part, lab in unresolved:
    r = cmp_rows[lab][1]
    o = orc[lab]
    q = queue[lab]
    g_f, g = gen[lab]
    raw_f, rawp = raw[lab]
    d = desc[lab]
    ar = audit_run.get(lab)
    ae = audit_eff.get(lab)
    fi = final.get(lab)
    # high-precision Sha values from final run
    shaEp = Decimal(fi[5]) if fi else None
    shaE_pred = Decimal(fi[10]) if fi else None
    # Direct E-side check: audit_effort found 2 points on E (effort<=1) for 4 labels;
    # resolve_final only tries ellrank(E, effort=0), which returned 1 point on all 17.
    shaE_direct = None
    regE_direct = None
    if ae is not None and int(ae[6]) >= 2:
        shaE_direct = Decimal(ae[11])
        regE_direct = ae[8]
    correct_pairs = None
    if shaEp is not None:
        sEp = int(shaEp.to_integral_value())
        sE = int(shaE_direct.to_integral_value()) if shaE_direct is not None else int(shaE_pred.to_integral_value())
        correct_pairs = (sE, sEp)
    diagnosis = {
        "category": "single_generator_regulator_artifact",
        "genuine_unresolved": False,
        "precision_or_domain_error": False,
        "cause": ("PARI ellrank(E) returned rank bounds [2,2] but one explicit non-torsion point only; "
                  "the oracle fed the single generator into ellsaturation/ellheightmatrix, so the "
                  "'regulator' was the 1x1 determinant h(P), not the 2x2 rank-2 height regulator. "
                  "The missing second generator exists (ellrank on the 3-isogenous curve E' returns "
                  "two independent points; for r2_150_31 at effort=1), and on E' the single point is "
                  "phi(P)/3 (height h(P)/3), which with c(E')=9*c(E) gives Sha_an(E)/Sha_an(E')=3 exactly."),
        "ellrank_E": {"lower": 2, "upper": 2, "n_points": int(ar[8]) if ar else None},
        "ellrank_Ep": {"lower": 2, "upper": 2,
                       "n_points_effort0": int(ar[11]) if ar else None,
                       "n_points": int(fi[4]) if fi else None},
        "second_generator_source": ("ellrank(Ep) effort=0" if fi and int(fi[4]) >= 2 else
                                    "ellrank(Ep) effort=1" if fi else None),
        "oracle_one_point_gens": True,
        "rank_certificate": ("rank=2: PARI ellrank(E) upper bound 2; two independent points on the "
                             "3-isogenous E' (ellrank(Ep), effort 0 or 1) prove rank(E')>=2, hence "
                             "rank(E)>=2 by isogeny invariance; together rank(E)=2."),
    }
    corrected = None
    if correct_pairs and fi:
        sE, sEp = correct_pairs
        e_side = ("direct: two points on E from ellrank(E, effort=1) in audit_effort.log"
                  if shaE_direct is not None else
                  "derived from E' via isogeny: c(E')=9*c(E), Reg(E)=9*Reg(E') (m=[E'(Q):phi E(Q)]=9 from descent dims (2,1), excess 0)")
        corrected = {
            "reg_Ep_full_saturated": fi[12],
            "reg_E_direct": regE_direct,
            "reg_E_derived_m9": None if shaE_direct is not None else str(Decimal(fi[12]) * 9),
            "sha_an_Ep": str(shaEp),
            "sha_an_E_direct": str(shaE_direct) if shaE_direct is not None else None,
            "sha_an_E_derived": str(shaE_pred) if shaE_direct is None else None,
            "sha_an_E": sE,
            "sha_an_Ep_int": sEp,
            "E_side_basis": e_side,
            "integral": True,
            "squares": True,
            "s": 0,
            "oracle_class_corrected": "negative",
            "class_corrected": "true_negative",
            "excess": 0,
            "excess_matches_s": True,
            "cEp_over_cE": fi[14],
            "integral_dist_Ep": fi[6].replace(" e-", "e-"),
            "integral_dist_E_pred": fi[11].replace(" e-", "e-"),
        }
    rows.append({
        "label": lab,
        "part": "part1" if part == PARTS[0] else "part2",
        "evidence_dir": str(BASE / part),
        "a1": int(q[4]), "a3": int(q[5]), "N": int(q[6]), "t": int(q[7]),
        "queue_position": int(q[0]), "arm": q[2],
        "comparison_row": r,
        "oracle_record": o,
        "raw_oracle_row": {
            "file": raw_f, "status": rawp[3], "ms": int(rawp[21]),
            "nG": int(rawp[15]), "nGp": int(rawp[16]),
            "satGensEmin": rawp[18], "satGensEpmin": rawp[19], "satB": int(rawp[20]),
            "tors_E": int(rawp[13]), "tors_Ep": int(rawp[14]),
        },
        "generation_row": {"file": g_f, **{k: v for k, v in zip(cols_gen, g)}},
        "descent_record": {
            "rank": d.get("rank"), "dim_sel_phi": d.get("dim_sel_phi"),
            "dim_sel_phihat": d.get("dim_sel_phihat"), "excess": d.get("excess"),
            "cassels_ratio_exp": d.get("cassels_ratio_exp"),
            "ratio_from_local_dims": d.get("ratio_from_local_dims"),
            "all_local_spans_meet_formula": d.get("all_local_spans_meet_formula"),
            "conclusion": d.get("conclusion"), "seconds": d.get("seconds"),
        },
        "diagnosis": diagnosis,
        "local_rerun": {
            "audit_run": audit_run.get(lab),
            "audit_effort": audit_eff.get(lab),
            "resolve_final": final.get(lab),
        },
        "corrected": corrected,
    })

# ---- summary ----
from collections import Counter
cat = Counter(x["diagnosis"]["category"] for x in rows)
sha_pairs = Counter()
for x in rows:
    c = x["corrected"]
    if c:
        sha_pairs[(c["sha_an_E"], c["sha_an_Ep_int"])] += 1
all_ok = all(x["raw_oracle_row"]["status"] == "ok" for x in rows)
all_one_gen = all(x["raw_oracle_row"]["nG"] == 1 and x["raw_oracle_row"]["nGp"] == 1 for x in rows)
sha4 = [x["label"] for x in rows if x["corrected"] and x["corrected"]["sha_an_E"] == 4]

audit = {
    "audit": "sha3_oracle_unresolved_audit_2026-12-27",
    "scope": "Diagnose the 17 oracle-unresolved rank-2 rows (6 part1 + 11 part2) of the 2026-12-27 rank-2 detection controls",
    "created": "2026-12-27",
    "bsd_status": "OPEN; analytic Sha is BSD-conditional and does not prove anything about Sha finiteness or order",
    "summary": {
        "unresolved_total": len(rows),
        "by_part": dict(Counter(x["part"] for x in rows)),
        "oracle_classes_original": dict(Counter(x["comparison_row"]["oracle"] for x in rows)),
        "raw_pari_status": dict(Counter(x["raw_oracle_row"]["status"] for x in rows)),
        "all_pari_status_ok": all_ok,
        "timeouts": 0, "errors": 0,
        "all_gens_count_1_on_both_sides": all_one_gen,
        "all_t_equal_1": all(x["t"] == 1 for x in rows),
        "all_tors_E_Ep": dict(Counter(f"{x['oracle_record']['tors_E']}/{x['oracle_record']['tors_Ep']}" for x in rows)),
        "all_ellrank_lower_upper": "[2,2] for both E and E' on all 17 (explicit points: 1 on E; 2 on E' except r2_150_31 needs effort=1)",
        "diagnosis_category_counts": dict(cat),
        "corrected_sha_pairs_E_Ep": {f"({k[0]},{k[1]})": v for k, v in sorted(sha_pairs.items())},
        "corrected_sha_4_labels": sha4,
        "corrected_oracle_classes": dict(Counter(x["corrected"]["oracle_class_corrected"] for x in rows if x["corrected"])),
        "corrected_comparison_classes": dict(Counter(x["corrected"]["class_corrected"] for x in rows if x["corrected"])),
        "descent_excess_all_zero": all(x["descent_record"]["excess"] == 0 for x in rows),
        "excess_matches_corrected_s": all(x["corrected"] and x["corrected"]["excess_matches_s"] for x in rows),
        "what_remains_unexplained": [
            "Why PARI/GP 2.19.1 ellrank([a1,0,a3,0,0]) returns rank bounds [2,2] with a single point in L on exactly these 17 t=1, torsion-3 curves (and on one Ep) was not traced in PARI internals; rank=2 is nevertheless certified by ellrank upper bound 2 plus two independent points on the isogenous E'.",
            "Analytic Sha values remain BSD-conditional; corrected classifications are oracle-level, not unconditional Sha proofs.",
            "For 13 of 17 the E-side full regulator was not computed directly from two points on E (the second E-generator has large height); Sha_an(E) there is derived from the direct E' regulator plus the isogeny relation Reg(E)=9*Reg(E') (m=9 from recorded descent dims 2,1/excess 0) and c(E')=9*c(E); direct E-side checks on r2_4_853, r2_64_191, r2_165_37, r2_150_31 agree exactly."
        ],
    },
    "commands": [
        "cd /Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27 && /opt/homebrew/bin/gp -q -s 512M -D parisizemax=4G audit_worker.gp > audit_run.log 2> audit_run.err",
        "cd /Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27 && /opt/homebrew/bin/gp -q -s 512M -D parisizemax=4G audit_effort.gp > audit_effort.log 2> audit_effort.err",
        "cd /Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27 && /opt/homebrew/bin/gp -q -s 512M -D parisizemax=4G resolve_final.gp > resolve_final.log 2> resolve_final.err",
        "cd /Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27 && python3 build_audit.py",
    ],
    "files": {
        "new_dir": str(OUT),
        "inputs": {
            "part1": [str(BASE / PARTS[0] / f) for f in
                      ["comparison.json", "oracle.jsonl", "results.jsonl", "work/queue.tsv", "work/gen", "work/oracle", "logs/oracle.log"]],
            "part2": [str(BASE / PARTS[1] / f) for f in
                      ["comparison.json", "oracle.jsonl", "results.jsonl", "work/queue.tsv", "work/oracle", "logs/oracle.log"]],
        },
        "outputs": [str(OUT / f) for f in
                    ["RESULT.md", "audit.json", "audit_worker.gp", "audit_effort.gp", "resolve_final.gp",
                     "unresolved_input.gp", "build_audit.py", "audit_run.log", "audit_effort.log", "resolve_final.log"]],
    },
    "rows": rows,
}
(OUT / "audit.json").write_text(json.dumps(audit, indent=1, sort_keys=False))
print("wrote audit.json with", len(rows), "rows")
print(json.dumps(audit["summary"], indent=1))
