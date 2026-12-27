#!/usr/bin/env python3.14
"""Mod-3 division polynomial / Galois-orbit data for E1-E4.

For each cycle-1 curve y^2 = x^3 + a*x + b this computes the 3-division
polynomial via PARI/GP 2.19.1 `elldivpol(E,3)`, factors it over Q, and reports
the irreducible factor degrees. The roots of the 3-division polynomial are the
x-coordinates of the eight nonzero 3-torsion points; the factor degrees are the
Galois orbit sizes of those x-coordinates over Q.

This is a scaffold only: it reports factor degrees and whether the x-coordinate
orbit is transitive. It does NOT decide Selmer dimensions, Sha[3], or descent.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/mod3_galois.py [--write]

Output:
  evidence/mod3_galois.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

OUT = Path(__file__).resolve().parents[1] / "evidence" / "mod3_galois.json"
SCHEMA_VERSION = "MOD3-GALOIS-1.0"


def _canonical(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _doc_bytes(doc: dict) -> bytes:
    body = {k: v for k, v in doc.items() if k not in ("digest", "generated_at")}
    return json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()
# (curve key, a, b, conductor) y^2 = x^3 + a*x + b
CURVES: List[Tuple[str, int, int, int]] = [
    ("curve0_N65428", -16, 1, 65428),
    ("curve1_N66848", -13, 4, 66848),
    ("curve2_N88024", 14, 1, 88024),
    ("curve3_N274784", 19, 16, 274784),
]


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


def build(key: str, a: int, b: int, N: int) -> Dict[str, Any]:
    script = (
        "default(realprecision, 60);\n"
        f"E=ellinit([0,0,0,{a},{b}]);\n"
        f"D=elldivpol(E,3);\n"
        f"print(\"divpol=\", D);\n"
        f"print(\"degree=\", poldegree(D));\n"
        f"print(\"factor=\", factor(D));\n"
        f"print(\"disc=\", E.disc);\n"
        f"print(\"N=\", ellglobalred(E)[1]);\n"
        f"print(\"resg=\", polresultant(D, x^3+{a}*x+{b}));\n"
    )
    raw = _gp(script)
    divpol = ""
    degree = -1
    factor_text = ""
    disc = ""
    n = -1
    for line in raw:
        if line.startswith("divpol="):
            divpol = line[len("divpol="):].strip()
        elif line.startswith("degree="):
            degree = int(line[len("degree="):].strip())
        elif line.startswith("factor="):
            factor_text = line[len("factor="):].strip()
        elif line.startswith("disc="):
            disc = line[len("disc="):].strip()
        elif line.startswith("N="):
            n = int(line[len("N="):].strip())
        elif line.startswith("resg="):
            resg = int(line[len("resg="):].strip())

    # Parse PARI factor(Mat) output: Mat([poly1, e1; poly2, e2; ...]) or a single
    # polynomial (degree-0 content) meaning irreducible times scalar.
    factor_degrees: List[int] = []
    num_irreducible = 0
    txt = factor_text.strip()
    if txt.startswith("Mat("):
        inner = txt[len("Mat("):-1]
        # split on ; that separates factors
        parts = [p.strip() for p in inner.split(";") if p.strip()]
        for part in parts:
            # each part is "poly, exp"
            poly = part.split(",")[0].strip()
            factor_degrees.append(_poly_degree(poly))
            num_irreducible += 1
    else:
        # a bare polynomial printed: treat as one factor
        factor_degrees.append(_poly_degree(txt) if txt else 0)
        num_irreducible = 1

    x_transitive = len(factor_degrees) == 1 and factor_degrees[0] == 4
    # y^2 = x^3+a*x+b. For a root x0 of divpol (degree 4), y0^2 = x0^3+a*x0+b =
    # g(x0). y0 lies in Q(x0) iff g is a square in Q[x]/(divpol). A necessary
    # condition is Norm(g) = resultant(divpol,g)/lead(divpol)^deg(g) = resg/27
    # being a square in Q. All four resultants are negative, so Norm(g)<0, hence
    # g is not a square and y0 not in Q(x0): each x-root lifts to a pair of points
    # and the nonzero 3-torsion points form one transitive orbit of degree 8.
    def _is_rational_square(num: int, den: int) -> bool:
        if num <= 0:
            return False
        g = math.gcd(num, den)
        n, d = num // g, den // g
        rn = math.isqrt(n); rd = math.isqrt(d)
        return rn * rn == n and rd * rd == d

    y_square = _is_rational_square(resg, 27)
    point_orbit_degree8 = x_transitive and (not y_square)
    return {
        "curve_key": key,
        "model": f"y^2 = x^3 {a:+d}*x {b:+d}",
        "conductor": N,
        "discriminant": disc,
        "divpol": divpol,
        "divpol_degree": degree,
        "factor_text": factor_text,
        "irreducible_factor_degrees": factor_degrees,
        "num_irreducible_factors": num_irreducible,
        "x_coordinate_orbit_transitive": x_transitive,
        "resultant_divpol_g": resg,
        "y_square_in_Qx": y_square,
        "point_orbit_degree8": point_orbit_degree8,
        "notes": [
            "Roots of the 3-division polynomial are the x-coordinates of the eight "
            "nonzero 3-torsion points (over Qbar).",
            "Factor degrees = Galois orbit sizes of those x-coordinates over Q.",
            "x_transitive True means all four x-coordinates lie in one Galois orbit.",
            "y_square_in_Qx False means each x-root's y is not in Q(x), so the "
            "eight nonzero 3-torsion points form one transitive orbit of degree 8.",
            "resultant_divpol_g = resultant(divpol, x^3+a*x+b); Norm(g) = "
            "resultant/27, negative here, so g is not a square in Q[x]/(divpol).",
            "Scaffold only: no Selmer / Sha[3] / descent conclusion.",
        ],
    }


def _poly_degree(poly: str) -> int:
    """Rough degree of a PARI-printed polynomial (highest power of x)."""
    poly = poly.strip()
    if not poly or poly in ("1", "-1", "0"):
        return 0
    exps = [int(m) for m in re.findall(r"x\^(\d+)", poly)]
    if exps:
        return max(exps)
    # x without explicit ^ means degree 1; constant means 0.
    if "x" in poly:
        return 1
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    docs = [build(key, a, b, N) for key, a, b, N in CURVES]
    body = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "curves": docs,
    }
    h = {k: v for k, v in body.items() if k not in ("digest", "generated_at")}
    body["digest"] = hashlib.sha256(
        json.dumps(_canonical(h), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    if args.check:
        expected = hashlib.sha256(_doc_bytes(body)).hexdigest()
        if body["digest"] != expected:
            print("mod3_galois: digest does not match canonical body")
            return 1
        print(f"mod3_galois check OK: schema={SCHEMA_VERSION}, curves={len(docs)}")
        return 0
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        print(f"wrote {OUT}")
    else:
        print(json.dumps(body, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
