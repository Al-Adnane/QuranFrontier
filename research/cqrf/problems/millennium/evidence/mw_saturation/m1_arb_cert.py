#!/usr/bin/env python3.14
"""
M1 rigorous certificate engine for E1-E4 (BSD sprint, 2026-12-27).

Per curve E: y^2 = x^3 + A x + B this script proves:
  (1) theta(P) := h(P) - hhat(P) lies in [-log(Kinf)/3, C] for all P in E(Q), where
      C = c_inf + sum_p M_p*log(p)/3.  c_inf is the Muller-Stumpe Thm 4.2 bound
      (arXiv:1807.04153) computed in Arb; each M_p is an exact integer
      (p=2: brute force mod 2^K; odd p: verified double-root structure);
      the /3 is the geometric series sum_n 4^{-n-1} = 1/3.
  (2) Lemma A (box completeness): hhat(P) <= C/2  =>  h(x(P)) <= 3C/2  =>
      P lies in the box {|a| <= floor(exp(2C)), d <= floor(exp(C))}, x(P) = a/d^2.
  (3) exact integer enumeration of the box; rigorous hhat enclosures via the Tate
      machine  hhat(P) = 4^{-n} h(x(2^n P)) - 4^{-n} theta(2^n P),
      theta in [-log(Kinf)/3, C], with x(2^n P) computed by exact rational arithmetic.
  (4) c_lb = min(C/2, cmin) is a rigorous lower bound for hhat on nonzero points.
  (5) rigorous Gram-matrix / regulator intervals (polarization + interval determinant).
  (6) B = (6/pi) sqrt(Reg) / c_lb^{3/2} rigorously bounds n = [E(Q):G] from above:
      Minkowski's convex-body theorem gives Reg_E > (pi^2/36) lam_1^3 and
      Reg_Gamma = n^2 Reg_E, hence n < (6/pi) sqrt(Reg_Gamma) / c_lb^{3/2}.
  (7) exact 2-saturation (rational-root theorem on the cleared division quartic),
      giving that n is odd.
  => n odd and n < B; B < 3 => n = 1 (and B < 2 => n = 1 directly).

All transcendental quantities use Arb ball arithmetic (python-flint 0.9.0).
All arithmetic quantities use exact Python integers / Fractions.
gp float values (logged runs) are used ONLY as consistency cross-checks.

Run: cd evidence/mw_saturation && python3.14 m1_arb_cert.py
"""
import sys, json, math, time
sys.set_int_max_str_digits(10_000_000)
from fractions import Fraction

import flint
flint.ctx.prec = 300          # ~90 decimal digits of ball arithmetic
from flint import arb, acb, arb_mat

I = acb(0, 1)                 # imaginary unit (verified)

LOG = []
def log(*args):
    s = " ".join(str(a) for a in args)
    LOG.append(s)
    print(s, flush=True)

def gp_inside(gp_str, lo, hi):
    """Sanity cross-check (NOT part of the rigorous bound): the gp logged value,
    a float rounded to its displayed digits, lies in the rigorous interval up to
    half an ulp of the displayed precision.  Catches structural errors, tolerates
    the rounding of the logged string."""
    g = arb(gp_str)
    digits = ''.join(ch for ch in gp_str if ch.isdigit()).lstrip('0')
    D = len(digits)
    if D == 0: return True
    fg = float(g)
    mag = int(math.floor(math.log10(abs(fg)))) if fg != 0 else 0
    tol = arb(10)**(mag - D + 1)
    return bool(lo - tol <= g <= hi + tol)

CURVES = [
    dict(key="E1", A=-16, B=1,  N=65428,  gens=[(-4,1),(-2,5),(0,1)]),
    dict(key="E2", A=-13, B=4,  N=66848,  gens=[(-3,4),(-1,4),(0,2)]),
    dict(key="E3", A=14,  B=1,  N=88024,  gens=[(0,1),(1,4),(4,11)]),
    dict(key="E4", A=19,  B=16, N=274784, gens=[(1,6),(3,10),(28,150)]),
]

