# D-T1 independent cross-check in Sage (Cremona database shipped with Sage, not PARI elldata).
# Run: sage sage_crosscheck.sage > sage_crosscheck.json
# 1. Build the curve list again from Sage's Cremona database: 11 <= N <= 2500,
#    rank <= 1, 3 | torsion order. Compare the label set with curves.tsv (PARI elldata).
# 2. For each curve of curves.tsv: E' = codomain of the 3-isogeny with kernel <T> (Sage,
#    Velu), minimal model, Cremona label; compare with the PARI label.
# 3. Analytic Sha of E and E' by Sage's E.sha().an() (rank 0: exact L-ratio from modular
#    symbols; rank 1: L'(E,1), regulator of Sage's generators). Compare with PARI values.
import json, os, sys, time
t0 = time.time()
LIMIT = int(os.environ.get("DT1_LIMIT", "0"))  # >0: test on the first LIMIT rows plus 2310t4

def nearest(x):
    """Sage returns an exact rational for analytic rank 0 and a real number for rank 1."""
    q = QQ(x) if x in QQ else None
    if q is not None and q.denominator() == 1:
        return int(q), float(0)
    n = int(RR(x).round())
    return n, float(abs(RR(x) - n))
db = CremonaDatabase()
sage_list = []
for N in range(11, 2501):
    for E in db.iter([N]):
        if E.rank() <= 1 and E.torsion_order() % 3 == 0:
            sage_list.append(E.cremona_label())
here = "curves.tsv"
rows = [l.rstrip("\n").split("\t") for l in open(here) if l.strip()]
pari_list = [r[0] for r in rows]
if LIMIT:
    rows = rows[:LIMIT] + [r for r in rows if r[0] == "2310t4"]
out = {"sage_version": str(version()), "cremona_db": str(db), "limit": LIMIT,
       "n_sage_list": int(len(sage_list)), "n_pari_list": int(len(pari_list)),
       "same_label_set": set(sage_list) == set(pari_list),
       "only_in_sage": sorted(set(sage_list) - set(pari_list)),
       "only_in_pari": sorted(set(pari_list) - set(sage_list)),
       "same_order": sage_list == pari_list}
mism = []
per = {}
maxerr = float(0)
for r in rows:
    lab, a, T, shaE, shaP, plabP = r[0], json.loads(r[1]), json.loads(r[2]), int(r[9]), int(r[10]), r[5]
    E = EllipticCurve(a)
    phi = E.isogeny(E(T))
    Ep = phi.codomain().minimal_model()
    slabP = Ep.cremona_label()
    EpL = EllipticCurve(slabP)
    sE, eE = nearest(E.sha().an())
    sP, eP = nearest(EpL.sha().an())
    err = float(max(eE, eP))
    maxerr = max(maxerr, err)
    per[lab] = [str(slabP), sE, sP, err]
    if slabP != plabP or sE != shaE or sP != shaP or err > 1e-6:
        mism.append({"label": lab, "pari": [plabP, shaE, shaP], "sage": [str(slabP), sE, sP, err]})
out["n_compared"] = int(len(rows))
out["max_sha_round_err"] = float(maxerr)
out["mismatches"] = mism
out["per_curve"] = per
out["seconds"] = float(time.time() - t0)
print(json.dumps(out, indent=1, sort_keys=True))
