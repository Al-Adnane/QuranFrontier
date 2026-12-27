default(realprecision, 100);
/* Check CM status of a sample of rank-2, 3-torsion family curves */
sample = [
  [-7, 0, 7, 0, 0],
  [1, 0, 1, -75, 242],
  [1, 0, 1, -680, 6762],
  [1, 0, 0, -387, 2881],
  [0, 1, 1, -1373, 19131],
  [0, 1, 1, -1293, 21540],
  [0, 1, 1, -5155, 140756],
  [0, 1, 0, 23, 24],
  [0, 1, 1, -13491, 598665],
  [0, 0, 1, -450, 3674]
];

cm_j = [0, 1728, -3375, 8000, 54000, -32768, 287496, 16581375, 3271584000, -191025, 632000, 13824000, -1213152];

for(i = 1, #sample,
  my(a = sample[i], E, j, N, ginv);
  E = ellinit(a);
  j = ellj(E);
  N = ellglobalred(E)[1];
  ginv = isint(j) && j > 0 && abs(j - 0) < 1e-5;
  print("N=", N, " j=", j);
);
