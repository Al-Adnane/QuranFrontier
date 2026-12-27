"""Local solubility of all 243 minus-part S-class coverings at p in {2,3,7,13,19,157,239} (all other primes are good: see step10).
Parallel, per-task timeout 300s (reported as undetermined)."""
import json,sys,time,signal
from multiprocessing import Pool
sys.path.insert(0,'code')
from localsol import search
order=[(3,0,0),(2,1,0),(2,0,1),(1,2,0),(1,1,1),(1,0,2),(0,3,0),(0,2,1),(0,1,2),(0,0,3)]
PR=[2,3,7,13,19,157,239]
class TO(Exception): pass
def h(sig,frm): raise TO()
def task(arg):
    cls,c,p=arg
    F={e:v for e,v in zip(order,c) if v}
    signal.signal(signal.SIGALRM,h); signal.alarm(300)
    t=time.time()
    try:
        r=search(F,p,nodecap=10**9)
        st=r["status"]; pt=r.get("point")
    except TO:
        st="undetermined(timeout)"; pt=None
    signal.alarm(0)
    return cls,p,st,pt,round(time.time()-t,1)
if __name__=="__main__":
    rows=json.load(open('out/all_243_cubics.json'))
    tasks=[(tuple(r['class']),r['c'],p) for r in rows for p in PR]
    res={}
    with Pool(4) as pool:
        for k,(cls,p,st,pt,dt) in enumerate(pool.imap_unordered(task,tasks,chunksize=4)):
            res.setdefault(cls,{})[p]={"status":st,"secs":dt}
            if st!="soluble" or dt>30: print(cls,p,st,dt,flush=True)
            if k%200==0: print("progress",k,len(tasks),flush=True)
    sel=[c for c,d in res.items() if all(v["status"]=="soluble" for v in d.values())]
    und=[(c,p) for c,d in res.items() for p,v in d.items() if v["status"].startswith("undet")]
    print("everywhere-locally-soluble classes:",len(sel),"; undetermined local tests:",len(und))
    json.dump({",".join(map(str,c)):{str(p):v for p,v in d.items()} for c,d in res.items()},open('out/step5b_all_classes.json','w'),indent=1)
    json.dump(sorted(map(list,sel)),open('out/step5b_selmer_classes.json','w'))
