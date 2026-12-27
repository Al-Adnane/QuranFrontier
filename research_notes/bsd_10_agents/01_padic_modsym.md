# Agent 1 — p-adic modular-symbols route at rank 3: exact boundary + analytic BSD numeric (2026-12-27)

Scope: NON-OBVIOUS route to the p-adic BSD diagnostic at rank 3, p=5, on the four curves
[-16,1] (N=65428), [-13,4] (N=66848), [14,1] (N=88024), [19,16] (N=274784), bypassing the
known `ellpadicL` overflow. **BSD remains OPEN. No #Sha claim anywhere below; every BSD
comparison is graded NUMERICAL only, never PROVED.** This file is the only file written by
agent 1; no existing file was modified.

## 0. Verdict (5 lines)

1. **No p-adic L-value is feasible on any of the four curves** within the mandated envelope
   (`parisizemax=1000000000`, `timeout 300`): `ellpadicL`, `ellpadicbsd`, `msfromell`,
   `ellpadiclambdamu` all die in the `msinit(N,2)` precomputation, before any p-adic parameter
   (p, precision n, series index r) is reached. Exact boundary in §3.
2. The modular-symbols route is **dead at these conductors but not broken**: the full chain
   `msfromell → mspadicinit → mspadicmoments → mspadicL/mspadicseries` plus `ellpadicbsd`
   runs end-to-end on N=17 in <0.25 s (§3.4). `msinit(N,2)` succeeds at 1 GB for N ≤ 20000
   and overflows for N ≥ 25000; targets are 65428–274784 (2.6–11× above the threshold).
3. The **lfun-based (complex analytic) route works**: `ellanalyticrank` gives order of
   vanishing **3** for all four curves (L, L′, L″ vanish to ~1e-96; L⁗ ≠ 0), with leading
   terms at \p 80 (§4). Analytic rank 3 = algebraic rank 3, numerically.
4. **BSD numeric check passes to ≥50 digits** with the normalization
   `L⁗(E,1)/3! = c_∞ · Ω⁺ · Reg · ∏c_p · #Sha/|tors|²`, Ω⁺=E.omega[1], c_∞=#real components:
   implied algebraic part = 1.000… for all four (torsion 1). Consistent with #Sha=1,
   Manin constant 1 — **numerical evidence only** (§5).
5. p-adic components that **do** compute at the targets despite the block: cyclotomic
   **p-adic regulators R_p** (all with v₅(R_p)=3=rank) and **p-adic Frobenius matrices**
   (§6). The p-adic BSD relation `(1-5⁻¹F)⁻²·L_p⁽³⁾(E,χ⁰)/3! ≡ R_p·S` stays unevaluated
   until an L_p source appears.

## 1. Environment and build quirks (reproducibility-critical)

- `/opt/homebrew/bin/gp`, GP/PARI 2.19.1 (released), arm64-darwin, GMP-6.3.0, compiled
  Nov 14 2026. Machine: 8.6 GB RAM shared with 9 other agents. Protocol honored on every
  call: `default(parisizemax,1000000000)` (953.688 MiB) on its own line, `timeout 300`.
- **Quirk 1 — one statement per line.** This build parses input line-by-line: multi-line
  expressions fail with `syntax error, unexpected end of file` (verified with minimal reps:
  `x = (1+\n2);` fails; single-line works).
- **Quirk 2 — `default()` must be alone on its line.** `default(parisizemax,X); print(…);`
  on one line silently discards everything after `default(…)`.
- **Quirk 3 — missing functions** (vs upstream PARI): `elltag`, `ellrootnumber`, `defined`,
  components `E.omega1`, `E.omega2`, `E.cpx`, `E.eta1`, `E.eta2`. Working substitutes:
  `ellglobalred(E)[3]` = Tamagawa product; `ellrootno(E)` = root number; `E.omega` is a
  2-component vector `[Ω⁺, (imag part)·I]` = period-lattice generators.
