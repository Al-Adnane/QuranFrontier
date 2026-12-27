default(parisizemax,1000000000);
E=ellinit([-7,0,7,0,0]);
print("E5 comps 6..13:");
for(i=6,13, print("  E5[",i,"]=",E[i]));
E2=ellinit([0,0,0,8183/48,1128421/864]);
print("E2 comps 6..13:");
for(i=6,13, print("  E2[",i,"]=",E2[i]));
print("hand: E5 c4=0 c6=", -216*49, " disc=", -27*49^2);
print("hand: E2 c4=", -8183, " c6=", -1128421);
