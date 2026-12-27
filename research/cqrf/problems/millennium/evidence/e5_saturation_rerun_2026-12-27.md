# E5 saturation rerun (2026-12-27)

Curve E5: y^2 - 7xy + 7y = x^3 (a1 = -7, a3 = 7). Rank 2, torsion Z/3 (from earlier probe).
Generators from ellrank(E,10): L = [[-14,-49],[-7,-7]].

## Commands (PARI/GP 2.19.1, `gp -q -s 2000000000`)
- ellsaturation(E, L, 100) = [[-7,-7],[-14,-56]]
- ellsaturation(E, L, 10000) = [[-7,-7],[-14,-56]]  (the run completed; 2 GB stack set)
- Gram determinant with the height pairing <P,Q> = (h(P+Q) - h(P) - h(Q))/2, 60 digits:
  Reg(L) = Reg(S) = 0.852269403355797170597902634418901820270701129715219678319124
  Reg(L)/Reg(S) = 1 (to 60 digits)

## Reading
- Saturation with bound B = 10000 returns the same lattice generators as B = 100, and the regulator ratio is 1. Within PARI's bound, L is saturated and the index is 1.
- This is a PARI computation with a finite search bound. It is not a proof of global saturation (the bound is not derived from a height lower bound).
- The earlier grid cell `curveE5.saturation` said "B=10000; regulator unchanged to 38 digits". This rerun supports the first part at 60 digits. The earlier "stack overflow" report was not reproduced here: the run completed with -s 2 GB.
- Timing: the first attempt was killed at 110 s by the wrapper; the timed rerun finished in the background (time not recorded). Record this honestly.

## Not done
- The grid cell has not been changed. It still reads the earlier claim. Owner decision whether to update its source to cite this file.
