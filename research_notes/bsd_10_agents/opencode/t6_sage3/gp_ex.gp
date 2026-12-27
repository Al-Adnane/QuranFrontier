default(parisizemax,1000000000);
E=ellinit([0,0,0,-16,1]);
r=elldescent(E);
print("elldescent ok: ", r);