- **Quirk 4 — `sort` → `vecsort`** (build emits a GP-1.39 migration error).
- **Quirk 5 — `intnum` endpoints must be numeric literals.** With a symbolic endpoint
  (`pi`, or `2*atan(1)`) intnum silently returns a formal series / wrong value (first
  period run: oval integral 0.58488… — wrong; literal π/2: 1.31820342… = Ω⁺ — right,
  §5.2). Treated as a tooling artifact after cross-validation.
- **Quirk 6 — runtime errors do not abort the rest of a script file** (each line is
  independent; a `… skipping file` message appears and later lines still run; unbound
  variables then print as `t_POL`). Exit codes: gp exits 0 after reporting a stack-overflow
  error in its output; `timeout(1)` kills at 300 s → exit 124.
- Scratch scripts (ephemeral, outside repo): `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/bsd01/`
  (`c1,p1..p22,gp files`; key commands re-embedded inline in §8).

## 2. Curve invariants (all computed 2026-12-27, this agent)

| | E1: y²=x³−16x+1 | E2: y²=x³−13x+4 | E3: y²=x³+14x+1 | E4: y²=x³+19x+16 |
|---|---|---|---|---|
| conductor N | 65428 = 2²·11·1487 | 66848 = 2⁵·2089 | 88024 = 2³·11003 | 274784 = 2⁵·31·277 |
| disc | 261712 = 2⁴·11·1487 | 133696 = 2⁶·2089 | −176048 = −2⁴·11003 | −549568 = −2⁶·31·277 |
| c₄, c₆ | 768, −864 | 624, −3456 | −672, −864 | −912, −13824 |
| rank (`ellrank`) | 3 | 3 | 3 | 3 |
| `ellrank` basis | (−4,1),(−2,5),(0,1) | (−3,4),(−1,4),(0,2) | (0,1),(1,4),(4,11) | (1,6),(3,10),(28,150) |
| torsion | 1 | 1 | 1 | 1 |
| root number | −1 | −1 | −1 | −1 |
| Tamagawa product `ellglobalred[3]` | 3 | 2 | 2 | 2 |
| Tamagawa at 2 (c₂) | 3 | 2 | 2 | 2 |
| odd-prime Tamagawa | c₁₁=c₁₄₈₇=1 | c₂₀₈₉=1 | c₁₁₀₀₃=1 | c₃₁=c₂₇₇=1 |
| Reg (matdet height matrix) | 0.93095692591106906065512136995578064150605454800892 | 1.3607004670651470421227147444651081140892220175028 | 1.9816384270249490824556733800948479042813617978975 | 4.5665500349205851172268690718761125788563497171206 |
| Ω⁺ = E.omega[1] | 1.31820342037803399003153712362282032677346734568486311026579 | 1.42683334040247405641143916875363283322045417642522169078300 | 1.92921741818255064705430338779167698004841536237280195756391 | 1.85687025318455674651981908370781862133799631795795116577189 |
| c_∞ (#real components, sign disc) | 2 | 2 | 1 | 1 |
| elldata name / basis cross-check | 65428d1 ✓ | 66848j1 ✓ | 88024a1 ✓ | 274784a1 ✓ |

- Reg values at \p 50 agree between the `ellrank` basis and the local elldata basis
  (`ellidentify`) to ≥30 digits for all four (script p6) — the target bases are saturated
  (index 1), consistent with the coordinator's `ellsaturation` results (index 1 ≤ 10000;
  ≤ 100000 for E1,E2 — cited from `00_direct_session_progress.md`, not re-run).
- Tamagawa derivation (script p5): at every odd prime p|N, v_p(c₄)=0 and v_p(disc)=1 ⇒
  Kodaira type I₁ ⇒ c_p=1; at p=2 additive (v₂(c₄)>0, v₂(c₆)>0) ⇒ c₂ = product (3,2,2,2).
- Root numbers −1 (odd) are consistent with odd analytic rank (§4).

## 3. The p-adic boundary (exact, this agent's runs)

