#!/usr/bin/env python3.14
"""Extract explicit nontrivial Selmer classes for the rank-2 controls whose excess lies
on the phihat side (8 of 10). For the two phi-side curves a separate K-minus-part
extraction is required; they are recorded as pending here.

For a curve with Sha-side = Sha(E')[phihat], the Sel^phihat group lives in Q(S,3) and
is computed by local conditions; modulo the image of E(Q) the quotient gives explicit
nonzero classes. This script writes explicit exponent vectors and rational representatives
in Q(S,3), not genus-1 torsor equations. BSD remains OPEN.
"""
from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")  # part-2 copy: absolute root
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "r2_rank2_part2_positives_2026-12-27"  # verification copy: writes only inside the new folder
sys.path.insert(0, str(ROOT / "research/ops"))
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
import rank2_sha_side as SIDE  # noqa: E402
import sel_phi_direct as D  # noqa: E402
sys.path.insert(0, str(ROOT / "research/cqrf/problems/millennium/tooling"))
import sha3_isogeny_descent as OLD  # noqa: E402


def gp_pts(P):
    return "[" + ",".join(f"[{x},{y}]" for x, y in P) + "]"


def vec_span3(rows, n):
    """All vectors in the F3 span of rows (as tuples), and rref rank."""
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


def main() -> int:
    sides = {json.loads(l)["label"]: json.loads(l)
             for l in open(CTRL / "direct_selmer/sha_side.jsonl")}
    labels = sorted(sides)
    cand = {}
    for l in open(CTRL / "candidates.tsv"):
        p = l.rstrip("\n").split("\t")
        if p[0] in labels:
            cand[p[0]] = p
    out = []
    for lab in labels:
        p = cand[lab]
        a = json.loads(p[1]); T = json.loads(p[2]); gens = p[4]
        side = sides[lab]
        rec = {"label": lab, "sha3_nonzero_group": side["sha3_nonzero_group"],
               "sha3_dim": side["sha3_dim"], "status": None}
        if side["sha3_nonzero_group"] != "Sha(E')[3]":
            rec["status"] = "pending_phi_side_K_extraction"
            out.append(rec)
            print(json.dumps(rec, sort_keys=True))
            continue
        gd = SIDE.gp_points(a, gens)
        G0 = D._parse_points(gd["G0"])
        res = OLD.run(lab, a, T, {"rank": 2, "gens": gp_pts(G0)})
        S = list(res["S"])
        images = {p: set(map(tuple, res["local"][str(p)]["image_classes"])) for p in S}
        cols = {p: [OLD.rational_class(p, F(q)) for q in S] for p in S}
        admissible = []
        for e in itertools.product(range(3), repeat=len(S)):
            ok = True
            for p in S:
                h = OLD.hdim(p)
                vec = tuple(sum(e[j] * cols[p][j][i] for j in range(len(S))) % 3 for i in range(h))
                if vec not in images[p]:
                    ok = False
                    break
            if ok:
                admissible.append(list(e))
        if len(admissible) != 3 ** side["dim_sel_phihat"]:
            raise RuntimeError((lab, len(admissible), side["dim_sel_phihat"]))
        # image of E(Q): y(G0) plus alpha(T)=1/a3
        def vp(n, pr):
            if n == 0:
                return 10**9
            v = 0
            while n % pr == 0:
                n //= pr; v += 1
            return v

        def rat_vec(q):
            q = F(q)
            return [(vp(q.numerator, pr) - vp(q.denominator, pr)) % 3 for pr in S]

        gys = OLD.global_alpha_classes(a, gp_pts(G0), a, T)
        img_rows = [rat_vec(y) for y in gys if y != 0]
        img_rows.append(rat_vec(F(1, int(a[2]))))
        img_span = row_space(img_rows, len(S))
        admissible_set = set(map(tuple, admissible))
        if not img_span <= admissible_set:
            raise RuntimeError((lab, "image not inside admissible"))
        # quotient basis: pick 2 independent nonzero classes modulo image
        reps = []
        current = set(img_span)
        for e in admissible:
            et = tuple(e)
            if et not in current:
                reps.append(e)
                # enlarge current by span of reps
                newrows = img_rows + reps
                current = row_space(newrows, len(S))
                if current == set(admissible_set):
                    break
        # express representatives as rational x = prod p^e
        rep_objs = []
        for e in reps[:side["sha3_dim"]]:
            xnum = 1; xden = 1
            for pr, ex in zip(S, e):
                if ex:
                    xnum *= pr ** ex
            rep_objs.append({"exponents": e, "x_numerator": xnum})
        rec.update({
            "status": "explicit_Q_S3_class",
            "S": S,
            "dim_admissible": side["dim_sel_phihat"],
            "dim_image": side["dim_image_E_over_phihatEprime"],
            "quotient_dim": side["sha3_dim"],
            "admissible_count": len(admissible),
            "image_y_classes": [str(y) for y in gys],
            "representatives": rep_objs,
            "note": ("explicit Q(S,3) classes outside the image of E(Q); they represent "
                     "nonzero elements of Sel^phihat modulo rational points, i.e. "
                     "Sha(E')[phihat]. Torsor equation not constructed here."),
        })
        out.append(rec)
        print(json.dumps(rec, sort_keys=True))
    (CTRL / "direct_selmer/sha_classes.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
