#!/usr/bin/env python3
"""Phi-hat-side Selmer bookkeeping + explicit Q(S,3) class representatives for the five
t=-3 rank-2 controls (r2_20_910, r2_50_780, r2_25_1740, r2_52_1980, r2_24_1365).

Method is a direct adaptation of research/ops/extract_rank2_selmer_classes.py (the script
that produced sha_classes.jsonl for the seven completed phi-hat torsors), plus the
side determination of research/ops/rank2_sha_side.py, re-pointed at the part-2 queue
artifacts and at outputs inside THIS evidence directory only.

Everything written here: out/phi_hat_descent_raw.jsonl (full local-condition records from
tooling/sha3_isogeny_descent.run), out/phi_hat_selmer.jsonl (dims, image dims, Sha-side
dims, class representatives), logs/phi_hat_selmer.log (stdout of this run).

Additive, machine-bounded; BSD remains OPEN; no Sha finiteness / #Sha claims.
"""
from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
LOGS = HERE.parent / "logs"
ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL2 = EVID / "sha3_rank2_controls_part2_2026-12-27"
sys.path.insert(0, str(ROOT / "research/ops"))
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
sys.path.insert(0, str(ROOT / "research/cqrf/problems/millennium/tooling"))
import rank2_sha_side as SIDE  # noqa: E402
import sel_phi_direct as D  # noqa: E402
import sha3_isogeny_descent as OLD  # noqa: E402

LABELS = ["r2_20_910", "r2_50_780", "r2_25_1740", "r2_52_1980", "r2_24_1365"]


def gp_pts(P):
    return "[" + ",".join(f"[{x},{y}]" for x, y in P) + "]"


def row_space(rows, n):
    """F3 span of rows (as tuples) — mirrors extract_rank2_selmer_classes.vec_span3."""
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
    return span


def vp(n: int, pr: int) -> int:
    if n == 0:
        return 10 ** 9
    v = 0
    while n % pr == 0:
        n //= pr
        v += 1
    return v


