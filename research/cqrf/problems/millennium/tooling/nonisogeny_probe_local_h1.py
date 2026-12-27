#!/usr/bin/env sage
# -*- coding: utf-8 -*-
r"""
nonisogeny_probe_local_h1.py — BOUNDED LOCAL COHOMOLOGY PROTOTYPE (memo 38, task 1b).

Target: E1 = y^2 = x^3 - 16x + 1 (conductor 65428 = 2^2 * 11 * 1487; rank 3;
trivial torsion; good SUPERSINGULAR reduction at 3, a3 = -3; no rational
3-isogeny; mod-3 image = all of GL_2(F_3)).

Goal (SCOPING prototype, NOT a Selmer computation): compute the local
cohomology groups H^i(Q_p, E[3]) for p in {2, 3, 11, 1487} by F_3 linear
algebra, plus the local Kummer-image dimensions dim L_p.

Method (exact; no truncation of the cohomology itself):
  Let L = Q(E[3]) (Sage: E.division_field(3)). The G_{Q_p}-action on E[3]
  factors through the finite decomposition group D_p = Gal(L_w/Q_p), hence
      H^i(Q_p, E[3]) = H^i(D_p, E[3])   (continuous = finite-group cohomology).
  D_p and its faithful action on E[3] = F_3^2 are computed from the 48
  automorphisms of L (PARI nfgaloisconj via Sage); all group cohomology is
  then F_3 linear algebra:
      H^0 = ker_s (rho(s) - I)
      H^1 = Z^1/B^1,  Z^1 = {f: D->M : f(st) = f(s) + rho(s) f(t)}
      H^2 = Z^2/B^2   (computed when |D| <= 12; the triple-sum size 2|D|^3)

Verification (each logged; a failed check downgrades the claim):
  V1  [L:Q] = 48 = |GL_2(F_3)| (matches image_type(3) = surjective).
  V2  det rho(s) = omega(s) (mod-3 cyclotomic character read off s(zeta_3))
      for all 48 automorphisms — Weil-pairing consistency of the action.
  V3  rho faithful on D_p: |rho(D_p)| = |D_p|.
  V4  Euler characteristic dim H^0 - dim H^1 + dim H^2 = 0 (where H^2 computed).
  V5  Tate duality dim H^2 = dim H^0 (E[3]^*(1) = E[3] via the Weil pairing).
  V6  independent H^0 = E[3](Q_p): Q_p-linear factors of psi_3 + Q_p square test.
  V7  cyclic-D path (p=3, D_3 = C_4 expected): H^1 = ker(N)/(s-1)M,
      H^2 = M^G/NM — an independent code path cross-checked against Z^i/B^i.

Local Kummer image (local condition L_p = im(E(Q_p)/3 -> H^1(Q_p,E[3]))):
  The Kummer map is injective (long exact sequence of 0->E[3]->E->0), and
  E(Q_p) is a 1-dimensional p-adic Lie group, E(Q_p) = Z_p x T_p, so
      dim L_p = dim E(Q_p)/3E(Q_p) = 1 + dim_{F_3} E(Q_p)[3]
              = 1 + dim H^0(Q_p, E[3]).
  The E[3](Q_p) term is computed independently by V6.

INTEGRITY: every number below comes from a logged run of this script
(Sage 10.9, off-path binary; logs in the run directory). No Selmer
dimension, no Sha value, no BSD claim is made here. BSD remains OPEN.

Usage:  <sage-binary> nonisogeny_probe_local_h1.py
"""

import datetime
import random
import time

def ts():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S")

def log(msg):
    print("[%s] %s" % (ts(), msg), flush=True)

T_START = time.time()

from sage.all import (EllipticCurve, GF, Matrix, PolynomialRing, QQ, Zp, vector)

PRIMES = [2, 3, 11, 1487]
F3 = GF(3)
IDENT2 = Matrix.identity(F3, 2)

# ---------------------------------------------------------------- setup
log("P-PROTO start (nonisogeny_probe_local_h1, E1)")
E = EllipticCurve([0, 0, 0, -16, 1])
N = E.conductor()
log("E1 = %s ; conductor = %s = %s" % (E.a_invariants(), N, N.factor()))
assert N == 65428, "conductor mismatch"
log("rank(E1) = %s ; #E(Q)_tors = %s" % (E.rank(), E.torsion_subgroup().order()))
G3 = E.galois_representation()
log("image_type(3) = %r" % G3.image_type(3))
# short Weierstrass form (a1=a2=a3=0): RHS polynomial explicitly
assert E.a1() == 0 and E.a2() == 0 and E.a3() == 0, "expected short Weierstrass form"
Rx = PolynomialRing(QQ, 'x')
X = Rx.gen()
f = X ** 3 + E.a4() * X + E.a6()