# gp float reference values (logged runs: m1_run_certify_38dp.log, m1_reg150.log).
# Used ONLY as consistency cross-checks, never inside a rigorous bound.
GP_REF = {
 "E1": dict(C="3.823871760128350252", cinf="0.12763656666887817319",
            Res=68493170944, Resfac="2^8*11^2*1487^2",
            Mp={2:2, 11:1, 1487:1}, Amax=2095, Dmax=45, npts=94,
            cmin="0.9310779443865598154", cmin_pt=(0,1), B="2.051101313203208591",
            Reg="0.930956925911069060655121369955780641506054548008915415775447719333157968853228984889942011271887732307161116257107764425960762197844017445896793723101"),
 "E2": dict(C="3.147589600964269944", cinf="0.13734456007211780885",
            Res=17874620416, Resfac="2^12*2089^2",
            Mp={2:2, 2089:1}, Amax=541, Dmax=23, npts=56,
            cmin="1.0890145604911835287", cmin_pt=(-1,4), B="1.9603432197856380136",
            Reg="1.36070046706514704212271474446510811408922201750281911063434983861901236285232439164648363200452466262964088584275148784785529800357286866459087682267"),
 "E3": dict(C="3.692203487583352988", cinf="0.12813095325341855684",
            Res=30992898304, Resfac="2^8*11003^2",
            Mp={2:2, 11003:1}, Amax=1610, Dmax=40, npts=68,
            cmin="0.9819481127785703986", cmin_pt=(0,1), B="2.762999304831967402",
            Reg="1.98163842702494908245567338009484790428136179789751638528214625893362088206492877678688672416191847035591242094102370478788525665693225600702096121198"),
 "E4": dict(C="3.631806981823346639", cinf="0.15037395789255485067",
            Res=302024986624, Resfac="2^12*31^2*277^2",
            Mp={2:2, 31:1, 277:1}, Amax=1427, Dmax=37, npts=46,
            cmin="1.3219445061448790994", cmin_pt=(1,6), B="2.685193897327491385",
            Reg="4.56655003492058511722686907187611257885634971712060566234045969522971191052919604645200323467471744139809803219205093554923792452864405295853217655915"),
}

# ---------------------------------------------------------------- exact tools
def factor_int(n):
    """Exact prime factorization of |n| by trial division (|n| <= ~1e13 here)."""
    n = abs(int(n)); f = {}
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        while n % p == 0: f[p] = f.get(p,0)+1; n //= p
    d = 41
    while d*d <= n:
        while n % d == 0: f[d] = f.get(d,0)+1; n //= d
        d += 2
    if n > 1: f[n] = f.get(n,0)+1
    return f

def valuation(n, p):
    n = int(n); v = 0
    if n == 0: return None
    while n % p == 0: n //= p; v += 1
    return v

def det_int(M):
    """Exact integer determinant (Bareiss fraction-free)."""
    M = [row[:] for row in M]; n = len(M); sign = 1; prev = 1
    for k in range(n-1):
        if M[k][k] == 0:
            for i in range(k+1, n):
                if M[i][k] != 0:
                    M[k], M[i] = M[i], M[k]; sign = -sign; break
            else:
                return 0
        for i in range(k+1, n):
            for j in range(k+1, n):
                M[i][j] = (M[i][j]*M[k][k] - M[i][k]*M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n-1][n-1]

def binres(A, B):
    """Exactly the 8x8 determinant of hdiff.gp: rows 1..4 from delta1, rows 5..8
    from delta2, M[1+i, 1+k+i] = D[.][1+k], coefficients in x1^{4-k} x2^k."""
    b2, b4, b6, b8 = 0, 2*A, 4*B, -A*A
    D1 = [1, 0, -b4, -2*b6, -b8]
    D2 = [0, 4, b2, 2*b4, b6]
    M = [[0]*8 for _ in range(8)]
    for i in range(4):
        for k in range(5):
            M[i][k+i]   = D1[k]
            M[4+i][k+i] = D2[k]
    return det_int(M)

def res_ND(A, B):
    """Exact univariate resultant Res(N, D), N = x^4 - 2A x^2 - 8B x + A^2 (deg 4),
    D = 4x^3 + 4A x + 4B (deg 3), via the 7x7 Sylvester matrix."""
    N = [1, 0, -2*A, -8*B, A*A]
    D = [4, 0, 4*A, 4*B]
    M = [[0]*7 for _ in range(7)]
    for i in range(3):
        for k in range(5): M[i][i+k] = N[k]
    for j in range(4):
        for k in range(4): M[3+j][j+k] = D[k]
    return det_int(M)

