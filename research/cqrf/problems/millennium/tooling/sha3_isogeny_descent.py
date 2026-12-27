#!/usr/bin/env python3.14
"""General 3-isogeny descent for E/Q with a rational point T of order 3.

Spec: specs/SMALL_CONTRIBUTION_SPEC_2026-12-27.md (approved 2026-12-27).

Method (all arithmetic in PARI/GP 2.19.1, F_3 linear algebra here):
  1. Move T to (0,0) with horizontal flex tangent: E_T : y^2 + A1 xy + A3 y = x^3.
     The Kummer map of the dual isogeny is alpha(P) = y(P) in Q*/Q*^3
     (div(y) = 3(T) - 3(O)); y scales by cubes under x=u^2x', y=u^3y'.
  2. phi : E -> E' = E/<T> (Velu, phi'(0) = 1 on these models); phihat : E' -> E,
     ker phihat = mu_3.
  3. Local image sizes, Schaefer's lemma |B(K)/psi A(K)| = ||psi'(0)||^-1 #A(K)[psi] c(B)/c(A):
       #alpha(E(Q_p)) = #mu_3(Q_p) * c_p(E)/c_p(E') * (p == 3 ? 3^(1 + v3(u_E) - v3(u_E')) : 1),
     where u_X is the scaling from the working model to a minimal model (ellglobalred).
     The sampled classes must span exactly this many classes (a lower bound meeting
     the exact size); a larger span aborts.
  4. Sel^phihat(E'/Q) = classes in Q(S,3) (S = bad primes, 3, primes of A3) satisfying
     every local condition. Units at p outside S are unramified, which is the local
     condition there.
  5. Cassels ratio: dim Sel^phi - dim Sel^phihat
       = 1 (E(Q)[phi]=Z/3, E'(Q)[phihat]=mu_3(Q)=0) - 1 (infinity: odd degree, cokernel
         trivial, E(R)[phi]=Z/3) + sum_p v3(c_p(E')/c_p(E)) + (v3(u_E') - v3(u_E)).
  6. dim E'(Q)/phiE(Q) + dim E(Q)/phihatE'(Q) = dim E(Q)/3E(Q) = r + 1 (E'(Q)[phihat] = 0).
     If dim Sel^phi + dim Sel^phihat = r + 1 then Sha(E)[phi] = Sha(E')[phihat] = 0, hence
     Sha(E)[3] = 0 and Sha(E')[3] = 0. If larger, the excess is
     dim Sha(E)[phi] + dim Sha(E')[phihat] > 0 and is reported.

Hardening (2026-12-27, review specs/SHA3_ADVERSARIAL_REVIEW_2026-12-27.md, items D-M2/3/5/6):
  * D-M3: every sampled p-adic y used for a local image must have relative precision
    padicprec(y,p) - v_p(y) >= 2 at p = 3 (the unit class is read mod 9) and >= 1 at every
    other prime. A sample below this raises PrecisionError. Limitation: y-values equal to 0 at
    working precision (no significant digit, e.g. O(2^22)) are skipped by the pre-existing
    filter ys[i]!=0, as before. So every sample reaching the check has relative precision >= 1:
    the condition at p != 3 holds by construction and the assertion has force only at p = 3.
    Skipping a sample can only shrink the sampled span, which must still equal the formula.
  * D-M5: the Mordell-Weil generators used (Cremona tables in family mode, ellrank output
    otherwise) must lie on the curve, be as many as the rank used, and have a clearly nonzero
    regulator. This is a NUMERICAL check (ellheightmatrix at \\p 60; normalised determinant
    det(H)/prod(H_ii) > REG_NORM_TOL), not an exact one. Failure raises IndependenceError.
  * D-M2: the output key "ratio_from_local_dims" is NOT an independent duality cross-check.
    For every input it equals "cassels_ratio_exp" by algebra (see the comment in run()), so
    the comparison in "conclusion" can never fail. The key is kept so stored certificates and
    digests stay comparable; it is a consistency identity only.
  * D-M6: no parity test is done in this file. The family runner's root-number test
    (sha3_family_run.py, key "parity_ok") checks only the parity of the product of the local
    factors, not their direction; see that file.
  The new data is stored under res["hardening"], which is added AFTER the digest is computed,
  so the digest and every pre-existing field are unchanged.

Usage: python3.14 sha3_isogeny_descent.py LABEL [--write]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from fractions import Fraction
from itertools import product
from pathlib import Path

EVID = Path(__file__).resolve().parents[1] / "evidence"
SCHEMA = "SHA3-ISOGENY-DESCENT-1.0"
GP = "/opt/homebrew/bin/gp"
PADIC_DIGITS = 24
# D-M3: minimum relative p-adic precision of each sampled y (3 -> unit class mod 9).
MIN_RELPREC_AT_3 = 2
MIN_RELPREC_OTHER = 1
# D-M5: normalised regulator det(H)/prod(H_ii) (in (0, 1] by Hadamard) must exceed this.
# Dependent points give about 1e-70 at \p 60; genuine Cremona bases give far above 1e-20.
REG_NORM_TOL = 1e-20
HEIGHT_TOL = 1e-20


class PrecisionError(RuntimeError):
    """A sampled p-adic value has too little relative precision for its local class."""


class IndependenceError(RuntimeError):
    """The Mordell-Weil generators used are not (numerically) independent, or miscounted."""


def min_relprec_required(p: int) -> int:
    return MIN_RELPREC_AT_3 if p == 3 else MIN_RELPREC_OTHER


def check_relprec(p: int, relprec, context: str = "") -> None:
    """D-M3: raise PrecisionError unless relprec >= the requirement at p.
    relprec None means an exact value (infinite precision) and passes."""
    if relprec is None:
        return
    need = min_relprec_required(p)
    if int(relprec) < need:
        raise PrecisionError(f"{context} p={p}: sampled y has relative p-adic precision "
                             f"{relprec} < {need} required (PADIC_DIGITS={PADIC_DIGITS})")

CURVES = {
    "1862a1_E5": {"a": [-7, 0, 7, 0, 0], "T": [0, 0]},
    "201042o1": {"a": [1, -1, 0, -3516, 81116], "T": [37, 7]},
    "308691b1": {"a": [0, 0, 1, 306, 2135], "T": [3, 55]},
    # falsification controls: rank 0, torsion Z/3, analytic Sha = 9 (PARI lfun/ellbsd);
    # the descent must report a positive excess on these.
    "ctrl_1638j3": {"a": [1, -1, 0, -140967, 20406843], "T": [217, -108]},
    "ctrl_1953g3": {"a": [0, 0, 1, -771186, 260667459], "T": [507, 0]},
    "ctrl_2366d1": {"a": [1, 0, 1, 503, -2702], "T": [14, 77]},
    "ctrl_4914n1": {"a": [1, -1, 0, -11058, 450348], "T": [61, -30]},
    "ctrl_5514a2": {"a": [1, 0, 0, -18264, -951768], "T": [234, 2640]},
    # controls with analytic Sha = 1 (expect excess 0)
    "ctrl_14a1": {"a": [1, 0, 1, 4, -6], "T": [2, -5]},
}


def gp(script: str, timeout: int = 900) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script + "\nquit;\n")
        path = f.name
    r = subprocess.run([GP, "-q", "-s", "1000000000", path], capture_output=True,
                       text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:] or r.stdout[-2000:])
    return [ln for ln in r.stdout.splitlines() if ln.strip()]


def kv(lines: list[str]) -> dict[str, str]:
    out = {}
    for ln in lines:
        if "\t" in ln:
            k, v = ln.split("\t", 1)
            out[k.strip()] = v.strip()
    return out


# ---------- step 1-2: models, quotient, local data ----------

def setup(a: list[int], T: list[int], given=None) -> dict:
    rank_lines = ('r=ellrank(E0,12); print("RANK\\t",[r[1],r[2]]); print("GENS\\t", r[4]);\n'
                  'rp=ellrank(Ep,12); print("RANKP\\t",[rp[1],rp[2]]);') if given is None else ''
    s = f"""