Envelope on every run: `default(parisizemax,1000000000)`, `timeout 300`. Failure mode for
blocked calls: stack-doubling warnings 16→32→64→128→256→512 MB→1000013824, then
`*** <fn>: the PARI stack overflows ! current stack size: 1000013824 (953.688 Mbytes)`.

### 3.1 Blocked calls on the targets (stack or time boundary)

| Call | Curve | Result | Wall | Record |
|---|---|---|---|---|
| `ellpadicL(E,5,1,0,0,1)` | E1 | overflow @1GB | ~s | p9 probe3, EXIT=124 (timeout killed later probe9) |
| `ellpadicL(E,5,1,0,3,1)` (r=3) | E1 | overflow @1GB | ~s | p9 probe4 |
| `ellpadicL(E,7,1,0,0,1)` | E1 | overflow @1GB | ~s | p9 probe5 |
| `ellpadicbsd(E,5,1)` / `(E,5,2)` | E1 | overflow @1GB | ~s | p9 probe1,2 |
| `msfromell(E,1)` | E1 | overflow @1GB | ~s | p9 probe6 |
| `ellpadiclambdamu(E,5)` | E1 | overflow @1GB | 23.891 s | boundary2/lmu.gp |
| `ellpadicL(E,5,1,0,0,1)` | E2 | overflow @1GB | ~s | p13 |
| `ellpadicL(E,5,1,0,0,1)` | E3 | overflow @1GB | ~s | p13 |
| `ellpadicL(E,5,1,0,0,1)` | E4 | **timeout >300 s, stack ≥128 MB at cutoff** (time boundary, never reached 1 GB) | 300.05 s | p13, EXIT=124 |
| `msinit(65428,2)` | E1 | overflow @1GB | 30.046 s | probe run |
| `msinit(66848,2)` | E2 | overflow @1GB | 25.186 s | probe run |
| `msinit(88024,2)` | E3 | overflow @1GB | 45.978 s | probe run |
| `msinit(274784,2)` | E4 | **timeout >300 s, stack ≥128 MB at cutoff** | 300.11 s | probe run |
| `msinit(65428,4)` (weight 4) | E1 | overflow @1GB | 75.06 s | w4.gp |

Prior evidence, cited not re-run (RAM shared; envelope respected): `ellpadicL(E1,5,n,0,0)`
overflows at parisizemax 1/2/4 GB for n=1 and n=10, s∈{0,1}, r∈{0,3}
(`evidence/padic_bsd_diagnostic_2026-12-27.md`); `msinit(65428,2)` overflows at 1/2/4/6 GB
(`research_notes/bsd_10_agents/00_direct_session_progress.md`).

### 3.2 `msinit(N,2)` threshold at 1 GB (weight 2 — the only weight relevant to E's L-function)

| N | result | wall |
|---|---|---|
| 1000 | OK | 0.155 s |
| 2000 | OK | 0.176 s |
| 5000 | OK | 0.545 s |
| 10000 | OK | 2.862 s |
| 20000 | **OK — reaches the 1 GB cap** (warnings to 1000013824) | 11.368 s |
| 25000 | overflow @1GB | 5.997 s |
| 30000 | overflow @1GB (full error captured) | 15.651 s |
| 40000 / 50000 / 60000 | overflow @1GB | 11.270 / 27.973 / 62.34 s |
| 65428 / 66848 / 88024 | overflow @1GB | 30.046 / 25.186 / 45.978 s |
| 274784 | >300 s, ≥128 MB at cutoff | 300.11 s |

**Threshold at the mandated envelope: between 20000 (feasible, using the full 1 GB) and
25000 (overflow).** All four target conductors lie 2.6–11× above it.

### 3.3 Entry-point questions answered

- **`msfromell(E,1)`** (the high-level elliptic-curve entry point) does **not** bypass
  `msinit(N,2)` — overflows identically on E1 (p9 probe6). Docs confirm: "M is
  msinit(N,2)" (`usersch3.tex` §msfromell).
- **Different weight**: `msinit(65428,4)` overflows too (75.06 s, slower than weight 2's
  30.0 s). Weight 2 is also the only weight attached to E's L-function, so no weight
  escape exists.
