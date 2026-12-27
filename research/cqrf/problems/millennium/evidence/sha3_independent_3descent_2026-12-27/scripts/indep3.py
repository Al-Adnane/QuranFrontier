"""Independent Stage-1 3-isogeny descent: dim Sel^phihat(E') for E: y^2 + a1 x y + a3 y = x^3.

Method (Cohen-Pazuki Theorem 3.1, adapted to Tate form, see SOURCES.md S2, S3):
  classes u = u1^2 u2 (positive, cubefree, u1 u2 | 8 a3) are accepted iff the cubic
  u1 X^3 + u2 Y^3 + (8 a3/(u1 u2)) Z^3 - 2 a1 XYZ = 0  has a point over Q_p for every prime p
  in a finite set B of primes (bad primes of the cubic, 2, 3, primes of 2 a3) and over R.
Local solubility is certified, not sampled:
  soluble   : a point (chart, a, b) with v(F) > 2 v(grad F) (Hensel), checked by certify();
  insoluble : exhaustive tree of residue discs that dies, p <= PMAX_TREE.
  otherwise : UNDECIDED.
Imports: standard library and numpy only. No PARI, Sage, sympy, no project script.
"""
import sys, json, math, random, itertools
from collections import deque
import numpy as np

INF = 10**9
PMAX_TREE = 200000   # v3: level-1 exhaustive enumeration via root finding (was 20000)
PMAX_CHILD = 500    # expansion of singular residue discs (p^2 children)
NODE_CAP = 400000
DEPTH_CAP = 40
XMAX = 60

# ------------------------------------------------------------------ number theory
def vp(n, p):
    if n == 0:
        return INF
    n = abs(n); v = 0
    while n % p == 0:
        n //= p; v += 1
    return v

def is_prime(n):
    if n < 2: return False
    for q in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % q == 0: return n == q
    d = n-1; s = 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x = pow(a, d, n)
        if x in (1, n-1): continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1: break
        else:
            return False
    return True

def _rho(n):
    if n % 2 == 0: return 2
    while True:
        c = random.randrange(1, n); y = random.randrange(0, n); m = 128; g = r = q = 1
        while g == 1:
            x = y
            for _ in range(r): y = (y*y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r-k)):
                    y = (y*y + c) % n; q = q*abs(x-y) % n
                g = math.gcd(q, n); k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys*ys + c) % n; g = math.gcd(abs(x-ys), n)
        if g != n: return g

def factor(n):
    """set of prime divisors of |n|."""
    n = abs(n); out = set()
    if n < 2: return out
    for q in range(2, 10000):
        if q*q > n: break
        if n % q == 0:
            out.add(q)
            while n % q == 0: n //= q
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if m == 1: continue
        if is_prime(m): out.add(m); continue
        d = _rho(m); stack += [d, m//d]
    return out

# ------------------------------------------------------------------ polynomials mod p (low -> high)
def ptrim(f):
    while f and f[-1] == 0: f.pop()
    return f

def pmod(a, b, p):
    a = a[:]; db = len(b)-1; inv = pow(b[-1], -1, p)
    while len(a)-1 >= db and a:
        c = a[-1]*inv % p; s = len(a)-1-db
        for i in range(db+1): a[s+i] = (a[s+i] - c*b[i]) % p
        ptrim(a)
    return a

def pmul(a, b, p):
    if not a or not b: return []
    r = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): r[i+j] = (r[i+j] + x*y) % p
    return ptrim(r)

def ppow(base, e, m, p):
    result = [1]; b = pmod(base, m, p)
    while e:
        if e & 1: result = pmod(pmul(result, b, p), m, p)
        b = pmod(pmul(b, b, p), m, p); e >>= 1
    return result

def psub(a, b, p):
    n = max(len(a), len(b)); r = [0]*n
    for i in range(n):
        r[i] = ((a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0)) % p
    return ptrim(r)

def pgcd(a, b, p):
    a = ptrim(a[:]); b = ptrim(b[:])
    while b:
        a, b = b, pmod(a, b, p)
    if a:
        inv = pow(a[-1], -1, p); a = [x*inv % p for x in a]
    return a

def pdiv(a, b, p):
    a = a[:]; db = len(b)-1; inv = pow(b[-1], -1, p); q = [0]*max(1, len(a)-db)
    while len(a)-1 >= db and a:
        c = a[-1]*inv % p; s = len(a)-1-db; q[s] = c
        for i in range(db+1): a[s+i] = (a[s+i] - c*b[i]) % p
        ptrim(a)
    return ptrim(q)

