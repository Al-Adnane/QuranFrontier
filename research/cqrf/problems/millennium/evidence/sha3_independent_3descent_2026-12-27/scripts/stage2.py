"""Stage 2: dim Sel^phi(E) for E: y^2 + a1 x y + a3 y = x^3 (phi: E -> E' = E/<(0,0)>), independent of PARI.

Method: Cohen-Pazuki Theorem 4.1 for the isogenous curve E^ (D^ = -3, a^ = 3 a1, b^ = 12 (27 a3 - a1^3)), see SOURCES.md S7-S9.
Classes of G3 in K*/K*^3, K = Q(sqrt -3) (class number 1): u = v^2 tau(v) with v = zeta3^j * prod w_i, w_i in {1, pi_i, conj pi_i}
over split primes p_i | 2 b^ (or a wider set for the completeness test). Each class gives a plane cubic over Q; it is accepted iff soluble over
Q_p for every p in a finite set B2 (certified local test, same method as indep3.py: Hensel witness / dying residue-disc tree / UNDECIDED).
Imports: standard library, numpy (through indep3), and the frozen Stage-1 helpers (factor, roots_mod_p, vp).
"""
import sys, itertools, json, math
from fractions import Fraction as Fr
from collections import deque
sys.path.insert(0, "scripts")
import indep3 as I

D_HAT = -3
import os
PMAX_CHILD2 = int(os.environ.get('S2_PMAX_CHILD', 4000))   # v2: was indep3.PMAX_CHILD = 500 (only affects classes that were UNDECIDED)
INF = I.INF

# ---------------- generic homogeneous cubic as dict {(i,j,k): c}
def Fm(mon, X, Y, Z):
    return sum(c * X**i * Y**j * Z**k for (i, j, k), c in mon.items())

def gradm(mon, X, Y, Z):
    gX = sum(c*i * X**(i-1) * Y**j * Z**k for (i, j, k), c in mon.items() if i)
    gY = sum(c*j * X**i * Y**(j-1) * Z**k for (i, j, k), c in mon.items() if j)
    gZ = sum(c*k * X**i * Y**j * Z**(k-1) for (i, j, k), c in mon.items() if k)
    return gX, gY, gZ

def certify(p, mon, chart, a, b):
    X, Y, Z = I.embed(chart, a, b)
    Fv = Fm(mon, X, Y, Z)
    g1, g2 = I.free_grad(chart, gradm(mon, X, Y, Z))
    vg = min(I.vp(g1, p), I.vp(g2, p))
    if vg >= INF: return False
    return I.vp(Fv, p) > 2*vg

def fibre(mon, chart, t):
    co = [0, 0, 0, 0]
    for (i, j, k), c in mon.items():
        if chart == "Z": co[j] += c * t**i          # x = t, variable y
        elif chart == "Y": co[k] += c * t**i        # x = t, variable z
        else: co[k] += c * t**j                     # y = t, variable z
    return co

def find_smooth(p, mon, mutate=None):
    for chart in ("Z", "Y", "X"):
        for t in range(min(p, I.XMAX)):
            for r in I.roots_mod_p(fibre(mon, chart, t), p):
                if mutate == "nohensel" or certify(p, mon, chart, t, r):
                    return (chart, t, r)
    return None

def exhaustive(p, mon):
    q = deque()
    for chart in ("Z", "Y", "X"):
        for t in range(p):
            for r in I.roots_mod_p(fibre(mon, chart, t), p, full=True):
                q.append((chart, t, r, 1))
    n0 = len(q); nodes = 0; maxk = 1
    while q:
        chart, a, b, k = q.popleft(); nodes += 1
        if nodes > I.NODE_CAP: return ("undecided", "node cap")
        if certify(p, mon, chart, a, b): return ("soluble", (chart, a, b, k))
        if k >= I.DEPTH_CAP: return ("undecided", "depth cap")
        X, Y, Z = I.embed(chart, a, b)
        if Fm(mon, X, Y, Z) % p**(k+1) != 0: continue
        if p > PMAX_CHILD2: return ("undecided", f"singular disc needs expansion at p={p}")
        pk = p**k; maxk = max(maxk, k+1)
        for i in range(p):
            for j in range(p):
                q.append((chart, a + pk*i, b + pk*j, k+1))
    return ("insoluble", {"level1_points": n0, "nodes": nodes, "max_level": maxk})

def local_test(p, mon, mutate=None):
    s = find_smooth(p, mon, mutate)
    if s is not None: return ("soluble", s)
    if p <= I.PMAX_TREE: return exhaustive(p, mon)
    return ("undecided", f"p={p} > {I.PMAX_TREE}")

