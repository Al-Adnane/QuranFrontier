#!/usr/bin/env python3.14
"""Extended saturation scan for E1-E4 and E5 (data collection only).

Runs `ellsaturation(E, L, B)` at B = 100, 1000, 10000 for each curve and
records whether the returned basis / regulator changes. This is explicitly
NOT a proof of global saturation — an index divisible only by primes >= B
remains possible in principle.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/saturation_scan.py [--write]

Output:
  evidence/saturation_scan.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

OUT = Path(__file__).resolve().parents[1] / "evidence" / "saturation_scan.json"
# (curve key, PARI model, conductor). E5: [-7,0,7,0,0] general model.
CURVES: List[Tuple[str, str, int]] = [
    ("curve0_N65428", "[0,0,0,-16,1]", 65428),
    ("curve1_N66848", "[0,0,0,-13,4]", 66848),
    ("curve2_N88024", "[0,0,0,14,1]", 88024),
    ("curve3_N274784", "[0,0,0,19,16]", 274784),
    ("curveE5_N1862", "[-7,0,7,0,0]", 1862),
]
B_VALUES = [100, 1000, 10000]
STACK_MB = 6000
SCHEMA_VERSION = "SATURATION-SCAN-1.0"


def _canonical(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _doc_bytes(doc: dict) -> bytes:
    body = {k: v for k, v in doc.items() if k != "digest"}
    return json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()


def _gp(script: str) -> List[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        p = f.name
    try:
        r = subprocess.run(["gp", "-q", p], capture_output=True, text=True, timeout=600)
    finally:
        Path(p).unlink(missing_ok=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def build() -> dict:
    curves: List[Dict[str, Any]] = []
    for key, model, N in CURVES:
        script = (
            f"default(parisizemax, {STACK_MB * 1000000});\n"
            "default(realprecision, 80);\n"
            f"E=ellinit({model});\n"
            "rk=ellrank(E,4);\n"
            "L=rk[4];\n"
            "regL=matdet(ellheightmatrix(E,L));\n"
        )
        for B in B_VALUES:
            script += (
                f"S=ellsaturation(E,L,{B});\n"
                f"regS=matdet(ellheightmatrix(E,S));\n"
                f"ratio=regS/regL;\n"
                f'print("B={B}\\t",#S,"\\t",ratio);\n'
            )
        raw = _gp(script)
        curve_doc: Dict[str, Any] = {
            "curve_key": key,
            "model": model,
            "conductor": N,
            "scan_bound": B_VALUES,
            "stack_mb": STACK_MB,
            "scans": [],
        }
        for line in raw:
            if not line.startswith("B="):
                continue
            parts = line.split("\t")
            b_val = int(parts[0].split("=")[1])
            ratio_str = parts[2].strip()
            # PARI prints 1 as "1.0000..."; compare numerically.
            try:
                ratio_val = float(ratio_str)
                unchanged = abs(ratio_val - 1.0) < 1e-50
            except ValueError:
                ratio_val = None
                unchanged = None
            curve_doc["scans"].append({
                "B": b_val,
                "saturation_count": int(parts[1].strip()),
                "regulator_ratio": ratio_str,
                "regulator_unchanged": unchanged,
                "new_generators_found": None,
                "index_divisible_only_by_primes_ge_B": None,
            })
        curves.append(curve_doc)
    body: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "curves": curves,
        "notes": [
            "ellsaturation(E, L, B) run at B = 100, 1000, 10000 for each curve.",
            "regulator_ratio = matdet(ellheightmatrix(E, S)) / matdet(ellheightmatrix(E, L)).",
            "Ratio 1 means the returned basis spans the same lattice (no new generators found up to B).",
            "NOT a proof of global saturation: an index divisible only by primes >= B remains possible.",
            "For E5 the model is the general model [-7,0,7,0,0] (y^2 - 7xy + 7y = x^3).",
            f"PARI stack set to {STACK_MB} MB via parisizemax; B=10000 may overflow for large conductors.",
        ],
    }
    h = {k: v for k, v in body.items() if k != "digest"}
    body["digest"] = hashlib.sha256(_doc_bytes(body)).hexdigest()
    return body


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    doc = build()
    if args.check:
        expected = hashlib.sha256(_doc_bytes(doc)).hexdigest()
        if doc["digest"] != expected:
            print("saturation_scan: digest does not match canonical body")
            return 1
        print(f"saturation_scan check OK: schema={SCHEMA_VERSION}, curves={len(doc['curves'])}")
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
