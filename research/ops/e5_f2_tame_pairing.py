#!/usr/bin/env python3.14
"""Verify tame local Tate-pairing orthogonality for E5 at p=7,19.

Uses the direct-script local class coordinates (v mod 3, unit class index t) and the
tame cubic Hilbert pairing matrix [[0,1],[-1,0]] on Q_p*/Q_p*^3 for p = 1 mod 3.
Reads E5 local span bases from the F2 certificate and writes a JSON result.
BSD remains OPEN; this only closes the tame split-prime pairing check.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CERT = EVID / "e5_local_tate_certificate_2026-12-27.json"


def pair(a, b):
    # coordinates (valuation, unit-class) for p = 1 mod 3
    return (a[0] * b[1] - a[1] * b[0]) % 3


def main():
    d = json.loads(CERT.read_text())
    out = {"curve": d.get("curve", "E5"), "label": d.get("label", "1862a1"),
           "method": "tame cubic Hilbert symbol in (valuation, unit-class) basis",
           "primes": {}}
    for p in ("7", "19"):
        loc = d["local"][p]
        assert loc["place"] == "split"
        phi = [tuple(x) for x in loc["span_phi_basis"]]
        hat = [tuple(x) for x in loc["span_hat_basis"]]
        all_pairs = [[pair(a, b) for b in hat] for a in phi]
        orth = all(v == 0 for row in all_pairs for v in row)
        # annihilator of phi under the skew pairing
        if len(phi) == 1:
            a = phi[0]
            # pair(a,(x,y)) = a[0]*y - a[1]*x = 0, so annihilator = span(a)
            ann_phi = [tuple((a[0] * m % 3, a[1] * m % 3)) for m in (0, 1, 2)]
            ann_set = {tuple(x) for x in ann_phi}
        else:
            ann_set = {(0, 0)}
        # rebuild the F3 span explicitly
        span_hat_set = {(0, 0)}
        for b in hat:
            span_hat_set |= {((x[0] + m * b[0]) % 3, (x[1] + m * b[1]) % 3)
                             for x in list(span_hat_set) for m in (1, 2)}
        out["primes"][p] = {
            "span_phi": phi, "span_hat": hat,
            "pairing_values_phi_hat": all_pairs,
            "orthogonal": orth,
            "span_hat_equals_annihilator": span_hat_set == ann_set,
            "dimensions_sum_h": len(phi) + len(hat) == loc["h_phihat_space"],
        }
    out["all_tame_checks_pass"] = all(v["orthogonal"] and v["span_hat_equals_annihilator"]
                                      and v["dimensions_sum_h"] for v in out["primes"].values())
    (EVID / "e5_f2_tame_pairing_2026-12-27.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