- **Different p**: p=5 and p=7 both overflow on E1; p=5 on E2–E4. The failure happens in
  the level-N precomputation *before* p enters, so no good-ordinary p rescues the route
  (good-ordinary primes ≤47 per curve are listed in the cited diagnostic note).
- **Smaller-conductor curves**: the route is alive below the threshold (§3.4), but the four
  targets' conductors are fixed; no smaller-conductor member exists in this family.
  (`ellsearch` is broken in this build: `incorrect type in ellsearch (t_VEC)`.)

### 3.4 Feasibility demo — full p-adic chain at N=17 (script p14/p22, <0.25 s total)

`e = ellinit("17a1")` (N=17, a₅=−2 good ordinary, rank 0):

- `ellpadicL(e,5,1,0,0,1)` = `4 + O(5)` — **n=1 already feasible**; n=2: `4+3·5+O(5²)`;
  n=4: `4+3·5+4·5²+2·5³+O(5⁴)` (matches the upstream doc example); n=8: 8 digits.
- `ellpadicL(e,5,8,0,3,1)` (r=3 derivative, "series index") = `3·5³+4·5⁴+2·5⁵+O(5⁷)` — OK.
- `ellpadicL(e,3,4,0,0,1)` (p=3, supersingular for 17a1) = pair
  `[2·3⁻¹+1+3+3²+3³+O(3⁴), 3⁻¹+1+3+3²+3³+O(3⁴)]~` — OK (values in D, per docs).
- Chain: `[M,phi]=msfromell(e,1)` (phi=[1/4,−1/2,−1/2]~) → `mspadicinit(M,5,8)` →
  `mspadicmoments(Mp,phi)` → `mspadicL(mu,0,r)` for r=0..3 (r=0: `4+3·5+4·5²+2·5³+2·5⁴+5⁵+4·5⁶+3·5⁷+O(5¹⁰)`)
  → `mspadicseries(mu,i)` for i=0..3 (full power series in the Iwasawa variable x to x⁸).
- `ellpadicbsd(e,5,4)` = `[0, 1+O(5⁵)]`; `ellpadicbsd(e,5,8)` = `[0, 1+O(5⁸)]` — r=0 =
  MW rank, L_p ≡ R_p·S with S≡1 (numerically).
- `ellpadiclambdamu(17a1,5)` = `[0,0]` (λ=0, μ=0); `(11a1,5)` = `[0,1]`.

**Smallest feasible (p, n, series index r) summary:** on the four targets — *none* within
the envelope, for every tested good-ordinary p, n≥1, r≥0 (block precedes all of them).
On the method-validation curve 17a1: (p=5, n=1, r=0) feasible in milliseconds; r=0..3 at
n=8; the rank-3 central diagnostic would target (s,r,D)=(0,3,1) per §7.

## 4. Complex analytic side — lfun-based route (works; scripts p8/p16)

Normalization recorded explicitly: L(E,s)=Σa_n n^{−s}; completed
Λ(E,s)=(√N/2π)^s Γ(s) L(E,s); Λ(2−s)=ε·Λ(s) with ε=−1 (all four); **central point s=1**;
**derivative order r=3**; leading term A := L^{(3)}(E,1)/3!.

`ellanalyticrank(E)` (default precision) → order, first nonzero derivative:

| curve | order r | L^{(r)}(E,1) (default prec) |
|---|---|---|
| E1 | 3 | 44.178861742581283663011262423768116168 |
| E2 | 3 | 46.595827025034489317849361218013423019 |
| E3 | 3 | 45.876136439476836810212156614894550246 |
| E4 | 3 | 101.75389103427520006557600533282661038 |

`ellL1(E,k)` at \p 80, E1 (vanishing pattern; k=0 exact zero forced by ε=−1):
L=0; L′=−1.8734958272070351022313343567721477425309809879164529540275990476218468530841486 E−97;
L″=1.1725311325108383616829624572976220121509029963191802127223526739604819845817505 E−96;
L⁗=44.178861742581283663011262423768116167653966333915248250481576314230196808052298;
L^{(4)}=−552.98858999106999373021717587262135848260075449414194315702330138415363480886564 (≠0 —
next term, as expected). E2/E3/E4 same pattern (L′,L″ ~ 1e-95..1e-98; L⁗ as above).

