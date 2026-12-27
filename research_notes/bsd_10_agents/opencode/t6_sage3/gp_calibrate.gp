default(parisizemax,1000000000);
E11=ellinit([0,0,1,-1,0]);
E37=ellinit([1,1,0,-37,57]);
E1=ellinit([0,0,1,-16,1]);
print("11a1 rank0:", ellrank(E11));
print("37a1 rank1:", ellrank(E37));
print("E1 ellrank:", ellrank(E1));
print("E1 ellanalyticrank:", ellanalyticrank(E1));
print("E1 conductor:", ellglobalred(E1)[1]);
