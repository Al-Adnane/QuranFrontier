"""General minus-part 3-isogeny torsor builder for E: y^2 + a1*x*y + a3*y = x^3.

K = Q(zeta_3), zeta^2 = -1 - zeta.  A class u = A + B*zeta in the minus part of
K(S,3) with N(u) = n^3 gives the Q-rational plane cubic (coordinates X,s,t):

    G_u = -(a1^3 - 27*a3) X^3 - Tr_{K/Q}(u (s + t*zeta)^3) + 3*a1*n*X*(s^2 - s*t + t^2)

(derived from the Hesse form of the embedding E -> P^2 by L(O+T+2T) and Galois
descent along translation by T=(0,0); see ../sha3_torsor_r2_124_239_2026-12-27/RESULT.md).
This module is pure Python (fractions.Fraction); it does not need Sage.

Monomial order: (X^3, X^2*s, X^2*t, X*s^2, X*s*t, X*t^2, s^3, s^2*t, s*t^2, t^3).
"""
from fractions import Fraction as Fr
import math

ORDER = [(3, 0, 0), (2, 1, 0), (2, 0, 1), (1, 2, 0), (1, 1, 1),
         (1, 0, 2), (0, 3, 0), (0, 2, 1), (0, 1, 2), (0, 0, 3)]


def kmul(p, q):
    """(a + b z)*(c + d z), z^2 = -1 - z."""
    a, b = p
    c, d = q
    return (a * c - b * d, a * d + b * c - b * d)


def kconj(p):
    a, b = p
    return (a - b, -b)


def kpow(p, e):
    r = (Fr(1), Fr(0))
    for _ in range(e % 3):
        r = kmul(r, p)
    return r


def norm(u):
    a, b = u
    return a * a - a * b + b * b


def find_pi(p):
    """prime element a + b*zeta of norm p for p = 1 mod 3 (a > 0, b >= 0)."""
    for a in range(-4 * p, 4 * p + 1):
        for b in range(0, 4 * p + 1):
            if a * a - a * b + b * b == p and a > 0:
                return (Fr(a), Fr(b))
    raise ValueError("no prime element for %s" % p)


def class_rep(ex, primes, PI):
    """u' = zeta^e0 * prod_pi (pi^e * conj(pi)^(3-e)), n = prod p^e (for e != 0).

    In K*/K*^3 this equals prod (pi/conj(pi))^e and zeta^e0; N(u') = n^3 exactly.
    ex = (e0, e_{p1}, ...), primes = [p1, ...] the split primes in the basis.
    """
    u = kpow((Fr(0), Fr(1)), ex[0])
    n = Fr(1)
    for p, e in zip(primes, ex[1:]):
        e = e % 3
        if e:
            pi = PI[p]
            u = kmul(u, kmul(kpow(pi, e), kpow(kconj(pi), 3 - e)))
            n *= p
    assert norm(u) == n ** 3, (norm(u), n ** 3)
    return u, n


def build_cubic(u, n, a1, a3):
    """Return Fraction coefficient dict {(i,j,k): c} for G_u(X,s,t)."""
    A, B = Fr(u[0]), Fr(u[1])
    assert Fr(n) ** 3 == norm((A, B)), ("N(u) must be n^3", norm((A, B)), n)
    c = {}
    c[(3, 0, 0)] = -(Fr(a1) ** 3 - 27 * Fr(a3))
    c[(1, 2, 0)] = 3 * Fr(a1) * Fr(n)
    c[(1, 1, 1)] = -3 * Fr(a1) * Fr(n)
    c[(1, 0, 2)] = 3 * Fr(a1) * Fr(n)
    c[(0, 3, 0)] = B - 2 * A
    c[(0, 2, 1)] = 3 * (A + B)
    c[(0, 1, 2)] = 3 * (A - 2 * B)
    c[(0, 0, 3)] = B - 2 * A
    return {k: v for k, v in c.items() if v != 0}


def build_cubic_from_ex(ex, primes, PI, a1, a3):
    u, n = class_rep(ex, primes, PI)
    return build_cubic(u, n, a1, a3), u, n


def prim_int(F):
    """Clear denominators and divide the content; returns integer dict and scale (d/g)."""
    dens = [Fr(c).denominator for c in F.values()]
    d = 1
    for x in dens:
        d = d * x // math.gcd(d, x)
    G = {k: int(Fr(c) * d) for k, c in F.items()}
    g = 0
    for v in G.values():
        g = math.gcd(g, abs(v))
    if g == 0:
        g = 1
    return {k: v // g for k, v in G.items()}, Fr(d, g)


def factor(n):
    n = abs(int(n))
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def exact_rational_root(num, den=1, power=2):
    """Return rational r with r**power == num/den, or None (num/den >= 0)."""
    f = Fr(num, den)
    n, d = f.numerator, f.denominator
    if n < 0:
        return None
    if power == 2:
        a, b = math.isqrt(n), math.isqrt(d)
        return Fr(a, b) if a * a == n and b * b == d else None
    if power == 3:
        def icbrt(m):
            lo, hi = 0, 1
            while hi ** 3 <= m:
                hi *= 2
            while lo < hi:
                mid = (lo + hi) // 2
                if mid ** 3 < m:
                    lo = mid + 1
                else:
                    hi = mid
            return lo if lo ** 3 == m else None
        a, b = icbrt(n), icbrt(d)
        return Fr(a, b) if a is not None and b is not None else None
    return None


def coeffs_as_list(F):
    return [int(F.get(e, 0)) for e in ORDER]


def coeffs_dict(F):
    return {e: int(F[e]) for e in ORDER if F.get(e, 0) != 0}


def cubic_c4_c6(F, c4E, c6E):
    """Check c4/c4E = mu^4 and c6/c6E = mu^6 for a rational mu."""
    from cubic_invariants import c4c6, disc
    c4, c6 = c4c6({k: Fr(v) for k, v in F.items()})
    D = disc({k: Fr(v) for k, v in F.items()})
    r4 = Fr(c4) / Fr(c4E)
    r6 = Fr(c6) / Fr(c6E)
    m6_over_m4 = r6 / r4  # = mu^2
    mu2 = exact_rational_root(m6_over_m4.numerator, m6_over_m4.denominator, 2)
    ok = mu2 is not None and mu2 ** 4 == r4 and mu2 ** 6 == r6
    mu = mu2 if ok else None
    if D.denominator != 1:
        raise ValueError("discriminant not an integer: %s" % D)
    return {"c4": str(c4), "c6": str(c6), "disc": str(D),
            "ratio_c4": str(r4), "ratio_c6": str(r6),
            "mu": str(mu) if mu is not None else None,
            "jacobian_is_E_over_Q": bool(ok),
            "disc_factor": {str(p): e for p, e in factor(int(D)).items()}}
