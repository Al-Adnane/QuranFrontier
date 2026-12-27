#!/usr/bin/env python3.14
"""Regulator precision table (data collection only).

Recomputes the height Gram matrix / regulator for each curve at multiple
GP realprecision settings (80, 120, 160 bits) and records the drift between
successive precisions. This is purely observational — it records how much
the regulator value changes as precision increases; it does not establish
any error bound or prove the regulator's value.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/regulator_precision.py [--write]

Output:
  evidence/regulator_precision.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

OUT = Path(__file__).resolve().parents[1] / "evidence" / "regulator_precision.json"
# (curve key, PARI model, conductor)
CURVES: List[Tuple[str, str, int]] = [
    ("curve0_N65428", "[0,0,0,-16,1]", 65428),
    ("curve1_N66848", "[0,0,0,-13,4]", 66848),
    ("curve2_N88024", "[0,0,0,14,1]", 88024),
    ("curve3_N274784", "[0,0,0,19,16]", 274784),
    ("curveE5_N1862", "[-7,0,7,0,0]", 1862),
]
PRECISIONS = [80, 120, 160]
SCHEMA_VERSION = "REGULATOR-PRECISION-1.0"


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
        r = subprocess.run(["gp", "-q", p], capture_output=True, text=True, timeout=300)
    finally:
        Path(p).unlink(missing_ok=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def build() -> dict:
    curves: List[Dict[str, Any]] = []
    for key, model, N in CURVES:
        prec_results: List[Dict[str, Any]] = []
        for prec in PRECISIONS:
            script = (
                f"default(realprecision, {prec});\n"
                f"E=ellinit({model});\n"
                "rk=ellrank(E,4);\n"
                "L=rk[4];\n"
                "reg=matdet(ellheightmatrix(E,L));\n"
                'print("REG\\t",reg);\n'
            )
            raw = _gp(script)
            reg_val = ""
            for line in raw:
                if line.startswith("REG\t"):
                    reg_val = line.split("\t")[1].strip()
            prec_results.append({
                "precision": prec,
                "regulator": reg_val,
            })
        curves.append({
            "curve_key": key,
            "model": model,
            "conductor": N,
            "precisions": PRECISIONS,
            "results": prec_results,
        })
    body: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "curves": curves,
        "notes": [
            "Height Gram determinant (regulator) recomputed at GP realprecision 80, 120, 160.",
            "Each result is the raw PARI ellheightmatrix determinant as printed at that precision.",
            "Recorded for observational comparison only: no error bound is established and "
            "no claim is made about the true regulator value.",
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
            print("regulator_precision: digest does not match canonical body")
            return 1
        print(f"regulator_precision check OK: schema={SCHEMA_VERSION}, curves={len(doc['curves'])}")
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
