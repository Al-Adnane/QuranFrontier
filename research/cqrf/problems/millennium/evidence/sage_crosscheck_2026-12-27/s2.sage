import json
out = {"sage_version": version()}
desc = {"1862a1_E5": ([-7,0,7,0,0],(0,0)), "201042o1": ([1,-1,0,-3516,81116],(37,7)), "308691b1": ([0,0,1,306,2135],(3,55))}
for lab,(a,T) in desc.items():
    E = EllipticCurve(a); P = E(T); phi = E.isogeny(P); Ep = phi.codomain()
    bad = sorted(set(E.conductor().prime_factors()) | {3})
    rec = {"conductor": int(E.conductor()), "order_T": int(P.order()),
           "Ep_conductor": int(Ep.conductor()),
           "tamagawa_E": {int(p): int(E.tamagawa_number(p)) for p in bad},
           "tamagawa_Ep": {int(p): int(Ep.tamagawa_number(p)) for p in bad},
           "rank_E_mwrank": int(E.minimal_model().rank(only_use_mwrank=True)),
           "rank_Ep_mwrank": int(Ep.minimal_model().rank(only_use_mwrank=True)),
           "sha_an": str(E.minimal_model().sha().an(use_database=False)) }
    out[lab] = rec; print(lab, rec, flush=True)
m1 = {"E1":[0,0,0,-16,1],"E2":[0,0,0,-13,4],"E3":[0,0,0,14,1],"E4":[0,0,0,19,16]}
gens = {"E1":[(-4,1),(-2,5),(0,1)],"E2":[(-3,4),(-1,4),(0,2)],"E3":[(0,1),(1,4),(4,11)],"E4":[(1,6),(3,10),(28,150)]}
for k,a in m1.items():
    E = EllipticCurve(a); pts = [E(p) for p in gens[k]]
    sat, index, reg = E.saturation(pts, max_prime=-1)
    out[k] = {"mwrank_full_saturation_index": int(index), "regulator": str(reg), "rank_mwrank": int(E.rank(only_use_mwrank=True))}
    print(k, out[k], flush=True)
json.dump(out, open("sage_crosscheck.json","w"), indent=1)
