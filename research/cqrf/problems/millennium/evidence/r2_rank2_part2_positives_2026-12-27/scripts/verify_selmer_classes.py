#!/usr/bin/env python3.14
"""Verify the explicit Q(S,3) classes for the five E'-side (phihat) part-2
rank-2 positives, modulo the image of E(Q).

Method copied from research/ops/extract_rank2_selmer_classes.py (the part-2 copy in
sha3_rank2_part2_direct_2026-12-27/scripts differs only in paths).  Here the recorded
representatives are re-checked and the independence / span checks are recorded:

  * admissible set recomputed with tooling/sha3_isogeny_descent.py (OLD.run);
  * rational image span recomputed from saturated E generators and alpha(T)=1/a3;
  * each rep: admissible, nonzero mod cubes, outside image, independent mod image;
  * span(image, reps) equals the full admissible set.

Writes verify/selmer_classes_verified.jsonl inside this folder only.
BSD remains OPEN; these are finite F3-span checks conditional on local completeness.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
MINE = EVID / "r2_rank2_part2_positives_2026-12-27"
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
sys.path.insert(0, str(ROOT / "research/cqrf/problems/millennium/tooling"))
import sel_phi_direct as D  # noqa: E402
import sha3_isogeny_descent as OLD  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "sha_side_verify", MINE / "scripts/rank2_sha_side_verify.py")
SIDE = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SIDE)


def gp_pts(P):
    return "[" + ",".join(f"[{x},{y}]" for x, y in P) + "]"


def vec_span3(rows, n):
    basis = []
    for r in rows:
        r = [x % 3 for x in r]
        for b in basis:
            piv = next(i for i, x in enumerate(b) if x)
            if r[piv]:
                f = r[piv]
                r = [(x - f * y) % 3 for x, y in zip(r, b)]
        if any(r):
            piv = next(i for i, x in enumerate(r) if x)
            inv = {1: 1, 2: 2}[r[piv]]
            r = [(x * inv) % 3 for x in r]
            basis.append(r)
    span = {tuple([0] * n)}
    for b in basis:
        span |= {tuple((x + m * y) % 3 for x, y in zip(v, b)) for v in list(span) for m in (1, 2)}
    return span, basis


def row_space(rows, n):
    return vec_span3(rows, n)[0]


def vp(n, pr):
    if n == 0:
        return 10**9
    v = 0
    while n % pr == 0:
        n //= pr; v += 1
    return v


def rat_vec(q, S):
    q = F(q)
    return [(vp(q.numerator, pr) - vp(q.denominator, pr)) % 3 for pr in S]


def main() -> int:
    sides = {json.loads(l)["label"]: json.loads(l)
             for l in open(MINE / "direct_selmer/sha_side.jsonl") if l.strip()}
    mine = {json.loads(l)["label"]: json.loads(l)
            for l in open(MINE / "direct_selmer/sha_classes.jsonl") if l.strip()}
    existing = {json.loads(l)["label"]: json.loads(l)
                for l in open(EVID / "sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_classes.jsonl")
                if l.strip()}
    cand = {}
    for l in open(MINE / "inputs/part2_7.tsv"):
        p = l.rstrip("\n").split("\t")
        cand[p[0]] = p
    out = []
    for lab in sorted(mine):
        side = sides[lab]
        if side["sha3_nonzero_group"] != "Sha(E')[3]":
            continue
        rec = mine[lab]
        p = cand[lab]
        a = json.loads(p[1]); T = json.loads(p[2]); gens = p[4]
        gd = SIDE.gp_points(a, gens)
        G0 = D._parse_points(gd["G0"])
        res = OLD.run(lab, a, T, {"rank": 2, "gens": gp_pts(G0)})
        S = list(res["S"])
        images = {pr: set(map(tuple, res["local"][str(pr)]["image_classes"])) for pr in S}
        cols = {pr: [OLD.rational_class(pr, F(q)) for q in S] for pr in S}
        admissible = []
        for e in itertools.product(range(3), repeat=len(S)):
            ok = True
            for pr in S:
                h = OLD.hdim(pr)
                vec = tuple(sum(e[j] * cols[pr][j][i] for j in range(len(S))) % 3 for i in range(h))
                if vec not in images[pr]:
                    ok = False
                    break
            if ok:
                admissible.append(list(e))
        gys = OLD.global_alpha_classes(a, gp_pts(G0), a, T)
        img_rows = [rat_vec(y, S) for y in gys if y != 0]
        img_rows.append(rat_vec(F(1, int(a[2])), S))
        img_span, img_basis = vec_span3(img_rows, len(S))
        admissible_set = set(map(tuple, admissible))
        reps = []
        current = set(img_span)
        all_reps_ok = True
        for r in rec["representatives"]:
            e = tuple(r["exponents"])
            xnum = 1
            for pr, ex in zip(S, e):
                if ex:
                    xnum *= pr ** ex
            in_adm = e in admissible_set
            in_img = e in img_span
            reps.append({
                "exponents": list(e),
                "x_numerator": r["x_numerator"],
                "x_matches_exponents": r["x_numerator"] == xnum,
                "in_admissible_set": in_adm,
                "in_rational_image": in_img,
                "outside_rational_image": in_adm and not in_img,
            })
            if not (in_adm and not in_img and r["x_numerator"] == xnum):
                all_reps_ok = False
            if not in_img:
                current = row_space(img_rows + [list(t["exponents"]) for t in reps], len(S))
        # independence chain: rep i not in span(image, earlier reps)
        indep = True
        span_prev = set(img_span)
        for idx, r in enumerate(reps):
            e = tuple(r["exponents"])
            if e in span_prev:
                indep = False
            span_prev = row_space(img_rows + [[x for x in t["exponents"]]
                                              for t in reps[:idx + 1]], len(S))
        spans_all = (current == admissible_set)
        dims_ok = (len(admissible) == 3 ** side["dim_sel_phihat"]
                   and len(img_span) == 3 ** side["dim_image_E_over_phihatEprime"]
                   and len(S) == len(side["S"])
                   and S == side["S"])
        rec_check = {
            "label": lab,
            "S": S,
            "S_matches_sha_side": S == side["S"],
            "dim_admissible": side["dim_sel_phihat"],
            "admissible_count": len(admissible),
            "dim_image": side["dim_image_E_over_phihatEprime"],
            "image_span_size": len(img_span),
            "dim_quotient": side["sha3_dim"],
            "image_y_classes": [str(y) for y in gys],
            "image_vectors": img_rows,
            "reps": reps,
            "all_reps_admissible_and_outside_image": all_reps_ok,
            "independent_mod_rational_image": indep,
            "span_image_plus_reps_equals_admissible": spans_all,
            "dims_ok": dims_ok,
            "matches_existing_sha_classes_record": rec == existing.get(lab),
            "ok": bool(all_reps_ok and indep and spans_all and dims_ok),
        }
        out.append(rec_check)
        print(json.dumps(rec_check, sort_keys=True))
    (MINE / "verify/selmer_classes_verified.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