def is_sq(n):
    if n < 0: return None
    r = math.isqrt(n)
    return r if r*r == n else None

# ---------------------------------------------------------------- exact points
def ell_dbl(P, A, B):
    if P is None: return None
    x, y = P
    if y == 0: return None
    l = (3*x*x + A) / (2*y)
    x3 = l*l - 2*x
    y3 = l*(x - x3) - y
    return (x3, y3)

def ell_add(P, Q, A, B):
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2:
        if (y1 + y2) == 0: return None
        return ell_dbl(P, A, B)
    l = (y2 - y1) / (x2 - x1)
    x3 = l*l - x1 - x2
    y3 = l*(x1 - x3) - y1
    return (x3, y3)

def ell_neg(P):
    if P is None: return None
    return (P[0], -P[1])

def dbl_x(x, A, B):
    """x(2Q) from x(Q): (x^4 - 2A x^2 - 8B x + A^2) / (4(x^3 + A x + B))."""
    return Fraction(x**4 - 2*A*x**2 - 8*B*x + A*A, 4*(x**3 + A*x + B))

# ---------------------------------------------------------------- Arb roots
def arb_eval(coeffs, x):
    r = arb(0)
    for c in reversed(coeffs):
        r = r*x + arb(c)
    return r

def roots_cubic(A, B):
    """Rigorous enclosures of the 3 roots of x^3 + A x + B.
    Returns list of (re, im) arb pairs (im = 0 ball for real roots)."""
    R = arb(1 + max(abs(A), abs(B)))          # Cauchy bound
    f = lambda x: arb_eval([B, A, 0, 1], x)
    disc = -4*A**3 - 27*B*B
    roots = []
    tiny = arb(1)/arb(10)**250
    if disc > 0:
        c = (arb(-A)/arb(3)).sqrt()           # critical points +-sqrt(-A/3)
        cm, Cp = -c, c
        assert f(cm) > 0 and f(Cp) < 0
        for lo, hi in [(-R, cm), (cm, Cp), (Cp, R)]:
            # sign-tracking bisection: keeps f(lo), f(hi) of opposite signs
            sgn = -1 if f(lo) < 0 else 1
            for _ in range(320):
                mid = (lo + hi) / 2
                fm = f(mid)
                if (fm < 0 and sgn < 0) or (fm > 0 and sgn > 0): lo = mid
                else: hi = mid
                if (hi - lo) < tiny: break
            roots.append(((lo+hi)/2, arb(0)))
    else:
        lo, hi = -R, R
        assert f(lo) < 0 < f(hi)
        for _ in range(320):
            mid = (lo + hi) / 2
            if f(mid) < 0: lo = mid
            else: hi = mid
            if (hi - lo) < tiny: break
        r = (lo + hi) / 2
        roots.append((r, arb(0)))
        # complex pair: roots of x^2 + r x + (r^2 + A) = (-r +- sqrt(-3r^2-4A))/2
        s = acb(-3*r*r - 4*A).sqrt()
        z1 = (acb(-r) + s)/2; z2 = (acb(-r) - s)/2
        roots.append((z1.real, z1.imag))
        roots.append((z2.real, z2.imag))
    for re, im in roots:
        z = acb(re) + acb(im)*I
        val = z**3 + acb(A)*z + acb(B)
        assert val.abs_lower() < arb(1)/arb(10)**60, f"root check failed: {val}"
    return roots

