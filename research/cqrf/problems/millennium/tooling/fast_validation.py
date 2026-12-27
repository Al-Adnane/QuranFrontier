#!/usr/bin/env python3.14
"""Fast validation wrapper for the BSD evidence pipeline.

Runs every fast producer/check in sequence and records exit codes, runtimes and
output sha256 into `evidence/validation_run.json`. Never edits any receipt, log,
grid cell, status, or tracked file. All scripts are run with `--check` (no
writes); the wrapper itself only writes the validation record.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/fast_validation.py [--write]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
TOOLING = HERE
OUT = HERE.parent / "evidence" / "validation_run.json"

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

# Each entry: (label, script path, args). All are run with --check only.
STEPS: List[tuple[str, Path, List[str]]] = [
    ("mw_inputs", TOOLING / "mw_inputs.py", ["--check"]),
    ("mod3_galois", TOOLING / "mod3_galois.py", ["--check"]),
    ("sha3_probe", TOOLING / "sha3_probe.py", ["--check"]),
    ("sha3_e5_selmer", TOOLING / "sha3_e5_selmer.py", ["--check"]),
    ("e5_isogeny_maps", TOOLING / "e5_isogeny_maps.py", ["--check"]),
    ("e5_local_kummer", TOOLING / "e5_local_kummer.py", ["--check"]),
    ("lmfdb_check", TOOLING / "lmfdb_check.py", ["--check"]),
    ("h1_receipt_inventory", TOOLING / "h1_receipt_inventory.py", ["--check"]),
]

# Module-level checks (import-based, no subprocess).
MODULE_CHECKS: List[tuple[str, str]] = [
    ("bsd_obligation_grid --check",
     "research.cqrf.problems.millennium.tooling.bsd_obligation_grid"),
    ("millennium --check",
     "research.cqrf.problems.millennium.millennium"),
]

# pytest targets (fast, no network).
PYTEST_TARGETS: List[str] = [
    "research/cqrf/tests/test_mw_inputs.py",
    "research/cqrf/tests/test_sha3_probe.py",
    "research/cqrf/tests/test_sha3_e5_selmer.py",
    "research/cqrf/tests/test_evidence_schemas.py",
    "research/cqrf/tests/test_bsd_obligation_grid.py",
    "research/cqrf/tests/test_certified_lderiv_receipts.py",
]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _run_script(label: str, script: Path, args: List[str]) -> Dict[str, Any]:
    entry: Dict[str, Any] = {
        "label": label,
        "kind": "script",
        "script": str(script.relative_to(REPO)),
        "exit_code": None,
        "stdout_sha256": None,
        "stderr_sha256": None,
        "stdout_tail": None,
        "wall_seconds": None,
        "ok": False,
    }
    start = time.time()
    r = subprocess.run(
        [sys.executable, str(script)] + args,
        capture_output=True, text=True, timeout=300,
    )
    entry["wall_seconds"] = round(time.time() - start, 3)
    entry["exit_code"] = r.returncode
    entry["stdout_sha256"] = _sha256_bytes(r.stdout.encode())
    entry["stderr_sha256"] = _sha256_bytes(r.stderr.encode())
    entry["stdout_tail"] = r.stdout[-500:] if r.stdout else ""
    entry["ok"] = (r.returncode == 0)
    return entry


def _run_module_check(label: str, module: str) -> Dict[str, Any]:
    entry: Dict[str, Any] = {
        "label": label,
        "kind": "module_check",
        "module": module,
        "exit_code": None,
        "stdout_tail": None,
        "wall_seconds": None,
        "ok": False,
    }
    start = time.time()
    r = subprocess.run(
        [sys.executable, "-m", module, "--check"],
        capture_output=True, text=True, timeout=300,
        cwd=str(REPO),
    )
    entry["wall_seconds"] = round(time.time() - start, 3)
    entry["exit_code"] = r.returncode
    entry["stdout_tail"] = r.stdout[-500:] if r.stdout else ""
    entry["ok"] = (r.returncode == 0)
    return entry


def _run_pytest() -> Dict[str, Any]:
    entry: Dict[str, Any] = {
        "label": "pytest battery",
        "kind": "pytest",
        "targets": list(PYTEST_TARGETS),
        "exit_code": None,
        "wall_seconds": None,
        "passed": None,
        "failed": None,
        "ok": False,
    }
    start = time.time()
    r = subprocess.run(
        [sys.executable, "-m", "pytest"] + PYTEST_TARGETS + ["-q"],
        capture_output=True, text=True, timeout=600,
    )
    entry["wall_seconds"] = round(time.time() - start, 3)
    entry["exit_code"] = r.returncode
    entry["stdout_tail"] = r.stdout[-1000:] if r.stdout else ""
    # parse "N passed" / "N failed" from the tail
    import re
    m = re.search(r"(\d+) passed", r.stdout)
    entry["passed"] = int(m.group(1)) if m else None
    m = re.search(r"(\d+) failed", r.stdout)
    entry["failed"] = int(m.group(1)) if m else None
    entry["ok"] = (r.returncode == 0)
    return entry


def build() -> Dict[str, Any]:
    results: List[Dict[str, Any]] = []
    for label, script, args in STEPS:
        results.append(_run_script(label, script, args))
    for label, module in MODULE_CHECKS:
        results.append(_run_module_check(label, module))
    results.append(_run_pytest())

    body: Dict[str, Any] = {
        "schema_version": "VALIDATION-RUN-1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "note": ("Fast validation wrapper: every producer run with --check (no writes), "
                 "module --check imported in-process, and a fast pytest battery. Records "
                 "exit codes, runtimes and output hashes only; never edits receipts, "
                 "logs, grid cells, statuses, or tracked files."),
        "results": results,
        "all_ok": all(r["ok"] for r in results),
    }
    h = {k: v for k, v in body.items() if k not in ("digest", "generated_at")}
    body["digest"] = hashlib.sha256(
        json.dumps(h, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return body


def _md(doc: Dict[str, Any]) -> str:
    lines = ["# Fast Validation Run", ""]
    lines.append(f"Schema version: {doc['schema_version']}")
    lines.append(f"Generated at: {doc['generated_at']}")
    lines.append(f"All OK: {doc['all_ok']}")
    lines.append("")
    lines.append("| label | kind | exit_code | ok | wall_seconds |")
    lines.append("|---|---|---|---|---|")
    for r in doc["results"]:
        lines.append(
            f"| {r['label']} | {r['kind']} | {r['exit_code']} | {r['ok']} | "
            f"{r.get('wall_seconds')} |"
        )
    lines.append("")
    lines.append("## Per-run detail", "")
    lines.append("| label | stdout_sha256 | stderr_sha256 | stdout_tail |")
    lines.append("|---|---|---|---|")
    for r in doc["results"]:
        tail = (r.get("stdout_tail") or "").replace("|", "\\|").replace("\n", " ")[:120]
        lines.append(
            f"| {r['label']} | {r.get('stdout_sha256','')[:16]}... | "
            f"{r.get('stderr_sha256','')[:16]}... | {tail} |"
        )
    return "\n".join(lines)


def _canonical(obj):
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _doc_bytes(doc):
    body = {k: v for k, v in doc.items() if k not in ("digest", "generated_at")}
    return json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()


def verify() -> list[str]:
    """Deterministic checks: digest stability and result consistency."""
    errs: list[str] = []
    d1 = build()
    # Digest stability: canonical body (excluding generated_at) must match digest.
    h1 = {k: v for k, v in d1.items() if k not in ("digest", "generated_at")}
    expected = hashlib.sha256(
        json.dumps(_canonical(h1), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    if d1["digest"] != expected:
        errs.append("fast_validation: digest does not match canonical body")
    # All results must be OK.
    for r in d1["results"]:
        if not r["ok"]:
            errs.append(f"fast_validation: result not ok: {r['label']} exit={r['exit_code']}")
    # Written file, if present, must have same labels/exit_codes/ok statuses.
    if OUT.is_file():
        written = json.loads(OUT.read_text(encoding="utf-8"))
        w_labels = {(r["label"], r["exit_code"], r["ok"]) for r in written.get("results", [])}
        f_labels = {(r["label"], r["exit_code"], r["ok"]) for r in d1.get("results", [])}
        if w_labels != f_labels:
            errs.append("fast_validation: written file results differ from rebuild")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    doc = build()
    if args.check:
        errs = verify()
        if errs:
            print("fast_validation check FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"fast_validation check OK: schema={doc['schema_version']}, all_ok={doc['all_ok']}")
        return 0 if doc["all_ok"] else 1
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        print(f"wrote {OUT}")
        print(json.dumps({"schema_version": doc["schema_version"],
                          "all_ok": doc["all_ok"],
                          "results": [(r["label"], r["ok"], r["exit_code"])
                                      for r in doc["results"]]},
                         ensure_ascii=False, indent=1))
    else:
        print(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0 if doc["all_ok"] else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
