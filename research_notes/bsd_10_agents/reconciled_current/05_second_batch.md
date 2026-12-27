# 05 — Second batch of rank-3 curves (Agent 5, rank-3 BSD sprint)

Date 2026-12-27. Tool: PARI/GP 2.19.1 (`/opt/homebrew/bin/gp`), started with `-s 1000000000`
(`default(parisizemax,1000000000)`), 300 s timeout per call. **Every GP run below exited 0.**
Scripts were run from the session temp dir (not committed, per the write-one-file constraint);
the load-bearing snippet is embedded in §5.

**Grading discipline.** BSD remains **OPEN**. No `#Sha` claim is made. No non-vanishing is
certified — every leading coefficient here is a PARI float, graded **NUMERICAL only** (a
certified statement would need the repo's Arb `certified_lderiv.py` contour machinery, which is
out of scope and not run here).

---

## 1. Search box and method (stated, bounded)

Cycle 1's four curves (N ≈ 65k–274k) were uniform: odd bad primes all I₁ (c_p = 1), Sha[2] = 0,
`#Sha_pred` = 1, and no rational 3-isogeny. The goal was a *second* batch of rank-3 curves that
breaks at least one of those patterns. Two targeted sweeps used `ellanalyticrank` as a fast rank
sieve (≈ms/curve, vs ≈4–7 s for full `ellrank` 2-descent):

- **Sweep A — rational 3-torsion family** `E[a,b]: y² + a·x·y + b·y = x³`. The point (0,0) is
  3-torsion; `Δ = b³(a³−27b)` so singularity is a cheap integer test. Box `a,b ∈ [−25,25]²`,
  keep minimal conductor `N ≤ 3000`. **Result: 912 curves, max analytic rank 2.** (It reproduced
  the known rank-2 3-torsion candidate N=1862, `[−7,0,7,0,0]`.)
- **Sweep B — short Weierstrass** `y² = x³ + A·x + B`. Box `A,B ∈ [−50,50]²`, `N ≤ 3000`.
  **Result: 461 curves, max analytic rank 2.**

**Finding: no rank-3 curve has conductor ≤ 3000.** This agrees with the external record (LMFDB and
the Waterloo rank census) that the **smallest-conductor rank-3 curve over Q is 5077** (`5077.a1`,
`[0,0,1,−7,6]`). The box was therefore moved to the low-conductor head of the Waterloo
`census_rank3.tsv.zst` file (sorted by conductor; first 104,601 rank-3 curves fetched via an HTTP
range request, conductor ≤ 3,755,110, **all status `E` = rank proven** by listed points + 2-descent).
From that head, 95 rank-3 curves carry 3-torsion; the lowest-conductor ones were taken as candidates.

## 2. Candidates and receipts

All three are rank 3 in PARI (`ellrank` = `[3,3,0]`) and rank 3 in the census (status `E`).
Receipt fields below come from the §5 script. `elllocalred(E,p)` returns
`[v, ·, type, c_p]`; the **Tamagawa number is the 4th component** (calibrated on 11a1, see §4).

### Candidate 1 — best pattern-breaker: N = 201042, `[1,−1,0,−3516,81116]`
`y² + xy = x³ − x² − 3516x + 81116`  (lowest-conductor rank-3 curve with 3-torsion in the census head)

| field | value |
|---|---|
| `ellrootno` | **−1** (odd rank, consistent with ε = (−1)^r) |
| `ellrank` | `[3,3,0]`, gens (−65,211), (−31,415), (−14,364) |
| `ellsaturation(E,L,100)` | basis (−14,364), (−65,211), (−31,415) — index 1 at primes ≤ 100 |
| `elltors` | **Z/3**, generator **(37,7)** ⇒ rational 3-torsion ⇒ rational 3-isogeny |
| Tamagawa (`elllocalred`) | c₂=2, **c₃=3, c₁₇=3**, c₇₃=1 → product **18** |
| `ellanalyticrank` | `[3, 64.758294996577757071122749816509950043]` = L³(1)/3! |
| `ellperiods` (real) | Ω = 0.75687567964156324829183302190129322518 |
| regulator | 3.5650006521571686183568398472462834100 |

**Breaks cycle-1 patterns (two of them):** rational 3-torsion/3-isogeny (cycle 1 had none), and
nontrivial **odd** Tamagawa c₃ = c₁₇ = 3 (cycle 1 had every odd c_p = 1).

### Candidate 2: N = 308691, `[0,0,1,306,2135]`
`y² + y = x³ + 306x + 2135`

| field | value |
|---|---|
| `ellrootno` | −1 |
| `ellrank` | `[3,3,0]`, gens (−3,34), (15,100), (21,133); `ellsaturation(…,100)` index 1 |
| `elltors` | **Z/3**, generator **(3,55)** |
| Tamagawa | **c₃=3, c₃₇=3**, c₁₀₃=1 → product **9** |
| `ellanalyticrank` | `[3, 86.221300699853478651102267498693374018]` |
| `ellperiods` (real) | Ω = 0.59901187017776020045734704519678655700 |
| regulator | 15.380671430305728503508639138525967337 |

**Breaks:** rational 3-torsion + nontrivial odd Tamagawa (c₃ = c₃₇ = 3). ⚠️ its BSD-ratio came out
non-integer (9.358…), see §4.

### Candidate 3 — minimal anchor: N = 5077, `[0,0,1,−7,6]`
`y² + y = x³ − 7x + 6`  (smallest-conductor rank-3 curve over Q)

