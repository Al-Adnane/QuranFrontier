# Independent check of the p = 3 inputs of Schaefer's formula, Sage 10.9.
# For each curve: phi : E -> E/<T> with E the (minimal) Cremona model, composed with the
# isomorphism onto a minimal model of the codomain, so the scaling factor is phi'(0) on
# Neron differentials. Predicted dim alpha(E(Q_3)) = v3(c3(E)/c3(E')) + 1 - v3(phi'(0)_N).
import json, sys
EV = sys.argv[1]
res = {}
for line in open(EV + "/family_list.tsv"):
    lab, a, T = line.split("\t")[:3]
    a = json.loads(a); T = json.loads(T)
    E = EllipticCurve(a)
    assert E.is_minimal()
    phi = E.isogeny(E(T))
    C = phi.codomain()
    iso = C.isomorphism_to(C.minimal_model())
    psi = iso * phi
    s = QQ(psi.scaling_factor())
    Ep = C.minimal_model()
    c3E, c3P = E.tamagawa_number(3), Ep.tamagawa_number(3)
    pred = QQ(c3E / c3P).valuation(3) + 1 - s.valuation(3)
    res[lab] = {"phi0_neron": str(s), "v3_phi0": int(s.valuation(3)), "c3E": int(c3E), "c3Ep": int(c3P),
                "kodE": str(E.kodaira_symbol(3)), "kodEp": str(Ep.kodaira_symbol(3)), "pred_dim": int(pred)}
json.dump(res, open(EV + "/p3_check/sage_p3.json", "w"), sort_keys=True)
print("DONE", len(res))
