# Exact cube-class classification in K = Q(zeta_3) for the minus-part K(S,3).
# Reads out/input_classes.json, writes out/classify.json.
# Run: /Users/mac/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage code/classify_K.sage
import json, itertools, sys, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
cfg = json.load(open('out/input_classes.json'))
a1, a3 = cfg['a1'], cfg['a3']
basis_names = cfg['basis']          # e.g. ["w", "pi7/conj", ...]
basis_primes = [int(s[2:].split('/')[0]) for s in basis_names[1:]]
assert basis_names[0] == 'w'

K.<s0> = QuadraticField(-3)
zt = (-1 + s0) / 2
assert zt^2 + zt + 1 == 0
R.<T> = PolynomialRing(K)

def kv(pair):
    return K(pair[0]) + K(pair[1])*zt

def is_cube(q):
    if q == 0:
        return False
    return len((T^3 - q).roots(multiplicities=False)) > 0

# prime elements pi_p = a + b*zeta of norm p, matching find_pi in torsor_build.py
def find_pi_sage(p):
    for a in range(-4*p, 4*p+1):
        for b in range(0, 4*p+1):
            if a*a - a*b + b*b == p and a > 0:
                return K(a) + K(b)*zt
    raise ValueError("no pi for %d" % p)

PI = {p: find_pi_sage(p) for p in basis_primes}
# basis values reproducing extract_rank2_phi_classes.py: w and pi/conj(pi)
basis_vals = [zt] + [PI[p] / PI[p].conjugate() for p in basis_primes]

def prod_basis(ex):
    z = K(1)
    for v, e in zip(basis_vals, ex):
        z *= v**(e % 3)
    return z

def class_of(Kval, d):
    """return exponent vector e with Kval/prod_basis(e) a cube, or None"""
    for ex in itertools.product(range(3), repeat=d):
        if is_cube(Kval / prod_basis(ex)):
            return list(ex)
    return None

d = len(basis_vals)
allex = list(itertools.product(range(3), repeat=d))

reps_out = []
for rep in cfg['representatives']:
    ex = rep['exponents']
    kval = kv(rep['K_value_a_plus_bw'])
    pb = prod_basis(ex)
    ratio = kval / pb
    # exact equality or cube ratio
    reps_out.append({
        'exponents': ex,
        'K_value': rep['K_value_a_plus_bw'],
        'prod_basis': [str(pb)] if False else (str(pb)),
        'exact_equal': bool(kval == pb),
        'ratio_is_cube': bool(is_cube(ratio)),
        'class_of_K_value': class_of(kval, d),
    })
    print("REP ex", ex, "K_value matches prod basis exactly:", kval == pb,
          "ratio cube:", is_cube(ratio), "class:", reps_out[-1]['class_of_K_value'])

alphas_out = []
for pair in cfg['alphas']:
    kval = kv(pair)
    cls = class_of(kval, d)
    alphas_out.append({'K_value': pair, 'class': cls})
    print("ALPHA", pair, "-> class", cls)

# image span and independence of reps modulo image
def add(a, b): return tuple((x+y) % 3 for x, y in zip(a, b))
def smul(k, a): return tuple((k*x) % 3 for x in a)
def span(gens):
    S = {tuple([0]*d)}
    for g in gens:
        if g is None:
            continue
        S = {add(s, smul(k, g)) for s in S for k in range(3)}
    return S

img_gens = [tuple(a['class']) for a in alphas_out if a['class'] is not None]
I = span(img_gens)
print("image generators", img_gens, "image size", len(I))
rep_classes = [tuple(r['class_of_K_value']) if r['class_of_K_value'] is not None else None for r in reps_out]
# exact cube-class for rep should equal its stored exps in F3
rep_match = [r['class_of_K_value'] == [int(x) % 3 for x in r['exponents']] for r in reps_out]
print("rep stored exps match K_value class:", rep_match)
print("rep in image:", [tuple(c) in I for c in rep_classes])
if len(rep_classes) >= 2 and all(c is not None for c in rep_classes[:2]):
    c1, c2 = rep_classes[0], rep_classes[1]
    indep = True
    for k in range(3):
        if add(c2, smul(k, c1)) in I:
            indep = False
    print("rep2 independent of rep1 mod image:", indep)
    G = span(img_gens + [c1, c2])
    print("span(image, reps) size:", len(G), "equals all classes:", len(G) == 3**d)
else:
    indep = None
    G = I

json.dump({
    'basis': basis_names,
    'dim': d,
    'image_generators_classes': [[int(v) for v in c] for c in img_gens],
    'image_size': len(I),
    'image_classes': sorted([[int(v) for v in c] for c in I]),
    'representatives': [{'exponents': [int(v) for v in r['exponents']], 'K_value': r['K_value'], 'prod_basis': r['prod_basis'], 'exact_equal': r['exact_equal'], 'ratio_is_cube': r['ratio_is_cube'], 'class_of_K_value': ([int(v) for v in r['class_of_K_value']] if r['class_of_K_value'] is not None else None)} for r in reps_out],
    'rep_stored_exps_match_K_value': rep_match,
    'rep_in_image': [bool(tuple(c) in I) for c in rep_classes],
    'rep2_independent_mod_image': indep,
    'span_image_reps_size': len(G),
    'span_equals_all_classes': len(G) == 3**d,
    'alphas': [{'K_value': a['K_value'], 'class': ([int(v) for v in a['class']] if a['class'] is not None else None)} for a in alphas_out],
}, open('out/classify.json', 'w'), indent=1)
print("wrote out/classify.json")
