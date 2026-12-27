read("r2_fields_only.gp");
Trel = rnfisnorminit(polL1, y^3-239, 1);
rnf = rnfinit(L1, y^3-239);
print("init done");
print("lifting e2 = ", e2m);
t=getwalltime();
r = rnfisnorm(Trel, e2m);
print("rnfisnorm done ms=", getwalltime()-t, " q=", r[2]);
print("norm check ", rnfeltnorm(rnf, r[1])==e2m);
