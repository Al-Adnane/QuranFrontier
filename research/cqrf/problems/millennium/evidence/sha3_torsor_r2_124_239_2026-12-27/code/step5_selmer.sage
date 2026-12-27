load('code/step4_classes.sage')
import time
def cubic_for(u,n):
    F=build_cubic_min(u,n); return prim_int(F)
def to_int_dict(F): return {tuple(m.exponents()[0]):int(c) for c,m in zip(F.coefficients(),F.monomials())}
results={}
t0=time.time()
for ex in allex:
    u,n=class_rep(ex)
    Fp=cubic_for(u,n); Fd=to_int_dict(Fp)
    D=disc({k:Fr(v) for k,v in Fd.items()}); assert D.denominator==1
    D=int(D)
    primes=sorted(set([2,3,7,13,19,157,239])|set(p for p,_ in factor(abs(D))))
    res={}
    for p in primes:
        r=search(Fd,p); res[p]=r["status"]
    results[ex]={"F":{str(k):v for k,v in Fd.items()},"disc":D,"disc_factor":str(factor(abs(D))),"primes_tested":primes,"local":{str(p):s for p,s in res.items()}}
    bad=[p for p,s in res.items() if s!="soluble"]
    results[ex]["failing"]=bad
print("time",time.time()-t0)
sel=[ex for ex in allex if not results[ex]["failing"]]
print("classes everywhere locally soluble (tested primes):",len(sel))
from collections import Counter
print("failure patterns:",Counter(tuple(results[ex]["failing"]) for ex in allex))
json.dump({",".join(map(str,k)):v for k,v in results.items()},open('out/step5_all_classes.json','w'),indent=1)
json.dump([list(x) for x in sel],open('out/step5_selmer_classes.json','w'))