def roots_mod_p(f, p, full=False):
    """all roots in F_p of polynomial f (low->high coefficients, any integers); returns list; zero polynomial -> first 3 residues."""
    f = ptrim([x % p for x in f])
    if not f: return list(range(p)) if full else list(range(min(p, 3)))
    if len(f) == 1: return []
    if p <= 61:
        return [y for y in range(p) if sum(c*pow(y, i, p) for i, c in enumerate(f)) % p == 0]
    g = pgcd(f, psub(ppow([0, 1], p, f, p), [0, 1], p), p)   # product of (y - r) over roots r
    out = []
    def split(h):
        if len(h)-1 == 0: return
        if len(h)-1 == 1:
            out.append((-h[0]) * pow(h[1], -1, p) % p); return
        while True:
            a = random.randrange(p)
            k = pgcd(h, psub(ppow([a, 1], (p-1)//2, h, p), [1], p), p)
            if 0 < len(k)-1 < len(h)-1:
                split(k); split(pdiv(h, k, p)); return
    split(g)
    return sorted(set(out))

# ------------------------------------------------------------------ the cubic
def Fval(c, X, Y, Z):
    c1, c2, c3, cc = c
    return c1*X**3 + c2*Y**3 + c3*Z**3 - cc*X*Y*Z

def grad(c, X, Y, Z):
    c1, c2, c3, cc = c
    return (3*c1*X*X - cc*Y*Z, 3*c2*Y*Y - cc*X*Z, 3*c3*Z*Z - cc*X*Y)

def embed(chart, a, b):
    return {"Z": (a, b, 1), "Y": (a, 1, b), "X": (1, a, b)}[chart]

def free_grad(chart, g):
    gX, gY, gZ = g
    return {"Z": (gX, gY), "Y": (gX, gZ), "X": (gY, gZ)}[chart]

def certify(p, c, chart, a, b):
    """Hensel certificate: v_p(F(P)) > 2 min v_p(partial derivatives in the chart variables)."""
    X, Y, Z = embed(chart, a, b)
    Fv = Fval(c, X, Y, Z)
    g1, g2 = free_grad(chart, grad(c, X, Y, Z))
    vg = min(vp(g1, p), vp(g2, p))
    if vg >= INF: return False
    return vp(Fv, p) > 2*vg

def cubic_poly(chart, c, t):
    """coefficients (low->high) in the second free variable when the first is fixed to t."""
    c1, c2, c3, cc = c
    if chart == "Z":   # (x=t, y): c2 y^3 - cc t y + (c1 t^3 + c3)
        return [c1*t**3 + c3, -cc*t, 0, c2]
    if chart == "Y":   # (x=t, z): c3 z^3 - cc t z + (c1 t^3 + c2)
        return [c1*t**3 + c2, -cc*t, 0, c3]
    return [c1 + c2*t**3, -cc*t, 0, c3]  # chart X: (y=t, z): c3 z^3 - cc t z + (c1 + c2 t^3)

def find_smooth(p, c, mutate=None):
    for chart in ("Z", "Y", "X"):
        for t in range(min(p, XMAX)):
            f = cubic_poly(chart, c, t)
            for r in roots_mod_p(f, p):
                if mutate == "nohensel" or certify(p, c, chart, t, r):
                    return (chart, t, r)
    return None

def exhaustive(p, c):
    """Tree of residue discs; returns ('soluble', cert) / ('insoluble', stats) / ('undecided', why).
    Level 1 is enumerated exactly with polynomial root finding over all fibres of the three charts."""
    q = deque()
    for chart in ("Z", "Y", "X"):
        for t in range(p):
            for r in roots_mod_p(cubic_poly(chart, c, t), p, full=True):
                q.append((chart, t, r, 1))
    n0 = len(q); nodes = 0; maxk = 1
    while q:
        chart, a, b, k = q.popleft()
        nodes += 1
        if nodes > NODE_CAP: return ("undecided", f"node cap {NODE_CAP}")
        if certify(p, c, chart, a, b):
            return ("soluble", (chart, a, b, k))
        if k >= DEPTH_CAP: return ("undecided", "depth cap")
        X, Y, Z = embed(chart, a, b)
        Fv = Fval(c, X, Y, Z)
        if Fv % p**(k+1) != 0: continue          # whole disc dies (gradient = 0 mod p here)
        if p > PMAX_CHILD: return ("undecided", f"singular disc needs expansion at p={p} > {PMAX_CHILD}")
        pk = p**k; maxk = max(maxk, k+1)
        for i in range(p):
            for j in range(p):
                q.append((chart, a + pk*i, b + pk*j, k+1))
    return ("insoluble", {"level1_points": n0, "nodes": nodes, "max_level": maxk})

def local_test(p, c, mutate=None):
    s = find_smooth(p, c, mutate)
    if s is not None:
        return ("soluble", s)
    if p <= PMAX_TREE:
        return exhaustive(p, c)
    return ("undecided", f"p={p} > {PMAX_TREE}: no smooth point found in {XMAX} fibres per chart")

def local_key(p, u):
    e = vp(u, p); w = u // p**e
    if p == 2: return (e,)
    if p == 3: return (e, min(w % 9, 9 - w % 9))
    if p % 3 == 1: return (e, pow(w, (p-1)//3, p))
    return (e,)

# ------------------------------------------------------------------ Selmer group
def classes_data(a1, a3, mutate=None):
    cc = 2*a1
    if mutate == "signc": cc = -cc
    S0 = sorted(factor(2*a3))
    Bset = set(S0) | factor(6*a3*(a1**3 - 27*a3)) | {2, 3}
    if mutate == "skip3": Bset.discard(3)
    if mutate == "dropbig":
        cand = sorted(x for x in Bset if x > 3)
        if cand: Bset.discard(cand[-1])
    return cc, S0, sorted(Bset)

def selmer(a1, a3, cache=True, mutate=None):
    if a3 == 0: raise ValueError("a3 = 0")
    cc, S0, Bs = classes_data(a1, a3, mutate)
    memo = {}
    acc, und, rej = [], [], []
    certs = {}
    for e in itertools.product(range(3), repeat=len(S0)):
        u1 = u2 = u = 1
        for p, ep in zip(S0, e):
            if ep == 1: u2 *= p; u *= p
            elif ep == 2: u1 *= p; u *= p*p
        c = (u1, u2, (8*a3)//(u1*u2), cc)
        assert (8*a3) % (u1*u2) == 0
        status = "ok"; detail = {}
        for p in Bs:
            kk = (p, local_key(p, u)) if cache else (p, u)
            if kk not in memo:
                memo[kk] = local_test(p, c, mutate)
            r = memo[kk]
            detail[p] = r[0]
            if r[0] == "insoluble": status = "insoluble"; break
            if r[0] == "undecided": status = "undecided"
        (acc if status == "ok" else und if status == "undecided" else rej).append(e)
        if status == "ok":
            certs[e] = {p: memo[(p, local_key(p, u)) if cache else (p, u)] for p in Bs}
    return {"a1": a1, "a3": a3, "S0": S0, "B": Bs, "accepted": acc, "undecided": und,
            "n_rejected": len(rej), "certs": certs}

def log3(n):
    k = 0
    while n % 3 == 0 and n > 1: n //= 3; k += 1
    return k if n == 1 else None

def closure_ok(accepted):
    s = set(accepted)
    if not s: return False
    z = tuple(0 for _ in next(iter(s)))
    if z not in s: return False
    for x in s:
        for y in s:
            if tuple((i+j) % 3 for i, j in zip(x, y)) not in s: return False
    return True

def result(a1, a3, cache=True, mutate=None):
    r = selmer(a1, a3, cache, mutate)
    n_acc, n_und = len(r["accepted"]), len(r["undecided"])
    out = {"a1": a1, "a3": a3, "S0": r["S0"], "n_accepted": n_acc, "n_undecided": n_und,
           "complete": n_und == 0, "closed": closure_ok(r["accepted"]),
           "dim": log3(n_acc) if n_und == 0 else None,
           "dim_lower": log3(n_acc), "accepted": r["accepted"], "undecided": r["undecided"]}
    return out, r

def point_class(a1, a3, S0, x, y):
    """class of y (modulo cubes) as exponent vector over S0; None if y has a cube-violating prime outside S0."""
    from fractions import Fraction
    y = Fraction(y)
    if y == 0: return None
    primes = set(factor(y.numerator)) | set(factor(y.denominator))
    v = {}
    for p in primes:
        e = vp(y.numerator, p) - vp(y.denominator, p)
        v[p] = e % 3
    bad = [p for p in v if p not in S0 and v[p] != 0]
    if bad: return ("outside", bad)
    return tuple(v.get(p, 0) for p in S0)

def torsion_class(a3, S0):
    return tuple((-vp(a3, p)) % 3 for p in S0)

if __name__ == "__main__":
    a1, a3 = int(sys.argv[1]), int(sys.argv[2])
    o, _ = result(a1, a3)
    print(json.dumps({k: o[k] for k in ("S0", "dim", "complete", "closed", "n_undecided")}))