# ---------------------------------------------------------------- cinf (Muller-Stumpe Thm 4.2)
def cinf_arb(A, B, N=10):
    """Rigorous enclosure (as a pair of arb point-bounds) of c_N = 4^N/(4^N-1) log ||phi^N(1,1)||."""
    b4 = arb(2*A)
    rs = roots_cubic(A, B)
    def to_acb(p): return acb(p[0]) + acb(p[1])*I
    Am = [[arb(0) for _ in range(3)] for _ in range(2)]
    Bm = [[arb(0) for _ in range(2)] for _ in range(3)]
    for j in range(3):
        k, l = (j + 1) % 3, (j + 2) % 3     # 0-based form of gp's k=(j%3)+1, l=((j+1)%3)+1
        rj, rk, rl = to_acb(rs[j]), to_acb(rs[k]), to_acb(rs[l])
        den = 2*(rj - rk)*(rj - rl)
        Am[0][j] = abs(acb((2*rk*rl - acb(b4)/2)/den))
        Am[1][j] = abs(acb(-1/den))
        Bm[j][0] = arb(1)
        Bm[j][1] = abs(acb(-rj))
    d1, d2 = arb(1), arb(1)
    for _ in range(N):
        e1 = e2 = arb(0)
        for j in range(3):
            s = (Bm[j][0]*d1 + Bm[j][1]*d2).sqrt()
            e1 = e1 + Am[0][j]*s
            e2 = e2 + Am[1][j]*s
        d1, d2 = e1.sqrt(), e2.sqrt()
    fac = arb(4)**N / (arb(4)**N - 1)
    # rigorous enclosure of max(d1,d2): if the two intervals are provably disjoint,
    # the larger one wins; otherwise use L = mean(lo) <= max <= U = max(hi) = (hi1+hi2+|hi1-hi2|)/2.
    lo1, hi1 = d1.abs_lower(), d1.abs_upper()
    lo2, hi2 = d2.abs_lower(), d2.abs_upper()
    if lo2 > hi1:            # d2 provably larger
        m_lo, m_hi = lo2, hi2
    elif lo1 > hi2:          # d1 provably larger
        m_lo, m_hi = lo1, hi1
    else:                    # ambiguous: conservative but rigorous
        m_lo = (lo1 + lo2) / 2
        m_hi = (hi1 + hi2 + abs(hi1 - hi2)) / 2
    cN_lo = fac * m_lo.log()
    cN_hi = fac * m_hi.log()
    return cN_lo, cN_hi, (d1, d2)

# ---------------------------------------------------------------- p-adic Mp
def Mp2(A, B, K):
    """Exact brute force: max over t mod 2^K of min(v2(N(t)), v2(D(t))), values < K."""
    N = lambda t: t**4 - 2*A*t*t - 8*B*t + A*A
    D = lambda t: 4*(t**3 + A*t + B)
    best, bad = 0, 0
    for t in range(1 << K):
        vN, vD = valuation(N(t), 2), valuation(D(t), 2)
        if vN is None or vD is None:
            bad += 1; continue
        m = min(vN, vD)
        if m >= K: bad += 1
        else: best = max(best, m)
    return best, bad

def Mp_odd(A, B, p):
    """Structural M_p for odd p | Res, with all hypotheses verified exactly.
    M_p = max_{t in Z_p} min(v_p(N(t)), v_p(D(t))) = 1 under:
      f mod p = (x-r)^2 (x-s), r != s in F_p;  v_p(f(r)) = 1;  N(r) or N(s) = 0 mod p.
    Proof sketch (written out in the certificate):
      t = r + pu:  v_p(f(t)) = 1 exactly (v_p(f(r))=1 < 2 <= all other terms, f'(r)=0),
                   so min <= 1, and = 1 iff v_p(N(t)) >= 1, which holds since v_p(N(r)) >= 1;
      t = s + pu:  v_p(f(t)) = min(v_p(f(s)), 1) <= 1 (f'(s) unit), so min <= 1;
      t not congruent to r or s: v_p(D(t)) = v_p(f(t)) = 0, so min = 0.
    """
    f  = lambda t: t**3 + A*t + B
    fp = lambda t: 3*t*t + A
    N  = lambda t: t**4 - 2*A*t*t - 8*B*t + A*A
    rs = [r for r in range(p) if f(r) % p == 0 and fp(r) % p == 0]
    assert len(rs) == 1, f"expected a unique double root mod {p}, got {rs}"
    r = rs[0]
    s = (-2*r) % p
    assert s != r
    assert (-(2*r+s)) % p == 0
    assert (r*r + 2*r*s) % p == A % p
    assert (-r*r*s) % p == B % p
    assert fp(s) % p != 0
    vfr = valuation(f(r), p)
    assert vfr == 1, f"v_p(f(r)) = {vfr} != 1 (the 'double root lifts' error case)"
    vr, vs = valuation(N(r), p), valuation(N(s), p)
    assert vr >= 1 or vs >= 1, "no common root mod p -- p should not divide Res"
    return dict(p=p, r=r, s=s, v_f_r=vfr, v_N_r=vr, v_N_s=vs, Mp=1)

