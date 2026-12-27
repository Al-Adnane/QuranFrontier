default(parisizemax,"3G");
read("ct_setup.gp");
read("ct_battery.gp");
A1=2;A3=30;Sp=[2,3,5,401];al=[2,3,5];
pointcls=[];
cl=[6,10,15,30,4,9,12,18,20,36,45,50];
G=ct_battery(A1,A3,Sp,al,pointcls,cl,[7,11,13,17,19,23,29,31,37,41]);
print("TOTAL pass ",npass," fail ",nfail);
quit;