def rat_vec(q: F, S) -> list[int]:
    q = F(q)
    return [(vp(q.numerator, pr) - vp(q.denominator, pr)) % 3 for pr in S]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    lines = open(CTRL2 / "candidates.tsv")
    cands = {}
    for ln in lines:
        p = ln.rstrip("\n").split("\t")
        if p[0] in LABELS:
            cands[p[0]] = p
    assert set(cands) == set(LABELS), set(LABELS) - set(cands)
    blind = {}
    for ln in open(CTRL2 / "results.jsonl"):
        r = json.loads(ln)
        if r.get("label") in LABELS:
            blind[r["label"]] = r

    records, raw = [], []
    for lab in LABELS:
        p = cands[lab]
        a = json.loads(p[1])
        T = json.loads(p[2])
        rank = int(p[3])
        gens = p[4]
        a3 = int(a[2])
        print(f"=== {lab} a={a} T={T} rank={rank} gens={gens}")

        # saturated bases for E(Q) and E'(Q)
        gd = SIDE.gp_points(a, gens)
        print("  TOR", gd.get("TOR"), " E'-rank bounds", gd.get("RP"))
        G0 = D._parse_points(gd["G0"])
        Gp = D._parse_points(gd["Gp"])
        assert len(G0) == rank, (lab, len(G0))

        # full local-condition / Sel^phihat record (the same code family as the queue's
        # blind descent, run here with the saturated generators)
        res = OLD.run(lab, a, T, {"rank": rank, "gens": gp_pts(G0)})
        raw.append(res)
        print("  S", res["S"], "dim_sel_phihat", res["dim_sel_phihat"],
              "dim_sel_phi", res["dim_sel_phi"], "excess", res["excess"],
              "cassels", res["cassels_ratio_exp"],
              "spans_ok", res["all_local_spans_meet_formula"])
        assert res["all_local_spans_meet_formula"], lab
        assert res["dim_sel_phihat"] == blind[lab]["dim_sel_phihat"] == 4, lab
        assert res["dim_sel_phi"] == blind[lab]["dim_sel_phi"] == 1, lab
        assert res["excess"] == blind[lab]["excess"] == 2, lab
        assert res["cassels_ratio_exp"] == blind[lab]["cassels_ratio_exp"], lab
        assert res["S"] == blind[lab]["S"], (lab, res["S"], blind[lab]["S"])

        S = list(res["S"])
        images = {q: set(map(tuple, res["local"][str(q)]["image_classes"])) for q in S}
        cols = {q: [OLD.rational_class(q, F(q2)) for q2 in S] for q in S}
        admissible = []
        for e in itertools.product(range(3), repeat=len(S)):
            ok = True
            for q in S:
                h = OLD.hdim(q)
                vec = tuple(sum(e[j] * cols[q][j][i] for j in range(len(S))) % 3 for i in range(h))
                if vec not in images[q]:
                    ok = False
                    break
            if ok:
                admissible.append(list(e))
        assert len(admissible) == 3 ** res["dim_sel_phihat"], (lab, len(admissible))

        # image of E(Q) in Q(S,3): y-classes of saturated generators on the Tate model
        # + alpha(T) = 1/a3  (same recipe as extract_rank2_selmer_classes.py)
        gys = OLD.global_alpha_classes(a, gp_pts(G0), a, T)
        img_rows = [rat_vec(y, S) for y in gys if y != 0]
        img_rows.append(rat_vec(F(1, a3), S))
        img_span = row_space(img_rows, len(S))
        dim_img_hat = len({tuple(r) for r in img_span})
        # dim via rank: |span| = 3^rank
        import math
        dim_img_hat = round(math.log(dim_img_hat, 3))
        assert dim_img_hat == 2, (lab, dim_img_hat)

        # phi-side image: alpha' Kummer classes of the saturated E'(Q) basis
        alpha, EP, _ = SIDE.alpha_prime_data(a, T, gens)
        als = [alpha(x, y) for (x, y) in Gp]
        dim_img_phi, rel = SIDE.class_rank_K(als)
        print("  image dims: phihat", dim_img_hat, "phi", dim_img_phi, "cube_relations", rel)
        assert dim_img_hat + dim_img_phi == rank + 1, (lab, dim_img_hat, dim_img_phi)

        shae = res["dim_sel_phi"] - dim_img_phi
        shaep = res["dim_sel_phihat"] - dim_img_hat
        print("  Sha dims: Sha(E)[phi]", shae, "Sha(E')[phihat]", shaep)
        assert shae == 0 and shaep == 2, (lab, shae, shaep)

        # quotient basis: two classes admissible, outside image, independent mod image,
        # preferring representatives m with m | a3 (the validated Cassels-Fisher shape
        # m X^3 + Y^3 + (a3/m) Z^3 - a1 XYZ = 0).
        a3_primes = set()
        t = a3
        d = 2
        while d * d <= t:
            while t % d == 0:
                a3_primes.add(d)
                t //= d
            d += 1
        if t > 1:
            a3_primes.add(t)

        def m_of(e):
            x = 1
            for pr, ex in zip(S, e):
                if ex:
                    x *= pr ** ex
            return x

        def supports_a3(e):
            return all(ex == 0 for pr, ex in zip(S, e) if pr not in a3_primes)

        ordered = sorted(admissible, key=lambda e: (not supports_a3(e),))
        admissible_set = set(map(tuple, admissible))
        reps = []
        current = set(img_span)
        for e in ordered:
            et = tuple(e)
            if et not in current:
                reps.append(e)
                current = row_space(img_rows + reps, len(S))
                if current == admissible_set:
                    break
        assert len(reps) >= 2, (lab, len(reps))
        reps = reps[:2]
        # independence of the two reps mod image + spanning the quotient
        assert row_space(img_rows + reps, len(S)) == admissible_set, (lab, "reps do not span quotient")

        rep_objs = []
        for e in reps:
            m = m_of(e)
            assert a3 % m == 0, (lab, m, a3)
            rep_objs.append({"exponents": e, "x_numerator": m})

        records.append({
            "label": lab,
            "model": a,
            "T": T,
            "rank": rank,
            "S": S,
            "torsion": gd.get("TOR"),
            "ep_rank_bounds": gd.get("RP"),
            "G0_saturated": [[str(x), str(y)] for x, y in G0],
            "Gp_saturated": [[str(x), str(y)] for x, y in Gp],
            "image_y_classes": [str(y) for y in gys],
            "dim_sel_phi": res["dim_sel_phi"],
            "dim_sel_phihat": res["dim_sel_phihat"],
            "dim_image_E_over_phihatEprime": dim_img_hat,
            "dim_image_Eprime_over_phiE": dim_img_phi,
            "dim_Sha_E_phi": shae,
            "dim_Sha_Eprime_phihat": shaep,
            "excess": res["excess"],
            "cassels_ratio_exp": res["cassels_ratio_exp"],
            "admissible_count": len(admissible),
            "quotient_dim": shaep,
            "representatives": rep_objs,
            "status": "explicit_Q_S3_class",
            "note": ("explicit Q(S,3) classes outside the image of E(Q); nonzero elements "
                     "of Sel^phihat modulo rational points, i.e. Sha(E')[phihat] under the "
                     "direct Selmer computation. Torsor equation built in phi_hat_torsors.py."),
        })
        print(json.dumps(records[-1], sort_keys=True))

    (OUT / "phi_hat_descent_raw.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in raw) + "\n")
    body = {"schema_version": "R2_EIGHT_TORSORS-PHIHAT-SEL-1.0",
            "labels": LABELS, "records": records}
    body["digest"] = __import__("hashlib").sha256(
        json.dumps(body, sort_keys=True).encode()).hexdigest()
    (OUT / "phi_hat_selmer.jsonl").write_text(json.dumps(body, indent=1, sort_keys=True) + "\n")
    print("WROTE", OUT / "phi_hat_selmer.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