| field | value |
|---|---|
| `ellrootno` | −1 |
| `ellrank` | `[3,3,0]`, gens (−3,0), (−1,3), (11,35); `ellsaturation(…,100)` → (1,−1),(2,−1),(0,−3) |
| `elltors` | trivial |
| Tamagawa | c₅₀₇₇ = 1 → product 1 |
| `ellanalyticrank` | `[3, 10.391099400715804138751850510360917070]` |
| `ellperiods` (real) | Ω = 2.0758439915434665249420878417536431499 |
| regulator | 0.41714355875838396981711954461809339675 |

Trivial torsion and trivial Tamagawa ⇒ does **not** break the torsion/Tamagawa patterns; kept as
the minimal-conductor reference point for the batch.

## 3. Pattern-breaking summary

The unambiguous, integer-valued, reproducible breaks are via `elltors` + `elllocalred`:

- **201042 and 308691** each carry a **rational point of order 3** (hence a rational 3-isogeny,
  the structure the direct-session φ-descent line cares about) **and** a **nontrivial odd
  Tamagawa number** (c₃ = 3, plus c₁₇ = 3 / c₃₇ = 3). Cycle 1 had neither.

## 4. `#Sha_pred` — numerical, explicitly NOT claimed

Solving the BSD leading-term identity `L^(r)(1)/r! = Ω·Reg·∏c_p·#Sha/#tors²` for `#Sha`, with
Ω = the real lattice period from `ellperiods`, gives under this normalization:

- 5077 → 12.000…, 201042 → 12.000…, and the cycle-1 curve (−16,1) `[0,0,0,−16,1]` (N=65428) →
  12.000… — **yet cycle 1 was reported with `#Sha_pred` = 1**; and 308691 → 9.358… (non-integer).
- Calibration that *does* hold: 11a1 (rank 0, torsion Z/5, c₁₁ = 5, `#Sha` = 1) gives
  `L(1)/Ω_real = 0.25384…/1.26920… = 0.2000… = c₁₁·#Sha/#tors²` exactly, which is how the
  Tamagawa-is-the-4th-component convention and Ω = real period were fixed at rank 0.

So the rank-0 normalization is pinned, but the rank ≥ 1 cross-checks are mutually inconsistent
(three unrelated rank-3 curves landing on 12, one landing off-integer, and a cycle-1 mismatch).
The real-period/regulator normalization is therefore **not determined** by these floats. **No value
of `#Sha` is asserted**; the 12's and the 9.358 are recorded only as flags that the normalization
is unresolved, not as results. (PARI `ellrank`'s second component `s` equals the rank on all these
curves, so it carries no extra Sha[2] signal here either.)

## 5. Reproducibility

Run as `gp -q -s 1000000000 final.gp` (exit 0). This PARI build rejects multi-line statements from
a file/stdin, so every loop and function is single-line.

```gp
default(parisizemax,1000000000);
reg(E,P)=local(n=#P,H,i,j);if(n==0,return(1));H=matrix(n,n);for(i=1,n,for(j=1,n,H[i,j]=(ellheight(E,elladd(E,P[i],P[j]))-ellheight(E,P[i])-ellheight(E,P[j]))/2));matdet(H);
rec(A)=local(E,N,ntors,tstr,w,rk,L,sat,fc,tam,ar,Llead,per,Om,Reg,Sp,i,p);E=ellinit(A);N=ellglobalred(E)[1];t=elltors(E);ntors=t[1];tstr=t[3];w=ellrootno(E);rk=ellrank(E);L=rk[4];sat=ellsaturation(E,L,100);fc=factor(N)[,1];tam=prod(i=1,#fc,elllocalred(E,fc[i])[4]);ar=ellanalyticrank(E);Llead=ar[2];per=ellperiods(E);Om=abs(if(abs(imag(per[1]))<abs(imag(per[2])),per[1],per[2]));Reg=reg(E,sat);Sp=Llead*ntors^2/(Om*Reg*tam);print("REC A=",A);print("  N=",N," tors=",ntors," struct=",tstr," rootno=",w," discsign=",sign(E.disc));print("  ellrank=[",rk[1],",",rk[2],",",rk[3],"] gens=",L);print("  sat100=",sat);print("  tam=",tam);for(i=1,#fc,p=fc[i];print("    c_",p,"=",elllocalred(E,p)[4]));print("  anarank=",ar[1]," Llead=",Llead);print("  Omega=",Om," Reg=",Reg," Sha_pred_num=",Sp);
rec([0,0,1,-7,6]);        (* 5077   *)
rec([1,-1,0,-3516,81116]);(* 201042 *)
rec([0,0,1,306,2135]);    (* 308691 *)
```

Sweeps A/B (§1) were the same `ellanalyticrank` sieve over the stated boxes; `ellsearch` returned
empty (no curve database in this PARI), so the census head supplied the rank-3 targets.

## 6. Status

- Rank 3 confirmed by PARI `ellrank` and census status `E` for all three candidates.
- Torsion, root number, Tamagawa product, leading coefficient, period, regulator: computed (floats).
- **Pattern breaks (solid):** 201042, 308691 — rational 3-torsion/3-isogeny + nontrivial odd Tamagawa.
- `#Sha`: **not claimed** (normalization unresolved, §4). Certified non-vanishing: **not done**.
- **BSD: OPEN.**