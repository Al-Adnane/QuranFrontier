#!/usr/bin/env python3.14
"""Compare baseline, M1 consistent-swap control, and the inconsistent swaps M5/M6/M7.

Writes run/summary.json and run/compare_full.txt.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OLD = HERE.parent / "sha3_mutation_test_2026-12-27"

MUTS = ["m1c", "m5", "m6", "m7"]

SCRIPTS = {
    "baseline": "sel_phi_direct.baseline.py",
    "m1c": "sel_phi_direct.m1_consistent.py",
    "m5": "sel_phi_direct.m5_phi_class_swap_formula_kept.py",
    "m6": "sel_phi_direct.m6_class_swap_formula_kept.py",
    "m7": "sel_phi_direct.m7_formula_swap_class_kept.py",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_cmd(label: str, script: str) -> str:
    return f"/opt/homebrew/bin/python3.14 run/run_one.py scripts/{script} {label} 8 inputs/control_set_239.tsv"
GROUPS = {}
for g, tsv in (("r2", "inputs/controls_r2.tsv"), ("r1", "inputs/controls_r1.tsv"),
               ("family", "inputs/family_subset.tsv")):
    for line in open(HERE / tsv):
        parts = line.rstrip("\n").split("\t")
        if parts:
            GROUPS[parts[0]] = g


def load(path: Path, label: str) -> dict:
    return {json.loads(l)["label"]: json.loads(l) for l in open(path / f"{label}.jsonl")}


def strip_seconds(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "seconds"}


def canon(rec: dict) -> str:
    return json.dumps(strip_seconds(rec), sort_keys=True)


def headline(r: dict):
    return (r.get("dim_sel_phi_direct"), r.get("dim_sel_phihat_direct"),
            r.get("excess_direct"), r.get("complete"))


def split_dims(r: dict):
    return (r.get("dim_sel_phi_direct"), r.get("dim_sel_phihat_direct"))


def local_key(r: dict):
    return {k: tuple(sorted(v.items())) for k, v in (r.get("local") or {}).items()}


def analyze(base: dict, m: dict) -> dict:
    n_dev = n_same = n_err = n_miss = 0
    dev_by_group, err_by_group, same_by_group = Counter(), Counter(), Counter()
    same_list, err_list = [], []
    split_changed = excess_changed = complete_changed = local_changed = 0
    excess_dist = Counter()
    excess_delta = Counter()
    complete_changed_to_false = complete_changed_to_true = 0
    for lab, b in base.items():
        mm = m.get(lab)
        if mm is None:
            n_miss += 1
            err_by_group[GROUPS.get(lab)] += 1
            continue
        if "error" in mm:
            n_err += 1
            err_by_group[GROUPS.get(lab)] += 1
            err_list.append(lab)
            continue
        excess_dist[mm.get("excess_direct")] += 1
        g = GROUPS.get(lab)
        if headline(mm) != headline(b):
            n_dev += 1
            dev_by_group[g] += 1
        else:
            n_same += 1
            same_by_group[g] += 1
            same_list.append(lab)
        if split_dims(mm) != split_dims(b):
            split_changed += 1
        if mm.get("excess_direct") != b.get("excess_direct"):
            excess_changed += 1
            excess_delta[(b.get("excess_direct"), mm.get("excess_direct"))] += 1
        if mm.get("complete") != b.get("complete"):
            complete_changed += 1
            if mm.get("complete") is False:
                complete_changed_to_false += 1
            else:
                complete_changed_to_true += 1
        if local_key(mm) != local_key(b):
            local_changed += 1
    n_ok = len(base) - n_err - n_miss
    return {
        "records": len(base),
        "non_error": n_ok,
        "errors": n_err,
        "missing": n_miss,
        "error_by_group": dict(err_by_group),
        "error_labels": err_list,
        "deviated_headline": n_dev,
        "same_headline": n_same,
        "dev_by_group": dict(dev_by_group),
        "same_by_group": dict(same_by_group),
        "same_list": same_list,
        "split_changed": split_changed,
        "excess_changed": excess_changed,
        "excess_delta": {f"{a}->{b}": c for (a, b), c in sorted(excess_delta.items(), key=lambda kv: str(kv[0]))},
        "complete_changed": complete_changed,
        "complete_changed_to_false": complete_changed_to_false,
        "complete_changed_to_true": complete_changed_to_true,
        "local_changed": local_changed,
        "excess_distribution_non_error": {str(k): v for k, v in sorted(excess_dist.items(), key=lambda kv: str(kv[0]))},
        "complete_true_non_error": sum(1 for lab, mm in m.items() if "error" not in mm and mm.get("complete") is True),
    }


def determinism(a: dict, b: dict) -> dict:
    diffs = [lab for lab in a if lab not in b or canon(a[lab]) != canon(b[lab])]
    return {"compared": len(a), "second_run_records": len(b), "differing_rows_excl_seconds": len(diffs),
            "differing_labels_sample": diffs[:10]}


def compare_external(new: dict, old_path: Path, old_label: str) -> dict:
    old = {json.loads(l)["label"]: json.loads(l) for l in open(old_path / f"{old_label}.jsonl")}
    diffs = [lab for lab in new if lab not in old or canon(new[lab]) != canon(old[lab])]
    return {"old_file": str(old_path / f"{old_label}.jsonl"), "compared": len(new),
            "differing_rows_excl_seconds": len(diffs), "differing_labels_sample": diffs[:10]}


base = load(HERE, "baseline")
verify_base = load(HERE, "verify_baseline")
summary = {
    "folder": str(HERE),
    "control_set": "inputs/control_set_239.tsv (239 curves: 10 r2 + 28 r1 + 201 family)",
    "environment": {"python": "3.14.8 (/opt/homebrew/bin/python3.14)", "pari_gp": "2.19.1 (/opt/homebrew/bin/gp)"},
    "scripts": {k: {"file": f"scripts/{v}", "sha256": sha256(HERE / "scripts" / v)} for k, v in SCRIPTS.items()},
    "mutation_generator": {"file": "scripts/make_mutations.py", "sha256": sha256(HERE / "scripts" / "make_mutations.py")},
    "frozen_original": {
        "file": "../sha3_repro_2026-12-27/sel_phi_direct.py",
        "sha256": "b936ae91c3514d7c49724ea8e3e6282260401f6ca4f38b15138499bedb2736ae",
        "baseline_copy_identical": sha256(HERE / "scripts" / SCRIPTS["baseline"]) == "b936ae91c3514d7c49724ea8e3e6282260401f6ca4f38b15138499bedb2736ae",
    },
    "commands": ["/opt/homebrew/bin/python3.14 -I scripts/make_mutations.py"]
                + [run_cmd(lab, SCRIPTS[lab]) for lab in ("baseline", "m1c", "m5", "m6", "m7")]
                + [run_cmd("verify_" + lab, SCRIPTS[lab]) for lab in ("baseline", "m1c", "m5", "m6", "m7")]
                + ["/opt/homebrew/bin/python3.14 -I run/compare.py"],
    "baseline": {
        "records": len(base),
        "errors": sum(1 for r in base.values() if "error" in r),
        "complete_true": sum(1 for r in base.values() if r.get("complete") is True),
        "incomplete": sum(1 for r in base.values() if "error" not in r and r.get("complete") is not True),
        "excess_distribution": dict(Counter(r["excess_direct"] for r in base.values())),
        "determinism": determinism(base, verify_base),
        "matches_prior_mutation_test_baseline": compare_external(base, OLD, "baseline"),
    },
    "mutations": {},
    "determinism": {},
    "m1_control_vs_prior_mutation_test": compare_external(load(HERE, "m1c"), OLD, "m1"),
}

for mut in MUTS:
    m = load(HERE, mut)
    vm = load(HERE, f"verify_{mut}")
    summary["mutations"][mut] = analyze(base, m)
    summary["determinism"][mut] = determinism(m, vm)
    summary["determinism"][f"baseline"] = summary["baseline"]["determinism"]

# Subset relations: where nphi == |S| (no inert bad prime) the dimension mismatch
# disappears and the inconsistent variants degenerate.
base_d = load(HERE, "baseline")
m1c_d = load(HERE, "m1c")
m6_d = load(HERE, "m6")
m7_d = load(HERE, "m7")
nphi_eq = {lab for lab, r in base_d.items() if len(r["S"]) == r["dim_minus_K_S3"]}
m6_ok = {lab for lab, r in m6_d.items() if "error" not in r}
m7_ok = {lab for lab, r in m7_d.items() if "error" not in r}
def norm(r):
    return canon(r)
summary["subset_checks"] = {
    "nphi_eq_lenS_count": len(nphi_eq),
    "nphi_eq_lenS_by_group": dict(Counter(GROUPS[l] for l in nphi_eq)),
    "m6_non_error_equals_nphi_eq": m6_ok == nphi_eq,
    "m7_non_error_equals_nphi_eq": m7_ok == nphi_eq,
    "m6_non_error_rows_identical_to_m1c": all(norm(m6_d[l]) == norm(m1c_d[l]) for l in m6_ok),
    "m7_non_error_rows_identical_to_baseline": all(norm(m7_d[l]) == norm(base_d[l]) for l in m7_ok),
    "m6_m7_error_labels_identical": {l for l, r in m6_d.items() if "error" in r} == {l for l, r in m7_d.items() if "error" in r},
    "m5_negative_excess_count": sum(1 for r in load(HERE, "m5").values() if "error" not in r and r["excess_direct"] < 0),
}

with open(HERE / "run" / "summary.json", "w") as f:
    json.dump(summary, f, indent=2, sort_keys=True)
(HERE / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

# ---- human-readable full comparison ----
lines = []
def P(*a):
    lines.append(" ".join(str(x) for x in a))

P("== baseline ==")
P(json.dumps({k: v for k, v in summary["baseline"].items()}, indent=2, sort_keys=True))
for mut in MUTS:
    a = summary["mutations"][mut]
    P(f"\n===== {mut} =====")
    P(f"records={a['records']} non_error={a['non_error']} errors={a['errors']} missing={a['missing']}")
    P(f"error_by_group={a['error_by_group']}")
    P(f"deviated_headline={a['deviated_headline']} same_headline={a['same_headline']} dev_by_group={a['dev_by_group']}")
    P(f"split_changed={a['split_changed']} excess_changed={a['excess_changed']} excess_delta={a['excess_delta']}")
    P(f"complete_changed={a['complete_changed']} (->False {a['complete_changed_to_false']}, ->True {a['complete_changed_to_true']})")
    P(f"local_changed={a['local_changed']} excess_dist(non-error)={a['excess_distribution_non_error']} complete_true(non-error)={a['complete_true_non_error']}")
    P(f"determinism: {json.dumps(summary['determinism'][mut])}")
    if a["same_list"] and len(a["same_list"]) <= 40:
        P(f"same_headline labels: {a['same_list']}")
    if a["error_labels"] and len(a["error_labels"]) <= 40:
        P(f"error labels: {a['error_labels']}")
    # detail for non-error rows that changed
    m = load(HERE, mut)
    shown = 0
    for lab, b in base.items():
        mm = m.get(lab)
        if mm is None or "error" in mm:
            continue
        if headline(mm) != headline(b):
            if shown < 30:
                P(f"  DEV [{GROUPS[lab]:6}] {lab:16} phi {b['dim_sel_phi_direct']}->{mm['dim_sel_phi_direct']} hat {b['dim_sel_phihat_direct']}->{mm['dim_sel_phihat_direct']} excess {b['excess_direct']}->{mm['excess_direct']} complete {b['complete']}->{mm['complete']}")
            shown += 1
    if shown > 30:
        P(f"  ... {shown - 30} more DEV rows")

P("\n== determinism (all labels) ==")
P(json.dumps(summary["determinism"], indent=2, sort_keys=True))
P("\n== cross-check vs prior sha3_mutation_test_2026-12-27 ==")
P(json.dumps({"baseline": summary["baseline"]["matches_prior_mutation_test_baseline"],
              "m1_control": summary["m1_control_vs_prior_mutation_test"]}, indent=2, sort_keys=True))
P("\n== subset checks ==")
P(json.dumps(summary["subset_checks"], indent=2, sort_keys=True))

(HERE / "run" / "compare_full.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:120]))
