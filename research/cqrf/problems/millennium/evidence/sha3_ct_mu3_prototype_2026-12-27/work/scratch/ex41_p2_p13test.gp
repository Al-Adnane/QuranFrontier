read("mu3_localtools.gp");
print("primes over 2: ", idealprimedec(L1,2));
LD2 = ct_localdatag(2,1);
print("LD2 deg ", LD2[6], " gens ", LD2[4]);
print("a1=w class p2: ", ct_coordsg(Mod(w,polL1), LD2));
print("a2=39w+52 class p2: ", ct_coordsg(Mod(39*w+52,polL1), LD2));
\\ P at p=2: x=4, y=68 mod 2^8
N2=12;
x2 = 4 + O(2^N2); y2 = 68 + O(2^N2);
\\ F check
print("F(4,68) = ", 68^2 - (4^3 -48*4^2 -1248*4 -8112));
u2 = y2 - 4*x2 - 52; v2 = -8*x2 - 104;
print("tan class p2: ", ct_classL1qp(u2, v2, 2, LD2, N2));
print("----- p=13 -----");
prs13 = idealprimedec(L1,13);
print("prs13: ", prs13);
for(i=1,#prs13, print("root w mod pr ",i,": ", nfmodpr(L1, Mod(w,polL1), nfmodprinit(L1,prs13[i]))));
\\ find iw with w == 3 mod pr
iw13=0; for(i=1,#prs13, if(nfmodpr(L1, Mod(w,polL1), nfmodprinit(L1,prs13[i]))==3, iw13=i));
print("iw13 = ", iw13);
LD13 = ct_localdatag(13, iw13);
print("LD13 deg ", LD13[6], " gens ", LD13[4]);
print("a1 class p13: ", ct_coordsg(Mod(w,polL1), LD13), "  a2 class p13: ", ct_coordsg(Mod(39*w+52,polL1), LD13));
print("class of 2 p13: ", ct_coordsg(Mod(2,polL1), LD13), " class of 13^2: ", ct_coordsg(Mod(13^2,polL1), LD13));
N13=8;
\\ P1=(6, 10+4*13+12*13^2); P2=(13, 4*13+3*13^2+5*13^3)
xP1 = 6 + O(13^N13); yP1 = 10 + 4*13 + 12*13^2 + O(13^N13);
xP2 = 13 + O(13^N13); yP2 = 4*13 + 3*13^2 + 5*13^3 + O(13^N13);
print("F P1: ", yP1^2 - (xP1^3 -48*xP1^2 -1248*xP1 -8112));
print("F P2: ", yP2^2 - (xP2^3 -48*xP2^2 -1248*xP2 -8112));
uP1 = yP1 - 4*xP1 - 52; vP1 = -8*xP1 - 104;
uP2 = yP2 - 4*xP2 - 52; vP2 = -8*xP2 - 104;
print("tan class P1 p13: ", ct_classL1qp(uP1, vP1, 13, LD13, N13));
print("tan class P2 p13: ", ct_classL1qp(uP2, vP2, 13, LD13, N13));
