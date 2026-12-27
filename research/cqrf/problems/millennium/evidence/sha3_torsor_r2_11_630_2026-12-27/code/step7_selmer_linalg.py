import json,itertools
d=json.load(open('../out/step5_local_81.json'))
ok=[r for r in d if all(v["status"]=="soluble" for v in r["local"].values())]
print("classes in <2,3,5,7> tested:",len(d),"; locally soluble at every bad prime (2,3,5,7,15679):",len(ok))
print("any non-soluble / undetermined:",[ (r["class"],{p:v["status"] for p,v in r["local"].items()}) for r in d if r not in ok])
# F_3 linear algebra
def rank3(rows):
    rows=[list(r) for r in rows]; rk=0; n=len(rows[0]) if rows else 0
    for c in range(n):
        piv=None
        for i in range(rk,len(rows)):
            if rows[i][c]%3: piv=i;break
        if piv is None: continue
        rows[rk],rows[piv]=rows[piv],rows[rk]
        inv=pow(rows[rk][c],-1,3); rows[rk]=[(x*inv)%3 for x in rows[rk]]
        for i in range(len(rows)):
            if i!=rk and rows[i][c]%3:
                f=rows[i][c]; rows[i]=[(a-f*b)%3 for a,b in zip(rows[i],rows[rk])]
        rk+=1
    return rk
yg1=[1,0,0,2,0]; yg2=[0,1,2,1,0]; yT=[2,1,2,2,0]
I=[yg1,yg2,yT]
print("dim image I = rank{y(g1),y(g2),y(T)} =",rank3(I))
c7=[0,0,0,1,0]; c5=[0,0,1,0,0]
print("rank(I,7)=",rank3(I+[c7]),"rank(I,5)=",rank3(I+[c5]),"rank(I,7,5)=",rank3(I+[c7,c5]),"=> 7,5 independent mod I, dim Sha(E')[phihat] >= 2")
Sel=[[1,0,0,0,0],[0,1,0,0,0],[0,0,1,0,0],[0,0,0,1,0]]
print("rank(<2,3,5,7>)=",rank3(Sel),"; I inside <2,3,5,7>:", all(v[4]==0 for v in I), "; rank(Sel+I)=",rank3(Sel+I),"; Sel/I dimension =",rank3(Sel)-rank3(I))
# set of 9 cosets: every nonzero combination of 7,5 is outside I
S=set()
Iset={tuple((a*yg1[i]+b*yg2[i])%3 for i in range(5)) for a in range(3) for b in range(3)}
print("|I|=",len(Iset))
for a in range(3):
  for b in range(3):
    v=tuple((a*c7[i]+b*c5[i])%3 for i in range(5))
    print("class 7^%d 5^%d: in I:"%(a,b), v in Iset)
