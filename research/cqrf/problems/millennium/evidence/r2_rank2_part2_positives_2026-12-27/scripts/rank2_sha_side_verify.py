#!/usr/bin/env python3.14
"""Determine which side of Sha carries excess for the 10 rank-2 excess-2 controls.

Input: evidence/sha3_rank2_controls_2026-12-27/candidates.tsv (first 5 columns for the
10 control labels) and direct_selmer/results.jsonl.
Uses saturated E and E' Mordell-Weil bases (PARI ellsaturation) and the two Kummer maps:
  phihat side: alpha(P)=y(P) on the Tate model (plus alpha(T)=1/a3),
  phi side: alpha'(P) on E' via the direct Selmer implementation.
Writes JSONL + summary JSON into evidence/sha3_rank2_controls_2026-12-27/direct_selmer/.
BSD remains OPEN; all claims are machine-bounded.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")  # part-2 copy: absolute root
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "r2_rank2_part2_positives_2026-12-27"  # verification copy: writes only inside the new folder
REPRO = EVID / "sha3_repro_2026-12-27"
sys.path.insert(0, str(REPRO))
import sel_phi_direct as D  # noqa: E402


def vp(n: int, p: int) -> int:
    if n == 0:
        return 10**9
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def vq(q: F, p: int) -> int:
    return vp(q.numerator, p) - vp(q.denominator, p)


def rank_mod3(vectors: list[list[int]], n: int) -> int:
    rows = [[x % 3 for x in v] for v in vectors]
    # rref
    R = []
    piv = []
    for row in rows:
        row = row[:]
        for r, pc in zip(R, piv):
            if row[pc]:
                fac = row[pc]
                row = [(x - fac * y) % 3 for x, y in zip(row, r)]
        pcol = next((i for i, x in enumerate(row) if x % 3), None)
        if pcol is None:
            continue
        inv = {1: 1, 2: 2}[row[pcol] % 3]
        row = [(x * inv) % 3 for x in row]
        R.append(row)
        piv.append(pcol)
    return len(R)


def gp_points(a, gens):
    """Saturated E basis and saturated E' basis on models E0 and ellisogeny(E0,[0,0])."""
    s = f"""
E0=ellinit({a});
G0=ellsaturation(E0,{gens},10000);
print("G0\\t",G0);
iso=ellisogeny(E0,[0,0]); Ep=ellinit(iso[1]);
r=ellrank(Ep,12); print("RP\\t",[r[1],r[2]]); print("Gp\\t",ellsaturation(Ep,r[4],10000));
print("TOR\\t",[elltors(E0)[1],elltors(Ep)[1]]);
TPp=elltors(Ep)[3]; print("TP\\t",if(#TPp==0,"[]",TPp));
"""
    d = {}
    for ln in D.gp(s):
        if "\t" in ln:
            k, v = ln.split("\t", 1)
            d[k.strip()] = v.strip()
    return d


def alpha_prime_data(a, T, gens):
    """x0, y0, lam and E' model for the direct-script Kummer map alpha' on E'."""
    d = D.gp_data(a, T, gens)
    EP = [F(t) for t in d["EP"].strip("[]").split(",")]
    x0s = d["X0"].strip("[]").split(",")
    assert len(x0s) == 3, d["X0"]
    x0, Bq, Dq = (F(t.strip(" []")) for t in x0s)
    s2 = Dq / F(-3)
    sq = F(isqrt(s2.numerator), isqrt(s2.denominator))
    assert sq * sq == s2
    y0 = (F(-Bq) / 2 + sq / 2, sq)
    a1, a2, a3, a4, a6 = EP
    num = D.kadd((3 * x0**2 + 2 * a2 * x0 + a4, F(0)), D.ksc(-a1, y0))
    den = D.kadd(D.ksc(F(2), y0), (a1 * x0 + a3, F(0)))
    lam = D.kmul(num, D.kinv(den))

    def alpha(x, y):
        return D.kadd(D.kadd((F(y), F(0)), D.ksc(F(-1), y0)), D.ksc(-(F(x) - x0), lam))
    return alpha, EP, d


