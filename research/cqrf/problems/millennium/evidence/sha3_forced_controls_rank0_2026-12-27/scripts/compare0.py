import json,collections,sys
orc={r["label"]:r for r in map(json.loads,open("oracle.jsonl"))}
res=[json.loads(l) for l in open("results.jsonl")]
out={"curves":len(res),"bsd_status":"OPEN; the oracle (analytic Sha) is BSD-conditional","rows":[]}
cnt=collections.Counter()
for r in res:
    o=orc[r["label"]]
    e=r.get("excess"); err=r.get("error") or ("excess" not in r)
    forced_min=abs(r["cassels_ratio_exp"])-(r["rank"]+1) if not err else None
    c1= (not err) and e>=forced_min
    c2= (o["oracle"]=="resolved") and (e==o["v3_product"])
    c3= (not err) and r.get("parity_ok") and r.get("rank_parity_ok") and r.get("spans_ok")
    cnt[("C1",c1)]+=1; cnt[("C2",c2)]+=1; cnt[("C3",bool(c3))]+=1
    cnt[("e",e)]+=1; cnt[("split",(r.get("dim_sel_phi"),r.get("dim_sel_phihat")))]+=1; cnt[("t",r.get("cassels_ratio_exp"))]+=1
    out["rows"].append({"label":r["label"],"N":o["N"],"e":e,"split":[r.get("dim_sel_phi"),r.get("dim_sel_phihat")],"t":r.get("cassels_ratio_exp"),"sha_E":o.get("sha_an_E_int"),"sha_Ep":o.get("sha_an_Ep_int"),"v3_product":o.get("v3_product"),"C1":c1,"C2":c2,"C3":bool(c3),"torsion":r.get("torsion")})
out["summary"]={str(k):v for k,v in cnt.items()}
json.dump(out,open("comparison.json","w"),indent=1)
for k,v in sorted(cnt.items(),key=str): print(k,v)
