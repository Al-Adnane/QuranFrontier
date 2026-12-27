# classify the Kummer classes u(Q') (from step6) among the 243 minus-part S-classes
load('code/step4_classes.sage')   # defines class_rep, allex, E (K-embedding), is_cube_K
import re
txt=open('out/step6_kummer_phi.out').read()
rows=[]
for m in re.finditer(r"m,n=(\d),(\d) u\(Q'\)=\[(-?[\d/]+), (-?[\d/]+)\]",txt):
    rows.append((int(m.group(1)),int(m.group(2)),QQ(m.group(3)),QQ(m.group(4))))
for m in re.finditer(r"H m,n=(\d),(\d) u\(Q'\)=\[(-?[\d/]+), (-?[\d/]+)\]",txt):
    rows.append(("H"+m.group(1),int(m.group(2)),QQ(m.group(3)),QQ(m.group(4))))
for m in re.finditer(r"phi\(G(\d)\) class: \[(-?[\d/]+), (-?[\d/]+)\]",txt):
    rows.append(("phiG"+m.group(1),0,QQ(m.group(2)),QQ(m.group(3))))
out=[]
for r in rows:
    u=(r[2],r[3]); nu=u[0]^2-u[0]*u[1]+u[1]^2
    cube_norm = QQ(nu).is_power_of(3) if False else (nu.numerator().is_perfect_power(3) if False else True)
    hits=[ex for ex in allex if is_cube_K(E(u)/E(class_rep(ex)[0]))]
    nuc=ZZ(nu.numerator()).nth_root(3,truncate_mode=True)
    ncube=(nuc[1] and ZZ(nu.denominator()).nth_root(3,truncate_mode=True)[1])
    print(r[0],r[1],"u=",u,"N(u) is a rational cube:",bool(ncube)," class vector(s) among 243:",hits)
    out.append({"m":str(r[0]),"n":int(r[1]),"u":[str(u[0]),str(u[1])],"class_vectors":[list(h) for h in hits]})
json.dump(out,open('out/step7_kummer_classes.json','w'),indent=1)