**Analytic order 3 = algebraic rank 3 for all four, numerically** (root number −1 forces
odd order; 3 is the first non-vanishing derivative). This is the rank-equality half of the
diagnostic that the p-adic route was meant to refine — obtained without modular symbols.

## 5. BSD numeric comparison (NUMERICAL grade only; never PROVED; no #Sha claim)

### 5.1 Formula and period normalization (explicit)

A := L^{(3)}(E,1)/3! compared against the algebraic prediction

    A  =  Ω_full · Reg · ∏_p c_p · #Sha / |E(Q)_tors|²,
    Ω_full := c_∞ · Ω⁺,   Ω⁺ = E.omega[1],   c_∞ = #connected components of E(R).

Ω⁺ is PARI's documented real period: "Ω⁺ = E.omega[1] … integration of the Néron
differential dx/(2y+a₁x+a₃) on the connected component of E(R), i.e. the generator of
H₁(E,Z)⁺", with interpolation x⁺([0]−[∞]) = L(E,1)/Ω⁺ (`usersch3.tex` §msfromell).
The full-period factor c_∞ is empirically forced by §5.2 and §5.3.

### 5.2 Period identities (scripts p15/p19, \p 60)

- E1: ∫_{r₃}^{∞}dx/√f = 1.31820342037803399003153712362282032677346734568486311026**350**
  vs Ω⁺=…**6579**: diff −2.29e−57. Oval ∫_{r₁}^{r₂}dx/√f (literal π/2 endpoint) = Ω⁺:
  diff −1.56e−64. (Symbolic-endpoint intnum artifact 0.58488… documented in §1 Quirk 5.)
- E2: unbounded diff −9.47e−58. E3: full circle = Ω⁺, diff 3.96e−29. E4: diff −9.97e−25
  (both root-precision-limited; polroots at \p 60).
- ⇒ each real component contributes Ω⁺; Ω_full = c_∞·Ω⁺ (c_∞=2 for E1,E2 [disc>0]; 1 for
  E3,E4 [disc<0]).

### 5.3 Results (script p16, \p 50; tors=1 for all four)

| curve | A = L⁗/6 | ρ := A·tors²/(c_∞·Ω⁺·Reg·∏c_p) |
|---|---|---|
| E1 | 7.3631436237635472771685437372946860279423277223192 | **1.0000000000000000000000000000000000000000000000000** |
| E2 | 7.7659711708390815529748935363355705031609363699997 | **1.0000000000000000000000000000000000000000000000000** |
| E3 | 7.6460227399128061350353594358157583749845610365006 | **1.0000000000000000000000000000000000000000000000000** |
| E4 | 16.958981839045866677596000888804435064159508172472 | **1.0000000000000000000000000000000000000000000000000** |

(E1/E2 use c_∞=2; E3/E4 c_∞=1. Equivalently: A/(Ω⁺·Reg·∏c_p) = c_∞·1.000… exactly.)

### 5.4 Calibration on known curves (script p17/p20) — and the saturation trap

- **11a1** (rank 0, tors=5, c_∞=1, ∏c=5): A=L(E,1)=0.25384186085591068433775892335090946104389844836612;
  A·25/(Ω⁺·1·5) = 1.000… with Ω⁺=1.2692093042795534216887946167545473052194922418306. ✓
- **37a1, 389a1, 5077a1** (ranks 1,2,3; tors=1; ∏c=1; c_∞=2): with `ellrank` bases the raw
  ratio was 2/9 — **systematic factor 9**. Cause (script p20): `ellrank` returned
  **index-3 (non-saturated) bases** for these three: Reg_elldata = Reg_ellrank/9 exactly
  (37a1: 0.051111408239968840235886099756942021610 vs 0.46000267415971956212297489781247819449;
  389a1: 0.15246017794314375162432475704945582324 vs 1.3721416014882937646189228134451024092;
  5077a1: 0.41714355875838396981711954461809339675 vs 3.7542920288254557283540759015628405708).
  With the saturated elldata bases: **ρ = 1.000… for all three**. ✓
