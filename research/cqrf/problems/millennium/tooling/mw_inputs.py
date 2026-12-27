#!/usr/bin/env python3.14
"""Mordell-Weil input collector for the four rank-3 curves E1-E4.

Emits one JSON file per curve (under evidence/mw_inputs/) with the raw PARI/GP
quantities that feed an exact Mordell-Weil / regulator certificate:

  * model a-invariants (input model y^2 = x^3 + a*x + b), conductor, c4/c6/Delta
  * points from ellrank(E,4) and ellsaturation(E, points, 100)
  - height (Gram) matrix via PARI ellheight at stated precision; determinant =
    the regulator for the returned basis
  * local reduction data elllocalred at every bad prime (prime divisors of Delta)
  * root number
  * exact references to the grid cells and G4 / builder receipts that already
    exist on disk

No PROVED / proof / theorem wording is emitted: this is a data-collection tool,
not a certificate. It reproduces, from PARI/GP 2.19.1, the same curve data the
grid and sha3_probe already record, so it can be diffed against them.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/mw_inputs.py [--write]

Output (one file per curve):
  evidence/mw_inputs/mw_inputs_curve{idx}_N{N}.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

OUT_DIR = Path(__file__).resolve().parents[1] / "evidence" / "mw_inputs"
FOUR: List[Tuple[int, int, int, int]] = [
    (0, -16, 1, 65428),   # curve 0, y^2 = x^3 - 16x + 1
    (1, -13, 4, 66848),   # curve 1, y^2 = x^3 - 13x + 4
    (2, 14, 1, 88024),    # curve 2, y^2 = x^3 + 14x + 1
    (3, 19, 16, 274784),  # curve 3, y^2 = x^3 + 19x + 16
]
REALPRECISION = 80
SATURATION_B = 100


def _gp(script: str) -> List[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        p = f.name
    try:
        r = subprocess.run(["gp", "-q", p], capture_output=True, text=True, timeout=180)
    finally:
        Path(p).unlink(missing_ok=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _canonical(obj: Any) -> Any:
    """Canonical JSON-ish form: recursively stringify dict keys and sort."""
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _on_curve(a: int, b: int, x: Any, y: Any) -> bool:
    xi, yi = int(x), int(y)
    return yi * yi - xi ** 3 - a * xi - b == 0


def _script(idx: int, a: int, b: int, N: int) -> str:
    lines = [f"default(realprecision, {REALPRECISION});",
             f"E=ellinit([0,0,0,{a},{b}]);",
             f"g=ellglobalred(E);",
             f"rk=ellrank(E,4);",
             f"L=rk[4];",
             f"S=ellsaturation(E,L,{SATURATION_B});",
             f"H=ellheightmatrix(E,L);",
             f"D=matdet(H);",
             f"f=factor(E.disc);",
             f"print(\"MW\\tindex\\t{idx}\");",
             f"print(\"MW\\tmodel_a\\t0\\t0\\t0\\t{a}\\t{b}\");",
             f"print(\"MW\\tc4\\t\", E.c4);",
             f"print(\"MW\\tc6\\t\", E.c6);",
             f"print(\"MW\\tdisc\\t\", E.disc);",
             f"print(\"MW\\tN\\t\", g[1]);",
             f"print(\"MW\\trootno\\t\", ellrootno(E));",
             f"print(\"MW\\trank_lower\\t\", rk[1]);",
             f"print(\"MW\\trank_upper\\t\", rk[2]);",
             f"print(\"MW\\ttors_order\\t\", elltors(E)[1]);",
             f"for(i=1,#L, print(\"MW\\tpoint\\t\", i-1, \"\\t\", L[i][1], \"\\t\", L[i][2]));",
             f"print(\"MW\\tsat_count\\t\", #S);",
             f"for(i=1,#S, print(\"MW\\tsat_point\\t\", i-1, \"\\t\", S[i][1], \"\\t\", S[i][2]));",
             f"print(\"MW\\theight_det\\t\", D);",
             f"for(i=1,#L, for(j=1,#L, print(\"MW\\theight_entry\\t\", i-1, \"\\t\", j-1, \"\\t\", ellheight(E,L[i],L[j]))));",
             f"print(\"MW\\tnbad\\t\", #f[,1]);",
             f"for(i=1,#f[,1], p=f[i,1]; if(p>1, print(\"MW\\tbad_prime\\t\", p)));",
             f"for(i=1,#f[,1], p=f[i,1]; if(p>1, print(\"MW\\tlocal\\t\", p, \"\\t\", elllocalred(E,p))));",
             ]
    return "\n".join(lines) + "\n"


def _rat(token: str) -> str:
    """Return a PARI-printed rational/integer verbatim (exact, no float coercion)."""
    return token.strip()


def build(idx: int, a: int, b: int, N: int) -> Dict[str, Any]:
    raw = _gp(_script(idx, a, b, N))
    bad_primes: List[int] = []
    local: Dict[str, str] = {}
    data: Dict[str, Any] = {
        "schema_version": "MW-INPUTS-1.0",
        "curve_index": idx,
        "model": f"y^2 = x^3 {a:+d}*x {b:+d}",
        "model_a_invariants": [0, 0, 0, a, b],
        "precision": REALPRECISION,
        "saturation_bound": SATURATION_B,
        "sources": {
            "grid": "evidence/bsd_obligation_grid.json",
            "grid_cells": {
                "rank": f"curve{('(-16,1)','(-13,4)','(14,1)','(19,16)')[idx]}.rank",
                "selmer2": f"curve{('(-16,1)','(-13,4)','(14,1)','(19,16)')[idx]}.selmer2",
                "root_number": f"curve{('(-16,1)','(-13,4)','(14,1)','(19,16)')[idx]}.root_number",
                "analytic_rank": f"curve{('(-16,1)','(-13,4)','(14,1)','(19,16)')[idx]}.analytic_rank",
                "rank_equality": f"curve{('(-16,1)','(-13,4)','(14,1)','(19,16)')[idx]}.rank_equality",
                "saturation": f"curve{('(-16,1)','(-13,4)','(14,1)','(19,16)')[idx]}.saturation",
                "sha_pred": f"curve{('(-16,1)','(-13,4)','(14,1)','(19,16)')[idx]}.sha_pred",
            },
            "g4_receipt": f"evidence/certified_lderiv/g4/receipt_curve{idx}_N{N}.json",
            "builder_receipt": f"evidence/certified_lderiv/receipt_curve{idx}_N{N}.json",
            "sha3_probe": "evidence/sha3_probe.json",
        },
        "notes": [
            "Raw PARI/GP 2.19.1 output; exact rationals printed verbatim.",
            "Height (Gram) matrix via ellheight at realprecision "
            f"{REALPRECISION}; determinant is the regulator for the ellrank basis.",
            "ellsaturation(...) reorders/re-signs the basis, so the index is read off "
            "the regulator ratio, not list equality.",
            "Data collection only: no status or certificate wording is emitted.",
        ],
    }
    points: List[List[str]] = []
    sat_points: List[List[str]] = []
    height_entries: Dict[str, str] = {}
    for line in raw:
        p = line.split("\t")
        if len(p) < 2 or p[0] != "MW":
            continue
        k = p[1]
        if k == "model_a":
            data["model_a_invariants"] = [int(x) for x in p[2:]]
        elif k == "c4":
            data["c4"] = _rat(p[2])
        elif k == "c6":
            data["c6"] = _rat(p[2])
        elif k == "disc":
            data["discriminant"] = _rat(p[2])
        elif k == "N":
            data["conductor"] = int(p[2])
        elif k == "rootno":
            data["root_number"] = int(p[2])
        elif k == "rank_lower":
            data["rank_lower"] = int(p[2])
        elif k == "rank_upper":
            data["rank_upper"] = int(p[2])
        elif k == "tors_order":
            data["torsion_order"] = int(p[2])
        elif k == "point":
            points.append([_rat(p[3]), _rat(p[4])])
        elif k == "sat_count":
            data["saturation_count"] = int(p[2])
        elif k == "sat_point":
            sat_points.append([_rat(p[3]), _rat(p[4])])
        elif k == "height_det":
            data["regulator_determinant"] = _rat(p[2])
        elif k == "height_entry":
            height_entries[f"{p[2]},{p[3]}"] = _rat(p[4])
        elif k == "nbad":
            data["num_bad_primes"] = int(p[2])
        elif k == "bad_prime":
            bad_primes.append(int(p[2]))
        elif k == "local":
            local[p[2].strip()] = p[3].strip()
    data["points"] = points
    data["saturated_points"] = sat_points
    n = len(points)
    matrix: List[List[str]] = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(height_entries.get(f"{i},{j}", ""))
        matrix.append(row)
    data["height_matrix"] = matrix
    data["bad_primes"] = bad_primes
    data["local_reduction"] = {int(p): local[str(p)] for p in bad_primes}
    body = {k: v for k, v in data.items() if k != "digest"}
    data["digest"] = hashlib.sha256(
        json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return data


def verify(idx: int, a: int, b: int, N: int) -> List[str]:
    """Deterministic checks: points on curve, height matrix symmetric, and a
    rerun produces byte-identical JSON."""
    errs: List[str] = []
    doc1 = build(idx, a, b, N)
    doc2 = build(idx, a, b, N)
    if json.dumps(doc1, sort_keys=True) != json.dumps(doc2, sort_keys=True):
        errs.append(f"curve{idx}: rerun is not deterministic")
    for x, y in doc1["points"]:
        if not _on_curve(a, b, x, y):
            errs.append(f"curve{idx}: point ({x},{y}) not on curve")
    H = doc1["height_matrix"]
    n = len(H)
    for i in range(n):
        for j in range(n):
            if H[i][j] != H[j][i]:
                errs.append(f"curve{idx}: height matrix not symmetric at ({i},{j})")
    det = doc1["regulator_determinant"]
    if det != doc2["regulator_determinant"]:
        errs.append(f"curve{idx}: regulator not deterministic")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if args.check:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        errs: List[str] = []
        all_ok = True
        for idx, a, b, N in FOUR:
            errs.extend(verify(idx, a, b, N))
            out = OUT_DIR / f"mw_inputs_curve{idx}_N{N}.json"
            if out.is_file():
                written = json.loads(out.read_text(encoding="utf-8"))
                written_no_digest = {k: v for k, v in written.items() if k != "digest"}
                current = hashlib.sha256(
                    json.dumps(_canonical(written_no_digest), ensure_ascii=False).encode()).hexdigest()
                doc = build(idx, a, b, N)
                fresh_no_digest = {k: v for k, v in doc.items() if k != "digest"}
                fresh = hashlib.sha256(
                    json.dumps(_canonical(fresh_no_digest), ensure_ascii=False).encode()).hexdigest()
                if current != fresh:
                    errs.append(f"curve{idx}: written file hash drifted from rebuild")
                    all_ok = False
        if errs:
            print("CHECK FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"mw_inputs check OK: {len(FOUR)} curves deterministic and valid")
        return 0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for idx, a, b, N in FOUR:
        doc = build(idx, a, b, N)
        if args.write:
            out = OUT_DIR / f"mw_inputs_curve{idx}_N{N}.json"
            out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                           encoding="utf-8")
            print(f"wrote {out}")
        else:
            print(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