# ---------------- arithmetic in K = Q(sqrt -3): (r, s) = r + s sqrt(-3), Fractions
def kmul(x, y): return (x[0]*y[0] - 3*x[1]*y[1], x[0]*y[1] + x[1]*y[0])
def kconj(x): return (x[0], -x[1])
ZETA = (Fr(-1, 2), Fr(1, 2))     # zeta3 = (-1 + sqrt -3)/2

def prime_above(p):
    """pi = a + b*zeta3 with a^2 - ab + b^2 = p, p = 1 mod 3; returns (v1, v2) with pi = v1 + v2 sqrt(-3)."""
    b = 0
    while True:
        b += 1
        # a^2 - a b + b^2 = p  ->  a = (b +- sqrt(4p - 3 b^2))/2
        disc = 4*p - 3*b*b
        if disc < 0: raise ValueError(("no prime element", p))
        r = math.isqrt(disc)
        if r*r == disc and (b + r) % 2 == 0:
            a = (b + r)//2
            return (Fr(a) - Fr(b, 2), Fr(b, 2))

def cubic_from_v(a_h, b_h, v):
    v1, v2 = v
    N = v1*v1 + 3*v2*v2
    co = {(3, 0, 0): 2*v2, (0, 3, 0): 2*D_HAT*v1, (0, 0, 3): 2*b_h/N,
          (2, 1, 0): 6*v1, (1, 2, 0): 6*v2*D_HAT, (2, 0, 1): 2*a_h, (0, 2, 1): -2*a_h*D_HAT}
    co = {k: Fr(c) for k, c in co.items() if c != 0}
    den = 1
    for c in co.values(): den = den*c.denominator//math.gcd(den, c.denominator)
    ints = {k: int(c*den) for k, c in co.items()}
    g = 0
    for c in ints.values(): g = math.gcd(g, c)
    return {k: c//g for k, c in ints.items()}

def selmer2(a1, a3, widen=False, mutate=None):
    a_h = 3*a1; b_h = 12*(27*a3 - a1**3)
    assert b_h != 0
    base = I.factor(2*b_h)
    primes = set(base)
    if widen: primes |= I.factor(6*a3) | I.factor(b_h)
    split = sorted(p for p in primes if p % 3 == 1)
    B2 = set(I.factor(6*a3*(27*a3 - a1**3))) | set(split) | {2, 3}
    if mutate == "skip3": B2.discard(3)
    if mutate == "dropsplit" and split: B2.discard(split[-1])
    if mutate == "dropbig":
        cand = sorted(x for x in B2 if x > 3)
        if cand: B2.discard(cand[-1])
    pis = {p: prime_above(p) for p in split}
    acc, und = [], []
    nrej = 0
    jrange = (0,) if mutate == "nounit" else (0, 1, 2)
    for j in jrange:
        for xs in itertools.product(range(3), repeat=len(split)):
            v = (Fr(1), Fr(0))
            for _ in range(j): v = kmul(v, ZETA)
            for p, x in zip(split, xs):
                if x == 1: v = kmul(v, pis[p])
                elif x == 2: v = kmul(v, kconj(pis[p]))
            mon = cubic_from_v(a_h, b_h, v)
            status = "ok"
            for p in sorted(B2):
                r = local_test(p, mon, mutate)
                if r[0] == "insoluble": status = "insoluble"; break
                if r[0] == "undecided": status = "undecided"
            e = (j,) + xs
            if status == "ok": acc.append(e)
            elif status == "undecided": und.append(e)
            else: nrej += 1
    return {"split": split, "B2": sorted(B2), "accepted": acc, "undecided": und, "n_rejected": nrej}

def closure_ok(acc):
    s = set(acc)
    if not s: return False
    z = tuple(0 for _ in next(iter(s)))
    if z not in s: return False
    return all(tuple((i+j) % 3 for i, j in zip(x, y)) in s for x in s for y in s)

def result2(a1, a3, widen=False, mutate=None):
    r = selmer2(a1, a3, widen, mutate)
    n = len(r["accepted"]); u = len(r["undecided"])
    dim = I.log3(n) if u == 0 else None
    return {"a1": a1, "a3": a3, "split": r["split"], "B2": r["B2"], "n_accepted": n, "n_undecided": u,
            "complete": u == 0, "closed": closure_ok(r["accepted"]), "dim": dim, "dim_lower": I.log3(n),
            "accepted": r["accepted"]}

if __name__ == "__main__":
    o = result2(int(sys.argv[1]), int(sys.argv[2]))
    print(json.dumps({k: o[k] for k in ("split", "dim", "complete", "closed", "n_undecided")}))