- The four targets' `ellrank` bases are saturated (p6: identical to elldata bases; §2),
  so §5.3 is basis-independent. Lesson recorded: never take `ellrank` bases as saturated
  without a cross-check (independent evidence for the coordinator's saturation cells).

### 5.5 Grade

The leading-term identity holds to ≥50 significant digits with #Sha-implied = 1 and
Manin-constant-implied = 1, for all four rank-3 curves, under the normalization of §5.1.
**This is numerical evidence consistent with BSD at rank 3; it proves nothing.** BSD and
finiteness of #Sha remain OPEN; no #Sha value is claimed. The p-adic refinement of this
diagnostic (which would tie the same algebraic side to L_p^{(3)} and R_p at p=5) is the
blocked part — §3, §6.

## 6. p-adic components computable at the targets despite the block (scripts p9/p18)

Cyclotomic **p-adic regulator** `ellpadicregulator(E,5,n,G)` (G = `ellrank` basis; basis
(ω,Fω) per docs; output precision observed = n+3):

| curve | n=3 | n=6 |
|---|---|---|
| E1 | 4·5³ + 4·5⁵ + O(5⁶) | 4·5³ + 4·5⁵ + 2·5⁶ + 4·5⁸ + O(5⁹) |
| E2 | 3·5³ + 5⁵ + O(5⁶) | — |
| E3 | 2·5³ + O(5⁶) | — |
| E4 | 2·5³ + 3·5⁴ + 2·5⁵ + O(5⁶) | — |

Observation (numerical, not interpreted as proof): v₅(R_p) = 3 = rank for all four.

**p-adic Frobenius** `ellpadicfrobenius(E,5,3)` on H¹_dR (basis (ω,Fω)):

- E1: [[4+O(5³), 3+4·5+4·5²+O(5³)], [2·5+5²+O(5³), 3+4·5²+O(5³)]]
- E2: [[2·5+2·5²+O(5³), 2+4·5+4·5²+O(5³)], [5+2·5²+O(5³), 4+2·5+2·5²+O(5³)]]
- E3: [[5+2·5²+O(5³), 3+5²+O(5³)], [4·5+4·5²+O(5³), 3+3·5+2·5²+O(5³)]]
- E4: [[2·5+5²+O(5³), 3+5+4·5²+O(5³)], [5²+O(5³), 3+2·5+3·5²+O(5³)]]

`ellpadiclambdamu`: feasible at small levels (17a1→[0,0], 11a1→[0,1]); **overflows at
E1** (23.891 s, §3.1). The p-adic BSD relation to be tested once any L_p source exists:
`(1−5⁻¹F)⁻² · L_p^{(3)}(E,χ⁰)/3! ≡ R_p · #Sha(E) mod 5^N` — with R_p and F in hand, only
L_p is missing; it is blocked at these conductors (§3).

## 7. Normalization and interpolation conventions (explicit record)

**Complex side (obtained):** s = central point 1 of L(E,s); Λ(E,s)=(√N/2π)^sΓ(s)L(E,s),
Λ(2−s)=εΛ(s), ε=−1; derivative order r=3; A=L^{(3)}(E,1)/3!; BSD formula of §5.1 with
Ω_full=c_∞·E.omega[1]; `ellanalyticrank` second component = L^{(r)}(E,1) (verified against
`ellL1(E,r)` and the upstream 5077a1 doc example).

**p-adic side (target convention; nothing obtained on the targets):** GP call
`ellpadicL(E,p,n,s,r,D)`: p prime; n = p-adic precision (mod p^n); s = character exponent,
**s=0 ↔ χ⁰ trivial character** (the central specialization for the BSD diagnostic);
**r = derivative order = "series index"**, L_p^{(r)}(E,χ^s)=∫_{Z_p^*} log_p^r(a)χ^s(a)dμ(a);
D = quadratic twist. Good ordinary reduction: value is the α-unit-eigenvalue projection,
with (1−α⁻¹)⁻²·L_{p,α}(E,χ⁰) = L(E,1)/Ω⁺; interpolation convention
x⁺([0]−[∞]) = L(E,1)/Ω⁺ and Σ_{0≤a<|D|}(D|a)x^ε([a/|D|]−[∞]) = L(E,(D|·),1)/Ω^ε
(`usersch3.tex` §ellpadicL, §msfromell). p-adic BSD (Mazur–Tate–Teitelbaum–Bernardi–
Perrin-Riou): (1−p⁻¹F)⁻²·L_p^{(r)}(E_D,χ⁰)/r! ≡ R_p·#Sha(E_D) (mod p^N), R_p from
`ellpadicregulator` in basis (ω,Fω); expected r = MW rank (+1 iff split multiplicative at
p — not the case at p=5 here, good ordinary). **For the rank-3 diagnostic the intended
parameters were (p,n,s,r,D) = (5, ≥1, 0, 3, 1); every such call overflows (§3.1).**

## 8. Reproducibility appendix

All numbers above come from gp runs on 2026-12-27 by this agent (scratch dir
`/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/bsd01/`; scripts
c1,p1–p22,w4,msn*,lmu + logs p8–p20). Representative exact commands (one statement per
line, per §1):

```
default(parisizemax,1000000000)
E = ellinit([-16,1])
print(ellanalyticrank(E))            # [3, 44.1788…]            p8: 0.654 s, exit 0
print(ellL1(E,3))                    # \p 80 leading term       p8
print(ellpadicL(E,5,1,0,0,1))        # overflow @1GB            p9
print(ellpadicbsd(E,5,1))            # overflow @1GB            p9
print(msfromell(E,1))                # overflow @1GB            p9
print(ellpadicregulator(E,5,3,ellrank(E)[4]))   # 4*5^3+4*5^5+O(5^6)  p9/p18: 1.089 s
print(ellpadicfrobenius(E,5,3))      # matrix mod 5^3           p9/p18
print(msinit(65428,2))               # overflow @1GB, 30.046 s  probe run
print(ellpadiclambdamu(E,5))         # overflow @1GB, 23.891 s  boundary2
e = ellinit("17a1")                  # N=17 feasibility chain   p14/p22: <0.25 s
print(ellpadicL(e,5,1,0,0,1))        # 4 + O(5)
print(ellpadicbsd(e,5,8))            # [0, 1+O(5^8)]
```

Wall-time/exit record: p8 0.654 s/0; p9 300.06 s/124 (probes 1–8 complete, probe 9 killed);
p13 300.05 s/124 (E2,E3 complete, E4 killed); p15 0.166 s/0; p16 0.380 s/0; p17 1.183 s/0;
p18 1.089 s/0; p19 0.328 s/0; p20 0.188 s/0; p21 0.158 s/0; p14 0.189 s/0; p22 0.221 s/0;
msinit sweep and boundary2 as tabulated in §3.1–3.2. Cited (not re-run) prior evidence:
`evidence/padic_bsd_diagnostic_2026-12-27.md` (1/2/4 GB ellpadicL boundary; conductor-11
success 5+4·5²+4·5³+O(5⁵) in 6 ms; a₅/a₇ tables), `00_direct_session_progress.md`
(msinit(65428,2) overflow to 6 GB; saturation index 1).

**Bottom line:** the modular-symbols route to L_p at these conductors is resource-dead in
this environment (boundary: msinit feasible ≤20000 < 25000 ≤ targets at 1 GB; E4 also time-
blocked >300 s), the high-level entry points die in the same precomputation, and no
(p,n,r) is feasible on the four curves. The diagnostic therefore stands on: analytic order
3 + leading term (lfun route), the ≥50-digit BSD numeric of §5 (normalization §5.1/§7),
and the computable p-adic regulators/Frobenius of §6 — with BSD OPEN and no #Sha claim.