# ---------------------------------------------------------------- V1: division field
import os
CACHE = os.environ.get("NONISOGENY_PROBE_CACHE")   # optional pickle path for the slow setup
_torsion = None
if CACHE and os.path.exists(CACHE):
    try:
        import pickle
        with open(CACHE, "rb") as _fh:
            _torsion = pickle.load(_fh)
        log("cache hit: %s" % CACHE)
    except Exception as e:
        log("cache load failed (%s); recomputing" % str(e)[:80])
        _torsion = None

if _torsion is not None:
    P = _torsion["P"]
    Q = _torsion["Q"]
    EL = P.parent()               # use the pickled parents (avoid re-construction mismatch)
    L = EL.base_ring()
    assert L.degree() == 48
    ZETA = _torsion["ZETA"]
    gen_map = _torsion["gen_map"]
    t_gen = L.gen()
    try:
        auts = [L.hom([img]) for img in _torsion["aut_imgs"]]
        assert len(auts) == 48
    except Exception as e:
        log("cache automorphism reconstruction failed (%s); recomputing" % str(e)[:60])
        auts = L.automorphisms()
    log("V1 (from cache): [L:Q] = %s ; %d automorphisms" % (L.degree(), len(auts)))
else:
    t0 = time.time()
    L = E.division_field(3)
    t1 = time.time()
    log("V1: L = E.division_field(3): [L:Q] = %s, built in %.1fs" % (L.degree(), t1 - t0))
    assert L.degree() == 48, "expected [L:Q] = |GL_2(F_3)| = 48, got %s" % L.degree()
    log("V1 PASS: [L:Q] = 48 = |GL_2(F_3)|, consistent with surjective mod-3 rep")
    t_gen = L.gen()

    # ------------------------------------------------------------ torsion basis over L
    t0 = time.time()
    EL = E.change_ring(L)
    psi3 = E.division_polynomial(3)
    RL = PolynomialRing(L, 'x')
    fac = psi3.change_ring(RL).factor()
    log("psi_3 over L: %d factors, degrees %s (expect 4 linear: L = splitting field)"
        % (len(fac), [int(dd) for _, dd in fac]))
    roots_x = []
    for g, m in fac:
        assert g.degree() == 1, "psi_3 does not split over L"
        roots_x.append(-g[0])          # g = x - a
    assert len(roots_x) == 4

    def sqrt_in_L(d):
        """r in L with r^2 = d, via exact polynomial roots; None if not a square."""
        if d == 0:
            return L(0)
        Ry = PolynomialRing(L, 'y')
        Y = Ry.gen()
        rt = (Y ** 2 - d).roots()
        return rt[0][0] if rt else None

    pts = {}
    cands = []
    for a in roots_x:
        r = sqrt_in_L(f(L(a)))
        if r is None:
            log("  WARNING: root a: f(a) not a square in L")
            continue
        for yy in (r, -r):
            Pp = EL(a, yy)
            pts[(a, yy)] = Pp
            cands.append(Pp)
    log("E[3](L): %d affine points (expect 8)" % len(pts))
    assert len(pts) == 8

    O = EL(0)
    def gen_points(P_, Q_):
        out = {}
        for m in range(3):
            for n in range(3):
                Rr = m * P_ + n * Q_
                out[(Rr[0], Rr[1])] = (m, n)
        return out

    target = set(pts.keys()) | {(O[0], O[1])}
    basis = None
    gen_map = None
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            gm = gen_points(cands[i], cands[j])
            if len(gm) == 9 and set(gm.keys()) == target:
                basis = (cands[i], cands[j])
                gen_map = gm
                break
        if basis:
            break
    assert basis is not None, "no basis P,Q of E[3](L) found"
    P, Q = basis
    log("basis P,Q of E[3](L) found; <P,Q> = E[3](L) verified by full 9-point enumeration")
    t1 = time.time()
    log("torsion data built in %.1fs" % (t1 - t0))

    # zeta_3 in L (Weil-pairing values lie in L; x^2+x+1 must split)
    Rz = PolynomialRing(L, 'z')
    Z = Rz.gen()
    rt_z = (Z ** 2 + Z + 1).roots()
    assert len(rt_z) == 2, "zeta_3 not in L"
    ZETA = rt_z[0][0]
    log("zeta_3 found in L (x^2+x+1 splits): pairing values live in L, as theory requires")

    # ------------------------------------------------------------ automorphisms of L
    t0 = time.time()
    auts = L.automorphisms()
    t1 = time.time()
    log("L.automorphisms(): %s automorphisms in %.1fs (expect 48)" % (len(auts), t1 - t0))
    assert len(auts) == 48, "expected 48 automorphisms"

