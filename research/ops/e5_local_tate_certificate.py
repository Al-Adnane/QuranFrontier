#!/usr/bin/env python3.14
"""F2 local Tate-pairing certificate for E5 (1862a1), p=2,3,7,19.

Recomputes the direct-script local spans in the F3 local class space, records explicit
span bases and annihilators, checks dimensions sum to dim H^1(Q_p,Z/3), and checks
orthogonality of the two local spans under the standard dot pairing where applicable.
Output: JSON certificate + human summary. BSD remains OPEN; machine-bounded.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
import sel_phi_direct as D  # noqa: E402


def dot(a, b):
    return sum(x * y for x, y in zip(a, b)) % 3


def main():
    # E5 family row: 1862a1 [1,0,1,-75,242], T=[4,1], rank 2, gens [[5,-4],[6,1]]
    a = [1, 0, 1, -75, 242]
    T = [4, 1]
    gens = "[[5,-4],[6,1]]"
    d = D.gp_data(a, T, gens)
    ET = [F(t) for t in d["ET"].strip("[]").split(",")]
    EP = [F(t) for t in d["EP"].strip("[]").split(",")]
    ETs = "[" + ",".join(str(t) for t in ET) + "]"
    EPs = "[" + ",".join(str(t) for t in EP) + "]"
    S = sorted(set(int(x) for x in D.parse_vec(d["S"])))
    x0s = d["X0"].strip("[]").split(",")
    x0, Bq, Dq = (F(t.strip(" []")) for t in x0s)
    s2 = Dq / F(-3)
    sq = F(isqrt(s2.numerator), isqrt(s2.denominator)); assert sq * sq == s2
    y0 = (F(-Bq) / 2 + sq / 2, sq)
    a1, a2, a3, a4, a6 = EP
    num = D.kadd((3 * x0**2 + 2 * a2 * x0 + a4, F(0)), D.ksc(-a1, y0))
    den = D.kadd(D.ksc(F(2), y0), (a1 * x0 + a3, F(0)))
    lam = D.kmul(num, D.kinv(den))

    def alpha(x, y):
        return D.kadd(D.kadd((F(y), F(0)), D.ksc(F(-1), y0)), D.ksc(-(F(x) - x0), lam))

    gE = D._parse_points(d["GE"]); gEP = D._parse_points(d["GEP"])
    out = {"label": "1862a1", "curve": "E5", "S": S, "local": {}}
    for p in S:
        pl = D.Place(p)
        Nprec = 40 if p < 100 else 16
        ptsP = D.sample_script(EPs, p, Nprec)
        cl_phi = set(); used = 0
        for (x, v, prc, u) in ptsP:
            al = alpha(x, F(u) * F(p) ** v)
            if al == (0, 0):
                continue
            try:
                vv, _ = pl.val_unit(al)
            except ValueError:
                continue
            e = 2 if pl.kind == "ram" else 1
            if vv + 6 > e * prc:
                continue
            cl_phi.add(pl.cls(al)); used += 1
        for (x, y) in gEP:
            al = alpha(x, y)
            if al != (0, 0):
                cl_phi.add(pl.cls(al))
        if pl.kind == "split":
            ym = D.kadd(D.ksc(F(-1), y0), (-(a1 * x0 + a3), F(0)))
            alm = D.kadd(D.kadd(ym, D.ksc(F(-1), y0)), D.ksc(F(0), lam))
            c = pl.cls(alm)
            cl_phi.add(c); cl_phi.add(tuple((-t) % 3 for t in c))
        span_phi = D.rref([list(c) for c in cl_phi], pl.h)[0]
        hq = 1 if p % 3 == 2 else 2
        ptsE = D.sample_script(ETs, p, Nprec)
        cl_hat = set()
        for (x, v, prc, u) in ptsE:
            if v + 4 > prc:
                continue
            cl_hat.add(D.qclass(p, F(u) * F(p) ** v))
        for (x, y) in gE:
            if y != 0:
                cl_hat.add(D.qclass(p, F(y)))
        span_hat = D.rref([list(c) for c in cl_hat], hq)[0]
        ann_phi = D.annihilator(span_phi, pl.h)
        ann_hat = D.annihilator(span_hat, hq)
        # The direct script uses separate coordinate spaces: pl.h for the K-side
        # phi basis and hq for the Q-side phihat basis at inert p. The standard dot
        # pairing is therefore only meaningful when both sides have the same length.
        dot_applicable = bool(span_phi) and bool(span_hat) and all(
            len(x) == len(y) for x in span_phi for y in span_hat)
        orth_phi_hat = (all(dot(x, y) == 0 for x in span_phi for y in span_hat)
                        if dot_applicable else None)
        same_dual = (sorted(map(tuple, span_hat)) == sorted(map(tuple, ann_phi)))
        same_dual_other = (sorted(map(tuple, span_phi)) == sorted(map(tuple, ann_hat)))
        out["local"][str(p)] = {
            "place": pl.kind,
            "h_phi_space": pl.h, "h_phihat_space": hq,
            "dim_W_phi": len(span_phi), "dim_W_phihat": len(span_hat),
            "duality_sum_ok": len(span_phi) + len(span_hat) == hq,
            "standard_dot_applicable": dot_applicable,
            "orthogonal_under_standard_dot": orth_phi_hat,
            "span_hat_equals_ann_phi": same_dual,
            "span_phi_equals_ann_hat": same_dual_other,
            "span_phi_basis": [list(map(int, x)) for x in span_phi],
            "span_hat_basis": [list(map(int, x)) for x in span_hat],
            "ann_phi_basis": ann_phi,
            "ann_hat_basis": ann_hat,
            "sampled_phi_points_used": used,
        }
    out["all_duality_sum_ok"] = all(v["duality_sum_ok"] for v in out["local"].values())
    out["all_orthogonal_dot"] = all(v["orthogonal_under_standard_dot"] is True for v in out["local"].values())
    out["all_span_hat_equals_ann_phi"] = all(v["span_hat_equals_ann_phi"] for v in out["local"].values())
    out["note"] = ("explicit F3 span bases and direct-script dimension-sum certificates; "
                   "local Tate pairing is not the standard dot pairing in these coordinates "
                   "(e.g. p=7 and the p=2 inert spaces have different lengths), so exact "
                   "annihilator matrices require a local-duality pairing/basis conversion.")
    (EVID / "e5_local_tate_certificate_2026-12-27.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
