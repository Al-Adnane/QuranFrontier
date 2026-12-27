# Probe for the forced-controls specification (2026-12-27)

Status: exploratory, read-only. It computes only the exponent t of the Cassels ratio for pairs (a1, a3), using the formula of tooling/sha3_isogeny_descent.py (copied from evidence/sha3_rank2_controls_2026-12-27/scripts/gen_worker.gp, function tval): t = sum over p | N and p = 3 of v3(c_p(E')/c_p(E)) + v3(u_E') - v3(u_E). No rank, no analytic Sha, no descent was run. BSD stays OPEN.

Curves: y^2 + a1 xy + a3 y = x^3 with T = (0,0); E' = E/<T>; primitivity as in gen_worker.gp; N = conductor.
Boxes (a1 range x a3 range): orig 0..200 x 1..2000; 10k 0..100 x 2001..10000; 40k 0..60 x 10001..40000; 120k 0..20 x 40001..120000.
out_box_*.txt: counts per key [|t|, N in [500000, 10^8] (1 or 0), root number w].
pairs_all.tsv: every pair in the three larger boxes with 500000 <= N <= 10^8 and |t| >= 5 (columns a1, a3, N, t, w); the original box has none. 118 rows; every row has t = -5 and w = +1.
Not covered: a1 above the stated limits in the larger boxes, a3 above 120000, a1 > 200.
Reproduce: gp -q -s 256M with read("scan.gp") and scan(A0,A1,B0,B1,1), or OUTF="pairs.tsv"; read("list.gp"); listpairs(A0,A1,B0,B1).
