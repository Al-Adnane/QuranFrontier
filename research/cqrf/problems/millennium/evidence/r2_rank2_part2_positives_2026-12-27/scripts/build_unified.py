#!/usr/bin/env python3.14
"""Build the unified 17/17 table (10 part-1 + 7 part-2 rank-2 positives) and
verification.json for r2_rank2_part2_positives_2026-12-27.

Read-only on all existing evidence; writes only inside this folder:
  verification.json
  out/unified_table.md   (markdown table fragment used in RESULT.md)
No new mathematics: every number is read from an existing artifact or from the
recomputations recorded in this folder.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
MINE = EVID / "r2_rank2_part2_positives_2026-12-27"
P1 = EVID / "sha3_rank2_controls_2026-12-27"
P1D = P1 / "direct_selmer"
P2D = EVID / "sha3_rank2_part2_direct_2026-12-27"
P2C = EVID / "sha3_rank2_controls_part2_2026-12-27"
E8 = EVID / "r2_rank2_eight_torsors_2026-12-27"

P1_LABELS = ["r2_11_630", "r2_16_546", "r2_17_1932", "r2_29_1610", "r2_29_462",
             "r2_38_1638", "r2_47_1155", "r2_73_1260", "r2_124_239", "r2_159_449"]
P2_LABELS = ["r2_155_1331", "r2_174_1009", "r2_20_910", "r2_24_1365",
             "r2_25_1740", "r2_50_780", "r2_52_1980"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_jsonl(path: Path):
    return [json.loads(l) for l in open(path) if l.strip()]


def by_label(rows):
    d = {}
    for r in rows:
        d[r["label"]] = r
    return d


def canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def norm_direct(r):
    return {k: v for k, v in r.items() if k != "seconds"}


def fmt_K(a: str, b: str) -> str:
    if b == "0":
        return a
    wpart = "w" if b == "1" else (f"{b}w" if b != "-1" else "-w")
    if a == "0":
        return wpart
    return f"{a}+{wpart}" if not wpart.startswith("-") else f"{a}{wpart}"


def render_class_cell(side_group, rec):
    reps = rec["representatives"]
    if side_group == "Sha(E')[3]":
        items = []
        for r in reps:
            e = ",".join(str(x) for x in r["exponents"])
            items.append(f'{r["x_numerator"]}^{{[{e}]}}')
        return ("explicit Q(S,3) classes: " + ", ".join(items) +
                "; 2 reps, verified outside and independent mod rational image")
    items = []
    for r in reps:
        a, b = r["K_value_a_plus_bw"]
        e = ",".join(str(x) for x in r["exponents"])
        items.append(f"({fmt_K(a, b)})^{{[{e}]}}")
    return ("explicit minus-part K(S,3) classes: " + ", ".join(items) +
            "; 2 reps, verified outside and independent mod rational image")


def main() -> int:
    # ---------- load ----------
    p1_ctrl = {}
    for l in open(P1D / "controls.tsv"):
        p = l.rstrip("\n").split("\t")
        p1_ctrl[p[0]] = {"a": json.loads(p[1]), "T": json.loads(p[2]),
                         "rank": int(p[3]), "gens": p[4]}
    p2_ctrl = {}
    for l in open(MINE / "inputs/part2_7.tsv"):
        p = l.rstrip("\n").split("\t")
        p2_ctrl[p[0]] = {"a": json.loads(p[1]), "T": json.loads(p[2]),
                         "rank": int(p[3]), "gens": p[4]}

    p1_direct = by_label(load_jsonl(P1D / "results.jsonl"))
    p1_side = by_label(load_jsonl(P1D / "sha_side.jsonl"))
    p1_sha_cls = by_label(load_jsonl(P1D / "sha_classes.jsonl"))
    p1_phi_cls = by_label(load_jsonl(P1D / "phi_side_classes.jsonl"))
    p1_desc = {r["label"]: r for r in load_jsonl(P1 / "results.jsonl")
               if r.get("label") in set(P1_LABELS)}
    p1_oracle = {r["label"]: r for r in load_jsonl(P1 / "oracle.jsonl")
                 if r.get("label") in set(P1_LABELS)}
    p1_verif_hat = by_label(load_jsonl(MINE / "verify/part1_selmer_classes_verified.jsonl"))
    p1_verif_phi = by_label(load_jsonl(MINE / "verify/part1_phi_side_classes_verified.jsonl"))

    p2_direct = by_label(load_jsonl(MINE / "direct_selmer/results.jsonl"))
    p2_side = by_label(load_jsonl(MINE / "direct_selmer/sha_side.jsonl"))
    p2_sha_cls = by_label(load_jsonl(MINE / "direct_selmer/sha_classes.jsonl"))
    p2_phi_cls = by_label(load_jsonl(MINE / "direct_selmer/phi_side_classes.jsonl"))
    p2_direct_existing = by_label(load_jsonl(P2D / "direct_selmer/results.jsonl"))
    p2_side_existing = by_label(load_jsonl(P2D / "direct_selmer/sha_side.jsonl"))
    p2_sha_cls_existing = by_label(load_jsonl(P2D / "direct_selmer/sha_classes.jsonl"))
    p2_phi_cls_existing = by_label(load_jsonl(P2D / "direct_selmer/phi_side_classes.jsonl"))
    p2_desc = {r["label"]: r for r in load_jsonl(P2C / "results.jsonl")
               if r.get("label") in set(P2_LABELS)}
    p2_oracle = {r["label"]: r for r in load_jsonl(P2C / "oracle.jsonl")
                 if r.get("label") in set(P2_LABELS)}
    p2_verif_hat = by_label(load_jsonl(MINE / "verify/selmer_classes_verified.jsonl"))
    p2_verif_phi = by_label(load_jsonl(MINE / "verify/phi_side_classes_verified.jsonl"))
    e8_direct = by_label(load_jsonl(E8 / "out/phi_side_direct_results.jsonl"))

    # ---------- source files ----------
    file_keys = {
        "part1_direct_results": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/results.jsonl",
        "part1_sha_side": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/sha_side.jsonl",
        "part1_sha_classes": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/sha_classes.jsonl",
        "part1_phi_side_classes": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/phi_side_classes.jsonl",
        "part1_controls": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/controls.tsv",
        "part1_descent_results": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/results.jsonl",
        "part1_oracle": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/oracle.jsonl",
        "part1_direct_RESULT_md": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/RESULT.md",
        "part1_direct_SHA256SUMS": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/SHA256SUMS",
        "part2_direct_results_existing": "research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/results.jsonl",
        "part2_sha_side_existing": "research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_side.jsonl",
        "part2_sha_classes_existing": "research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_classes.jsonl",
        "part2_phi_side_classes_existing": "research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl",
        "part2_candidates_existing": "research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/candidates.tsv",
        "part2_direct_RESULT_md": "research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/RESULT.md",
        "part2_direct_SHA256SUMS": "research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/SHA256SUMS",
        "part2_oracle": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/oracle.jsonl",
        "part2_descent_results": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/results.jsonl",
        "part2_combined_comparison": "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/combined_comparison.json",
        "eight_torsors_phi_side_direct": "research/cqrf/problems/millennium/evidence/r2_rank2_eight_torsors_2026-12-27/out/phi_side_direct_results.jsonl",
        "eight_torsors_phi_hat_selmer": "research/cqrf/problems/millennium/evidence/r2_rank2_eight_torsors_2026-12-27/out/phi_hat_selmer.jsonl",
        "my_inputs_part2_7": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/inputs/part2_7.tsv",
        "my_inputs_part1_10": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/inputs/part1_10.tsv",
        "my_direct_results": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/direct_selmer/results.jsonl",
        "my_sha_side": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/direct_selmer/sha_side.jsonl",
        "my_sha_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/direct_selmer/sha_classes.jsonl",
        "my_phi_side_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/direct_selmer/phi_side_classes.jsonl",
        "my_verify_selmer_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/verify/selmer_classes_verified.jsonl",
        "my_verify_phi_side_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/verify/phi_side_classes_verified.jsonl",
        "part1_verify_selmer_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/verify/part1_selmer_classes_verified.jsonl",
        "part1_verify_phi_side_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/verify/part1_phi_side_classes_verified.jsonl",
        "frozen_sel_phi_direct": "research/cqrf/problems/millennium/evidence/sha3_repro_2026-12-27/sel_phi_direct.py",
        "tooling_sha3_isogeny_descent": "research/cqrf/problems/millennium/tooling/sha3_isogeny_descent.py",
        "ops_rank2_sha_side_original": "research/ops/rank2_sha_side.py",
        "my_script_rank2_sha_side_verify": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/scripts/rank2_sha_side_verify.py",
        "my_script_verify_selmer_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/scripts/verify_selmer_classes.py",
        "my_script_verify_phi_classes": "research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/scripts/verify_phi_classes.py",
    }
    file_hashes = {}
    for k, rel in file_keys.items():
        p = ROOT / rel
        file_hashes[k] = {
            "path": rel,
            "sha256": sha256_file(p) if p.exists() else None,
            "exists": p.exists(),
        }

    def fh(key):
        return file_hashes[key]["sha256"]

    rows = []
    checks_global = []

    for part in (1, 2):
        labels = P1_LABELS if part == 1 else P2_LABELS
        for lab in sorted(labels):
            if part == 1:
                ctrl = p1_ctrl[lab]
                direct = p1_direct[lab]
                side = p1_side[lab]
                desc = p1_desc[lab]
                oracle = p1_oracle[lab]
                if side["sha3_nonzero_group"] == "Sha(E')[3]":
                    cls = p1_sha_cls[lab]
                    verif = p1_verif_hat[lab]
                    cls_key = "part1_sha_classes"
                    verif_key = "part1_verify_selmer_classes"
                else:
                    cls = p1_phi_cls[lab]
                    verif = p1_verif_phi[lab]
                    cls_key = "part1_phi_side_classes"
                    verif_key = "part1_verify_phi_side_classes"
                row_file_keys = ["part1_direct_results", "part1_sha_side", cls_key,
                                 "part1_controls", "part1_descent_results", "part1_oracle",
                                 verif_key]
            else:
                ctrl = p2_ctrl[lab]
                direct = p2_direct[lab]
                side = p2_side[lab]
                desc = p2_desc[lab]
                oracle = p2_oracle[lab]
                if side["sha3_nonzero_group"] == "Sha(E')[3]":
                    cls = p2_sha_cls[lab]
                    verif = p2_verif_hat[lab]
                    cls_key = "my_sha_classes"
                    verif_key = "my_verify_selmer_classes"
                else:
                    cls = p2_phi_cls[lab]
                    verif = p2_verif_phi[lab]
                    cls_key = "my_phi_side_classes"
                    verif_key = "my_verify_phi_side_classes"
                row_file_keys = ["my_direct_results", "my_sha_side", cls_key,
                                 "my_inputs_part2_7", "my_verify_selmer_classes",
                                 "my_verify_phi_side_classes", "part2_oracle",
                                 "part2_direct_results_existing",
                                 "part2_sha_side_existing",
                                 "part2_sha_classes_existing",
                                 "part2_phi_side_classes_existing",
                                 "part2_candidates_existing"]
            model = side["a"]
            rank = side["rank"]
            S = side["S"]
            direct_dims = [direct["dim_sel_phi_direct"], direct["dim_sel_phihat_direct"]]
            image_dims = [side["dim_image_Eprime_over_phiE"],
                          side["dim_image_E_over_phihatEprime"]]
            sha_dims = [side["dim_Sha_E_phi"], side["dim_Sha_Eprime_phihat"]]
            group_side = side["sha3_nonzero_group"]

            # -------- consistency checks --------
            checks = {
                "model_matches_candidate": model == ctrl["a"] == oracle["a"],
                "rank_2": rank == 2 == ctrl["rank"] == direct["rank"] == desc["rank"],
                "S_matches": S == direct["S"] == cls["S"] == side["S"]
                            and sorted(S) == sorted(desc["S"]),
                "direct_complete": bool(direct["complete"]),
                "global_alpha_norms_are_cubes": bool(direct["global_alpha_norms_are_cubes"]),
                "excess_direct_2": direct["excess_direct"] == 2 == desc["excess"],
                "direct_dims_match_descent": direct_dims == [desc["dim_sel_phi"],
                                                              desc["dim_sel_phihat"]],
                "direct_dims_sum_5": sum(direct_dims) == 5,
                "image_dims_sum_3": sum(image_dims) == rank + 1 == 3,
                "sha_dims_equal_direct_minus_image": [
                    direct_dims[i] - image_dims[i] for i in (0, 1)] == sha_dims,
                "sha_dims_sum_2": sum(sha_dims) == 2 == side["sha3_dim"],
                "one_side_zero_other_2": ((sha_dims == [0, 2] and group_side == "Sha(E')[3]"
                                           and side["nonzero_side"] == "E'[phihat]")
                                          or (sha_dims == [2, 0] and group_side == "Sha(E)[3]"
                                              and side["nonzero_side"] == "E[phi]")),
                "class_group_matches": cls["sha3_nonzero_group"] == group_side,
                "two_reps": len(cls["representatives"]) == 2 == cls["sha3_dim"],
                "class_status_explicit": cls["status"] in (
                    "explicit_Q_S3_class", "explicit_K_S3_class"),
                "class_verification_ok": bool(verif["ok"]),
                "classes_independent_mod_image": bool(verif["independent_mod_rational_image"]),
                "oracle_t_consistent": (
                    (part == 1 and oracle["t"] == 3 and group_side == "Sha(E)[3]")
                    or (part == 1 and oracle["t"] == -3 and group_side == "Sha(E')[3]")
                    or (part == 2 and oracle["t"] == 3 and group_side == "Sha(E)[3]")
                    or (part == 2 and oracle["t"] == -3 and group_side == "Sha(E')[3]")),
                "torsion_orders_match_oracle": side["torsion_orders"] ==
                    f'[{oracle["tors_E"]}, {oracle["tors_Ep"]}]',
            }
            if part == 1:
                checks["part2_only_not_applicable"] = True
            else:
                checks.update({
                    "recomputed_direct_matches_existing": norm_direct(direct) ==
                        norm_direct(p2_direct_existing[lab]),
                    "recomputed_sha_side_matches_existing": side == p2_side_existing[lab],
                    "recomputed_class_record_matches_existing": (
                        cls == (p2_sha_cls_existing[lab] if group_side == "Sha(E')[3]"
                                else p2_phi_cls_existing[lab])),
                    "recomputed_direct_matches_eight_torsors": (
                        lab not in e8_direct or norm_direct(direct) == norm_direct(e8_direct[lab])),
                })
                if group_side == "Sha(E)[3]":
                    checks["Eprime_torsion_handled_in_image"] = (
                        verif["dim_image_free_only"] <= verif["dim_image_full"] ==
                        image_dims[0] and verif["image_full_matches_sha_side"])
            assert all(checks.values()), (lab, {k: v for k, v in checks.items() if not v})

            # -------- row bundle / source hash --------
            bundle = {
                "part": part,
                "label": lab,
                "model": model,
                "rank": rank,
                "S": S,
                "direct_record": {k: v for k, v in norm_direct(direct).items()
                                  if k in ("S", "rank", "complete", "dim_minus_K_S3",
                                           "dim_sel_phi_direct", "dim_sel_phihat_direct",
                                           "excess_direct", "global_alpha_norms_are_cubes",
                                           "lam", "x0", "y0")},
                "sha_side_record": side,
                "class_record": cls,
                "verification_record": verif,
                "source_file_sha256": {k: fh(k) for k in row_file_keys},
            }
            rec_hash = hashlib.sha256(canon(bundle).encode()).hexdigest()
            cls_cell = render_class_cell(group_side, cls)
            row = {
                "label": lab,
                "part": part,
                "model": model,
                "rank": rank,
                "S": S,
                "direct_dims": direct_dims,
                "image_dims": image_dims,
                "sha_dims": sha_dims,
                "side": group_side,
                "side_dim": 2,
                "t": oracle["t"],
                "class_reps": cls["representatives"],
                "class_status": cls["status"],
                "class_reps_cell": cls_cell,
                "class_basis": (list(S) if group_side == "Sha(E')[3]"
                                else cls.get("basis")),
                "class_verification": {
                    "ok": verif["ok"],
                    "independent_mod_rational_image": verif["independent_mod_rational_image"],
                    "verification_file": file_keys[verif_key],
                    "detail": verif,
                },
                "checks": checks,
                "source_record_sha256": rec_hash,
                "source_file_keys": row_file_keys,
                "source_bundle": bundle,
            }
            rows.append(row)
            print(lab, part, "direct", direct_dims, "image", image_dims, "sha", sha_dims,
                  "side", group_side, "hash", rec_hash[:12])

    assert len(rows) == 17 and len({r["label"] for r in rows}) == 17

    # ---------- markdown table ----------
    hdr = ("| # | Label | Part | Model [a1,0,a3,0,0] | Rank | S | Direct dims (phi, phihat) | "
           "Image dims (phi, phihat) | Sha dims (Sha(E)[phi], Sha(E')[phihat]) | Side | "
           "Class reps / status | Source hash (sha256) |")
    sep = "|---:|---|---:|---|---:|---|---:|---:|---:|---|---|---|"
    lines = [hdr, sep]
    for i, r in enumerate(rows, 1):
        S_str = "{" + ", ".join(str(x) for x in r["S"]) + "}"
        lines.append(
            f"| {i} | `{r['label']}` | {r['part']} | `[{r['model'][0]}, 0, {r['model'][2]}, 0, 0]` | "
            f"{r['rank']} | {S_str} | ({r['direct_dims'][0]}, {r['direct_dims'][1]}) | "
            f"({r['image_dims'][0]}, {r['image_dims'][1]}) | "
            f"({r['sha_dims'][0]}, {r['sha_dims'][1]}) | `{r['side']}` | "
            f"{r['class_reps_cell']} | `{r['source_record_sha256']}` |")
    table_md = "\n".join(lines) + "\n"
    (MINE / "out/unified_table.md").write_text(table_md)

    counts = {
        "total": 17,
        "part1": 10,
        "part2": 7,
        "direct_dims_distribution": {
            "(1,4)": sum(1 for r in rows if r["direct_dims"] == [1, 4]),
            "(4,1)": sum(1 for r in rows if r["direct_dims"] == [4, 1]),
        },
        "image_dims_distribution": {
            "(1,2)": sum(1 for r in rows if r["image_dims"] == [1, 2]),
            "(2,1)": sum(1 for r in rows if r["image_dims"] == [2, 1]),
        },
        "sha_side_distribution": {
            "Sha(E')[3] (Sha dims 0,2)": sum(1 for r in rows if r["side"] == "Sha(E')[3]"),
            "Sha(E)[3] (Sha dims 2,0)": sum(1 for r in rows if r["side"] == "Sha(E)[3]"),
        },
        "classes_explicit": sum(1 for r in rows if r["class_status"] in
                                ("explicit_Q_S3_class", "explicit_K_S3_class")),
        "classes_verified_independent_mod_image": sum(
            1 for r in rows if r["class_verification"]["ok"]
            and r["class_verification"]["independent_mod_rational_image"]),
        "all_row_consistency_checks_pass": all(all(r["checks"].values()) for r in rows),
        "part2_recomputed_matches_existing": all(
            r["checks"]["recomputed_direct_matches_existing"]
            and r["checks"]["recomputed_sha_side_matches_existing"]
            and r["checks"]["recomputed_class_record_matches_existing"]
            for r in rows if r["part"] == 2),
        "blockers": [],
    }

    verification = {
        "schema": "R2_RANK2_PART2_POSITIVES-1.0",
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": ("Direct-Selmer, Sha-side and explicit-class unified table for the 17 "
                  "rank-2 unforced controls (10 part-1 + 7 part-2) of the rank-2 detection "
                  "queue. Part-2 seven positives verified/recomputed in this folder; part-1 "
                  "ten read from existing evidence and independently re-checked for class "
                  "admissibility and independence."),
        "bsd_status": "OPEN; the oracle that selected the controls (analytic Sha) is BSD-conditional",
        "counts": counts,
        "conventions": {
            "direct_dims": "(dim Sel^phi(E/Q), dim Sel^phihat(E'/Q)) from sel_phi_direct.py",
            "image_dims": "(dim E'(Q)/phi E(Q), dim E(Q)/phihat E'(Q))",
            "sha_dims": "(dim Sha(E)[phi], dim Sha(E')[phihat]) = direct - image",
            "side": "nonzero group: Sha(E')[3] means dim Sha(E)[phi]=0, dim Sha(E')[phihat]=2; "
                    "Sha(E)[3] means dim 2, 0",
            "class_reps": ("exponents for Sha(E')[3] are in Q(S,3) with basis S in the listed "
                           "order; exponents for Sha(E)[3] are in the minus part of K(S,3) with "
                           "basis [w, pi_p/conj for p in S, p = 1 mod 3] as recorded per curve"),
            "source_record_sha256": ("SHA-256 of the canonical JSON of source_bundle in this "
                                     "file (direct record without 'seconds', sha_side record, "
                                     "class record, verification record, and SHA-256 of the "
                                     "source files); each row is self-checkable from verification.json"),
        },
        "rows": rows,
        "source_files": file_hashes,
        "source_consistency_notes": [
            ("part1 sha3_rank2_controls_2026-12-27/direct_selmer/SHA256SUMS has a stale entry "
             "for RESULT.md (recorded 90dfdbe6..., current 22bba165...; RESULT.md mtime 17:26, "
             "SHA256SUMS 14:21). All data files (results.jsonl, sha_side.jsonl, sha_classes.jsonl, "
             "phi_side_classes.jsonl, controls.tsv) match their recorded SHA-256."),
        ],
        "caveats": [
            "BSD remains OPEN; no claim of Sha finiteness or #Sha cardinality. 'dim 2' is an F3-dimension "
            "of the displayed 3-isogeny Selmer quotient; via the exact sequences recorded in part 1 this "
            "forces the displayed 3-torsion group to have dimension 2.",
            "r2_155_1331 has rank certified only by PARI ellrank matching lower/upper bounds (mwrank "
            "did not finish in the part-2 control run); its direct-Selmer/Sha-side result is conditional "
            "on rank exactly 2, consistent with image dims summing to rank+1 = 3 and two independent "
            "saturated generators.",
            "The direct-Selmer script shares PARI with the blind descent for number-field arithmetic; "
            "it is a second Selmer implementation, not independent of PARI. Local completeness is from "
            "the local Tate duality sum checks in the direct records.",
            "Part-2 E-side class extraction: the shipped part-2 extractor (extract_rank2_phi_classes.py) "
            "used the free E' generators only; for r2_155_1331 E' has rational 3-torsion (torsion orders "
            "[3,3]) and the free-only image dimension is 1 while the full image dimension is 2. This "
            "folder re-checked the recorded reps against the full rational image (including the E'(Q)[3] "
            "generator [2068,5324]) and they remain outside the image and independent modulo it.",
        ],
    }
    (MINE / "verification.json").write_text(json.dumps(verification, indent=1, sort_keys=True) + "\n")
    print("COUNTS", json.dumps(counts, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