E0=ellinit({a}); T={T};
print("ON\\t", ellisoncurve(E0,T)); print("ORD\\t", ellorder(E0,T));
E1=ellchangecurve(E0,[1,T[1],0,T[2]]);
s=E1.a4/E1.a3; E2=ellchangecurve(E1,[1,0,s,0]);
A1=E2.a1; A3=E2.a3; print("A2A4A6\\t",[E2.a2,E2.a4,E2.a6]);
d=denominator(A1)*denominator(A3); E3=ellchangecurve(E2,[1/d,0,0,0]);
E=ellinit([E3.a1,0,E3.a3,0,0]); print("ET\\t",[E.a1,E.a2,E.a3,E.a4,E.a6]);
iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]); print("EP\\t",[Ep.a1,Ep.a2,Ep.a3,Ep.a4,Ep.a6]);
gE=ellglobalred(E); gP=ellglobalred(Ep); print("N\\t",[gE[1],gP[1],ellglobalred(E0)[1]]);
print("UE\\t",gE[2][1]); print("UP\\t",gP[2][1]);
print("ISOG0\\t", ellisomat(E0)[1] != 0);
print("SIGN\\t",[sign(E.disc),sign(Ep.disc)]);
print("TORS\\t",[elltors(E)[2],elltors(Ep)[2]]);
{rank_lines}
P=factor(gE[1])[,1]~; print("BAD\\t",P);
for(i=1,#P, p=P[i]; a1=elllocalred(E,p); b1=elllocalred(Ep,p); print("LOC",p,"\\t",[a1[2],a1[4],b1[2],b1[4]]));
a1=elllocalred(E,3); b1=elllocalred(Ep,3); print("LOC3\\t",[a1[2],a1[4],b1[2],b1[4]]);
print("A3FAC\\t", factor(abs(E.a3))[,1]~);
"""
    d = kv(gp(s))
    if given is not None:
        d["RANK"] = f"[{given['rank']}, {given['rank']}]"
        d["GENS"] = given["gens"]
        d["RANKP"] = "not computed (family mode; rank from Cremona tables)"
    assert d["ON"] == "1" and d["ORD"] == "3", d
    assert d["A2A4A6"] == "[0, 0, 0]", d["A2A4A6"]
    return d


def ivec(s: str) -> list:
    s = s.strip().strip("~").strip("[]")
    return [Fraction(x.strip()) for x in s.split(",") if x.strip()]


def v3(q: Fraction) -> int:
    n, dd, v = q.numerator, q.denominator, 0
    while n % 3 == 0 and n:
        n //= 3; v += 1
    while dd % 3 == 0:
        dd //= 3; v -= 1
    return v


# ---------- local classes in Q_p*/Q_p*^3 ----------

def prim_root(p: int) -> int:
    fac, m, q = set(), p - 1, 2
    while q * q <= m:
        while m % q == 0:
            fac.add(q); m //= q
        q += 1
    if m > 1:
        fac.add(m)
    for g in range(2, p):
        if all(pow(g, (p - 1) // f, p) != 1 for f in fac):
            return g
    raise ValueError(p)


def hdim(p: int) -> int:
    if p == 3:
        return 2
    return 2 if p % 3 == 1 else 1


def unit_class(p: int, u: int) -> int:
    if p == 3:
        return {1: 0, 8: 0, 2: 1, 7: 1, 4: 2, 5: 2}[u % 9]
    g = prim_root(p)
    w = pow(g, (p - 1) // 3, p)
    t = pow(u % p, (p - 1) // 3, p)
    for k in range(3):
        if pow(w, k, p) == t:
            return k
    raise ValueError((p, u))


def class_vec(p: int, v: int, u: int) -> tuple:
    if hdim(p) == 1:
        return (v % 3,)
    return (v % 3, unit_class(p, u))


def rational_class(p: int, q: Fraction) -> tuple:
    n, dd = q.numerator, q.denominator
    v = 0
    while n % p == 0:
        n //= p; v += 1
    while dd % p == 0:
        dd //= p; v -= 1
    mod = 9 if p == 3 else p
    u = (n * pow(dd, -1, mod)) % mod
    return class_vec(p, v, u)


def span(vecs, h: int) -> set:
    sp = {tuple([0] * h)}
    for b in vecs:
        new = set(sp)
        for m in (1, 2):
            for x in sp:
                new.add(tuple((x[i] + m * b[i]) % 3 for i in range(h)))
        sp = new
    return sp


def sample_local(ET: list, p: int) -> list[tuple]:
    maxa = min(p ** 3 - 1, 400) if p > 3 else {2: 63, 3: 242}[p]
    L = [f"E=ellinit({ET}, O({p}^{PADIC_DIGITS}));", "{"]
    for k in range(0, 5):
        den = "1" if k == 0 else f"{p}^{2*k}"
        for sgn in (1, -1):
            L.append(
                f"for(a=0,{maxa}, x={sgn}*a/{den}+O({p}^{PADIC_DIGITS}); ys=ellordinate(E,x);"
                f" for(i=1,#ys, if(ys[i]!=0, vv=valuation(ys[i],{p}); uu=lift(ys[i]/{p}^vv);"
                f' print("P\\t",vv,"\\t",uu,"\\t",padicprec(ys[i],{p})-vv))));')
    for j in (1, 2, 3):
        L.append(
            f"for(a=1,{min(maxa, 80)}, x=a*{p}^{j}+O({p}^{PADIC_DIGITS}); ys=ellordinate(E,x);"
            f" for(i=1,#ys, if(ys[i]!=0, vv=valuation(ys[i],{p}); uu=lift(ys[i]/{p}^vv);"
            f' print("P\\t",vv,"\\t",uu,"\\t",padicprec(ys[i],{p})-vv))));')
    L.append("}")
    out = []
    for ln in gp("\n".join(L)):
        parts = ln.split("\t")
        if len(parts) == 4 and parts[0].strip() == "P":
            rp = parts[3].strip()
            rp = None if rp in ("+oo", "oo") else int(rp)
            out.append((int(parts[1]), int(parts[2]), rp))
        elif parts[0].strip() == "P":
            raise RuntimeError(f"unparsed sample line at p={p}: {ln!r}")
    return out


def mw_independence(a0: list, gens: str, rank: int) -> dict:
    """D-M5: numerical independence check of the generators used, on the input model E0.
    Requires: every point on E0, #gens == rank, each canonical height > HEIGHT_TOL, and
    det(H)/prod(H_ii) > REG_NORM_TOL for the height matrix H. Raises IndependenceError."""
    s = f"""
\\p 60
E0=ellinit({a0}); G={gens};
print("NG\\t", #G);
print("ON\\t", vector(#G,i,ellisoncurve(E0,G[i])));
{{if(#G, H=ellheightmatrix(E0,G); printf("DIAG\\t%s\\n", vector(#G,i,strprintf("%.6e",H[i,i])));
  printf("DET\\t%.12e\\n", matdet(H)); pd=prod(i=1,#G,H[i,i]);
  printf("NORM\\t%.12e\\n", if(pd > 10^-40, matdet(H)/pd, 0.)),
  print("DET\\t1"); print("NORM\\t1"); print("DIAG\\t[]"));}}
"""
    d = kv(gp(s))
    missing = [k for k in ("NG", "ON", "DIAG", "DET", "NORM") if k not in d]
    if missing:
        raise IndependenceError(f"independence check incomplete (GP output lacks {missing}): {d}")
    ng = int(d["NG"])
    on = d["ON"].strip("[]").replace(" ", "")
    on_all = all(x == "1" for x in on.split(",")) if on else True
    diag = [float(x.strip().strip('"').replace(" ", "")) for x in d["DIAG"].strip("[]").split(",")
            if x.strip()]
    reg = float(d["DET"].replace(" ", ""))
    norm = float(d["NORM"].replace(" ", ""))
    res = {"n_generators": ng, "rank_used": rank, "all_on_curve": on_all,
           "min_height": min(diag) if diag else None, "height_matrix_det": reg,
           "normalised_regulator": norm,
           "method": ("numerical: PARI ellheightmatrix (PARI height normalisation) at \\p 60, "
                      "det/prod(diag) > %g" % REG_NORM_TOL)}
    ok = (ng == rank and on_all and (not diag or min(diag) > HEIGHT_TOL)
          and (ng == 0 or norm > REG_NORM_TOL))
    res["independent"] = ok
    if not ok:
        raise IndependenceError(f"Mordell-Weil generators fail the independence check: {res}")
    return res


def global_alpha_classes(ET: list, gens_E0: str, a0: list, T: list) -> list[Fraction]:
    """y-coordinates on E_T of global points (generators of E0 mapped to E_T), as rationals."""
    s = f"""
E0=ellinit({a0}); T={T};
E1=ellchangecurve(E0,[1,T[1],0,T[2]]); s=E1.a4/E1.a3; E2=ellchangecurve(E1,[1,0,s,0]);
d=denominator(E2.a1)*denominator(E2.a3);
G={gens_E0};
c=[1,T[1],0,T[2]]; G1=ellchangepoint(G,c); G2=ellchangepoint(G1,[1,0,s,0]); G3=ellchangepoint(G2,[1/d,0,0,0]);
for(i=1,#G3, print("Y\\t", G3[i][2]));
"""
    ys = []
    for ln in gp(s):
        if ln.startswith("Y"):
            ys.append(Fraction(ln.split("\t")[1].strip()))
    return ys


def run(label: str, a0=None, T=None, given=None) -> dict:
    if a0 is None:
        a0, T = CURVES[label]["a"], CURVES[label]["T"]
    d = setup(a0, T, given)
    ET = [int(x) for x in ivec(d["ET"])]
    EP = d["EP"]
    rank_lo, rank_hi = [int(x) for x in ivec(d["RANK"])]
    assert rank_lo == rank_hi, ("rank not determined", d["RANK"])
    r = rank_lo
    uE, uP = Fraction(d["UE"]), Fraction(d["UP"])
    bad = [int(x) for x in ivec(d["BAD"])]
    a3_primes = [int(x) for x in ivec(d["A3FAC"])] if d["A3FAC"] not in ("[]", "[]~") else []
    S = sorted(set(bad) | {3} | set(a3_primes))
    loc = {}
    for p in bad:
        k = d[f"LOC{p}"]
        loc[p] = [int(x) for x in ivec(k)]
    if 3 not in loc:
        loc[3] = [int(x) for x in ivec(d["LOC3"])]
    for p in S:
        loc.setdefault(p, [1, 1, 1, 1])  # good primes from A3: c = 1 on both sides

    # local sizes from Schaefer's lemma (phihat side) and phi side
    local = {}
    for p in S:
        cE, cP = loc[p][1], loc[p][3]
        mu = 3 if (p != 3 and p % 3 == 1) else 1
        ratio = Fraction(mu * cE, cP)
        if p == 3:
            ratio *= Fraction(3) ** (1 + v3(uE) - v3(uP))
        size_hat = ratio
        assert size_hat.denominator == 1, (p, size_hat)
        size_hat = int(size_hat)
        dim_hat = {1: 0, 3: 1, 9: 2}[size_hat]
        local[p] = {"kodaira_E": loc[p][0], "c_E": cE, "kodaira_Ep": loc[p][2], "c_Ep": cP,
                    "mu3_in_Qp": mu == 3, "h": hdim(p), "dim_alpha_formula": dim_hat,
                    "dim_phi_side": hdim(p) - dim_hat}

    # D-M5: the generators used must be independent and as many as the rank
    mw = mw_independence(a0, d["GENS"], r)

    # sampling
    gys = global_alpha_classes(ET, d["GENS"], a0, T)
    relprec_min = {}
    for p in S:
        samp = sample_local(ET, p)
        for _v, _u, rp in samp:  # D-M3: abort loudly on any low-precision sample
            check_relprec(p, rp, label)
        finite = [rp for _v, _u, rp in samp if rp is not None]
        relprec_min[str(p)] = min(finite) if finite else None
        classes = {class_vec(p, v, u) for v, u, _rp in samp}
        gcls = {rational_class(p, y) for y in gys if y != 0}
        sp = span(classes | gcls, hdim(p))
        need = 3 ** local[p]["dim_alpha_formula"]
        local[p]["sampled_points"] = len(samp)
        local[p]["sampled_span_size"] = len(sp)
        local[p]["image_classes"] = sorted(list(map(list, sp)))
        local[p]["global_generator_classes_in_image"] = all(c in sp for c in gcls)
        if len(sp) > need:
            raise RuntimeError(f"{label} p={p}: sampled span {len(sp)} exceeds formula {need}")
        local[p]["span_meets_formula"] = len(sp) == need

    # global Selmer for phihat
    cols = {p: [rational_class(p, Fraction(q)) for q in S] for p in S}
    images = {p: set(map(tuple, local[p]["image_classes"])) for p in S}
    admissible = []
    for e in product(range(3), repeat=len(S)):
        ok = True
        for p in S:
            h = hdim(p)
            vec = tuple(sum(e[j] * cols[p][j][i] for j in range(len(S))) % 3 for i in range(h))
            if vec not in images[p]:
                ok = False
                break
        if ok:
            admissible.append(e)
    n_adm = len(admissible)
    dim_hat = {1: 0, 3: 1, 9: 2, 27: 3, 81: 4, 243: 5, 729: 6}[n_adm]

    # Cassels ratio
    sum_c = sum(v3(Fraction(local[p]["c_Ep"], local[p]["c_E"])) for p in S)
    ratio_exp = 1 - 1 + sum_c + (v3(uP) - v3(uE))
    local_cassels_exp = ratio_exp - 1  # product of local factors incl. infinity, without torsion
    dim_phi = dim_hat + ratio_exp
    # D-M2: NOT an independent check. This is a consistency identity: for every p in S,
    # dim_phi_side - 1 = h_p - dim_alpha_formula - 1 = v3(c_p(E')/c_p(E)) (+ v3(u_E') - v3(u_E)
    # at p = 3), using the same Tamagawa numbers and scalings as cassels_ratio_exp. So
    # ratio_from_local == ratio_exp for every input and the comparison below cannot fail.
    # The key name is kept for comparability with stored certificates (it is in the digest).
    ratio_from_local = sum(local[p]["dim_phi_side"] - 1 for p in S) - 1 + 1
    excess = dim_phi + dim_hat - (r + 1)
    all_spans = all(local[p]["span_meets_formula"] for p in S)
    res = {
        "schema_version": SCHEMA, "label": label, "input_model": a0, "torsion_point": T,
        "tate_model_E": ET, "isogenous_Ep": EP, "conductors": d["N"],
        "minimal_scaling_u": {"E": str(uE), "Ep": str(uP)},
        "disc_signs": d["SIGN"], "torsion": d["TORS"], "rank": r, "rank_Ep_bounds": d["RANKP"],
        "generators_input_model": d["GENS"], "S": S, "local": {str(p): local[p] for p in S},
        "dim_sel_phihat": dim_hat, "admissible_count": n_adm,
        "selmer_phihat_basis_exponents_over_S": [list(e) for e in admissible if any(e)][:4],
        "cassels_ratio_exp": ratio_exp, "local_cassels_exp": local_cassels_exp, "ratio_from_local_dims": ratio_from_local,
        "dim_sel_phi": dim_phi, "r_plus_1": r + 1, "excess": excess,
        "all_local_spans_meet_formula": all_spans,
        "conclusion": (
            "Sha(E)[3]=0 and Sha(E')[3]=0" if excess == 0 and all_spans and ratio_exp == ratio_from_local
            else ("INCOMPLETE: a local span is below the formula size" if not all_spans
                  else ("INCONSISTENT ratio" if ratio_exp != ratio_from_local
                        else f"excess {excess}: dim Sha(E)[phi] + dim Sha(E')[phihat] = {excess}"))),
        "caveats": [
            "Machine-bounded: PARI/GP 2.19.1 p-adic arithmetic at O(p^%d); rank from ellrank (2-descent)." % PADIC_DIGITS,
            "Local image sizes from Schaefer's lemma (cited, not re-proved here).",
            "BSD remains OPEN; nothing here proves Sha finite or #Sha = 1.",
        ],
    }
    blob = json.dumps(res, sort_keys=True).encode()
    res["digest"] = hashlib.sha256(blob).hexdigest()
    # Added after the digest on purpose: the digest and all fields above are unchanged.
    res["hardening"] = {
        "note": "added 2026-12-27 (review D-M2/3/5/6); not covered by digest",
        "relprec_required": {"p=3": MIN_RELPREC_AT_3, "other p": MIN_RELPREC_OTHER},
        "min_relprec_by_prime": relprec_min,
        "mw_independence": mw,
        "ratio_from_local_dims_status": ("consistency identity, equal to cassels_ratio_exp by "
                                         "algebra; not an independent duality check"),
    }
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("label", choices=sorted(CURVES))
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    res = run(a.label)
    print(json.dumps({k: res[k] for k in ("label", "S", "rank", "dim_sel_phihat", "dim_sel_phi",
                                          "r_plus_1", "excess", "all_local_spans_meet_formula",
                                          "cassels_ratio_exp", "ratio_from_local_dims",
                                          "conclusion")}, indent=1))
    print("note: ratio_from_local_dims is a consistency identity (equal to cassels_ratio_exp "
          "by algebra), not an independent check")
    print("hardening:", json.dumps(res["hardening"], sort_keys=True))
    for p, v in res["local"].items():
        print(p, {k: v[k] for k in ("c_E", "c_Ep", "dim_alpha_formula", "sampled_span_size",
                                     "span_meets_formula", "global_generator_classes_in_image")})
    if a.write:
        out = EVID / f"sha3_isogeny_descent_{a.label}.json"
        if out.exists():
            print(f"refusing to overwrite {out}", file=sys.stderr)
            return 2
        out.write_text(json.dumps(res, indent=1, sort_keys=True))
        print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
