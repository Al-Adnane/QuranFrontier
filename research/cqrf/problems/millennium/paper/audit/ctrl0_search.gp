\\ Recompute the search behind tex line 253: rank-0 curves with torsion Z/3, N <= 6000, Sha_an(E) = 9.
{
forell(e, 1, 6000, if(#e[3] == 0, my(E = ellinit(e[2]), t = elltors(E));
  if(t[2] == [3], my(s = round(lfun(E, 1) / ellbsd(E)));
    if(s % 3 == 0, print(e[1], "\tSha_an=", s)))));
}
quit;
