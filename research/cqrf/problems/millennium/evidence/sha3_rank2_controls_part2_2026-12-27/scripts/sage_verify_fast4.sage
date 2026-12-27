# Fast Sage verification for r2_124_239 without mwrank's stalled 2-descent.
# Rank is certified by PARI ellrank lower=upper=2 (generation certificate and Sage's
# algorithm='pari' call), with saturated minimal-model generators from the oracle raw row.
# All other checks (Sage saturation/regulator, L''(1), modular symbol, analytic Sha) run.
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
    rp = int(E.rank(algorithm="pari", proof=True))
    d["rank_pari"] = rp
    d["rank_mwrank"] = None
    d["rank_mwrank_method"] = ("mwrank 2-descent did not finish (selmer_only stalled >6 min); "
                               "rank 2 certified by PARI ellrank lower=upper=2 and Sage algorithm='pari'")
    d["rank_mwrank_bound"] = None
    d["rank_mwrank_certain"] = False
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
               "verification_mode": "pari_rank_plus_sage_other_checks_mwrank_stalled"}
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
print("FINISHED_FAST4")
