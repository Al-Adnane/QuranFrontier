default(parisizemax,"3G");
read("ct_setup.gp");
read("ct_battery.gp");
A1=11;A3=630;Sp=[2,3,5,7,15679];al=[2,3,5,7];
pointcls=[[0,1,2,1],[2,0,0,1]];
cl=[6,10,35,14,25,70];
G=ct_battery(A1,A3,Sp,al,pointcls,cl,[11,13,17,19,23,29,31,37]);
print("TOTAL pass ",npass," fail ",nfail);
quit;
