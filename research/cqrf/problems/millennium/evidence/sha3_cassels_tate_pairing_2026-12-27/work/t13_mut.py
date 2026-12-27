import subprocess,sys,re
base=open('ct_setup.gp').read()
muts={
 "M1_wrong_local_point_class": ("ct_findpts(al[i],p,A1,A3,pt)","ct_findpts(2*al[i],p,A1,A3,pt)"),
 "M2_drop_wild_place_3": ("[T,Vec(info),LD[10]]","[if(p==3,0*T,T),Vec(info),LD[10]]"),
 "M3_tanT_unscaled_constant": ("c=bs[i]/z;","c=2*bs[i]/z;"),
 "M4_wrong_sigma": ("if([xx,yy]==R, gsig=g);","if([xx,yy]==elladd(EM,[xT,yT],ellneg(EM,[0,0])), gsig=g);"),
}
for name,(a,b) in muts.items():
    assert a in base, name
    open('ct_setup_mut.gp','w').write(base.replace(a,b))
    gp='''default(parisizemax,"3G");
read("ct_setup_mut.gp");
A1=11;A3=630;Sp=[2,3,5,7,15679];al=[7,5,525,28];
ct_init(A1,A3,1,1); ct_galois();
bs=vector(#al,i,ct_lift(al[i])[2]);
print("HCHECK ",vector(#al,i,ct_Hcheck(al[i],bs[i])));
r=ct_global(A1,A3,al,bs,Sp,0,1,1,0);
G=r[1];
print("MATRIX ",G);
print("alternating ",vecmax(vector(4,i,G[i,i]))==0 && (G+G~)%3==0*G);
print("point rows zero ",G[3,]==0*G[3,] && G[4,]==0*G[4,]);
quit;
'''
    open('/tmp/_mut.gp','w').write(gp)
    out=subprocess.run(['gp','-q','/tmp/_mut.gp'],capture_output=True,text=True,timeout=600)
    print("==",name); print("\n".join(l for l in (out.stdout+out.stderr).splitlines() if 'zshenv' not in l and 'Warning' not in l)[:700])
