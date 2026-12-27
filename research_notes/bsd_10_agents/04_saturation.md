# Agent 04 — Saturation bound push (Phase 3)

Date: 2026-12-27. Tool: `/opt/homebrew/bin/gp` (GP/PARI 2.19.1, arm64, GMP 6.3.0).
Constraint honored: 300 s per gp call, shared machine. All numbers below are from actual runs in this session.

## Headline result

**Highest saturation bound with an actual result: B = 10^4, index 1, for ALL FOUR curves** (wall 34.8 s total).
Attempts at B = 10^5 and B = 10^6 did NOT complete inside the 300 s cap (killed/cancelled, no output).
**No global saturation is claimed or proven here.**

## 1. Environment quirks discovered (cost me several failed calls — recording for the team)

This homebrew gp build is NOT stock PARI in behavior:

- Multi-line `for(i=1,n, ...)` in a `-f` script file fails to parse ("unexpected end of file, expecting )->"). Single-line `for(...)` and plain per-statement lines work. All scripts below were written as flat single-line statements.
- `default(parisizemax, X)` on **stdin** silently swallows the rest of the input; in `-f` file mode it works. Never pipe scripts containing it.
- `ellinit([0,0,A,B])` (4-component) errors "incorrect type in ellinit (t_VEC)". The 5-component short Weierstrass form `ellinit([0,0,0,A,B])` (a1=a2=a3=0, a4=A, a6=B) works.
- `ellrank(E)` returns `[3, 3, 0, [P1,P2,P3]]` — i.e. it also hands back the three free generators (torsion order 3 format). This is how I recovered the generator sets (the task brief did not include them).
- Missing/non-functions in this build: `ellregulator`, `elldiscriminant`, `elldisc`, `elltorsion`, `time()`, `search`, `ellshafall` (undefined → t_POL). `qfminim` exists but rejects a symmetric matrix ("incorrect type in qfminim (t_MAT)") — the minimal-vector test could not be completed. `qflllgram` and `qflll` work.
- `ellsaturation(E, Llist, B)` takes the generators as a LIST and returns the saturated generator list (reordered), not a scalar index. "Index 1" reading = returned list is a permutation of the input list.

## 2. Curve data verified by actual run

`ellglobalred(E)[1]` (conductor) matched the claimed N for all four; `ellrank` rank 3 for all four:

| curve (A,B,N) | cond (run) | free generators (from ellrank) |
|---|---|---|
| (-16,1,65428) | 65428 ✓ | (-4,1), (-2,5), (0,1) |
| (-13,4,66848) | 66848 ✓ | (-3,4), (-1,4), (0,2) |
| (14,1,88024)  | 88024 ✓ | (0,1), (1,4), (4,11) |
| (19,16,274784)| 274784 ✓| (1,6), (3,10), (28,150) |

Non-integral rational points also found by `ellratpoints(E,6)`: E2 contains (1/4, ±7/8); E3 contains (1/4, ±17/8). (Harmless for saturation of the integral generators, but relevant to any Siegel-integral-point height bound.)

## 3. Saturation runs (commands, bounds, wall times, failures)

All via `/opt/homebrew/bin/gp -q -f <script>`; scripts in `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/`.

- **B = 10^4, all four curves** (`sat_b10000_all.gp`): each `ellsaturation(Ei,Gi,10000)` returned the input generator list permuted (E1 → [[0,1],[-4,1],[-2,5]]; E2 → [[-1,4],[0,2],[-3,4]]; E3, E4 unchanged). **Index 1 for all four.** Wall: **34.8 s** (12.4 s user).
- **B = 10^5, E1+E2 in one script** (`sat_b100000_e1e2.gp`): **killed at the 300 s cap (SIGTERM, exit 143), no result printed.** Note: the coordinator reported ~150 s per curve at B=10^5; here E1 alone exceeded 300 s under 9-agent load. A stray gp child (PID 8765) survived the first kill and was killed explicitly after ~10+ min — recorded as a hygiene note.
- **B = 10^6, E1** (`sat_b1000000_e1.gp`): ran past 330 s (last check etime 05:30) with `ellsaturation: Warning: increasing stack size to 16000000 → 32M → 64M → 128M → 256M → 512M` — genuine deep computation, memory growing — then cancelled at server restart **before any result**. Over cap; no bound reached.
- **B = 3·10^5, E1** (`qf_probe.gp`): cancelled at restart, no result.
- B = 100 sanity: `ellsaturation(E1,[[0,1]],100)` → [[0,1]], instant.

**Cost scaling observation:** 10^4 (all four) ≈ 35 s total; 10^5 (one curve) > 300 s under load. If the coordinator's ~150 s at 10^5 holds on an idle machine, 10^6 plausibly needs ~25–50 min and >512 MB stack — outside this sprint's budget. A strict-timebox push to 10^6+ is NOT achievable on this shared machine within 300 s/call; it needs a dedicated long-running box (recommend a nohup'd 1–2 h job on an idle agent's slot, if the coordinator wants it).

## 4. LLL / geometry-of-numbers test of the Mordell–Weil lattice

`ellheightmatrix(E, gens)` + `qflllgram` (actual output, full precision in run log):