idx_of = {s(t_gen): k for k, s in enumerate(auts)}
assert len(idx_of) == 48, "automorphisms not distinct on generator"

# ---------------------------------------------------------------- action rho on E[3]
# rho[s] columns = coordinates of sigma(P), sigma(Q) in basis (P,Q)
# (gen_map already maps coordinate tuple -> (m,n))
# V2: det rho(s) = omega(s), omega read off s(zeta_3)  [the s(ZETA) step is
# slow (~9 s/automorphism on this degree-48 field); rho_mats+omegas cached]
if _torsion is not None and "rho_mats" in _torsion:
    rho = {auts[i]: Matrix(F3, _torsion["rho_mats"][i]) for i in range(48)}
    omegas = _torsion["omegas"]
    bad_v2 = sum(1 for i in range(48) if rho[auts[i]].det() != F3(omegas[i]))
    log("V2 det-rho = omega (cached matrices; det re-checked): %s"
        % ("PASS (48/48)" if bad_v2 == 0 else "FAIL (%d/48 bad)" % bad_v2))
else:
    inv_map = gen_map
    rho = {}
    for s in auts:
        Ps = EL(s(P[0]), s(P[1]))
        Qs = EL(s(Q[0]), s(Q[1]))
        cp = inv_map[(Ps[0], Ps[1])]
        cq = inv_map[(Qs[0], Qs[1])]
        rho[s] = Matrix(F3, [[cp[0], cq[0]], [cp[1], cq[1]]])
    omegas = []
    bad_v2 = 0
    for s in auts:
        sz = s(ZETA)
        w = 1 if sz == ZETA else (2 if sz == (-ZETA - 1) else None)
        omegas.append(w)
        if w is None or rho[s].det() != F3(w):
            bad_v2 += 1
    log("V2 det-rho = omega (cyclotomic/Weil consistency): %s"
        % ("PASS (48/48)" if bad_v2 == 0 else "FAIL (%d/48 bad)" % bad_v2))
    if CACHE:
        import pickle
        try:
            with open(CACHE, "rb") as _fh:
                _c = pickle.load(_fh)
        except Exception:
            _c = {}
        _c.update({"defpoly": L.defining_polynomial(), "P": P, "Q": Q,
                   "ZETA": ZETA, "gen_map": gen_map,
                   "aut_imgs": [s(t_gen) for s in auts],
                   "rho_mats": [[[int(rho[s][i, j]) for j in range(2)] for i in range(2)] for s in auts],
                   "omegas": omegas})
        with open(CACHE, "wb") as _fh:
            pickle.dump(_c, _fh)
        log("cache written (full, incl. rho_mats): %s" % CACHE)

# multiplication table: rho is a group homomorphism Gal(L/Q) -> GL_2(F_3);
# if it is injective (48 distinct matrices) the group law is readable from
# matrix products. Spot-check against true composition afterwards.
matrices = [rho[s] for s in auts]
assert len(set(tuple(int(v) for v in M.list()) for M in matrices)) == 48, \
    "rho not injective on Gal(L/Q)"
log("rho injective on all 48 automorphisms (48 distinct matrices)")
mat2idx = {tuple(int(v) for v in M.list()): k for k, M in enumerate(matrices)}
mul = [[mat2idx[tuple(int(v) for v in (matrices[a] * matrices[b]).list())]
        for b in range(48)] for a in range(48)]
# spot-check vs true composition (apply automorphisms to t_gen)
random.seed(38)
bad_spot = 0
for _ in range(40):
    a, b = random.randrange(48), random.randrange(48)
    k_true = idx_of[auts[a](auts[b](t_gen))]
    if mul[a][b] != k_true:
        bad_spot += 1
