#!/usr/bin/env python3
"""Build, verify and certify the minus-part torsors for one rank-2 control curve.

Run from the folder containing code/ and out/:
    python3 code/run_verify.py
Requires out/input_classes.json and out/classify.json (written by classify_K.sage).
Pure Python except for the prior Sage cube-class classification; uses the copied
cubic_invariants.py and localsol.py modules from sha3_torsor_r2_124_239_2026-12-27.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, "code"))

import numpy as np
from torsor_build import (ORDER, build_cubic_from_ex, coeffs_as_list, coeffs_dict,
                          cubic_c4_c6, factor, find_pi, prim_int)
from localsol import search, ev, dgrad, val, point
from local_cert import prove_insoluble_line_certificate

NODE_CAP = 4_000_000


def _dict_from_list(coeffs):
    return {ORDER[i]: int(v) for i, v in enumerate(coeffs) if v}


def _scan_task(args):
    cls, coeffs, primes = args
    F = _dict_from_list(coeffs)
    st = {}
    ok = True
    certs = {}
    for p in primes:
        cert = prove_insoluble_line_certificate(F, p)
        if cert is not None:
            st[str(p)] = "insoluble_certificate"
            certs[str(p)] = cert
            ok = False
            break
        r = search(F, p, nodecap=NODE_CAP)
        st[str(p)] = r["status"]
        if r["status"] != "soluble":
            ok = False
            break
    return list(cls), st, ok, certs


def certificate(F, res, p):
    """Recompute valuations at the returned point and test the Hensel criterion."""
    c = res["chart"]
    P = [int(x) for x in res["point"]]
    if c == 0:
        a, b = P[1], P[2]
    elif c == 1:
        a, b = P[0] // p, P[2]
    else:
        a, b = P[0] // p, P[1] // p
    assert point(c, a, b, p) == P, (c, a, b, p, P)
    P2, da, db = dgrad(F, c, a, b, p)
    vF = val(ev(F, P2), p)
    vg = min(val(da, p), val(db, p))
    out = {
        "status": "soluble",
        "method": res.get("method"),
        "chart": c,
        "a": a,
        "b": b,
        "point": P,
        "v_F": int(vF),
        "v_grad": int(vg),
        "hensel_ok": bool(vF > 2 * vg),
    }
    if res.get("method", "").startswith("smooth"):
        out["residue_point"] = [a % p, b % p, 1] if c == 0 else None
        out["v_F_at_returned_point"] = int(res.get("v_F_at_point", vF))
    return out


def real_place(F):
    # F(0:1:t) = c3 t^3 + c2 t^2 + c1 t + c0
    c3 = F.get((0, 0, 3), 0)
    c2 = F.get((0, 1, 2), 0)
    c1 = F.get((0, 2, 1), 0)
    c0 = F.get((0, 3, 0), 0)
    coeffs = [c3, c2, c1, c0]
    while coeffs and coeffs[0] == 0:
        coeffs = coeffs[1:]
    roots = np.roots(coeffs) if len(coeffs) > 1 else np.array([])
    reals = [float(r.real) for r in roots if abs(r.imag) < 1e-8]
    if not reals:
        # odd-degree real polynomial must have a real root; fall back to a scan
        xs = np.linspace(-1e6, 1e6, 200001)
        ys = np.polyval(coeffs, xs)
        for i in range(len(xs) - 1):
            if ys[i] * ys[i + 1] <= 0:
                # bisection
                lo, hi = xs[i], xs[i + 1]
                for _ in range(100):
                    mid = (lo + hi) / 2
                    if np.polyval(coeffs, lo) * np.polyval(coeffs, mid) <= 0:
                        hi = mid
                    else:
                        lo = mid
                reals.append(float((lo + hi) / 2))
                break
    val_at = [float(np.polyval(coeffs, r)) for r in reals]
    return {
        "polynomial_F(0,1,t)_coeffs_high_to_low": [int(x) for x in coeffs],
        "real_roots_t": reals,
        "residual_at_roots": val_at,
        "point_example": [0, 1, reals[0]] if reals else None,
        "status": "soluble" if reals else "no_real_root_found",
        "note": "A real cubic polynomial in one variable always has a real zero (IVT).",
    }


def cover_subgroup(gens, d):
    S = {tuple([0] * d)}
    for g in gens:
        if g is None:
            continue
        g = tuple(int(x) % 3 for x in g)
        S = {tuple((s[i] + k * g[i]) % 3 for i in range(d)) for s in S for k in range(3)}
    return S


def add(a, b):
    return tuple((x + y) % 3 for x, y in zip(a, b))


def smul(k, a):
    return tuple((k * x) % 3 for x in a)


def main():
    t_start = time.time()
    cfg = json.load(open("out/input_classes.json"))
    classify = json.load(open("out/classify.json"))
    label = cfg["label"]
    a1, a3 = int(cfg["a1"]), int(cfg["a3"])
    S = sorted(set(int(x) for x in cfg["S"]))
    basis = cfg["basis"]
    split_primes = [int(b[2:].split("/")[0]) for b in basis[1:]]
    assert basis[0] == "w"
    d = len(basis)
    PI = {p: find_pi(p) for p in split_primes}
    c4E = a1 ** 4 - 24 * a1 * a3
    c6E = -(a1 ** 6) + 36 * a1 ** 3 * a3 - 216 * a3 ** 2
    DeltaE = a3 ** 3 * (a1 ** 3 - 27 * a3)

    # ---- two stored class representatives ----
    assert len(classify["representatives"]) == 2
    reps = []
    all_disc_primes = set()
    for i, rep in enumerate(cfg["representatives"]):
        cl_json = classify["representatives"][i]
        cls = cl_json["class_of_K_value"]
        assert cls is not None, ("class_of_K_value failed", label, i)
        F, u, n = build_cubic_from_ex(tuple(cls), split_primes, PI, a1, a3)
        Fi, scale = prim_int(F)
        Fd = coeffs_dict(Fi)
        jac = cubic_c4_c6(Fi, c4E, c6E)
        disc_primes = sorted(int(x) for x in jac["disc_factor"])
        all_disc_primes.update(disc_primes)
        places = {}
        primes = sorted(set(disc_primes) | {2, 3} | set(S))
        for p in primes:
            cert = prove_insoluble_line_certificate(Fi, p)
            if cert is not None:
                places[str(p)] = cert
                continue
            r = search(Fi, p, nodecap=NODE_CAP)
            if r["status"] == "soluble":
                c = certificate(Fi, r, p)
                c["chart_point_convention"] = "P[c]=1; coordinates before chart are p*a"
                places[str(p)] = c
            else:
                places[str(p)] = {k: v for k, v in r.items() if k != "p"} | {"status": r["status"]}
        real = real_place(Fi)
        reps.append({
            "index": i,
            "K_value_a_plus_bw": rep["K_value_a_plus_bw"],
            "stored_exponents_in_source_basis": rep["exponents"],
            "class_vector_in_class_rep_convention": [int(x) for x in cls],
            "K_value_classification": cl_json,
            "class_rep_u": [str(u[0]), str(u[1])],
            "class_rep_n": str(n),
            "primitive_scale_from_build": str(scale),
            "cubic_coefficients_order": ["X^3", "X^2s", "X^2t", "Xs^2", "Xst", "Xt^2", "s^3", "s^2t", "st^2", "t^3"],
            "cubic_coefficients": coeffs_as_list(Fi),
            "cubic_dict": {",".join(map(str, k)): v for k, v in Fd.items()},
            "equation": ("%+d*X^3 %+d*X*s^2 %+d*X*s*t %+d*X*t^2 %+d*s^3 %+d*s^2*t %+d*s*t^2 %+d*t^3"
                         % (Fi.get((3, 0, 0), 0), Fi.get((1, 2, 0), 0), Fi.get((1, 1, 1), 0),
                            Fi.get((1, 0, 2), 0), Fi.get((0, 3, 0), 0), Fi.get((0, 2, 1), 0),
                            Fi.get((0, 1, 2), 0), Fi.get((0, 0, 3), 0))),
            "jacobian": jac,
            "disc_primes": disc_primes,
            "places": places,
            "all_places_soluble": all(v.get("status") == "soluble" for v in places.values()),
            "real_place": real,
        })
        print(f"rep {i}: class {cls}, cubic {reps[-1]['equation']}, mu={jac['mu']}, jac_ok={jac['jacobian_is_E_over_Q']}, local_ok={reps[-1]['all_places_soluble']}")

    # ---- full Selmer scan over all 3^d classes ----
    print(f"Selmer scan: {3**d} classes, primes union={sorted(all_disc_primes)}")
    all_classes = list(itertools.product(range(3), repeat=d))
    built = []
    disc_union = set([2, 3]) | set(S)
    for cls in all_classes:
        F, u, n = build_cubic_from_ex(cls, split_primes, PI, a1, a3)
        Fi, scale = prim_int(F)
        cf = coeffs_as_list(Fi)
        # discriminant prime factors via invariants (cheap)
        from cubic_invariants import disc
        D = disc({k: Fr(v) for k, v in Fi.items()})
        if D.denominator != 1:
            raise ValueError("non-integral discriminant")
        pf = set(int(x) for x in factor(int(D)).keys())
        disc_union |= pf
        built.append((cls, cf))
    scan_primes = sorted(disc_union)
    # order small/decision primes first for early exit
    scan_primes.sort(key=lambda p: (p == 2, p == 3, p))
    tasks = [(cls, cf, scan_primes) for cls, cf in built]
    results = []
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        for res in ex.map(_scan_task, tasks, chunksize=4):
            results.append(res)
    per_class = {",".join(map(str, c)): st for c, st, ok, certs in results}
    scan_certs = {",".join(map(str, c)): certs for c, st, ok, certs in results if certs}
    sel_set = {tuple(c) for c, st, ok, certs in results if ok}
    sel_list = sorted(sel_set)
    is_group = all(add(a, b) in sel_set for a in sel_list for b in sel_list)
    undetermined = [(c, st) for c, st, ok, certs in results if any(v != "soluble" and v != "insoluble" and v != "insoluble_certificate" for v in st.values())]

    # ---- image and quotient checks ----
    I = cover_subgroup(classify["image_generators_classes"], d)
    rep_cls = [tuple(int(x) for x in r["class_vector_in_class_rep_convention"]) for r in reps]
    rep_in_sel = [c in sel_set for c in rep_cls]
    rep_in_I = [c in I for c in rep_cls]
    indep = False
    if len(rep_cls) >= 2:
        indep = all(add(rep_cls[1], smul(k, rep_cls[0])) not in I for k in range(3))
    G = cover_subgroup(list(I) + rep_cls, d)
    equals_sel = (G == sel_set)
    quotient_size = len(sel_set) // len(I) if I and sel_set and I <= sel_set else None

    # ---- stored side data (for context only) ----
    side = {}
    try:
        side_src = cfg.get("sha_side_source")
        # find entry by label in sibling evidence folder
        p_side = os.path.join(HERE, "..", side_src) if side_src else None
        if side_src and os.path.exists(os.path.join(HERE, "..", side_src)):
            p_side = os.path.normpath(os.path.join(HERE, "..", side_src))
            for line in open(p_side):
                dd = json.loads(line)
                if dd.get("label") == label:
                    side = dd
                    break
    except Exception:
        side = {}

    verification = {
        "schema": "SHA3_TORSOR_MINUS_PART-1.0",
        "label": label,
        "curve": {
            "a_invariants": [a1, 0, a3, 0, 0],
            "equation": f"y^2 + {a1}*x*y + {a3}*y = x^3",
            "T": [0, 0], "T_order": 3, "phi": "E -> E' = E/<T>",
            "c4_E": str(c4E), "c6_E": str(c6E),
            "Delta_E": str(DeltaE),
            "Delta_E_factor": {str(p): e for p, e in factor(DeltaE).items()},
            "stored_side_context": {k: side.get(k) for k in
                                    ("label", "S", "rank", "torsion_orders", "dim_sel_phi",
                                     "dim_sel_phihat", "dim_image_Eprime_over_phiE",
                                     "dim_Sha_E_phi", "sha3_dim", "nonzero_side")} if side else {},
            "stored_side_caveat": "rank/torsion/Selmer dimensions are quoted from the existing direct_selmer/sha_side.jsonl record; not re-proved here.",
        },
        "K_classes": {
            "field": "K = Q(zeta_3), zeta^2 = -1 - zeta",
            "basis": basis,
            "source": cfg.get("phi_source"),
            "representatives": [{
                "K_value_a_plus_bw": r["K_value_a_plus_bw"],
                "stored_exponents_in_source_basis": r["stored_exponents_in_source_basis"],
                "class_vector_in_class_rep_convention": r["class_vector_in_class_rep_convention"],
                "K_value_matches_class_rep_class": bool(r["K_value_classification"]["class_of_K_value"] is not None),
                "stored_exponents_match_K_value_class": bool(r["stored_exponents_in_source_basis"] == r["class_vector_in_class_rep_convention"]),
                "note_on_stored_exponents": "Stored exponent vectors come from the source generator's own choice of prime elements; the K_value is authoritative (as in sha3_torsor_r2_124_239 RESULT.md).",
            } for r in reps],
        },
        "torsors": reps,
        "selmer_dictionary": {
            "all_classes_count": 3 ** d,
            "primes_tested": scan_primes,
            "disc_primes_union": sorted(disc_union),
            "everywhere_locally_soluble_count": len(sel_set),
            "expected_from_dim_sel_phi_4": 3 ** 4,
            "is_subgroup": bool(is_group),
            "undetermined": [{"class": list(c), "status": st} for c, st in undetermined],
            "per_class_status": per_class,
            "insolubility_certificate_count": len(scan_certs),
            "insolubility_certificate_example": (list(scan_certs.items())[0] if scan_certs else None),
            "image_generators_classes": classify["image_generators_classes"],
            "image_size": len(I),
            "reps_classes": [list(c) for c in rep_cls],
            "reps_in_selmer": rep_in_sel,
            "reps_in_image": rep_in_I,
            "rep2_independent_of_rep1_mod_image": indep,
            "span_image_and_reps_size": len(G),
            "span_image_and_reps_equals_selmer": equals_sel,
            "sha_phi_quotient_size": quotient_size,
            "sha_phi_dim": (2 if quotient_size == 9 else None),
            "note": "Sel^phi/image is computed from the explicit coverings and the stored Kummer image classes; this is not a proof of Sha finiteness or BSD.",
        },
        "verification_status": {
            "all_reps_jacobian_is_E_over_Q": all(r["jacobian"]["jacobian_is_E_over_Q"] for r in reps),
            "all_reps_locally_soluble_at_all_tested_places": all(r["all_places_soluble"] for r in reps),
            "selmer_scan_complete": len(undetermined) == 0,
            "selmer_matches_image_plus_reps": bool(equals_sel),
            "all_ok": bool(all(r["jacobian"]["jacobian_is_E_over_Q"] for r in reps)
                           and all(r["all_places_soluble"] for r in reps)
                           and len(undetermined) == 0 and equals_sel and indep
                           and all(rep_in_sel) and not any(rep_in_I)),
        },
        "commands": [
            "cd <this folder>",
            "python3 code/prepare_inputs.py  # (if present) extracts out/input_classes.json from existing artifacts",
            "<sage> code/classify_K.sage",
            "python3 code/run_verify.py",
        ],
        "runtime_seconds": round(time.time() - t_start, 2),
        "caveats": [
            "BSD and finiteness of Sha remain OPEN; no analytic Sha or #Sha claim is made.",
            "The dictionary check uses the existing Kummer image classes from sha_side.jsonl, independently cube-classified in K by Sage; the identification of the covering class with the Selmer class follows the standard Galois-descent construction (same derivation as sha3_torsor_r2_124_239).",
            "Local solubility at all primes not dividing the discriminant is by smooth reduction + Hasse-Weil; only primes dividing the discriminant (plus 2,3) were explicitly searched.",
            "Stored source exponent vectors are not used for cubic construction; the K_value classes were recomputed exactly in K.",
        ],
    }
    body = json.dumps(verification, sort_keys=True, ensure_ascii=False)
    verification["digest_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    json.dump(verification, open("out/verification.json", "w"), indent=1, sort_keys=True)
    print("wrote out/verification.json")
    print("SUMMARY:", {k: verification["verification_status"][k] for k in verification["verification_status"]})
    print("selmer:", len(sel_set), "image:", len(I), "span(image,reps):", len(G), "quotient:", quotient_size,
          "is_group:", is_group, "undetermined:", len(undetermined))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
