#!/usr/bin/env python3.14
"""Untracked BSD evidence manifest (data collection only).

Lists all untracked BSD evidence/tooling files under the millennium folder with
size + sha256, grouped into milestone buckets. No deletion, no commit — the
owner decides the commit set.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/untracked_manifest.py [--write]

Output:
  evidence/manifest_bsd_2026-12-27.json
  evidence/manifest_bsd_2026-12-27.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

MILLENNIUM = Path(__file__).resolve().parents[1]
EVIDENCE = MILLENNIUM / "evidence"
TOOLING = MILLENNIUM / "tooling"
OUT_JSON = EVIDENCE / "manifest_bsd_2026-12-27.json"
OUT_MD = EVIDENCE / "manifest_bsd_2026-12-27.md"
SCHEMA_VERSION = "BSD-MANIFEST-1.0"
REPO_ROOT = MILLENNIUM.parents[3]

# Milestone buckets for untracked BSD files.
MILESTONES = ["M0", "M1", "M2", "M3", "M4", "M5", "out-of-scope"]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_untracked(root: Path) -> List[Path]:
    """List untracked files under root using git ls-files."""
    r = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"],
        capture_output=True, text=True, timeout=60, cwd=str(root),
    )
    if r.returncode != 0:
        return []
    out: List[Path] = []
    for line in r.stdout.splitlines():
        p = root / line
        if p.is_file():
            out.append(p)
    return out


def _milestone_bucket(path: Path) -> str:
    """Assign a file to a milestone bucket based on its path/name."""
    rel = path.relative_to(MILLENNIUM).as_posix()
    name = path.name.lower()
    parent = path.parent.name.lower()

    # M0: four-curve rank equality / grid / certified L-deriv receipts
    if any(s in rel for s in ("bsd_obligation_grid", "bsd_elldata_crosscheck",
                               "certified_lderiv", "receipt_curve", "g4/", "h1/")):
        return "M0"
    # M1: exact MW + regulator certificate
    if any(s in rel for s in ("mw_inputs", "mw_literature", "regulator_precision",
                               "saturation_scan", "sha3_probe")):
        return "M1"
    # M2: odd-primary Sha / 3-descent
    if any(s in rel for s in ("sha3_e5_selmer", "e5_isogeny", "e5_local_kummer",
                               "mod3_galois")):
        return "M2"
    # M3: p-adic leading term
    if "padic" in rel:
        return "M3"
    # M4: audit/hygiene
    if any(s in rel for s in ("h1_receipt_inventory", "manifest_bsd",
                               "validation_run", "padic_resource")):
        return "M4"
    # M5: public artifact — none yet on disk
    return "out-of-scope"


def build() -> dict:
    untracked = _git_untracked(REPO_ROOT)
    bsd_files: List[Path] = []
    for p in untracked:
        try:
            rel = p.relative_to(MILLENNIUM)
        except ValueError:
            continue
        bsd_files.append(p)

    buckets: Dict[str, List[Dict[str, Any]]] = {m: [] for m in MILESTONES}
    for p in sorted(bsd_files):
        st = p.stat()
        entry: Dict[str, Any] = {
            "path": p.relative_to(MILLENNIUM).as_posix(),
            "size_bytes": st.st_size,
            "sha256": _sha256(p),
            "milestone": _milestone_bucket(p),
        }
        buckets[entry["milestone"]].append(entry)

    # Flag potential duplicates/stale references by name patterns.
    flags: List[Dict[str, str]] = []
    names = [e["path"] for b in buckets.values() for e in b]
    for n in names:
        ln = n.lower()
        if "old" in ln or "stale" in ln or "superseded" in ln:
            flags.append({"path": n, "flag": "possible_stale_reference"})
        # Check for duplicate base names across different directories.
        base = n.rsplit("/", 1)[-1]
        if names.count(base) > 1:
            flags.append({"path": n, "flag": "duplicate_basename"})

    body: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "note": ("Manifest of untracked BSD evidence/tooling files. Grouped by "
                 "milestone bucket; the owner decides the commit set. No deletion, "
                 "no commit performed here."),
        "file_count": len(bsd_files),
        "buckets": buckets,
        "flags": flags,
    }
    h = {k: v for k, v in body.items() if k not in ("digest", "generated_at")}
    body["digest"] = hashlib.sha256(
        json.dumps(h, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return body


def _md(doc: dict) -> str:
    lines = ["# Untracked BSD Evidence Manifest", ""]
    lines.append(f"Schema version: {doc['schema_version']}")
    lines.append(f"Generated at: {doc['generated_at']}")
    lines.append(f"File count: {doc['file_count']}")
    lines.append("")
    lines.append("## Buckets")
    lines.append("")
    lines.append("| milestone | file | size_bytes | sha256 |")
    lines.append("|---|---|---|---|")
    for m in MILESTONES:
        for e in doc["buckets"][m]:
            lines.append(f"| {m} | {e['path']} | {e['size_bytes']} | {e['sha256'][:16]}... |")
    lines.append("")
    lines.append("## Flags")
    lines.append("")
    lines.append("| path | flag |")
    lines.append("|---|---|")
    for f in doc["flags"]:
        lines.append(f"| {f['path']} | {f['flag']} |")
    lines.append("")
    lines.append("> No deletion, no commit performed here. The owner decides the commit set.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    doc = build()
    if args.check:
        expected = hashlib.sha256(
            json.dumps({k: v for k, v in doc.items()
                        if k not in ("digest", "generated_at")},
                        ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if doc["digest"] != expected:
            print("untracked_manifest: digest does not match canonical body")
            return 1
        print(f"untracked_manifest check OK: schema={SCHEMA_VERSION}, "
              f"files={doc['file_count']}")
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
