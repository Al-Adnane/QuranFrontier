# Agent S — Global saturation / exact regulator for E1–E4 (cycle-1 rank-3): attempt, bounds reached, obstruction map

Date: 2026-12-27. Tool: `/opt/homebrew/bin/gp` (GP/PARI 2.19.1, released; arm64, GMP 6.3.0,
compiled Nov 14 2026). Constraints honored: 300 s cap per gp call; 8.6 GB machine shared with
other agents (load average ~8.5 during this session; one foreign gp process — an explicit-height
run `runE3.gp` in `…/opencode/lvalue` — was active for part of it; noted, not used, not cited);
scratch scripts and logs in `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/sat_agent_S/`.
Every number below comes from a logged run this session (log file named in place) or from the
local `gphelp` (PARI's own documentation, quoted), unless a prior agent's memo is explicitly cited.
**BSD remains OPEN. No global saturation is claimed or proven here.**

## 0. Bottom line

**(ii) Precise obstruction — no global-saturation certificate was reached, and none is reachable
in this gp build.** What *was* reached and verified this session:

1. **All four curves certified to B = 10⁵** — "[E(Q):G] has no prime factor < 10⁵", each by a
   fresh run this session (§2, §3): E3 and E4 are *new* bounds (were 10⁴); E1 and E2 independently
   re-verify the coordinator's 10⁵ with same-precision regulator ratios **exactly 1.000…0 to 50 digits**.
2. **Index is odd for all four curves** — `ellsaturation(Eᵢ,Gᵢ,2)` is a no-op with ratio exactly 1
   to 50 digits, and a control proves B=2 genuinely checks p=2 (§4). Together with the 2-descent
   spanning argument (§4), the 2-part of the index is completely settled: it is 1.
3. **Rank = 3, torsion = 1, root number −1, Sha[2] = 0 all re-verified** from `ellrank`/`elltors`/
   `ellrootno` semantics (§1) — the given data stands.
4. **Route (c) analytic numbers logged and cross-validated three ways** (§5): for E1,
   `lfun(E1,1,3)/3!/(ellbsd(E1)·Reg_G) = 1.000…0` to 60 digits; `ellperiods(E1)` real period
   W₁ = 1.31820342037803399003153712362282032677346734568486311026579 with
   `ellbsd(E1)/3 = 2·W₁` exactly (60 digits); grid `c_product = 3` (c₂=3; 11:I1, 1487:I1).
   Conditional structure: **#Sha = n²·(L'''/3!)/(ellbsd·Reg_G)**; with n = 1 this is the exact
   conditional prediction #Sha = 1 under BSD. Unconditionally it bounds nothing.
5. **Mordell–Weil sieve toolkit (route d) verified present and working in gp** (§6): `ellcard`,
   `ellinit(·,p)`, `ellmul`, `ellorder`, `elllog` (discrete log over F_q — *not* the complex
   elliptic logarithm), `ellordinate`. Demo computed end-to-end (E1 mod 7, p=3). But a sieve rules
   out one prime at a time; it cannot bound *all* primes, so it does not close globally.
6. **External corroboration (new): all four curves are in the local Cremona `elldata`** with
   generator lists generating *exactly the same groups* as ours (§7) — E2/E3 literally identical
   generator sets, E1/E4 unimodular changes of basis verified by exact integer relations. The
   elldata format carries **no index/saturation field**, so this corroborates the generator sets;
   it is not a saturation proof.
7. **Confirmed missing/broken in this build** (§8): `ellregulator`, `ellshafall`, `ell2descent`,
   `ellshaf` (undefined → t_POL); `qfminim` errors "incorrect type in qfminim (t_MAT)" on
   `ellheightmatrix` output and aborts `-f` scripts; no complex elliptic logarithm of a point is
   exposed; no p-descent for p ≥ 3. These are exactly the tools a global index bound needs.

What would close it (§9): Magma (`MordellWeilGroup`, proven saturation) or Sage + Cremona's
`mwrank` (neither installed here), or a from-scratch CPS/David implementation (weeks of explicit
constant bookkeeping, and the resulting bound may still not beat the 10⁵ sieve gap). Local
Cremona `elldata` + LMFDB are cross-checks (M0 territory), not proofs.

## 1. Task, definitions, and what the "M1 certificate" is

**"M1 certificate"** = milestone M1 of the consolidated Mordell–Weil certificate plan
(`specs/BSD_NEXT_STEPS_PLAN_2026-12-27.md`, §M): *"M1. Full saturation (= S1). Derive an explicit
index bound from a canonical-height lower bound, and choose the method (height lower bounds,
elliptic-logarithm reduction, LLL, or a Mordell–Weil sieve) before implementing. Cite each method
from its source, not from memory. Pass: for each basis, the bound shows index 1 at all primes, or
the index is found and reported."* This memo is the M1/S1 work product. Neither pass branch is
achieved: the bound does not show index 1 at *all* primes, and no index was found. §9 maps the
obstruction and what would close it.

Notation: Eᵢ: y² = x³+Aᵢx+Bᵢ, Gᵢ = ⟨P₁,P₂,P₃⟩ the `ellrank` generators, n = [E(Q):Gᵢ] the index.
Reg(G) = det of the Néron–Tate Gram matrix on G. If n > 1 then Reg_true = Reg(G)/n² (det-Gram
scaling; agent 04 §4, re-derived), so the BSD quotient satisfies #Sha = n²·#Sha_pred.

Re-verified given data (this session, s1/s15 logs):

| curve | (A,B) | N (`ellglobalred`) | `ellrank` | rank | `elltors` | `ellrootno` |
|---|---|---|---|---|---|---|
| E1 | (−16,1) | 65428 ✓ | [3,3,0,[(-4,1),(-2,5),(0,1)]] | 3 | [1,[],[]] | −1 |
| E2 | (−13,4) | 66848 ✓ | [3,3,0,[(-3,4),(-1,4),(0,2)]] | 3 | [1,[],[]] | −1 |
| E3 | (14,1) | 88024 ✓ | [3,3,0,[(0,1),(1,4),(4,11)]] | 3 | [1,[],[]] | −1 |
| E4 | (19,16) | 274784 ✓ | [3,3,0,[(1,6),(3,10),(28,150)]] | 3 | [1,[],[]] | −1 |

`ellrank` semantics (local gphelp, quoted): output [r₁,r₂,s,L] with **r₁ ≤ rank(E) ≤ r₂**; it
computes unconditionally C = rank of the 2-Selmer group, T = rank of 2-torsion, s = rank of
Sha[2]/2Sha[4], and r₂ = C−T−s with C = T+R+S (S = rank of Sha[2]). For our curves [3,3,0,·]
gives r₁ = r₂ = 3 ⇒ **rank = 3 exactly**; C = 3 = 0+3+S ⇒ **S = rank Sha[2] = 0**, hence
Sha[2^∞] = 0 (any 2-power-torsion element of order ≥ 4 has a square of order 2). Torsion 1 from
`elltors` = [1,[],[]]. These are machine-bounded facts (PARI 2-descent), as the grid labels them.

## 2. The sieve contract of `ellsaturation` in this build (gphelp, quoted)

Local help text: *"ellsaturation(E,V,B): … Return a new set W of the same length that generates a
subgroup H of E(Q) containing G and such that **[E(Q):H] is not divisible by any prime number less
than B**. The running time is roughly quadratic in B."*

So `ellsaturation` is a **prime sieve up to B**, not a global certificate — exactly the grid's
reading ("machine_bounded, NOT global"). Empirical semantics settled this session:

- **B=2 is not vacuous** (s9 control): fed the deliberately unsaturated basis
  ⟨2P₁,P₂,P₃⟩ (index 2 in G; Reg = 4·Reg(G) exactly, s3), `ellsaturation(·,·,2)` returns the
  original basis reordered, ratio exactly 1/4. So B=2 does check p=2, and the B=2 no-ops below are
  genuine 2-saturation certificates.
- **The tool does real saturation repair, including odd primes** (s3 oracle): ⟨3P₁,P₂,P₃⟩
  (Reg = 9·Reg(G) exactly) at B=10 → returns the original basis G reordered; ratio exactly 1/9.
  It recovered P₁ = (−4,1) from a basis containing 3P₁.
- Returned W may be reordered/re-signed (grid note confirmed): when W is literally the input list
  (E3/E4 at 10⁵), ⟨W⟩ = ⟨G⟩ and the guarantee applies to G directly; otherwise read the index off
  the regulator ratio (exact at fixed precision, §3).

Runtime reality on this machine (this session + agent 04 + coordinator): B=10⁴ ≈ 9 s/curve
(agent 04, all four); B=10⁵ ≈ 150–200 s/curve (coordinator ~150 s idle; this session ~200 s each,
E3+E4 run in parallel under load, both exit 0; E1/E2 exit 0); B=10⁶ > 300 s cap with stack ≥ 512 MB
(agent 04, no result). Quadratic-in-B per the docs ⇒ no meaningful push past 10⁵ inside the cap.

## 3. Sieve runs this session — all four curves to B = 10⁵ (logs s4, s5, s11, s12)

All runs: `default(parisizemax,1000000000)`, 5-component `ellinit`, `-f` file mode, stack warnings
16M→512M observed (normal at this B), exit 0.

| run | curve | Reg(G) (logged) | returned W | ratio | verdict |
|---|---|---|---|---|---|
| s4 | E3, B=10⁵ | 1.9816384270249490824556733800948479043 | [[0,1],[1,4],[4,11]] **== G₃ identical** | 1−1e−38 (mixed 38/50 prec) | no prime factor < 10⁵ |
| s5 | E4, B=10⁵ | 4.5665500349205851172268690718761125868 | [[1,6],[3,10],[28,150]] **== G₄ identical** | 1−1.7e−38 (mixed prec) | no prime factor < 10⁵ |
| s11 | E1, B=10⁵ | 0.93095692591106906065512136995578064150605454800892 (\p 50) | [[0,1],[-4,1],[-2,5]] (reordered) | **exactly 1.000…0 to 50 digits** (same prec) | no prime factor < 10⁵ |
| s12 | E2, B=10⁵ | 1.3607004670651470421227147444651081140892220175028 | [[-1,4],[0,2],[-3,4]] (reordered) | **exactly 1.000…0 to 50 digits** (same prec) | no prime factor < 10⁵ |

For E3/E4 the returned basis is *literally the input list*, so ⟨W⟩ = ⟨G⟩ and the doc guarantee
applies to G with no ratio argument needed. For E1/E2 both dets at \p 50 give ratio exactly 1.
The mixed-precision deviations in s4/s5 (1e−38, 1.7e−38) are the measurement noise floor of
`ellheightmatrix`, not index signal — any hidden n ≥ 2 would shift the ratio by ≥ 3/4.

**Noise-floor measurement (s10, E4 Gram):** `ellheightmatrix`+`matdet` is *deterministic at fixed
precision* (repeat differences exactly 0 at \p 50 and \p 80). Cross-precision differences:
\p 38 vs \p 50: rel −1.7426703750940412306e−36; \p 50 vs \p 80: rel −3.186183822264904554e−58.
So: same-precision ratio comparisons are exact to the stated digits; 38-digit dets carry
~1e−37…1e−36 relative error (this also explains the 1-ulp differences between agent 04's
…64152, s1's 60-digit …64150605…, and s13's …64151 for E1 — all the same number). The grid's
"1.000… to 38 digits" claims are safe; exact-1 claims at fixed precision (s9, s11, s12) are
decisive.

**Resulting certificate state (this session):** for all four curves, n = [E(Q):G] is 1 times an
integer whose prime factors are all ≥ 10⁵; combined with §4 (n odd), **if n > 1 then n ≥ 100003**.
This is a strictly stronger machine-bounded statement than the grid's current E3/E4 cells (10⁴);
recommend the coordinator update those two cells (I did not edit the grid, per constraints).

## 4. The 2-part of the index: complete, and it is 1 (s9 + spanning argument)

Runs (s9, all dets at \p 50, same precision both sides):

- Control: `ellsaturation(E1, ⟨2P₁,P₂,P₃⟩, 2)` → ratio exactly 1/4 ⇒ B=2 checks p=2 (§2).
- E1 B=2 on G: no-op, ratio exactly 1.000…0 to 50 digits (W reordered).
- E2 B=2 on G: no-op, ratio exactly 1 (W reordered). E3, E4 B=2: no-op, ratio exactly 1 (W == G).

**Spanning argument (why this is the complete 2-primary content).** E(Q) ≅ Z³ (torsion 1, rank 3 —
§1), so E(Q)/2E(Q) ≅ (Z/2)³ and G/2G ≅ (Z/2)³ (G ≅ Z³ free). The map G/2G → E(Q)/2E(Q) has
kernel (G ∩ 2E(Q))/2G, i.e. it is injective iff G is *2-saturated* (G ∩ 2E(Q) = 2G), and then —
same order — also surjective, i.e. E(Q) = G + 2E(Q). Then H := E(Q)/G (finite) satisfies H = 2H,
so the doubling map H → H is surjective, hence bijective (H finite), hence injective, so
H[2] = 0 and **n = |H| is odd**. The 2-saturation verified above is exactly injectivity, so the 2-descent
data determines the 2-part of n completely: it is 1. (Equivalently: the three generator classes
span Sel₂ = E(Q)/2E(Q) since Sha[2] = 0.) This is the *most* that 2-descent can give for
saturation; every remaining prime factor of n is odd and ≥ 10⁵, and excluding those needs
p-descent (absent), a per-prime Mordell–Weil sieve (§6), or height bounds (§8) — nothing in this
build goes beyond the sieve.

## 5. Route (c): analytic — exact and cross-validated, but conditional only (s1, s3)

`ellbsd(E)` exists in this build (gphelp: *"returns a real number c such that the Birch and
Swinnerton-Dyer conjecture predicts that L_E^(r)(1)/r! = c·R·S"*). Runs at \p 60 (s1, E1):

- `lfun(E1,1,3)` = 44.1788617425812836630112624237681161676539663339152482504816
- `ellbsd(E1)` = 7.90922052226820394018922274173692196064080407410917866159473
- Reg(G₁) = 0.930956925911069060655121369955780641506054548008915415775448
- **`lfun(E1,1,3)/3!/(ellbsd(E1)·Reg(G₁)) = 1.000…0` to 60 digits** (all zeros displayed).

Period leg (s3): `ellperiods(E1)` = [1.31820342037803399003153712362282032677346734568486311026579,
−1.30415445784177884006424310735484824704112038207376450772665·I] (normalized periods, τ = W₁/W₂
in the fundamental domain), and **`ellbsd(E1)/3` = 2·W₁ exactly to 60 digits**. With the grid's
`c_product = 3` (c₂ = 3; odd bad primes 11:I1, 1487:I1 — grid sha_pred cell), this says
`ellbsd(E1) = Ω·∏c_p` with Ω = 2W₁ = 2.63640684075606798006307424724564065354693469136972622053158,
agreeing with the grid's independent Arb real-period enclosure through its #Sha_pred = 1
(~51 digits) reading. Three legs agree: (i) my 60-digit ratio = 1; (ii) grid #Sha_pred = 1 at
~51 digits; (iii) ellperiods × 2 × c_product = ellbsd at 60 digits.

Also logged: `ellrootno` = −1 ×4 (s1); `ellcard(E1,p)` for p = 5,7,13,17,19,23 → 8,12,19,18,27,32
(s1/s8a), giving a₅ = 5+1−8 = −2, matching the grid's a₅ = −2.

**What this buys and does not.** The analytic side is exact and cross-validated, and the index
enters only through Reg_true = Reg(G)/n²:

    #Sha (BSD formula) = L'''(E,1)/3! · tors² / (Ω · Reg_true · ∏c_p) = n² · (L'''/3!)/(ellbsd·Reg_G).

So the grid's "#Sha_pred = 1" is *exactly* "#Sha = n²" conditional on BSD. No unconditional bound
on n follows from the analytic side — that would require knowing #Sha or an a priori upper bound
on the regulator, and BSD is the conjecture, not a tool. Route (c) becomes an exact conditional
prediction only once n = 1 is proved (which is what the M1 certificate is for). The certified
L'''(E,1) ≠ 0 receipts (G1–G4 + H1, `evidence/certified_lderiv/`, agent 07 summary) supply the
analytic-rank side of the M-plan; they say nothing about n.

## 6. Route (d): Mordell–Weil sieve — toolkit present and working, global gap remains (s8a, s8b)

Method (Sutherland; Stoll): if p | n, pick Q ∈ E(Q)\G with pQ ∈ G = ΣaᵢPᵢ (coset of order p in
E(Q)/G). For every good ℓ with p | #E(F_ℓ), reduction gives ΣāᵢP̄ᵢ ∈ p·Ē(F_ℓ) — a linear condition
on (aᵢ mod p) computable from the group structure of Ē(F_ℓ). Intersecting over enough ℓ can force
a ≡ 0 (mod p), i.e. Q ∈ G, contradiction ⇒ G is p-saturated.

Toolkit verified in gp this session (s8b): `ellinit([0,0,0,A,B],p)` works; `ellcard`; `ellmul`;
`ellorder(E,P,[N,factor(N)])`; `elllog(E,P,G,[N,factor(N)])` (discrete log); `ellordinate`.
Demo (s8a, E1, p=3, ℓ=7 — 3 | #E(F₇) = 12): manual enumeration mod 7 gives 11 affine points + O
= 12 = `ellcard` ✓; point orders listed; E(F₇) ≅ Z/12 cyclic with G = [4,1]; the table of kG
covers all points; reduced generators P̄₁ = (3,1), P̄₂ = (5,5), P̄₃ = (0,1) have discrete logs
(c₁,c₂,c₃) = (2,8,9) mod 12 — cross-checked two independent ways (manual table vs `elllog`,
identical); kernel of ψ₇: (Z/3)³ → E(F₇)/3E(F₇), a ↦ Σaᵢcᵢ mod 3, has 9 of 27 classes (18
excluded by this single prime). The mechanics are fully computable in this gp build.

**Why it does not close globally.** The sieve rules out *one prime p at a time*, and only when
enough ℓ's are collected that ∩ ker ψ_ℓ = {a ≡ 0 mod p}. n has no prime factor < 10⁵ already
(§3); ruling out every prime ≥ 10⁵ is impossible by any finite sieve. The sieve needs a prior
upper bound on the prime factors of n — exactly what is missing (§8). Where it would fit: *if* a
height-based bound B on the prime factors of n were obtained with B > 10⁵, the gap [10⁵, B] would
be closeable per-prime by this sieve (ℓ ~ p found by scanning; `ellcard` makes each test cheap —
all the local tools exist). That is a future-task note, not a closure.

## 7. External corroboration: local Cremona elldata contains all four curves (s13, s14, extract_elldata2.py)

Correction to an earlier in-session assumption: the elldata files are keyed by *leading conductor
digits* (`ell65.gz` covers 65000–65999), so all four conductors **are present** (an initial grep
for full conductor numbers was looking for wrong filenames). Format per curve:
[label, [a1,a2,a3,a4,a6], [generators]] — **no rank/torsion/Tamagawa/Sha/index field** in this
local version. Extracted blocks (raw, logged; reproducible with `extract_elldata2.py`):

- **65428** (6 curves in class): `65428d1` = [0,0,0,−16,1] = E1, gens **[[0,1],[−2,5],[4,1]]**.
  Our G contains (4,1): the line y = 1 meets E1 at (4,1), (−4,1), (0,1), and s13 verifies
  `(4,1)+(−4,1)+(0,1) = [0]` exactly ⇒ (4,1) = −(−4,1)−(0,1) ∈ G; regulator of Cremona's basis
  = 0.93095692591106906065512136995578064151 = ours within the 1-ulp 38-digit noise floor (§3).
  Same group, unimodular change of basis.
- **66848** (10 curves): `66848j1` = [0,0,0,−13,4] = E2, gens **[[−1,4],[−3,4],[0,2]]** —
  *identical set* to ours {(−3,4),(−1,4),(0,2)}.
- **88024** (1 curve): `88024a1` = [0,0,0,14,1] = E3, gens **[[0,1],[1,4],[4,11]]** — *identical,
  same order*.
- **274784** (2 curves): `274784a1` = [0,0,0,19,16] = E4, gens **[[1,6],[3,10],[9/4,67/8]]**.
  s14 verifies both inclusions with exact integer coefficients:
  (9/4,67/8) = −(1,6)−(3,10)−(28,150) and (28,150) = −(1,6)−(3,10)−(9/4,67/8)
  ⇒ same group, unimodular; regulators equal to 50 displayed digits
  (4.5665500349205851172268690718761125788563497171206, s13).

**Status of this evidence:** an independent published table lists full-rank (3-generator) bases for
all four curves generating *exactly our groups*. This corroborates that our generator lists are
complete (an incomplete list would generate a proper subgroup), and it is the M0/M3 cross-check
material for these conductors. It is **not** a saturation proof: the format records no index, and
the table's own saturation provenance is not documented in the local files. (Side observation, not
used: isogeny-class sizes are 6, 10, 1, 2 — the plan's S3 note "ellisomat returns an isogeny class
of size 1 for each of the four curves" is at best incomplete for E1/E2/E4.)

## 8. Routes (a) and (b): explicit height bounds and geometry of numbers — why they block here

**(a) CPS / David / Stroeker–Tzanakis route** (the route the plan's M1 names: "explicit index
bound from a canonical-height lower bound"). What a global certificate needs, and the state of
each piece in this build:

1. *Explicit upper bound H on ĥ of a basis of E(Q)* via the elliptic-logarithm method. Needs:
   (i) the Selmer side — `ellshafall`/`ellregulator`/`ell2descent` are **absent** (t_POL, s1;
   agent 04 §1 concur); (ii) the **complex elliptic logarithm** z(P) of a point — *not exposed*
   (`elllog` in this build is the discrete logarithm over F_q, s8b — the wrong function; no
   point→archimedean-log function exists; `ellzeta`/`ellwp` exist but no inverse is exposed);
   (iii) LLL on the z-lattice — `qflllgram` present ✓; (iv) David's/Stroeker–Tzanakis explicit
   constants — paper bookkeeping (David 1996; Stroeker–Tzanakis 1994).
2. *Explicit lower bound c(E) > 0 on ĥ of nonzero rational points* (David 1996) — paper work.
3. *Lemma chain* (for the record): if p | n, pick Q ∉ G with pQ ∈ G; the elliptic-log bound gives
   explicit coefficient bounds A(p) for pQ = ΣaᵢPᵢ, so p²ĥ(Q) = ĥ(pQ) ≤ 3λ_max·A(p)², and with
   ĥ(Q) ≥ c(E): **p ≤ √(3λ_max)·A(p)/√c(E)** — an explicit bound on every prime factor of n. If
   that bound were < 10⁵, n = 1 would follow against §3; if larger, the gap [10⁵, B] needs the
   per-prime MW sieve (§6).

Verdict: **not feasible in this build** — pieces (1i) and (1ii) are missing functions, and (1iv)/2
are the delicate constant bookkeeping agent 04 §5 flagged. Feasible in principle on Sage/Magma.
Observation (noted, not imported, not cited as a result): during this session another agent's gp
process (`runE3.gp`, cwd `…/opencode/lvalue`) was computing explicit-height machinery for E3
(resultants `binres`, archimedean bounds `archbound`/`c_inf`, naive-vs-canonical height checks) —
i.e. exactly pieces (1iv)/2 for this route. If that thread produces explicit constants, it feeds
this route; its claims are that thread's responsibility.

**(b) LLL / geometry of numbers — insufficient alone.** Re-verified (s2, s10): `qflllgram` on the
Gram matrices returns pure permutations/identity (E1: [0,1,0;0,0,1;1,0,0] — matches agent 04 §4),
so the descent bases are already LLL-minimal in their span; `qfminim` is **broken** ("incorrect
type in qfminim (t_MAT)" on `ellheightmatrix` output, and it aborts the `-f` script — s2), so
minimal-vector enumeration is unavailable regardless. Structural reason (agent 04 §4, re-derived):
a superlattice M ⊇ G of index n contains vectors outside G's span; LLL on the span cannot see
them. Quantitatively n² = Reg_G/Reg_M and any Minkowski-type bound on Reg_M from below needs lower
bounds on the successive minima of the *full* Mordell–Weil lattice — i.e. David's c(E) again.
Geometry of numbers alone gives no exclusion; the 2-descent spanning argument (§4) is the one
lattice-theoretic statement 2-descent *can* make, and it is fully exploited here.

## 9. Precise obstruction and what would close it

**The obstruction, in one sentence:** this gp build can verify "[E(Q):G] has no prime factor < B"
for B up to ~10⁵–10⁶ per curve (sieve, validated by oracle and control runs), and it can settle
the 2-part completely (n odd), but **no available tool produces an upper bound on the prime
factors of n** — the Selmer side (`ellshafall`), the complex elliptic logarithm, p-descent for
p ≥ 3, and working minimal-vector enumeration (`qfminim`) are all absent or broken, and the MW
sieve rules out primes one at a time without a prior bound.

What would close it, in order of practicality:

1. **Magma** — `MordellWeilGroup`/`RankInformation` with proven saturation implements the full
   CPS/Stoll machinery with verified constants; one command per curve. Not installed here
   (`which magma` → not found).
2. **Sage + Cremona's `mwrank`** — mwrank (Cremona) computes Mordell–Weil bases and reports an
   index; whether its index is *proven* saturated at these conductors should be checked against
   its documentation/source at install time (this memo does not assert it from memory). Sage not
   installed here (`which sage` → not found); [SUPERSEDED 2026-12-27: Sage 10.9 was installed on 2026-12-27 at ~/Applications/SageMath-10-9.app, off PATH; see research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md] installation is a separate owner decision.
3. **From-scratch CPS/David in gp** — possible in principle (§8 lists what exists: `ellcard`,
   `ellheightmatrix`, `qflllgram`, `lfun`, the whole F_q toolkit), but requires implementing
   complex elliptic logarithms + David's explicit constants from the papers: weeks of delicate
   work, and the resulting bound B may still exceed 10⁵, leaving a gap to sieve. Not recommended
   this sprint.
4. **External data (cross-check, not proof)** — local Cremona elldata: done, §7 (same groups, no
   index field). LMFDB / Cremona tables for the four conductors: the M0 novelty-check milestone's
   territory; if those tables carry proven-saturated bases, that is the practical "close" for the
   grid — cited as external evidence, with provenance, never as a proof produced here.

**Conditional payoff once n = 1 is proved** (for the grid/M-plan): with the exact regulator
Reg(G) = det Gram on the now-independently-corroborated basis (§7) and the logged identity
L'''(E,1)/3! = ellbsd(E)·Reg(G)·#Sha (verified to 60 digits for E1, §5), the grid's #Sha_pred cell
becomes the exact conditional statement **"#Sha = 1 (under BSD)"** with the exact regulator.
Until n = 1 is proved, the honest statement is:

> rank = 3, torsion = 1, root number −1, Sha[2^∞] = 0 (machine-bounded, §1);
> n = [E(Q):G] is odd and has no prime factor < 10⁵ (all four curves, this session; E3/E4 are new
> bounds); if n > 1 then n ≥ 100003;
> **conditional on BSD, #Sha = n²** — i.e. #Sha ∈ {1, n² : n odd, all prime factors ≥ 10⁵};
> global saturation and the exact regulator: **OPEN**.

## 10. Reproduction

Scripts + logs: `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/sat_agent_S/`:
`s1_probes`, `s2_qfminim`, `s3_oracle`, `s4_e3_b1e5`, `s5_e4_b1e5`, `s8a_mwsieve_demo`,
`s8b_fp_api`, `s9_b2_control`, `s10_noise`, `s11_e1_b1e5`, `s12_e2_b1e5`, `s13_elldata_basis`,
`s14_elldata_basis2`, `s15_tors`, `s16_isprime`, `extract_elldata2.py` (each `.gp` with matching
`.log`).
Run: `/opt/homebrew/bin/gp -q -f <file>` — never via stdin when `default(parisizemax,…)` is
present; single-line statements only (multi-line `for(…)` fails to parse — hit and re-recorded in
s13→s14); 5-component `ellinit([0,0,0,A,B])`; `qfminim` calls must be isolated (it aborts the
script on error).

## 11. What this does NOT establish

- No global saturation, no exact-regulator certificate, no #Sha value. **BSD remains OPEN.**
- The grid's `.saturation` cells stay `machine_bounded` in kind; only the bound for E3/E4 moves
  10⁴ → 10⁵ (recommend coordinator update; grid not edited here), and the odd-index statement
  (§4) is added for all four.
- The Cremona-elldata agreement (§7) corroborates the generator sets; it is not a saturation
  proof and cites no external provenance beyond the local files.
- Nothing here touches the Quran stack, the lens/governance layer, or any claim outside these
  four curves.