"""Fast local-insolubility certificates when reduction mod p forces three
independent linear forms to vanish (successive cube-line reductions).

Used for p = 1009 (split, p | a3) on classes with nonzero pi_1009/conj exponent.
If F mod p = c*X^3, then any P^2(Q_p) zero has X = p X1; after dividing by p,
G1 mod p = c1*(s - r t)^3 forces s = r t mod p; after substitution and division,
G2 mod p = c2*t^3 forces t = 0 mod p; hence X,s,t are all divisible by p, and
homogeneity (infinite descent) rules out a nonzero Q_p point.
"""
from __future__ import annotations

import math


def _cube_line_binary(F, p):
    """If mod-p support (in variables 1=s,2=t) is c*(s - r t)^3, return (r,c)."""
    nz = [e for e, c in F.items() if c % p != 0]
    vars_used = set()
    for i, j, k in nz:
        if i:
            vars_used.add(0)
        if j:
            vars_used.add(1)
        if k:
            vars_used.add(2)
    if vars_used != {1, 2}:
        return None
    a, b = 1, 2
    poly = [0, 0, 0, 0]
    for i, j, k in nz:
        e = [i, j, k]
        cf = F[(i, j, k)] % p
        if e[b] > 0:
            poly[e[a]] = (poly[e[a]] + cf) % p
        else:
            if e[a] != 3:
                return None
            poly[3] = (poly[3] + cf) % p
    if poly[3] % p == 0:
        return None
    c = poly[3] % p
    for r in range(p):
        # c*(s - r t)^3 = c*[s^3 -3r s^2t +3r^2 st^2 - r^3 t^3]
        if all((c * cc) % p == poly[d] % p for d, cc in enumerate([-r ** 3, 3 * r ** 2, -3 * r, 1])):
            return r, c
    return None


def _reduce_single(F, a, p):
    H = {}
    for (i, j, k), cf in F.items():
        e = [i, j, k]
        coeff = cf * (p ** e[a])
        if coeff % p:
            raise ValueError("not divisible by p in single reduction")
        H[(i, j, k)] = H.get((i, j, k), 0) + coeff
    if any(v % p for v in H.values()):
        raise ValueError("reduction failed")
    return {e: v // p for e, v in H.items() if v // p != 0}


def _reduce_binary_s_t(F, r, p):
    # substitute s = p*s1 + r*t, divide by p (variables are (X, s, t))
    H = {}
    for (i, j, k), cf in F.items():
        e = [i, j, k]
        m = e[1]
        for l in range(m + 1):
            coeff = cf * math.comb(m, l) * (p ** l) * (r ** (m - l))
            ne = e[:]
            ne[1] = l
            ne[2] = k + (m - l)
            H[tuple(ne)] = H.get(tuple(ne), 0) + coeff
    if any(v % p for v in H.values()):
        raise ValueError("reduction failed")
    return {e: v // p for e, v in H.items() if v // p != 0}


def prove_insoluble_line_certificate(F, p):
    """Return a certificate dict if F has no Q_p point by the three-form descent."""
    nz = [(e, c % p) for e, c in F.items() if c % p != 0]
    if set(e for e, c in nz) != {(3, 0, 0)}:
        return None
    try:
        G1 = _reduce_single(F, 0, p)
        res = _cube_line_binary(G1, p)
        if res is None:
            return None
        r, c1 = res
        G2 = _reduce_binary_s_t(G1, r, p)
    except ValueError:
        return None
    nz2 = [(e, c % p) for e, c in G2.items() if c % p != 0]
    if set(e for e, c in nz2) != {(0, 0, 3)}:
        return None
    c2 = [c for e, c in nz2][0]
    return {
        "status": "insoluble_certificate",
        "reason": "three independent forced linear forms; otherwise all coordinates divisible by p (infinite descent)",
        "forced_forms_in_original_coordinates": ["X", f"s - {r}*t", "t"],
        "linear_forms_det_mod_p": 1,
        "step0_F_mod_p": [[list(e), c] for e, c in nz],
        "step1_G1_mod_p_cube_line": {"r": int(r), "c": int(c1)},
        "step2_G2_mod_p": [[list(e), int(c)] for e, c in nz2],
    }
