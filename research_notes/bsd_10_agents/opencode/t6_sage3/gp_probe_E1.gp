default(parisizemax,1000000000);
E1=ellinit([0,0,0,-16,1]);
print("E1 conductor:", ellglobalred(E1)[1]);
print("E1 ellrank:", ellrank(E1));
print("E1 analyticrank:", ellanalyticrank(E1));
print("E1 ellisomat(E,3,1):", ellisomat(E1,3,1));
print("E1 elltors:", elltors(E1));
