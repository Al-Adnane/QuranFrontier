#!/usr/bin/env python3.14
"""H1 receipt inventory (read-only).

Collects every H1 primary / fixed-M / rgamma receipt under
`evidence/certified_lderiv/`, the reviewer files, and the curve-3 deviation
note, and records path / sha256 / conductor / parameters / outcome / exit-code
provenance / tail bound vs 1e-72 / ball exclusions / G4 overlap.

This is an inventory only: it does not edit any receipt, log, grid cell,
status, or tracked file, and it makes no status upgrades or certification
claims. Reviewer verdicts are quoted verbatim as status only.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/h1_receipt_inventory.py [--write]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE = Path(__file__).resolve().parents[1] / "evidence" / "certified_lderiv"
OUT_JSON = BASE.parent / "h1_receipt_inventory.json"
OUT_MD = BASE.parent / "h1_receipt_inventory.md"
CONDUCTOR = {"curve0": 65428, "curve1": 66848, "curve2": 88024, "curve3": 274784}
SCHEMA_VERSION = "H1-RECEIPT-INVENTORY-1.0"
TAIL_TARGET = 1e-72


def _sha256(path: Path) -> Optional[str]:
    if not path.exists():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _num(s: str) -> Optional[float]:
    """Extract the leading mantissa from an Arb ball string like '[x +/- e]'."""
    if not isinstance(s, str):
        return None
    m = re.search(r"\[([^,\]\s]+)", s)
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def _exit_source(receipt: dict) -> str:
    """Best-guess provenance of the recorded exit_code."""
    note = receipt.get("exit_code_note", "") or ""
    if "hardcoded" in note.lower() or "value returned by the script's main" in note:
        return "hardcoded / script return value (not captured from process)"
    if "shell exit status" in note.lower() or "echo EXIT=" in note:
        return "captured from shell wrapper (echo EXIT=$?)"
    if "process exit status" in note.lower():
        return "claimed process exit status"
    return "unknown"


def _tail_below_target(receipt: dict) -> Optional[bool]:
    val = _num(receipt.get("tail_T_L_upper", ""))
    if val is None:
        return None
    return val < TAIL_TARGET


def _build_run(
    series: str, curve_key: str, receipt_path: Path, log_path: Optional[Path]
) -> dict:
    receipt = _load(receipt_path)
    conductor = CONDUCTOR[curve_key]
    entry: Dict[str, Any] = {
        "run_id": f"{series}_{curve_key}_N{conductor}",
        "series": series,
        "curve": curve_key,
        "conductor": conductor,
        "receipt_path": str(receipt_path.relative_to(BASE.parents[2])),
        "receipt_sha256": _sha256(receipt_path),
        "script_path": None,
        "script_sha256": None,
        "params_path": None,
        "params_sha256": None,
        "log_path": None,
        "log_sha256": None,
        "exit_code_recorded": None,
        "exit_code_source": None,
        "exit_code_captured": None,
        "exit_in_log": None,
        "outcome_field_name": None,
        "outcome_value": None,
        "tail_target_exp": None,
        "tail_bound": None,
        "tail_below_1e-72": None,
        "M": None,
        "M_source": None,
        "ball_excludes_zero": None,
        "overlap_with_g4": None,
        "overlap_key_used": None,
        "pari_cross_check": None,
        "quarterings": None,
        "notes": [],
    }
    if receipt is None:
        entry["notes"].append("receipt missing or unreadable")
        return entry

    entry["script_path"] = receipt.get("script")
    if receipt.get("script_sha256"):
        entry["script_sha256"] = receipt["script_sha256"]
    entry["params_path"] = receipt.get("params_file")
    if receipt.get("params_file_sha256"):
        entry["params_sha256"] = receipt["params_file_sha256"]
    entry["exit_code_recorded"] = receipt.get("exit_code")
    entry["exit_code_source"] = _exit_source(receipt)
    entry["exit_code_captured"] = receipt.get("exit_code_captured")

    # outcome field: three names are in use across receipts.
    outcome_field = None
    outcome_value = None
    for fld in ("h1_outcome", "H1_outcome", "outcome"):
        if fld in receipt:
            outcome_field = fld
            outcome_value = receipt[fld]
            break
    entry["outcome_field_name"] = outcome_field
    entry["outcome_value"] = outcome_value

    # tail target + bound.
    params = receipt.get("parameters") or receipt.get("parameters_fixed_before_run") or {}
    entry["tail_target_exp"] = params.get("tail_target_exp")
    entry["tail_bound"] = receipt.get("tail_T_L_upper")
    entry["tail_below_1e-72"] = _tail_below_target(receipt)
    entry["M"] = params.get("M")
    if isinstance(params.get("M_rule"), str):
        entry["M_source"] = "rule-derived" if "smallest M" in params["M_rule"] else "fixed"
    elif "M_fixed" in receipt:
        entry["M_source"] = "fixed"
    elif params.get("M_source"):
        entry["M_source"] = str(params["M_source"])

    entry["ball_excludes_zero"] = receipt.get("ball_excludes_zero")
    # overlap key: three names are in use.
    overlap_key = None
    overlap_val = None
    for fld in ("overlap_with_g4", "overlap_with_g4_ball", "overlap_with_G4_ball"):
        if fld in receipt:
            overlap_key = fld
            overlap_val = receipt[fld]
            break
    entry["overlap_key_used"] = overlap_key
    entry["overlap_with_g4"] = overlap_val

    pc = receipt.get("pari_cross_check")
    if pc:
        entry["pari_cross_check"] = {
            "ball_contains_pari": pc.get("ball_contains_pari"),
            "lfun_1_3": pc.get("lfun_1_3"),
        }
    entry["quarterings"] = receipt.get("quartering_count") or receipt.get(
        "quartering_count_total"
    ) or receipt.get("quarterings")

    if log_path and log_path.exists():
        entry["log_path"] = str(log_path.relative_to(BASE.parents[2]))
        entry["log_sha256"] = _sha256(log_path)
        log_text = log_path.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"EXIT=(\d+)", log_text)
        entry["exit_in_log"] = f"EXIT={m.group(1)}" if m else None
        entry["exit_code_captured"] = (
            int(m.group(1)) if m else entry["exit_code_captured"]
        )

    return entry


def _collect_runs() -> List[dict]:
    runs: List[dict] = []
    for i in range(4):
        curve_key = f"curve{i}"
        rp = BASE / "h1" / f"{curve_key}_N{CONDUCTOR[curve_key]}" / "receipt.json"
        runs.append(_build_run("h1_primary", curve_key, rp, None))
        rp = (
            BASE
            / "h1_fixedM"
            / f"{curve_key}_N{CONDUCTOR[curve_key]}"
            / "receipt.json"
        )
        lp = (
            BASE
            / "h1_fixedM"
            / f"{curve_key}_N{CONDUCTOR[curve_key]}"
            / f"{curve_key}_fixedM.log"
        )
        runs.append(_build_run("h1_fixedM", curve_key, rp, lp if lp.exists() else None))
    # rgamma: curve 3 only.
    curve_key = "curve3"
    rp = BASE / "h1_rgamma" / f"{curve_key}_N{CONDUCTOR[curve_key]}" / "receipt.json"
    lp = (
        BASE
        / "h1_rgamma"
        / f"{curve_key}_N{CONDUCTOR[curve_key]}"
        / f"{curve_key}_rgamma.log"
    )
    runs.append(_build_run("h1_rgamma", curve_key, rp, lp if lp.exists() else None))
    # rgamma_captured logs (curves 0-2): no receipts, logs only.
    for i in range(3):
        curve_key = f"curve{i}"
        lp = (
            BASE
            / "h1_rgamma_captured"
            / f"{curve_key}_N{CONDUCTOR[curve_key]}"
            / f"{curve_key}_rgamma_captured.log"
        )
        if lp.exists():
            entry: Dict[str, Any] = {
                "run_id": f"h1_rgamma_captured_{curve_key}_N{CONDUCTOR[curve_key]}",
                "series": "h1_rgamma_captured",
                "curve": curve_key,
                "conductor": CONDUCTOR[curve_key],
                "receipt_path": None,
                "receipt_sha256": None,
                "script_path": None,
                "script_sha256": None,
                "params_path": str(
                    (BASE / "h1_rgamma_captured" / f"{curve_key}_N{CONDUCTOR[curve_key]}" / "h1_params.json").relative_to(BASE.parents[2])
                ),
                "params_sha256": _sha256(
                    BASE / "h1_rgamma_captured" / f"{curve_key}_N{CONDUCTOR[curve_key]}" / "h1_params.json"
                ),
                "log_path": str(lp.relative_to(BASE.parents[2])),
                "log_sha256": _sha256(lp),
                "exit_code_recorded": None,
                "exit_code_source": "wrapper (EXIT= line in log)",
                "exit_code_captured": None,
                "exit_in_log": None,
                "outcome_field_name": None,
                "outcome_value": None,
                "tail_target_exp": None,
                "tail_bound": None,
                "tail_below_1e-72": None,
                "M": None,
                "M_source": None,
                "ball_excludes_zero": None,
                "overlap_with_g4": None,
                "overlap_key_used": None,
                "pari_cross_check": None,
                "quarterings": None,
                "notes": ["log only; no receipt in this folder"],
            }
            m = re.search(r"EXIT=(\d+)", lp.read_text(encoding="utf-8", errors="replace"))
            entry["exit_in_log"] = f"EXIT={m.group(1)}" if m else None
            entry["exit_code_captured"] = int(m.group(1)) if m else None
            runs.append(entry)
    return runs


def _discrepancies(runs: List[dict]) -> List[dict]:
    disc: List[dict] = []
    # outcome naming.
    for r in runs:
        if r["receipt_sha256"] is None:
            continue
        if r["outcome_field_name"] not in ("h1_outcome", "H1_outcome", "outcome"):
            disc.append(
                {
                    "run": r["run_id"],
                    "issue": "no recognized outcome field",
                    "detail": f"outcome_field_name={r['outcome_field_name']}",
                    "severity": "hygiene",
                }
            )
        if r["outcome_value"] == "H1_CONFIRMED":
            disc.append(
                {
                    "run": r["run_id"],
                    "issue": "non-standard outcome value",
                    "detail": "outcome='H1_CONFIRMED' (not H1_PASS / H1_FAIL)",
                    "severity": "hygiene",
                }
            )
    # overlap key naming.
    keys_used = {r["overlap_key_used"] for r in runs if r["overlap_key_used"]}
    if len(keys_used) > 1:
        disc.append(
            {
                "run": "multiple",
                "issue": "overlap key naming mismatch",
                "detail": f"overlap keys in use: {sorted(keys_used)}",
                "severity": "hygiene",
            }
        )
    # exit code provenance.
    for r in runs:
        if r["receipt_sha256"] is None:
            continue
        if r["exit_code_recorded"] == 0 and r["exit_in_log"] is None:
            disc.append(
                {
                    "run": r["run_id"],
                    "issue": "exit_code recorded but not captured in a log",
                    "detail": "exit_code=0 is script/hardcoded; no EXIT= line in any log",
                    "severity": "evidence",
                }
            )
    # curve-3 primary: no top-level M, no log.
    c3p = next((r for r in runs if r["run_id"] == "h1_primary_curve3_N274784"), None)
    if c3p and c3p["receipt_sha256"]:
        if c3p["M"] is None:
            disc.append(
                {
                    "run": c3p["run_id"],
                    "issue": "M not a top-level receipt field",
                    "detail": "M lives only under parameters_fixed_before_run.M",
                    "severity": "hygiene",
                }
            )
        if not c3p["log_path"]:
            disc.append(
                {
                    "run": c3p["run_id"],
                    "issue": "no run log for primary curve-3 run",
                    "detail": "log was overwritten by a concurrent run (per DEVIATION_NOTE.md)",
                    "severity": "evidence",
                }
            )
    # fixedM curve3: H1_FAIL at fixed M.
    c3f = next((r for r in runs if r["run_id"] == "h1_fixedM_curve3_N274784"), None)
    if c3f and c3f["receipt_sha256"]:
        if c3f["outcome_value"] == "H1_FAIL":
            disc.append(
                {
                    "run": c3f["run_id"],
                    "issue": "fixed-M run fails tail target",
                    "detail": "outcome=H1_FAIL; tail 7.54e-71 > 1e-72 at M=15106",
                    "severity": "result",
                }
            )
    # rgamma receipt: exit_code hardcoded; real EXIT=0 only in log.
    rg = next((r for r in runs if r["run_id"] == "h1_rgamma_curve3_N274784"), None)
    if rg and rg["receipt_sha256"]:
        if rg["exit_code_recorded"] == 0 and rg["exit_in_log"] == "EXIT=0":
            disc.append(
                {
                    "run": rg["run_id"],
                    "issue": "exit_code hardcoded; real EXIT=0 only in log",
                    "detail": "receipt exit_code=0 set by script; process status captured as EXIT=0 in curve3_rgamma.log",
                    "severity": "hygiene",
                }
            )
    # DEVIATION_NOTE marked superseded.
    disc.append(
        {
            "run": "deviation_note",
            "issue": "DEVIATION_NOTE.md marked SUPERSEDED",
            "detail": "superseded by h1_rgamma/curve3 run (M=15076, tail 9.9974e-73); kept as historical record",
            "severity": "documentation",
        }
    )
    return disc


def _review_verdicts() -> dict:
    return {
        "h1_review_REVIEW.md": {
            "path": str(
                (BASE / "h1_review" / "REVIEW.md").relative_to(BASE.parents[2])
            ),
            "sha256": _sha256(BASE / "h1_review" / "REVIEW.md"),
            "verdict": "REJECT curve-3 deviation as written; ACCEPT WITH CONDITIONS curves 0-2 (receipt hygiene)",
        },
        "h1_review2_REVIEW2.md": {
            "path": str(
                (BASE / "h1_review2" / "REVIEW2.md").relative_to(BASE.parents[2])
            ),
            "sha256": _sha256(BASE / "h1_review2" / "REVIEW2.md"),
            "verdict": "ACCEPT WITH CONDITIONS for the rgamma run as curve 3's H1 result",
        },
    }


def build() -> dict:
    runs = _collect_runs()
    body: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": "research/cqrf/problems/millennium/evidence/certified_lderiv/",
        "note": ("Inventory only: no receipt, log, grid cell, status, or tracked file "
                 "is edited. Reviewer verdicts are quoted verbatim as status; no "
                 "certification claim is made."),
        "run_count": len(runs),
        "receipts_with_outcome": sum(1 for r in runs if r["outcome_value"]),
        "receipts_passing_tail": sum(
            1 for r in runs if r["tail_below_1e-72"] is True
        ),
        "runs": runs,
        "discrepancies": _discrepancies(runs),
        "review_verdicts": _review_verdicts(),
        "deviation_note": {
            "path": str(
                (BASE / "h1" / "curve3_N274784" / "DEVIATION_NOTE.md").relative_to(BASE.parents[2])
            ),
            "sha256": _sha256(BASE / "h1" / "curve3_N274784" / "DEVIATION_NOTE.md"),
            "status": "SUPERSEDED",
        },
    }
    h = {k: v for k, v in body.items() if k not in ("digest", "generated_at")}
    body["digest"] = hashlib.sha256(
        json.dumps(h, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()
    return body


def _md(doc: dict) -> str:
    lines = ["# H1 Receipt Inventory", ""]
    lines.append(f"Schema version: {doc['schema_version']}")
    lines.append(f"Generated at: {doc['generated_at']}")
    lines.append(f"Source: {doc['source']}")
    lines.append(f"Run count: {doc['run_count']}")
    lines.append(f"Receipts with an outcome field: {doc['receipts_with_outcome']}")
    lines.append(f"Receipts with tail bound below 1e-72: {doc['receipts_passing_tail']}")
    lines.append("")
    lines.append("## Runs")
    lines.append("")
    lines.append("| run_id | series | curve | conductor | outcome | tail < 1e-72 | M | ball_excludes_zero | overlap_with_g4 | exit_code | exit_in_log | receipt_sha256 |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in doc["runs"]:
        lines.append(
            f"| {r['run_id']} | {r['series']} | {r['curve']} | {r['conductor']} | "
            f"{r['outcome_value']} ({r['outcome_field_name']}) | {r['tail_below_1e-72']} | "
            f"{r['M']} | {r['ball_excludes_zero']} | {r['overlap_with_g4']} | "
            f"{r['exit_code_recorded']} | {r['exit_in_log']} | "
            f"{(r['receipt_sha256'] or '')[:12]}... |"
        )
    lines.append("")
    lines.append("## Discrepancies / hygiene")
    lines.append("")
    lines.append("| run | issue | severity | detail |")
    lines.append("|---|---|---|---|")
    for d in doc["discrepancies"]:
        lines.append(
            f"| {d['run']} | {d['issue']} | {d['severity']} | {d['detail']} |"
        )
    lines.append("")
    lines.append("## Reviewer verdicts")
    lines.append("")
    for k, v in doc["review_verdicts"].items():
        lines.append(f"### {k}")
        lines.append(f"- path: {v['path']}")
        lines.append(f"- sha256: {v['sha256']}")
        lines.append(f"- verdict: {v['verdict']}")
        lines.append("")
    lines.append("## Deviation note")
    lines.append("")
    dn = doc["deviation_note"]
    lines.append(f"- path: {dn['path']}")
    lines.append(f"- sha256: {dn['sha256']}")
    lines.append(f"- status: {dn['status']}")
    lines.append("")
    lines.append("> This inventory records what is on disk. It does not certify any result; ")
    lines.append("> reviewer verdicts and status fields are quoted verbatim.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    doc = build()
    if args.check:
        errs: list[str] = []
        # Digest stability (generated_at is a clock field, excluded).
        body = {k: v for k, v in doc.items() if k not in ("digest", "generated_at")}
        expected = hashlib.sha256(
            json.dumps(body, ensure_ascii=False, sort_keys=True).encode()
        ).hexdigest()
        if doc["digest"] != expected:
            errs.append("digest does not match canonical body")
        # On-disk file must match a fresh rebuild (generated_at is a clock field,
        # so it is excluded from the comparison).
        if OUT_JSON.is_file():
            written = json.loads(OUT_JSON.read_text(encoding="utf-8"))
            written_nod = {
                k: v for k, v in written.items() if k not in ("digest", "generated_at")
            }
            current = hashlib.sha256(
                json.dumps(written_nod, ensure_ascii=False, sort_keys=True).encode()
            ).hexdigest()
            fresh_nod = {
                k: v for k, v in doc.items() if k not in ("digest", "generated_at")
            }
            fresh = hashlib.sha256(
                json.dumps(fresh_nod, ensure_ascii=False, sort_keys=True).encode()
            ).hexdigest()
            if current != fresh:
                errs.append("on-disk inventory drifted from fresh rebuild")
        # Every receipt sha256 must match the file on disk.
        for r in doc["runs"]:
            if not r["receipt_path"]:
                continue
            p = Path(r["receipt_path"])
            if not p.is_absolute():
                # stored path is relative to .../research/cqrf/problems
                p = Path(__file__).resolve().parents[2] / p
            if p.exists():
                actual = _sha256(p)
                if actual != r["receipt_sha256"]:
                    errs.append(f"receipt hash drift: {r['receipt_path']}")
            else:
                errs.append(f"receipt missing: {r['receipt_path']}")
        if errs:
            print("h1_receipt_inventory check FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"h1_receipt_inventory check OK: {doc['run_count']} runs, "
              f"{doc['receipts_with_outcome']} with outcome, "
              f"{doc['receipts_passing_tail']} passing tail < 1e-72")
        return 0
    if args.write:
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                            encoding="utf-8")
        OUT_MD.write_text(_md(doc) + "\n", encoding="utf-8")
        print(f"wrote {OUT_JSON}")
        print(f"wrote {OUT_MD}")
    else:
        print(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
