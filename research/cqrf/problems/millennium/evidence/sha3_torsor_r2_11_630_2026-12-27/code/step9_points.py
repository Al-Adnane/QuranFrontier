import json,subprocess,itertools,sys
from multiprocessing import Pool
H=int(sys.argv[1])
models={tuple(e):m for e,m in json.load(open('../out/family_models.json'))}
yg1=(1,0,0,2,0); yg2=(0,1,2,1,0)
I={tuple((a*yg1[i]+b*yg2[i])%3 for i in range(5)) for a in range(3) for b in range(3)}
def run(e):
    A,B,C,K=models[e]
    out=subprocess.run(["./ptsearch",str(H),str(A),"0","0","0",str(-K),"0",str(B),"0","0",str(C)],capture_output=True,text=True).stdout.split("\n")
    pts=[tuple(map(int,l.split()[1:])) for l in out if l.startswith("POINT")]
    return e,models[e],pts
if __name__=="__main__":
    cl=[e for e in models if e[4]==0]
    with Pool(2) as p: res=p.map(run,cl)
    n_in=n_in_pts=n_out=n_out_pts=0
    rows=[]
    for e,m,pts in res:
        inI=e in I
        mh=min((max(abs(x) for x in P) for P in pts),default=None)
        rows.append((e,m,inI,len(pts),mh))
        if inI: n_in+=1; n_in_pts+= (len(pts)>0)
        else: n_out+=1; n_out_pts+=(len(pts)>0)
    print("H =",H)
    print("classes in the Kummer image I (expect rational points):",n_in," with a point found:",n_in_pts)
    print("classes in Sel\\I (expect none):",n_out," with a point found:",n_out_pts)
    for r in sorted(rows,key=lambda r:(not r[2],r[0])):
        if r[2]: print("IN I ",r[0],r[1],"npts",r[3],"min height",r[4])
    print("Sel \\ I with points:",[ (r[0],r[3]) for r in rows if (not r[2]) and r[3]])
    json.dump(rows,open(f"../out/step9_points_H{H}.json","w"))
