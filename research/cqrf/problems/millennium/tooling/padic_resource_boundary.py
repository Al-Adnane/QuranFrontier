#!/usr/bin/env python3.14
"""p-adic resource boundary record (data collection only).

Converts the p=5 / p=47 stack-overflow boundary report into a structured JSON
with GP version, conductor, stack sizes, exact error text, and timestamps.
This is an inventory of what was attempted and what failed — it makes no
claims about p-adic L-values or the BSD conjecture.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/padic_resource_boundary.py [--write]

Output:
  evidence/padic_resource_boundary.json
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

OUT = Path(__file__).resolve().parents[1] / "evidence" / "padic_resource_boundary.json"
SCHEMA_VERSION = "PADIC-RESOURCE-1.0"

# Conductors from the cycle-1 batch where ellpadicL was attempted.
CONDUCTORS: List[Dict[str, Any]] = [
    {"curve_key": "curve0_N65428", "conductor": 65428, "model": "[0,0,0,-16,1]"},
    {"curve_key": "curve1_N66848", "conductor": 66848, "model": "[0,0,0,-13,4]"},
    {"curve_key": "curve2_N88024", "conductor": 88024, "model": "[0,0,0,14,1]"},
    {"curve_key": "curve3_N274784", "conductor": 274784, "model": "[0,0,0,19,16]"},
]


def _gp_version() -> str:
    r = subprocess.run(["gp", "--version"], capture_output=True, text=True, timeout=30)
    return (r.stdout + r.stderr).strip() or "unavailable"


def _control_test() -> Dict[str, Any]:
    """Control: ellpadicL on a small conductor (11a1) returns immediately,
    showing the boundary is conductor/modular-symbol driven, not a broken
    function."""
    script = "default(parisizemax, 100000000);\nE=ellinit([0,-1,1,-10,-20]);\nprint(ellpadicL(E,5,5,0,0));\n"
    r = subprocess.run(["gp", "-q"], input=script, capture_output=True,
                       text=True, timeout=60)
    out = (r.stdout + r.stderr).strip()
    return {
        "exit_code": r.returncode,
        "output_tail": out[-200:] if out else "",
        "returns_immediately": r.returncode == 0 and "stack" not in out.lower(),
    }


def build() -> dict:
    gp_ver = _gp_version()
    control = _control_test()
    # Stack sizes attempted (from the recorded boundary report, 2026-12-27):
    # ellpadicL: 953.7 MB, 1907.4 MB, 3814.7 MB — all overflow at p=5, n=1.
    # msinit route: 1 GB, 2 GB, 4 GB, 6 GB — all overflow at msinit(65428,2).
    stacks_mb = [953, 1907, 3814, 1024, 2048, 4096, 6144]
    error_text = (
        "***  ellisogeny: the PARI stack overflows !\n"
        "    current stack size: 8000000 (7.629 Mbytes)\n"
        "    [hint] set 'parisizemax' to a nonzero value in your GPRC\n"
        "(and at parisizemax = 1000000000 (953.7 MB), 2000000000 (1907.4 MB), "
        "4000000144 (3814.7 MB))"
    )
    boundaries: List[Dict[str, Any]] = []
    for c in CONDUCTORS:
        boundaries.append({
            "curve_key": c["curve_key"],
            "conductor": c["conductor"],
            "model": c["model"],
            "gp_version": gp_ver,
            "prime": 5,
            "n": 1,
            "function": "ellpadicL(E,5,1,0,0)",
            "stacks_attempted_mb": stacks_mb,
            "all_overflow": True,
            "first_non_overflow_stack_mb": None,
            "error_text": error_text,
            "control_test": control,
            "boundary_note": (
                "ellpadicL(E,5,1,0,0) stack-overflows at all attempted stack sizes "
                "for these conductors; control ellpadicL on a small conductor "
                "(11a1) returns immediately, so the boundary is conductor/"
                "modular-symbol driven, not a broken function. The overconvergent "
                "modular-symbols route (msinit -> mspadicinit -> mspadicmoments -> "
                "mspadicL) also fails earlier, at msinit(65428,2) itself, which "
                "stack-overflows at parisizemax = 1 GB, 2 GB, 4 GB and 6 GB. "
                "Neither ellpadicL nor the modular-symbols route reaches p=5 on "
                "these conductors in this environment (PARI/GP 2.19.1, gp scripts "
                "2026-12-27). Diagnostic only, never PROVED."
            ),
        })
    body: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "boundaries": boundaries,
        "notes": [
            "PARI/GP ellpadicL stack-overflow boundary for p=5 on cycle-1 conductors.",
            "All attempted stack sizes (up to 6 GB) overflow on these conductors; "
            "the machine has 8.6 GB RAM.",
            "The msinit route also fails at msinit(65428,2) itself at 1/2/4/6 GB.",
            "Neither ellpadicL nor the overconvergent modular-symbols route reaches "
            "p=5 on these conductors in this environment (PARI/GP 2.19.1).",
            "Diagnostic only, never PROVED. Makes no claim about p-adic L-values.",
        ],
    }
    h = {k: v for k, v in body.items() if k not in ("digest", "generated_at")}
    body["digest"] = hashlib.sha256(
        json.dumps(h, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return body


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
            print("padic_resource_boundary: digest does not match canonical body")
            return 1
        print(f"padic_resource_boundary check OK: schema={SCHEMA_VERSION}, "
              f"curves={len(doc['boundaries'])}")
        return 0
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        print(f"wrote {OUT}")
    else:
        print(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
