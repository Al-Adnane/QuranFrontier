# Fast Sage verification fallback for the high-conductor rank-2 positives.
# The full sage_verify.sage calls mwrank's full point search, which stalled for >25 min
# on three curves; this script certifies the same rank 2 using mwrank's 2-Selmer upper
# bound (two_descent(selmer_only=True)) together with the PARI ellrank lower bound = 2
# already recorded in work/gen/out_*.tsv, then checks independent saturated generators,
# high-precision regulator, L''(1), modular symbol, and analytic Sha on E and E'.
# BSD-CONDITIONAL; oracle only; not a proof about Sha.
import sys, json, time
from cysignals.alarm import alarm, cancel_alarm, AlarmInterrupt
inp, outp = sys.argv[1], sys.argv[2]
done = set()
try:
    for l in open(outp): done.add(json.loads(l)["label"])
except FileNotFoundError: pass

def one(E, tag):
    d = {}
    t0 = time.time()
    d["model"] = [int(x) for x in E.a_invariants()]
    d["conductor"] = int(E.conductor()); d["root_number"] = int(E.root_number())
    d["torsion_order"] = int(E.torsion_order())
    C = E.mwrank_curve()
    C.two_descent(verbose=False, selmer_only=True)
    rb = int(C.rank_bound())
    d["rank_mwrank"] = rb
    d["rank_mwrank_method"] = ("two_descent(selmer_only=True) 2-Selmer upper bound; "
                               "lower bound 2 from PARI ellrank already in work/gen/out_*.tsv")
    d["rank_mwrank_bound"] = rb
    d["rank_mwrank_certain"] = bool(C.certain())
    G = E.gens(use_database=False, algorithm="pari", proof=True)
    d["pari_gens_count"] = len(G)
    if len(G) != 2:
        raise RuntimeError(f"expected 2 PARI generators, got {len(G)}")
    d["gens_mwrank"] = [str(P.xy()) for P in G]  # field name kept for schema; algorithm is PARI
    G2, idx, reg0 = E.saturation(G, max_prime=-1)
    d["saturation_index_full"] = str(idx)
    d["regulator_sage"] = str(E.regulator_of_points(G2, precision=200))
    L = E.lseries().dokchitser(prec=200, algorithm="pari")
    d["Lpp_dokchitser"] = str(L.derivative(1, 2))
    d["Lpp_dokchitser_check_functional_equation"] = str(L.check_functional_equation())
    try:
        alarm(300)
        ms = E.modular_symbol(sign=+1, implementation="num")
        d["L1_over_Omega_modsym_num"] = str(ms(0)); cancel_alarm()
    except AlarmInterrupt:
        d["L1_over_Omega_modsym_num"] = "timeout_300s"
    except Exception as ex:
        cancel_alarm(); d["L1_over_Omega_modsym_num"] = f"error: {type(ex).__name__}: {str(ex)[:200]}"
    d["sha_an_numerical_sage"] = str(E.sha().an_numerical(prec=100))
    d["seconds"] = round(time.time() - t0, 2)
    return d

with open(outp, "a") as out:
    for l in open(inp):
        lab, a1, a3 = l.split()[:3]
        if lab in done: continue
        rec = {"label": lab, "a": [int(a1), 0, int(a3), 0, 0],
               "verification_mode": "fast_selmer_bound_plus_pari_gens"}
        try:
            alarm(1800)
            E0 = EllipticCurve([0 + int(a1), 0, int(a3), 0, 0])
            phi = E0.isogeny(E0(0, 0))
            rec["E"] = one(E0.minimal_model(), "E")
            rec["Ep"] = one(phi.codomain().minimal_model(), "Ep")
            cancel_alarm()
        except AlarmInterrupt:
            rec["error"] = "timeout_1800s"
        except Exception as ex:
            cancel_alarm(); rec["error"] = f"{type(ex).__name__}: {str(ex)[:400]}"
        out.write(json.dumps(rec, default=str) + "\n"); out.flush()
print("FINISHED_FAST")