| curve | det(Gram) | sqrt(det) = Reg reading | LLL U | verdict |
|---|---|---|---|---|
| E1 (-16,1) | 0.93095692591106906065512136995578064152 | 0.96486109151062209295492590660499110557 | [0,1,0; 0,0,1; 1,0,0] (pure permutation) | basis already reduced |
| E2 (-13,4) | 1.3607004670651470421227147444651081141 | 1.1664906630852846402575282656168385049 | [0,0,1; 1,0,0; 0,1,0] (pure permutation) | basis already reduced |
| E3 (14,1)  | 1.9816384270249490824556733800948479043 | 1.4077067972503894542866864133202246942 | identity | basis already reduced |
| E4 (19,16) | 4.5665500349205851172268690718761125868 | 2.1369487675001909406976152589062392159 | identity | basis already reduced |

Generator heights (Gram diagonal): E1: 1.28016, 1.12811, 0.93108; E2: 1.28046, 1.08901, 1.31416; E3: 0.98195, 1.45792, 1.52936; E4: 1.32194, 1.53344, 3.41218. (h(0,1) on E1 = 0.93107794438655981543731487085954422824, verified standalone.)

**Interpretation:** LLL returned only permutations/identity — no shorter unimodular combination of the three generators exists, so the descent-produced basis is already LLL-minimal within its span. `qfminim` is broken in this build, so the lattice *minimum over all of M* could not be enumerated; however:

- An index n > 1 would mean the true Mordell–Weil group M is a superlattice of ⟨gens⟩ of index n, i.e. it contains vectors outside the span. LLL on the span cannot exclude those — geometry of numbers alone gives no exclusion without a lower bound on heights of rational points.
- Quantitatively: if [M : ⟨gens⟩] = n, the change-of-basis matrix A has |det A| = n, and det(Gram) scales by det(A)² = n², so **Reg_true = Reg_computed / n²** (rank-independent in this convention; Reg = det Gram). The smallest generator height is 0.931 (E1); a superlattice of index n forces a vector of height ≈ 0.931/n^{2/3}-ish below the current minimum in some direction — plausible-looking for small n only if a height lower bound rules it out, which we do not have. So **n > 10^4 is not excluded by the geometry; it is merely not indicated** (the generators came from a descent, and LLL-minimality is consistent with n = 1).

## 5. Cremona–Prickett–Siksek / David explicit-height route (assessment, not run)

What a global saturation certificate requires:

1. **Explicit upper bound on generator heights.** CPS/Prickett–Siksek (and the Simon–Stoll / Stroeker–Tzanakis elliptic-logarithm method that PARI's `ellsaturation` implements internally): a 2-/3-descent Selmer computation plus elliptic logarithms + LLL yields an explicit bound H on h(P) for all P in M/ torsion. Here rank 3, conductors < 3·10^5, |A|,|B| ≤ 19 — the descent is small and the constants harmless; **computationally reachable** in principle (Sage/Magma or full PARI; this gp build lacks `ellregulator`/`ellshafall`, so the Selmer side cannot be completed here).
2. **Explicit lower bound on heights of nonzero points** (David 1996-style, for y² = x³ + Ax + B): h(P) ≥ c(A,B) with c explicit and, for these tiny coefficients, numerically weak-but-finite. Combined with (1): if a generator L had index n, then h(L)/n² would be the height of another rational point, so **n ≤ sqrt(h(L)·(upper-bound constant)/c)** — an explicit finite cap. Note E2/E3 possess non-integral points ((1/4, ±7/8), (1/4, ±17/8)), so the bound must cover all rational points, exactly what the elliptic-logarithm method does (Siegel-integral-point bounds alone do not suffice).
3. **Conclusion:** the route is feasible for these four curves on a proper CAS (they are tiny: conductor ≤ 274784), but it is a *different* machine than this gp build, and the constant bookkeeping (David's explicit constants) is the delicate part. This session could not execute it; recorded as the recommended Phase-3b task.

## 6. Consequence for the #Sha_pred = 1 reading (mandatory caveat)

If the true index were n (a prime power q > B dividing n), then:

- Reg_true = Reg_computed / n²  (from det Gram scaling, §4);
- since #Sha_pred ∝ 1/Reg with L″(E,1)/Ω fixed, the predicted Sha computed from the inflated regulator reads **#Sha_pred = #Sha_true / n²** — i.e. the #Sha_pred = 1 readings are *lower bounds of the truth by a factor n²*, not a proof that #Sha = 1. An unseen index-n would push the true prediction up to n².
- Current status: index 1 verified for primes < 10^4 (all four curves; < 10^5 historically for two, per coordinator), index n with a prime factor > 10^4 remains open. **Global saturation: NOT proven.**

## 7. Reproduction scripts

All in `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/`: `sat_quick.gp`, `sat_all.gp`, `sat_lll.gp`, `sat_b10000_all.gp`, `sat_b100000_e1e2.gp`, `sat_b1000000_e1.gp`, `qf_probe.gp`. Run with `/opt/homebrew/bin/gp -q -f <file>` (never via stdin pipe when `default(parisizemax,...)` is present).
