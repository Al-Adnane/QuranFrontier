# Step A4 (spec 3.2 and 3.3, second implementation) for the oracle positives and any curve
# named on the command line: mwrank rank (proof=True), mwrank generators (saturated) and
# regulator, Sage Dokchitser-interface L''(1), exact
# modular symbol L(E,1)/Omega+, Sage an_numerical.
# NOTE: in Sage 10.9 E.lseries().dokchitser() offers only algorithm "pari" (PARI lfun via cypari2)
# or "magma" (not installed), so the Sage L''(1) is a second call path into the same PARI
# L-function code, not an independent implementation. Reported as such. Done for E and for E' = E/<(0,0)>.
# BSD-CONDITIONAL: Sha_an is the BSD prediction for #Sha, not a proof about Sha.
# Usage: sage sage_verify.sage IN.tsv OUT.jsonl   (IN: label a1 a3 per line)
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
    d["rank_mwrank"] = int(E.rank(use_database=False, only_use_mwrank=True, algorithm="mwrank_lib", proof=True))
    G = E.gens(proof=True, algorithm="mwrank_lib")
    d["gens_mwrank"] = [str(P.xy()) for P in G]
    G2, idx, reg = E.saturation(G, max_prime=-1)   # full saturation, index bound computed by eclib
    d["saturation_index_full"] = str(idx)
    d["regulator_sage"] = str(E.regulator(proof=True, precision=200))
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
        rec = {"label": lab, "a": [int(a1), 0, int(a3), 0, 0]}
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
print("FINISHED")
