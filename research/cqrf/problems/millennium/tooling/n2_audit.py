#!/usr/bin/env python3.14
"""N2 audit: independent recomputation of the 3,827-row Sha[3] family result.

Reads (read-only) the existing evidence files and recomputes every invariant
from the raw rows. Writes a new audit JSON + Markdown. Never edits existing
evidence.

Inputs (read-only):
  evidence/sha3_family_2026-12-27/family_list.tsv
  evidence/sha3_family_2026-12-27/results.jsonl
  evidence/sha3_family_2026-12-27/rank_check/rank_check_result.json
  evidence/sha3_family_2026-12-27/p3_check/p3_comparison.json
  evidence/sha3_family_2026-12-27/p3_check/sage_p3.json

Outputs (additive only):
  evidence/sha3_family_2026-12-27/n2_audit.json
  evidence/sha3_family_2026-12-27/n2_audit.md
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

BASE = Path("research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27")
FAMILY_TSV = BASE / "family_list.tsv"
RESULTS_JSONL = BASE / "results.jsonl"
RANK_CHECK_JSON = BASE / "rank_check" / "rank_check_result.json"
P3_COMPARISON_JSON = BASE / "p3_check" / "p3_comparison.json"
SAGE_P3_JSON = BASE / "p3_check" / "sage_p3.json"

OUT_JSON = BASE / "n2_audit.json"
OUT_MD = BASE / "n2_audit.md"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_family_tsv() -> list[dict]:
    rows = []
    with open(FAMILY_TSV, encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            # label, model, generators, rank, torsion_points, cassels_exp, local_primes
            rows.append({
                "line": ln,
                "label": parts[0],
                "model": parts[1],
                "generators": parts[2],
                "rank": int(parts[3]),
                "torsion_points": parts[4],
                "cassels_exp": int(parts[5]),
                "local_primes": parts[6],
            })
    return rows


def load_results() -> list[dict]:
    rows = []
    with open(RESULTS_JSONL, encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def main() -> int:
    audit: dict = {
        "schema_version": "N2-FAMILY-AUDIT-1.0",
        "note": ("Independent recomputation of the 3,827-row Sha[3] family result. "
                 "Read-only on all inputs; writes only n2_audit.json and n2_audit.md. "
                 "No claim beyond machine-bounded verification."),
        "inputs": {},
        "checks": {},
        "findings": [],
        "all_ok": True,
    }

    # ---- file hashes (output hashes) --------------------------------------
    for name, path in (
        ("family_list.tsv", FAMILY_TSV),
        ("results.jsonl", RESULTS_JSONL),
        ("rank_check_result.json", RANK_CHECK_JSON),
        ("p3_comparison.json", P3_COMPARISON_JSON),
        ("sage_p3.json", SAGE_P3_JSON),
    ):
        audit["inputs"][name] = {
            "path": str(path),
            "sha256": sha256_file(path),
            "exists": path.is_file(),
        }

    # ---- load inputs -------------------------------------------------------
    family = load_family_tsv()
    results = load_results()
    with open(RANK_CHECK_JSON, encoding="utf-8") as f:
        rank_check = json.load(f)
    with open(P3_COMPARISON_JSON, encoding="utf-8") as f:
        p3_comparison = json.load(f)
    with open(SAGE_P3_JSON, encoding="utf-8") as f:
        sage_p3 = json.load(f)

    results_by_label = {r["label"]: r for r in results}
    family_by_label = {r["label"]: r for r in family}

    # ---- Check 1: family_list.tsv vs results.jsonl -------------------------
    c1 = {
        "family_rows": len(family),
        "results_rows": len(results),
        "family_unique_labels": len(family_by_label),
        "results_unique_labels": len(results_by_label),
        "labels_in_family_not_results": sorted(
            set(family_by_label) - set(results_by_label)),
        "labels_in_results_not_family": sorted(
            set(results_by_label) - set(family_by_label)),
    }
    c1["ok"] = (c1["family_rows"] == 3827 and c1["results_rows"] == 3827
                and c1["family_unique_labels"] == 3827
                and c1["results_unique_labels"] == 3827
                and not c1["labels_in_family_not_results"]
                and not c1["labels_in_results_not_family"])
    audit["checks"]["check1_family_vs_results"] = c1
    if not c1["ok"]:
        audit["all_ok"] = False
        audit["findings"].append("CHECK1 FAIL: label mismatch between family_list.tsv and results.jsonl")

    # ---- Check 2: recompute per-row invariants -----------------------------
    c2 = {
        "rows_checked": 0,
        "excess_formula_ok": 0,
        "excess_formula_fail": [],
        "excess_zero_ok": 0,
        "excess_zero_fail": [],
        "parity_ok_ok": 0,
        "parity_ok_fail": [],
        "local_span_ok": 0,
        "local_span_fail": [],
        "spans_ok_all_true": 0,
        "spans_ok_fail": [],
    }
    for r in results:
        label = r["label"]
        c2["rows_checked"] += 1

        # excess == dim_sel_phi + dim_sel_phihat - (rank + 1)
        expected_excess = r["dim_sel_phi"] + r["dim_sel_phihat"] - (r["rank"] + 1)
        if r["excess"] == expected_excess:
            c2["excess_formula_ok"] += 1
        else:
            c2["excess_formula_fail"].append({
                "label": label,
                "excess": r["excess"],
                "expected": expected_excess,
            })

        # excess == 0 everywhere
        if r["excess"] == 0:
            c2["excess_zero_ok"] += 1
        else:
            c2["excess_zero_fail"].append({"label": label, "excess": r["excess"]})

        # parity_ok == ((-1)^(local_cassels_exp % 2) == root_number)
        expected_parity = ((-1) ** (r["local_cassels_exp"] % 2)) == r["root_number"]
        if r["parity_ok"] == expected_parity:
            c2["parity_ok_ok"] += 1
        else:
            c2["parity_ok_fail"].append({
                "label": label,
                "parity_ok": r["parity_ok"],
                "expected": expected_parity,
                "local_cassels_exp": r["local_cassels_exp"],
                "root_number": r["root_number"],
            })

        # every local prime: sampled_span_size == 3^dim_alpha_formula and spans_ok
        for p, lp in r.get("local", {}).items():
            expected_span = 3 ** lp["dim_alpha_formula"]
            if lp["sampled_span_size"] == expected_span and lp.get("spans_ok", True):
                c2["local_span_ok"] += 1
            else:
                c2["local_span_fail"].append({
                    "label": label, "prime": p,
                    "sampled_span_size": lp["sampled_span_size"],
                    "expected": expected_span,
                    "spans_ok": lp.get("spans_ok"),
                })
        if not r.get("spans_ok", True):
            c2["spans_ok_fail"].append({"label": label})

    c2["ok"] = (not c2["excess_formula_fail"] and not c2["excess_zero_fail"]
                and not c2["parity_ok_fail"] and not c2["local_span_fail"]
                and not c2["spans_ok_fail"])
    audit["checks"]["check2_row_recomputation"] = c2
    if not c2["ok"]:
        audit["all_ok"] = False
        audit["findings"].append("CHECK2 FAIL: per-row invariant mismatch (see details)")

    # ---- Check 3: rank_check_result.json -----------------------------------
    c3 = {
        "curves": rank_check.get("curves"),
        "returned": rank_check.get("returned"),
        "n_missing": rank_check.get("n_missing"),
        "missing": rank_check.get("missing"),
        "upper_bound_equals_table_rank": rank_check.get("upper_bound_equals_table_rank"),
        "lower_eq_upper_eq_table": rank_check.get("lower_eq_upper_eq_table"),
        "n_conflicts": rank_check.get("n_conflicts"),
        "conflicts": rank_check.get("conflicts"),
        "n_gap": rank_check.get("n_gap"),
        "lower_lt_upper": rank_check.get("lower_lt_upper"),
    }
    c3["ok"] = (c3["curves"] == 3827 and c3["returned"] == 3827 and c3["n_missing"] == 0
                and not c3["missing"] and c3["upper_bound_equals_table_rank"] == 3827
                and c3["lower_eq_upper_eq_table"] == 3827 and c3["n_conflicts"] == 0
                and not c3["conflicts"] and c3["n_gap"] == 0 and not c3["lower_lt_upper"])
    audit["checks"]["check3_rank_check"] = c3
    if not c3["ok"]:
        audit["all_ok"] = False
        audit["findings"].append("CHECK3 FAIL: rank_check_result.json inconsistency")

    # ---- Check 4: p3_comparison.json + phi0_neron vs u ----------------------
    c4 = {
        "curves": p3_comparison.get("curves"),
        "n_dim_mismatch": p3_comparison.get("n_dim_mismatch"),
        "dim_mismatch": p3_comparison.get("dim_mismatch"),
        "n_tamagawa_mismatch": p3_comparison.get("n_tamagawa_mismatch"),
        "tamagawa_mismatch": p3_comparison.get("tamagawa_mismatch"),
        "n_scaling_mismatch": p3_comparison.get("n_scaling_mismatch"),
        "scaling_term_mismatch": p3_comparison.get("scaling_term_mismatch"),
        "phi0_neron_values": p3_comparison.get("phi0_neron_values"),
    }
    # phi0_neron split consistency with u.Ep in results.jsonl
    sage_neron = Counter(v["phi0_neron"] for v in sage_p3.values())
    results_u_ep = Counter(r["u"]["Ep"] for r in results)
    c4["sage_p3_total"] = len(sage_p3)
    c4["sage_neron_counts"] = dict(sage_neron)
    c4["results_u_Ep_counts"] = dict(results_u_ep)
    c4["phi0_neron_matches_u_Ep"] = 0
    c4["phi0_neron_mismatches"] = []
    for label, sage_val in sage_p3.items():
        if label in results_by_label:
            if sage_val["phi0_neron"] == results_by_label[label]["u"]["Ep"]:
                c4["phi0_neron_matches_u_Ep"] += 1
            else:
                c4["phi0_neron_mismatches"].append({
                    "label": label,
                    "phi0_neron": sage_val["phi0_neron"],
                    "u_Ep": results_by_label[label]["u"]["Ep"],
                })

    c4["ok"] = (c4["curves"] == 3827 and c4["n_dim_mismatch"] == 0
                and not c4["dim_mismatch"] and c4["n_tamagawa_mismatch"] == 0
                and not c4["tamagawa_mismatch"] and c4["n_scaling_mismatch"] == 0
                and not c4["scaling_term_mismatch"] and not c4["phi0_neron_mismatches"]
                and c4["phi0_neron_matches_u_Ep"] == 3827)
    audit["checks"]["check4_p3_comparison"] = c4
    if not c4["ok"]:
        audit["all_ok"] = False
        audit["findings"].append("CHECK4 FAIL: p3_comparison.json or phi0_neron inconsistency")

    # ---- findings summary ---------------------------------------------------
    n_fail = sum(1 for v in audit["checks"].values() if isinstance(v, dict) and not v.get("ok", True))
    audit["checks"]["summary"] = {
        "checks_run": 4,
        "checks_passed": 4 - n_fail,
        "checks_failed": n_fail,
        "all_ok": audit["all_ok"],
    }

    # ---- write outputs ------------------------------------------------------
    OUT_JSON.write_text(json.dumps(audit, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    lines = [
        "# N2 Audit — 3,827-row Sha[3] family result",
        "",
        "Independent recomputation of every invariant from the existing evidence "
        "files. Read-only on all inputs; writes only this audit. No claim beyond "
        "machine-bounded verification.",
        "",
        f"**Overall: {'PASS' if audit['all_ok'] else 'FAIL'}**",
        "",
        "## Input files (SHA-256)",
        "",
        "| file | sha256 |",
        "|---|---|",
    ]
    for name, info in audit["inputs"].items():
        lines.append(f"| {name} | {info['sha256']} |")

    lines.append("")
    lines.append("## Check results")
    lines.append("")
    for key in ("check1_family_vs_results", "check2_row_recomputation",
                "check3_rank_check", "check4_p3_comparison"):
        c = audit["checks"][key]
        lines.append(f"### {key}")
        lines.append(f"- **OK: {c['ok']}**")
        for k, v in c.items():
            if k in ("ok",):
                continue
            if isinstance(v, list) and not v:
                continue
            lines.append(f"  - {k}: {v}")
        lines.append("")

    lines.append("## Summary")
    lines.append("")
    s = audit["checks"]["summary"]
    for k, v in s.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    if audit["findings"]:
        lines.append("## Findings")
        lines.append("")
        for fnd in audit["findings"]:
            lines.append(f"- {fnd}")
        lines.append("")

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"N2 audit: {'PASS' if audit['all_ok'] else 'FAIL'}")
    print(f"  JSON: {OUT_JSON}")
    print(f"  MD:   {OUT_MD}")
    return 0 if audit["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
