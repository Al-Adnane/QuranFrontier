#!/usr/bin/env python3.14
"""Build the inconsistent phi/phihat swap mutation copies from the frozen baseline logic.

Reads (in this folder):
  sel_phi_direct.baseline.py       byte-identical copy of frozen original
                                   ../sha3_repro_2026-12-27/sel_phi_direct.py
                                   (sha256 b936ae91c3514d7c49724ea8e3e6282260401f6ca4f38b15138499bedb2736ae)
  sel_phi_direct.m1_consistent.py  copy of the prior CONSISTENT swap control (M1)
                                   (sha256 1cf0e221cdde53e68069c3798f7a3a1b4216e1383f619b9657a95f843d74b012)

Writes:
  sel_phi_direct.m5_phi_class_swap_formula_kept.py
  sel_phi_direct.m6_class_swap_formula_kept.py
  sel_phi_direct.m7_formula_swap_class_kept.py

All replacements are exact-string asserted (count == 1). No frozen file is touched.
"""
from pathlib import Path
import hashlib

HERE = Path(__file__).resolve().parent
BASE = HERE / "sel_phi_direct.baseline.py"
M1 = HERE / "sel_phi_direct.m1_consistent.py"

base = BASE.read_text(encoding="utf-8")
m1 = M1.read_text(encoding="utf-8")


def replace_once(src: str, old: str, new: str, name: str) -> str:
    n = src.count(old)
    assert n == 1, f"{name}: expected 1 occurrence, found {n}"
    return src.replace(old, new)


# ---------------------------------------------------------------- M5
# Inconsistent PARTIAL swap: the phi branch's class computation is replaced by the
# phihat-side computation (Tate model ET + rational y-class map qclass, Q_p-space
# dimension hq), and its global-basis conditions are paired with the Q(S,3) basis
# (qcls).  The phi BRANCH FORMULA is NOT swapped: dim_phi is still
# nullity_of_conditions(cond_phi, nphi), i.e. it reads the first nphi coordinates of
# the |S|-wide Q(S,3) condition rows.  The phihat branch stays baseline.
m5_old_phi = '''        # phi side: points of E'(Q_p) on the Velu model EP
        ptsP = sample_script(EPs, p, Nprec)
        cl_phi, used = set(), 0
        for (x, v, prc, u) in ptsP:
            y = F(u) * F(p) ** v
            al = alpha(x, y)
            if al == (0, 0):
                continue
            try:
                vv, _ = pl.val_unit(al)
            except ValueError:
                continue
            e = 2 if pl.kind == "ram" else 1
            if vv + 6 > e * prc:          # too close to the precision of y: discard
                continue
            cl_phi.add(pl.cls(al)); used += 1
        for (x, y) in gEP:
            al = alpha(x, y)
            if al != (0, 0):
                cl_phi.add(pl.cls(al))
        # p = 1 mod 3: T' itself is in E'(Q_p); alpha'(T') = alpha'(-T')^-1, compute via -T'
        if pl.kind == "split":
            ym = kadd(ksc(F(-1), y0), (-(a1 * x0 + a3), F(0)))      # y(-T') in K
            alm = kadd(kadd(ym, ksc(F(-1), y0)), ksc(F(0), lam))      # x = x0
            c = pl.cls(alm)
            cl_phi.add(c); cl_phi.add(tuple((-t) % 3 for t in c))
        span_phi = rref([list(c) for c in cl_phi], pl.h)[0]
        dphi = len(span_phi)
'''
m5_new_phi = '''        # phi side - M5 INCONSISTENT SWAP (partial): phi branch now samples E(Q_p) on
        # the Tate model ET and uses the phihat-side rational y-class map (qclass) in
        # Q_p*/Q_p*^3 (same class computation as M1's phi branch; the split T' class
        # belongs to the K-space branch and is dropped here); the phi-branch formula
        # (nullity over nphi) is left unchanged below.
        hq = 1 if p % 3 == 2 else 2
        ptsP = sample_script(ETs, p, Nprec)
        cl_phi, used = set(), 0
        for (x, v, prc, u) in ptsP:
            if v + 4 > prc:
                continue
            cl_phi.add(qclass(p, F(u) * F(p) ** v)); used += 1
        for (x, y) in gE:
            if y != 0:
                cl_phi.add(qclass(p, F(y)))
        span_phi = rref([list(c) for c in cl_phi], hq)[0]
        dphi = len(span_phi)
'''
m5_old_cond = '''        # conditions: annihilator of W_phi applied to classes of basis elements
        ann = annihilator(span_phi, pl.h)
        bcls = [pl.cls(x) for _, x in basis]
        for f in ann:
            cond_phi.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in bcls])
        annh = annihilator(span_hat, hq)
        qcls = [qclass(p, q) for q in qbasis]
        for f in annh:
            cond_hat.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in qcls])
'''
m5_new_cond = '''        # conditions (M5): the phi branch's swapped y-class span (Q_p-space) is paired
        # with the Q(S,3) basis classes; the phi nullity below still uses nphi (baseline formula)
        ann = annihilator(span_phi, hq)
        qcls = [qclass(p, q) for q in qbasis]
        for f in ann:
            cond_phi.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in qcls])
        annh = annihilator(span_hat, hq)
        qcls = [qclass(p, q) for q in qbasis]
        for f in annh:
            cond_hat.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in qcls])
'''
m5 = replace_once(base, m5_old_phi, m5_new_phi, "m5-phi")
m5 = replace_once(m5, m5_old_cond, m5_new_cond, "m5-cond")

# ---------------------------------------------------------------- M6
# Literal "swap class computation but not the formula": start from the CONSISTENT swap
# M1 (both local class-computation blocks and their basis pairing swapped) and restore
# ONLY the two final formula lines to baseline (dim_phi over nphi variables, dim_hat
# over |S| variables).
m6_old = '''    dim_phi = nullity_of_conditions(cond_phi, len(qbasis))
    dim_hat = nullity_of_conditions(cond_hat, nphi)
'''
m6_new = '''    dim_phi = nullity_of_conditions(cond_phi, nphi)          # M6: baseline phi formula (nphi variables)
    dim_hat = nullity_of_conditions(cond_hat, len(qbasis))  # M6: baseline phihat formula (|S| variables)
'''
m6 = replace_once(m1, m6_old, m6_new, "m6-formula")

# ---------------------------------------------------------------- M7
# Reverse: swap ONLY the formula (nullity dimensions), leave the class computation
# baseline (phi span over pl.h with basis/bcls; phihat span over hq with qbasis/qcls).
m7_old = '''    dim_phi = nullity_of_conditions(cond_phi, nphi)
    dim_hat = nullity_of_conditions(cond_hat, len(qbasis))
'''
m7_new = '''    dim_phi = nullity_of_conditions(cond_phi, len(qbasis))  # M7: swapped formula, class computation kept baseline
    dim_hat = nullity_of_conditions(cond_hat, nphi)         # M7: swapped formula, class computation kept baseline
'''
m7 = replace_once(base, m7_old, m7_new, "m7-formula")

for name, text in (
    ("sel_phi_direct.m5_phi_class_swap_formula_kept.py", m5),
    ("sel_phi_direct.m6_class_swap_formula_kept.py", m6),
    ("sel_phi_direct.m7_formula_swap_class_kept.py", m7),
):
    out = HERE / name
    out.write_text(text, encoding="utf-8")
    print(f"{hashlib.sha256(text.encode()).hexdigest()}  {name}")
