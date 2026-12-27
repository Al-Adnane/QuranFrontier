#!/usr/bin/env python3.14
"""Attempt/record explicit torsor conversion for the 10 rank-2 Selmer classes.

Current status is intentionally explicit: explicit cohomology/Selmer classes exist
and are locally admissible (from the direct Selmer computation), but the current
toolchain has no 3-covering map from a Q(S,3)/K(S,3) class to a ternary plane cubic
aX^3+bY^3+cZ^3+dXYZ=0. Magma ThreeDescent is not installed; Sage three_selmer_rank
requires Magma. This script records the gap and the exact class representatives
instead of inventing equations.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "sha3_rank2_controls_2026-12-27/direct_selmer"


def main():
    out = {
        "status": "BLOCKED_ON_EXPLICIT_3_COVERING_MAP",
        "available": "explicit Selmer/cohomology classes from direct Selmer computation",
        "missing": [
            "explicit map from Q(S,3) or minus-part K(S,3) class to ternary cubic covering",
            "Magma ThreeDescent or equivalent full 3-descent engine",
            "local-solubility and global-insolubility certificate for a plane cubic",
        ],
        "records": [],
    }
    for fn, kind in (("sha_classes.jsonl", "Sha(E')[phihat]"),
                     ("phi_side_classes.jsonl", "Sha(E)[phi]")):
        p = CTRL / fn
        if not p.exists():
            continue
        for line in open(p):
            if not line.strip():
                continue
            r = json.loads(line)
            out["records"].append({
                "label": r.get("label"),
                "group": kind,
                "representatives": r.get("representatives"),
                "cohomology_class_available": True,
                "ternary_cubic_equation": None,
                "torsor_status": "not_constructed",
                "why": "class coordinates are known; producing a plane-cubic 3-covering is a separate descent computation not implemented in this environment",
            })
    (CTRL / "torsor_conversion_attempt.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"records": len(out["records"]), "status": out["status"]}, indent=1))


if __name__ == "__main__":
    main()