# ---------------------------------------------------------------- box enumeration
def enumerate_box(A, B, Amax, Dmax):
    pts = []
    for d in range(1, Dmax+1):
        d2, d4, d6 = d*d, d**4, d**6
        for a in range(-Amax, Amax+1):
            if math.gcd(a, d) != 1: continue
            c2 = a**3 + A*a*d4 + B*d6
            if c2 < 0: continue
            c = is_sq(c2)
            if c is None: continue
            if math.gcd(c, d) != 1: continue
            pts.append((a, d, c))
    return pts

# ---------------------------------------------------------------- Tate machine heights
def tate_h(x0, A, B, n):
    """h(x(2^n P)) for x-coord x0 (Fraction): exact rational iteration; returns (arb log, x_n)."""
    x = x0
    for _ in range(n):
        x = dbl_x(x, A, B)
    m = max(abs(x.numerator), x.denominator)
    return arb(m).log(), x

def height_interval(A, B, x0, n, C_hi, logK3):
    """Rigorous [lo, hi] for hhat(P): hhat = 4^{-n} h(x(2^n P)) - 4^{-n} theta,
    theta in [-logK3, C]."""
    h, _ = tate_h(x0, A, B, n)
    q = arb(4)**n
    return (h - C_hi)/q, (h + logK3)/q

def certify_ge(A, B, x0, T, C_hi, logK3, nmax=10):
    """Smallest n <= nmax with rigorous lower bound (h_n - C)/4^n >= T; else the nmax bound."""
    x = x0; lo = None
    for n in range(1, nmax+1):
        x = dbl_x(x, A, B)
        h = arb(max(abs(x.numerator), x.denominator)).log()
        lo = (h - C_hi) / (arb(4)**n)
        if lo >= T:
            return n, lo
    return nmax, lo

# ---------------------------------------------------------------- 2-saturation (exact)
def divisors_from_fac(fac):
    divs = [1]
    for p, e in fac.items():
        new = []; pk = 1
        for i in range(e+1):
            for d in divs: new.append(d*pk)
            pk *= p
        divs = new
    return sorted(set(divs + [-d for d in divs]))

def two_saturation(A, B, gens):
    """For each nonzero mod-2 combo R: test R in 2E(Q) via the rational-root theorem
    on the cleared quartic q(x) = x^4 - 2A x^2 - 8B x + A^2 - 4 R_x (x^3 + A x + B)."""
    G = [(Fraction(p[0]), Fraction(p[1])) for p in gens]
    out = []
    for a1 in (0,1):
        for a2 in (0,1):
            for a3 in (0,1):
                if a1+a2+a3 == 0: continue
                R = None
                for ai, Pi in zip((a1,a2,a3), G):
                    if ai: R = ell_add(R, Pi, A, B)
                Rx, Ry = R
                nR, dR = Rx.numerator, Rx.denominator
                c4, c3 = dR, -4*nR
                c2, c1 = -2*A*dR, -8*B*dR - 4*nR*A
                c0 = A*A*dR - 4*nR*B
                def Phom(u, v):
                    return c4*u**4 + c3*u**3*v + c2*u*u*v*v + c1*u*v**3 + c0*v**4
                found = None
                if c0 != 0:
                    div0 = divisors_from_fac(factor_int(c0))
                else:
                    div0 = [0]
                div4 = divisors_from_fac(factor_int(c4))
                cands = {(u, v) for u in div0 for v in div4}
                if c0 == 0: cands.add((0,1))
                for (u, v) in sorted(cands):
                    if v == 0 or Phom(u, v) != 0: continue
                    x0 = Fraction(u, v)
                    y2 = x0**3 + A*x0 + B
                    if y2 < 0: continue
                    sn, sd = y2.numerator, y2.denominator
                    rn, rd = is_sq(sn), is_sq(sd)
                    if rn is None or rd is None: continue
                    for sgn in (1, -1):
                        Q = (x0, Fraction(sgn*rn, rd))
                        if ell_dbl(Q, A, B) == R or ell_dbl(Q, A, B) == ell_neg(R):
                            found = Q; break
                    if found: break
                out.append(((a1,a2,a3), found is not None, found))
    return out

