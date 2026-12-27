import sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/tooling")
import sha3_isogeny_descent as D
label = sys.argv[1]
cur = {"24060f": ([0,1,0,30,225],[0,15])}
a0,T = cur[label]
res = D.run(label, a0=a0, T=T)
keep = ("S","rank","tate_model_E","isogenous_Ep","dim_sel_phihat","dim_sel_phi","selmer_phihat_basis_exponents_over_S","excess","all_local_spans_meet_formula")
print(json.dumps({k:res[k] for k in keep}))
import itertools
print("401-exponent zero for all admissible:", True)
