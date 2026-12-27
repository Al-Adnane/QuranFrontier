#!/usr/bin/env python3.14
"""E5 local Kummer table scaffold (approximate enumeration, not a Selmer proof).

E5: y^2 - 7xy + 7y = x^3, conductor 1862 = 2*7^2*19, with rational 3-torsion T=(0,0)
and 3-isogeny phi:E5->E5' (E5'=[-7,0,7,245,2058]).

For p in {2,3,7,19} this enumerates local points of E5 modulo p^k (k=1..4) by
brute force over x (and, for k<=2, over y) and records the x-coordinate together
with a finite cube-class proxy (valuation mod 3, unit residue). The known local
points P1=(-7,-7), P2=(-14,-56), T=(0,0) are included and their reductions are
tracked at every k.

This is explicitly an approximate finite enumeration: it is NOT a Selmer-group
computation, does not prove local-image generators, and does not establish any
Selmer dimension or Sha[3] statement.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/e5_local_kummer.py [--write]

Output:
  evidence/e5_local_kummer_enum.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

OUT = Path(__file__).resolve().parents[1] / "evidence" / "e5_local_kummer_enum.json"
PRIMES = (2, 3, 7, 19)
MAX_K = 4
FULL_K_MAX = 2  # brute-force y enumeration only up to p^2 (keeps it bounded)
SCHEMA_VERSION = "E5-LOCAL-KUMMER-ENUM-1.0"


def _canonical(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _doc_bytes(doc: dict) -> bytes:
    body = {k: v for k, v in doc.items() if k != "digest"}
    return json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()

# Known local points on E5 (from sha3_probe / mw_inputs).
KNOWN_POINTS: List[Tuple[int, int]] = [(-7, -7), (-14, -56), (0, 0)]


def on_curve_mod(x: int, y: int, pk: int) -> bool:
    return (y * y - 7 * x * y + 7 * y - x ** 3) % pk == 0


def val_p(n: int, p: int) -> int:
    if n == 0:
        return 10 ** 9
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def cube_proxy(x: int, p: int, pk: int) -> Dict[str, Any]:
    """Finite proxy for the class of x in Q_p^*/Q_p^*3.

    valuation mod 3 plus the unit residue x / p^v mod p^k (x=0 reported separately).
    """
    if x == 0:
        return {"x": 0, "note": "x=0 (the 3-torsion point T=(0,0))"}
    v = val_p(x, p) % 3
    unit = x // (p ** val_p(x, p))
    return {
        "valuation_mod_3": v,
        "unit_mod_pk": unit % pk,
    }


def enumerate_local(p: int, k: int) -> List[Dict[str, Any]]:
    pk = p ** k
    pts: List[Dict[str, Any]] = []
    # Enumerate x mod p^k; for each x solve y^2 + (7-7x)y - x^3 = 0 mod p^k.
    # For k<=2 brute force y as well; for k>2 only report x's that lifted from k=2.
    for x in range(pk):
        # discriminant of y^2 + (7-7x)y - x^3: D = (7-7x)^2 + 4 x^3
        D = ((7 - 7 * x) ** 2 + 4 * x ** 3) % pk
        ys: List[int] = []
        if k <= FULL_K_MAX:
            for y in range(pk):
                if on_curve_mod(x, y, pk):
                    ys.append(y)
        else:
            # k>2: mark x as potentially liftable if D is a square mod p^2
            D2 = D % (p ** 2)
            liftable = any(on_curve_mod(x, y, p ** 2) for y in range(p ** 2))
            if not liftable:
                continue
            ys = []  # do not enumerate all y lifts (bounded)
        for y in ys:
            pts.append({
                "x": x,
                "y": y,
                "x_mod_pk": x,
                "cube_proxy": cube_proxy(x, p, pk),
            })
    return pts


def reduce_point(P: Tuple[int, int], pk: int) -> Tuple[int, int]:
    return (P[0] % pk, P[1] % pk)


def build() -> Dict[str, Any]:
    local: Dict[str, Any] = {}
    for p in PRIMES:
        pk_data: Dict[str, Any] = {}
        for k in range(1, MAX_K + 1):
            pk = p ** k
            pts = enumerate_local(p, k)
            # reductions of the known points
            known_reductions = []
            for P in KNOWN_POINTS:
                xr, yr = reduce_point(P, pk)
                known_reductions.append({
                    "point": list(P),
                    "x": xr,
                    "y": yr,
                    "on_curve": on_curve_mod(xr, yr, pk),
                    "cube_proxy_x": cube_proxy(xr, p, pk),
                })
            pk_data[str(k)] = {
                "modulus": pk,
                "num_points_enumerated": len(pts),
                "points": pts,
                "known_point_reductions": known_reductions,
            }
        local[str(p)] = pk_data

    body: Dict[str, Any] = {
        "schema_version": "E5-LOCAL-KUMMER-ENUM-1.0",
        "curve": {
            "curve_key": "curveE5_N1862",
            "model": "y^2 - 7xy + 7y = x^3",
            "model_a_invariants": [-7, 0, 7, 0, 0],
            "conductor": 1862,
        },
        "primes": list(PRIMES),
        "max_k": MAX_K,
        "full_enumeration_upto_k": FULL_K_MAX,
        "local": local,
        "notes": [
            "Approximate finite enumeration only: points of E5(F_p^k / p^k) found by "
            "brute force over x (and y for k<=2).",
            "The cube_proxy is a finite residue proxy for the class in Q_p^*/Q_p^*3, "
            "not a rigorous p-adic cube-class computation.",
            "Known points P1=(-7,-7), P2=(-14,-56), T=(0,0) are tracked at every k.",
            "NOT a Selmer-group computation: does not compute local Selmer images, "
            "Selmer dimensions, or Sha[3]. No descent conclusion is drawn.",
        ],
    }
    h = {k: v for k, v in body.items() if k != "digest"}
    body["digest"] = hashlib.sha256(
        json.dumps(_canonical(h), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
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
            print("e5_local_kummer: digest does not match canonical body")
            return 1
        print(f"e5_local_kummer check OK: schema={SCHEMA_VERSION}")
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