def class_rank_K(alphas):
    """Rank in K*/K*3 of alpha classes using cube tests (at most two generators)."""
    vals = [a for a in alphas if a != (0, 0)]
    n = len(vals)
    if n == 0:
        return 0, []
    if n > 3:  # DEVIATION (part-2 copy): was n > 2
        raise RuntimeError("class_rank_K handles at most three generators")
    rel = []
    # exponent vectors in F3^n, excluding zero
    import itertools
    for exps in itertools.product(range(3), repeat=n):
        if not any(exps):
            continue
        z = (F(1), F(0))
        for e, v in zip(exps, vals):
            for _ in range(e):
                z = D.kmul(z, v)
        if D._is_cube_K(z):
            rel.append(list(exps))
    kernel_size = 1 + len(rel)
    # 1,3,9 -> rank 2,1,0 for n=2; adjust for n=1
    rank = n
    k = kernel_size
    while k > 1:
        if k % 3:
            raise RuntimeError(("unexpected kernel size", kernel_size, rel))
        k //= 3
        rank -= 1
    return rank, rel


def main() -> int:
    labels = set()
    for l in open(CTRL / "direct_selmer/results.jsonl"):
        labels.add(json.loads(l)["label"])
    cand = {}
    for l in open(CTRL / "candidates.tsv"):
        p = l.rstrip("\n").split("\t")
        if p[0] in labels:
            cand[p[0]] = p
    direct = {json.loads(l)["label"]: json.loads(l) for l in open(CTRL / "direct_selmer/results.jsonl")}
    out = []
    for lab in sorted(labels):
        p = cand[lab]
        a = json.loads(p[1]); T = json.loads(p[2]); gens = p[4]
        d0 = D.gp_data(a, T, gens)
        S = D.parse_vec(d0["S"])
        S = sorted(set(int(x) for x in S))
        gd = gp_points(a, gens)
        G0 = D._parse_points(gd["G0"])
        Gp = D._parse_points(gd["Gp"])
        # DEVIATION (part-2 copy): include the generator of E'(Q)[3] (needed when E'(Q) has a rational 3-torsion point)
        TPp = D._parse_points(gd["TP"]) if "TP" in gd else []
        # phihat side image: y coordinates on the Tate model (E0 is already Tate) + alpha(T)=1/a3
        vecs_hat = []
        for (x, y) in G0:
            if y != 0:
                vecs_hat.append([vq(y, pr) % 3 for pr in S])
        a3 = int(a[2])
        vecs_hat.append([vq(F(1, a3), pr) % 3 for pr in S])
        dim_img_hat = rank_mod3(vecs_hat, len(S))
        # phi side image: alpha'(Gp) classes in K*/K*3
        alpha, EP, _ = alpha_prime_data(a, T, gens)
        als = [alpha(x, y) for (x, y) in Gp + TPp]
        dim_img_phi, rel = class_rank_K(als)
        r = direct[lab]["rank"]
        assert dim_img_phi + dim_img_hat == r + 1, (lab, dim_img_phi, dim_img_hat, r)
        shae = direct[lab]["dim_sel_phi_direct"] - dim_img_phi
        shaep = direct[lab]["dim_sel_phihat_direct"] - dim_img_hat
        assert shae >= 0 and shaep >= 0
        if shae == 0 and shaep > 0:
            sha3_side, sha3_dim = "Sha(E')[3]", shaep
        elif shaep == 0 and shae > 0:
            sha3_side, sha3_dim = "Sha(E)[3]", shae
        else:
            sha3_side, sha3_dim = "undetermined", None
        rec = {
            "label": lab, "a": a, "S": S, "rank": r,
            "dim_sel_phi": direct[lab]["dim_sel_phi_direct"],
            "dim_sel_phihat": direct[lab]["dim_sel_phihat_direct"],
            "excess": direct[lab]["excess_direct"],
            "dim_image_Eprime_over_phiE": dim_img_phi,
            "dim_image_E_over_phihatEprime": dim_img_hat,
            "dim_Sha_E_phi": shae,
            "dim_Sha_Eprime_phihat": shaep,
            "nonzero_side": ("both" if shae and shaep else
                             "E[phi]" if shae else "E'[phihat]" if shaep else "none"),
            "sha3_nonzero_group": sha3_side,
            "sha3_dim": sha3_dim,
            "G0_y_classes": [str(y) for _, y in G0],
            "Gp_alpha_classes": [[str(x), str(y)] for (x, y) in als],
            "cube_relations": rel,
            "torsion_orders": gd["TOR"],
            "ep_rank": gd["RP"],
        }
        out.append(rec)
        print(json.dumps(rec, sort_keys=True))
    (CTRL / "direct_selmer/sha_side.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in out) + "\n")
    import collections
    print("SUMMARY", dict(collections.Counter(r["nonzero_side"] for r in out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
