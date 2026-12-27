read("scripts/oracle0.gp");
t0=getabstime();
r=iferr(one(83,6006), e, Str("ERR:",errname(e)));
print(r); print("ms ",getabstime()-t0); quit;