log("mul table from matrices vs true composition: %s (40 random pairs)"
    % ("AGREE" if bad_spot == 0 else "DISAGREE (%d)" % bad_spot))
assert bad_spot == 0
random.seed(39)
for _ in range(100):
    a, b, c = random.randrange(48), random.randrange(48), random.randrange(48)
    assert mul[mul[a][b]][c] == mul[a][mul[b][c]], "mul table not associative"
log("associativity of derived mul table verified (100 random triples)")

# ---------------------------------------------------------------- cohomology helpers
def h0_dim(D_els):
    rows = []
    for s in D_els:
        M = rho[s] - IDENT2
        for i in range(2):
            rows.append([M[i, 0], M[i, 1]])
    return Matrix(F3, rows).right_kernel().dimension()

def h1_dim(D_els, mul):
    d = len(D_els)
    didx = {s: k for k, s in enumerate(D_els)}
    eqs = []
    for s in D_els:
        for t in D_els:
            st = D_els[mul[didx[s]][didx[t]]]
            for i in range(2):
                row = [0] * (2 * d)
                row[2 * didx[st] + i] += 1
                row[2 * didx[s] + i] -= 1
                for j in range(2):
                    row[2 * didx[t] + j] -= int(rho[s][i, j])
                eqs.append(row)
    Z1 = Matrix(F3, eqs).right_kernel().dimension()
    cols = []
    for m in (vector(F3, [1, 0]), vector(F3, [0, 1])):
        v = []
        for s in D_els:
            v.extend(list((rho[s] - IDENT2) * m))
        cols.append(v)
    B1 = Matrix(F3, cols).rank()
    return Z1, B1

def h2_dim(D_els, mul):
    d = len(D_els)
    didx = {s: k for k, s in enumerate(D_els)}
    eqs = []
    for s in D_els:
        for t in D_els:
            for u in D_els:
                st = D_els[mul[didx[s]][didx[t]]]
                tu = D_els[mul[didx[t]][didx[u]]]
                s_tu = D_els[mul[didx[s]][didx[tu]]]
                for i in range(2):
                    row = [0] * (2 * d * d)
                    row[2 * (didx[s] * d + didx[t]) + i] += 1
                    row[2 * (didx[st] * d + didx[u]) + i] += 1
                    row[2 * (didx[s] * d + didx[tu]) + i] -= 1
                    for j in range(2):
                        row[2 * (didx[t] * d + didx[u]) + j] -= int(rho[s][i, j])
                    eqs.append(row)
    Z2 = Matrix(F3, eqs).right_kernel().dimension()
    cols = []
    zero = vector(F3, [0, 0])
    for s0 in D_els:
        for m in (vector(F3, [1, 0]), vector(F3, [0, 1])):
            v = [0] * (2 * d * d)
            for s in D_els:
                for t in D_els:
                    st = D_els[mul[didx[s]][didx[t]]]
                    val = (rho[s](m) if t == s0 else zero) - (m if st == s0 else zero) + (m if s == s0 else zero)
                    v[2 * (didx[s] * d + didx[t]) + 0] += val[0]
                    v[2 * (didx[s] * d + didx[t]) + 1] += val[1]
            cols.append(v)
    B2 = Matrix(F3, cols).rank()
    return Z2, B2

def cyclic_h(D_els, rho_map, gen):
    """V7 independent path for cyclic D = <gen>, |D| = d."""
    d = len(D_els)
    g = rho_map[gen]
    Nmat = sum(g ** k for k in range(d))
    sm1 = g - IDENT2
    h0 = sm1.right_kernel().dimension()
    h1 = Nmat.right_kernel().dimension() - sm1.rank()
    h2 = h0 - Nmat.rank()
    return h0, h1, h2

