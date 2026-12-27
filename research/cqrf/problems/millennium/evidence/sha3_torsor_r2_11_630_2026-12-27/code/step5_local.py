import sys,json,itertools
from multiprocessing import Pool
from fractions import Fraction as Fr
from family import *
from localbig import *
def primes_of(D):
    D=abs(int(D)); out=[]
    for p in [2,3,5,7,11,13,15679]:
        if D%p==0:
            out.append(p)
            while D%p==0: D//=p
    assert D==1,("unexpected prime in Delta",D)
    return out
def job(e):
    A,B,C,K=integral_model(e); F=cubic_dict(A,B,C,K)
    D=disc({k:Fr(v) for k,v in F.items()})
    res={"class":e,"model":[A,B,C,K],"bad_primes":primes_of(D),"local":{}}
    for p in res["bad_primes"]:
        if p==15679 and e[4]!=0:
            res["local"][p]={"status":"not_run_ramified_at_15679"}; continue
        r=local_test(F,p)
        if r["status"]=="soluble":
            vF,g=verify_point(F,r)
            r["recheck_vF"]=vF; r["recheck_vgrad"]=g
        res["local"][p]={k:(v if not isinstance(v,(np.integer,)) else int(v)) for k,v in r.items()}
    return res
if __name__=="__main__":
    which=sys.argv[1]
    if which=="nine": cl=[(0,0,i5,i7,0) for i5 in range(3) for i7 in range(3)]
    elif which=="81": cl=[(a,b,c,d,0) for a in range(3) for b in range(3) for c in range(3) for d in range(3)]
    with Pool(3) as pool: out=pool.map(job,cl,chunksize=1)
    json.dump(out,open(f"../out/step5_local_{which}.json","w"),default=str,indent=0)
    for r in out:
        st={p:v["status"] for p,v in r["local"].items()}
        print(r["class"],r["model"],r["bad_primes"],st)