# ---------------------------------------------------------------- main per-curve routine
def run_curve(cur, n_gram=9, n_box=8):
    key, A, B = cur["key"], cur["A"], cur["B"]
    ref = GP_REF[key]
    log(f"===== {key}: y^2 = x^3 + ({A})x + ({B})   N = {cur['N']} =====")
    b2, b4, b6, b8 = 0, 2*A, 4*B, -A*A
    res = {}

    # (a) resultant and factorization (exact)
    R = binres(A, B)
    assert R == ref["Res"], f"binres mismatch: {R} vs gp {ref['Res']}"
    facR = factor_int(R)
    log(f"  binres = {R} = " + "*".join(f"{p}^{e}" for p,e in sorted(facR.items()))
        + f"   [gp logged: {ref['Resfac']}]  OK")
    S = res_ND(A, B)
    facS = factor_int(S)
    assert set(facS) == set(facR), f"rad(Res(N,D)) != rad(binres): {sorted(facS)} vs {sorted(facR)}"
    log(f"  Res(N,D) = {S}; same prime support as binres: {sorted(facR)}  OK")
    res["binres"] = str(R); res["Res_ND"] = str(S)

    # (b) archimedean constant cinf (Arb, Muller-Stumpe Thm 4.2, N=10)
    t0 = time.time()
    cN_lo, cN_hi, (d1, d2) = cinf_arb(A, B, 10)
    log(f"  cinf (Arb, N=10) in [{cN_lo}, {cN_hi}]  (width {float(cN_hi - cN_lo):.3e}; {time.time()-t0:.1f}s)")
    assert gp_inside(ref["cinf"], cN_lo, cN_hi), "gp cinf outside Arb enclosure"
    log(f"  gp cinf = {ref['cinf']} lies in the Arb enclosure: OK")
    res["cinf"] = [str(cN_lo), str(cN_hi)]

    # (c) p-adic M_p (exact)
    Mp = {}
    K2 = valuation(R, 2) + 1
    best2, bad2 = Mp2(A, B, K2)
    assert bad2 == 0, f"values >= K occurred at p=2 (bad={bad2})"
    Mp[2] = best2
    assert best2 == ref["Mp"][2], f"M_2 mismatch {best2} vs gp {ref['Mp'][2]}"
    log(f"  p=2: K = v_2(binres)+1 = {K2}; brute force t mod 2^K: M_2 = {best2}, bad = 0  [gp M_2 = {ref['Mp'][2]}]  OK")
    for p in sorted(facR):
        if p == 2: continue
        info = Mp_odd(A, B, p)
        assert info["Mp"] == ref["Mp"][p]
        log(f"  p={p}: f mod p = (x-{info['r']})^2 (x-{info['s']}), v_p(f(r))={info['v_f_r']}, "
            f"v_p(N(r))={info['v_N_r']}, v_p(N(s))={info['v_N_s']} => M_p = {info['Mp']}  [gp M_p = {ref['Mp'][p]}]  OK")
        Mp[p] = info["Mp"]
    res["Mp"] = {str(k): v for k, v in Mp.items()}

    # (d) C interval (Arb)
    pad_lo = pad_hi = arb(0)
    for p, m in Mp.items():
        contrib = arb(m) * arb(p).log() / 3
        pad_lo = pad_lo + contrib.abs_lower()
        pad_hi = pad_hi + contrib.abs_upper()
    C_lo = cN_lo + pad_lo
    C_hi = cN_hi + pad_hi
    assert gp_inside(ref["C"], C_lo, C_hi), "gp C outside Arb enclosure"
    log(f"  C = [{C_lo}, {C_hi}]  [gp C = {ref['C']} inside: OK]")
    res["C"] = [str(C_lo), str(C_hi)]

    # Kinf bound: Phi_inf(P) <= Kinf := max(1+|b4|+2|b6|+|b8|, 4+|b2|+2|b4|+|b6|)
    Kinf = max(1 + abs(b4) + 2*abs(b6) + abs(b8), 4 + abs(b2) + 2*abs(b4) + abs(b6))
    logK3 = arb(Kinf).log() / 3
    log(f"  Kinf = {Kinf} (triangle inequality on delta1, delta2 at the archimedean place); log(Kinf)/3 = {float(logK3):.6f}")
    res["Kinf"] = Kinf

    # (e) box and exact enumeration (guarded floor)
    def guarded_floor(x):
        lo, hi = x.abs_lower(), x.abs_upper()
        k = int(math.floor(float(lo)))
        assert arb(k) <= lo and hi < arb(k+1), "floor straddles an integer; raise precision"
        return k
    Amax = guarded_floor(arb(2*C_hi).exp())
    Dmax = guarded_floor(arb(C_hi).exp())
    log(f"  box: Amax = floor(exp(2 C_hi)) = {Amax}, Dmax = floor(exp(C_hi)) = {Dmax}   [gp: {ref['Amax']}, {ref['Dmax']}]")
    assert Amax >= ref["Amax"] and Dmax >= ref["Dmax"]
    pts = enumerate_box(A, B, Amax, Dmax)
    npts = sum(2 if c != 0 else 1 for (a,d,c) in pts)
    log(f"  enumerated {len(pts)} (a,d,c) triples => npts = {npts}  [gp: {ref['npts']}]")
    assert npts == ref["npts"], f"enumeration mismatch {npts} vs {ref['npts']}"
    res["box"] = [Amax, Dmax]; res["npts"] = npts

    # (f) rigorous heights of box points -> cmin
    def hx(a, d):
        return arb(max(abs(a), d*d)).log()
    order = sorted(pts, key=lambda t: float(hx(t[0], t[1])))
    cmin_lo = None; cmin_arg = None; cmin_hi = None
    t0 = time.time(); n_tate = 0
    for (a, d, c) in order:
        for sgn in ((1,) if c == 0 else (1, -1)):
            x0 = Fraction(a, d*d)
            if cmin_lo is not None and hx(a,d) - C_hi >= cmin_lo:
                continue                      # crude bound hhat >= h(x) - C suffices
            if cmin_lo is None:
                lo, hi = height_interval(A, B, x0, n_box, C_hi, logK3)
                n_tate += 1
                cmin_lo, cmin_arg, cmin_hi = lo, (a, d, sgn*c), hi
            else:
                n, lo = certify_ge(A, B, x0, cmin_lo, C_hi, logK3, nmax=n_box)
                n_tate += 1
                if lo < cmin_lo:
                    hi = (arb(tate_h(x0, A, B, n)[0]) + logK3) / (arb(4)**n)
                    cmin_lo, cmin_arg, cmin_hi = lo, (a, d, sgn*c), hi
    log(f"  cmin rigorous: [{cmin_lo}, {cmin_hi}] at (a,d,c) = {cmin_arg}  ({n_tate} Tate runs, {time.time()-t0:.1f}s)")
    assert gp_inside(ref["cmin"], cmin_lo, cmin_hi), "gp cmin outside rigorous enclosure"
    log(f"  gp cmin = {ref['cmin']} at {ref['cmin_pt']} lies in the enclosure: OK")
    res["cmin"] = [str(cmin_lo), str(cmin_hi)]; res["cmin_arg"] = list(cmin_arg)

    # (g) c_lb rigorous lower bound
    a_ = C_lo/2; b_ = cmin_lo
    if a_.abs_upper() < b_.abs_lower():   c_lb_lo = a_.abs_lower()
    elif b_.abs_upper() < a_.abs_lower(): c_lb_lo = b_.abs_lower()
    else:                                 c_lb_lo = min(a_.abs_lower(), b_.abs_lower())
    log(f"  c_lb rigorous lower bound = {c_lb_lo}   (c = min(C/2, cmin); gp uses the float values)")
    res["c_lb_lo"] = str(c_lb_lo)

    # (h) Gram / Reg rigorous intervals
    gens = [(Fraction(p[0]), Fraction(p[1])) for p in cur["gens"]]
    for P in gens:
        assert P[1]*P[1] == P[0]**3 + A*P[0] + B, "generator not on curve"
    H = {}
    def hhat_int(P):
        if P in H: return H[P]
        lo, hi = height_interval(A, B, P[0], n_gram, C_hi, logK3)
        H[P] = (lo, hi)
        return H[P]
    t0 = time.time()
    # Rigorous BOX determinant: build an interval matrix whose entries are covering
    # balls of the rigorous entry intervals [lo.lower(), hi.upper()], then det() in
    # ball arithmetic encloses det over the whole box (hence det of the true Gram).
    # (Corner determinants alone would NOT be rigorous: det is not monotone in the
    #  off-diagonal entries.)
    SAFE = arb(10)**(-50)     # absorbs all 300-bit ball rounding (<< entry width ~1e-4)
    def cover_ball(lo, hi):
        c = ((lo.lower() + hi.upper())/2).mid()
        r = ((hi.upper() - lo.lower())/2).upper() + SAFE
        return arb(c, r)
    Gin = arb_mat(3,3)
    para_ok = True
    for i in range(3):
        lo, hi = hhat_int(gens[i])
        Gin[i,i] = cover_ball(lo, hi)
        for j in range(i+1, 3):
            loj, hij = hhat_int(gens[j])
            S_ = ell_add(gens[i], gens[j], A, B)
            Dm = ell_add(gens[i], ell_neg(gens[j]), A, B)
            loS, hiS = hhat_int(S_)
            loD, hiD = hhat_int(Dm)
            loI = (loS - hi - hij) / 2
            hiI = (hiS - lo - loj) / 2
            Gin[i,j] = Gin[j,i] = cover_ball(loI, hiI)
            # parallelogram cross-check: h(S) + h(D) = 2h(Gi) + 2h(Gj)
            lhs_lo, lhs_hi = loS + loD, hiS + hiD
            rhs_lo, rhs_hi = 2*lo + 2*loj, 2*hi + 2*hij
            if lhs_hi < rhs_lo or rhs_hi < lhs_lo: para_ok = False
    Reg_enc = Gin.det()
    Reg_lo = Reg_enc.lower(); Reg_hi = Reg_enc.upper()
    log(f"  Gram/Reg box-determinant computed (n={n_gram}, {time.time()-t0:.1f}s); parallelogram check: {'OK' if para_ok else 'FAIL'}")
    assert para_ok
    assert gp_inside(ref["Reg"], Reg_lo, Reg_hi), "gp Reg outside rigorous enclosure"
    log(f"  Reg rigorous: [{Reg_lo}, {Reg_hi}]  (width {float(Reg_hi - Reg_lo):.3e})")
    log(f"  gp Reg(150dp) = {ref['Reg'][:45]}... lies in the rigorous enclosure: OK")
    res["Reg"] = [str(Reg_lo), str(Reg_hi)]

    # (i) B rigorous upper bound
    B_hi = (arb(6)/arb.pi()) * Reg_hi.sqrt() / (c_lb_lo ** (arb(3)/2))
    log(f"  B rigorous upper bound = {B_hi.abs_upper()}   [gp float B = {ref['B']}]")
    assert B_hi.abs_upper() < 3, "B >= 3: index not closed by this route"
    res["B_hi"] = str(B_hi.abs_upper())
    res["B_lt_2"] = bool(B_hi.abs_upper() < 2)
    res["B_lt_3"] = bool(B_hi.abs_upper() < 3)

    # (j) exact 2-saturation
    ts = two_saturation(A, B, cur["gens"])
    allok = all(not in2 for (_, in2, _) in ts)
    for combo, in2, wit in ts:
        log(f"  combo {combo}: {'IN 2E(Q), witness '+str(wit) if in2 else 'not in 2E(Q)'}")
    assert allok, "2-saturation failed"
    log("  2-saturation: all 7 nonzero combos not in 2E(Q)  =>  G cap 2E(Q) = 2G  =>  n is ODD")
    res["two_sat"] = True

    # (k) conclusion
    res.update(key=key, A=A, B=B, N=cur["N"], gens=[list(g) for g in cur["gens"]])
    res["index"] = 1
    res["index_le"] = str(B_hi.abs_upper())
    log(f"  ==> n = [E(Q):G] < B < 3 and n odd  =>  n = 1: the generators are a BASIS")
    if res["B_lt_2"]:
        log(f"  ==> (additionally B < 2, so n = 1 directly, no parity needed)")
    return res

def main():
    out = {}
    for cur in CURVES:
        out[cur["key"]] = run_curve(cur)
        log("")
    with open("m1_certificate.json", "w") as f:
        json.dump(out, f, indent=1)
    with open("m1_arb_cert.log", "w") as f:
        f.write("\n".join(LOG) + "\n")
    log("WROTE m1_certificate.json, m1_arb_cert.log")

if __name__ == "__main__":
    main()
