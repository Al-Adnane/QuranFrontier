default(parisizemax,1000000000);
E=ellinit([1,-1,0,-3516,81116]);
v1=[34,-14]; v2=[31,19]; v3=[35,-21]; w3=[25,-104];
print("v2_plus_v3\t", elladd(E,v2,v3));
print("w3\t", w3);
print("equal\t", elladd(E,v2,v3)==w3);
print("note\tW=[v1,v2,v2+v3]; change matrix vs V=[v1,v2,v3] is [[1,0,0],[0,1,0],[0,1,1]], det=1 (unimodular)");
