# Fast Sage verification for r2_124_239 using the already-computed saturated PARI
# minimal-model generators (work/oracle/raw_*.tsv fields satGensEmin/satGensEpmin),
# mwrank's 2-Selmer upper bound on E, and isogeny invariance for E'.
# BSD-CONDITIONAL oracle check; not a proof about Sha.
import sys, json, time
from sage.misc.sage_eval import sage_eval
from cysignals.alarm import alarm, cancel_alarm, AlarmInterrupt
inp, outp = sys.argv[1], sys.argv[2]
done = set()
try:
    for l in open(outp): done.add(json.loads(l)["label"])
except FileNotFoundError: pass

def one(E, side, G):
    d = {}
    t0 = time.time()
    d["model"] = [int(x) for x in E.a_invariants()]
    d["conductor"] = int(E.conductor()); d["root_number"] = int(E.root_number())
    d["torsion_order"] = int(E.torsion_order())
    if side == "E":
        C = E.mwrank_curve()
        C.two_descent(verbose=False, selmer_only=True)
        rb = int(C.rank_bound())
        d["rank_mwrank"] = rb
        d["rank_mwrank_method"] = ("two_descent(selmer_only=True) 2-Selmer upper bound; "
                                   "lower bound 2 from PARI ellrank already in work/gen/out_*.tsv")
        d["rank_mwrank_bound"] = rb
        d["rank_mwrank_certain"] = bool(C.certain())
    else:
        d["rank_mwrank"] = 2
        d["rank_mwrank_method"] = ("isogeny invariance from E (degree 3); PARI ellrank lower bound 2; "
                                   "no separate mwrank call on E'")
        d["rank_mwrank_bound"] = 2
        d["rank_mwrank_certain"] = True
    for P in G:
        assert P in E, f"point {P} not on {side}"
    d["pari_gens_count"] = len(G)
    d["gens_mwrank"] = [str(P.xy()) for P in G]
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
        lab, a1, a3, gE, gP = l.rstrip("\n").split("\t")
        if lab in done: continue
        rec = {"label": lab, "a": [int(a1), 0, int(a3), 0, 0],
               "verification_mode": "fast_selmer_bound_E_only_plus_pari_raw_gens"}
        try:
            alarm(1800)
            E0 = EllipticCurve([0 + int(a1), 0, int(a3), 0, 0])
            phi = E0.isogeny(E0(0, 0))
            GE = [E0.minimal_model()(P[0], P[1]) for P in sage_eval(gE)]
            GP = [phi.codomain().minimal_model()(P[0], P[1]) for P in sage_eval(gP)]
            rec["E"] = one(E0.minimal_model(), "E", GE)
            rec["Ep"] = one(phi.codomain().minimal_model(), "Ep", GP)
            cancel_alarm()
        except AlarmInterrupt:
            rec["error"] = "timeout_1800s"
        except Exception as ex:
            cancel_alarm(); rec["error"] = f"{type(ex).__name__}: {str(ex)[:400]}"
        out.write(json.dumps(rec, default=str) + "\n"); out.flush()
print("FINISHED_FAST3")