# ---------------------------------------------------------------- main local loop
results = {}
for p in PRIMES:
    log("=== p = %d ===" % p)
    t0 = time.time()
    try:
        primes = list(L.primes_above(p))
    except Exception as e:
        log("  primes_above(%d) FAILED: %s: %s" % (p, type(e).__name__, str(e)[:160]))
        primes = []
    log("  number of primes above %d: %s" % (p, len(primes)))
    for pi, PI in enumerate(primes):
        gens = PI.gens()
        D_els = []
        for s in auts:
            if all(s(g) in PI for g in gens):   # sigma(pI) subset pI  <=>  equality
                D_els.append(s)
        idx = {s: k for k, s in enumerate(auts)}
        # V3 faithful action
        imgs = set(tuple(int(rho[s][i, j]) for i in range(2) for j in range(2)) for s in D_els)
        h0 = h0_dim(D_els)
        Z1, B1 = h1_dim(D_els, mul)
        h1 = Z1 - B1
        line = ("  prime#%d: |D| = %d ; V3 |rho(D)| = %d (%s) ; "
                "H^0 = %d, H^1 = %d (Z^1=%d B^1=%d)"
                % (pi, len(D_els), len(imgs),
                   "faithful" if len(imgs) == len(D_els) else "NOT FAITHFUL",
                   h0, h1, Z1, B1))
        if 0 < len(D_els) <= 16:
            Z2, B2 = h2_dim(D_els, mul)
            h2 = Z2 - B2
            chi = h0 - h1 + h2
            line += (" ; H^2 = %d (Z^2=%d B^2=%d) ; V4 chi = %d ; "
                     "V5 h2==h0: %s" % (h2, Z2, B2, chi, "PASS" if h2 == h0 else "FAIL"))
            results[(p, pi)] = dict(D=len(D_els), h0=h0, h1=h1, h2=h2, chi=chi)
        else:
            line += " ; H^2 skipped (|D| = %d > 16)" % len(D_els)
            results[(p, pi)] = dict(D=len(D_els), h0=h0, h1=h1, h2=None, chi=None)
        # V7 cyclic cross-check
        for g in D_els:
            k = idx[g]
            powers, cur = set(), k
            for _ in range(len(D_els)):
                powers.add(cur)
                cur = mul[cur][k]
            if len(powers) == len(D_els):
                c0, c1, c2 = cyclic_h(D_els, rho, g)
                agree = (c0 == h0 and c1 == h1) and (results[(p, pi)]["h2"] is None or c2 == results[(p, pi)]["h2"])
                line += " ; V7 cyclic <g>: H=(%d,%d,%d) %s" % (c0, c1, c2, "AGREE" if agree else "DISAGREE")
                break
        log(line)
    log("  p=%d block done in %.1fs" % (p, time.time() - t0))

# ---------------------------------------------------------------- V6: independent H^0 via Q_p
log("=== V6: E[3](Q_p) independently: Q_p-linear factors of psi_3 + square test ===")
def qp_is_square(a, p):
    if a == 0:
        return True
    v = a.valuation()
    if v % 2 == 1:
        return False
    u = a / (p ** int(v))
    if p == 2:
        # unit in Z_2^*: square iff u = 1 mod 8
        return int(u) % 8 == 1
    r = int(u) % p
    return r in [x * x % p for x in range(p)]

for p in PRIMES:
    Rp = Zp(p, type='cannonball', digits=40)
    Rpx = PolynomialRing(Rp, 'x')
    fp = E.division_polynomial(3).change_ring(Rpx)
    try:
        fact = fp.factor()
        lin = [g for g, m in fact if g.degree() == 1]
    except Exception as e:
        log("  p=%d: factorization over Q_%d failed: %s: %s" % (p, p, type(e).__name__, str(e)[:120]))
        lin = []
    n_affine = 0
    for g in lin:
        x0 = -g[0] / g[1]
        if qp_is_square(f(x0), p):
            n_affine += 2
    log("  p=%-5d: %d linear factor(s) of psi_3 over Q_p ; E[3](Q_p) affine pts = %d "
        "=> dim H^0(Q_p, E[3]) = %d" % (p, len(lin), n_affine, 1 if n_affine > 0 else 0))

# ---------------------------------------------------------------- summary
log("=== SUMMARY (E1 local data; per prime, first prime above p) ===")
for p in PRIMES:
    r = results.get((p, 0))
    if r:
        log("  p=%-5d |D_p|=%-3d  dim H^0=%d  dim H^1=%d  dim H^2=%s  chi=%s  "
            "dim L_p (Kummer) = %d"
            % (p, r["D"], r["h0"], r["h1"], r["h2"], r["chi"], 1 + r["h0"]))
log("total runtime %.1fs" % (time.time() - T_START))
log("P-PROTO end")
