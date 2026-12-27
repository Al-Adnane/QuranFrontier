# 35 — Cycle-1 odd Ш[3]: obstruction re-assessment with Sage 10.9 installed (feasibility note)

Agent T6, BSD sprint. Date: 2026-12-27. Scope: re-assess the memo-08 obstruction for odd Ш[3] on the
cycle-1 four (E1–E4: y²=x³+Ax+B, N = 65428, 66848, 88024, 274784) and 5077a1 (N=5077) — no rational
3-isogeny, supersingular at 3, S₄ monodromy — now that **Sage 10.9 is installed off-PATH** at
`/Users/mac/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`
(`which sage` empty). Magma NOT installed (filesystem search: /Applications, ~/Applications, mdfind, `which` — all clean).
All runs logged with start/end times in `research_notes/bsd_10_agents/opencode/t6_sage3/` (probe00–probe12).
gp runs: sequential, `-q -s 1000000000`, timeout 300/call, per memo-19 rules. BSD remains OPEN; no #Sha claim.

**Bottom line: (a) odd Ш[3] for E1–E4/5077a1 CANNOT be computed with the installed tools — Sage's only
3-Selmer method is a Magma wrapper (verified to fail with no Magma present); PARI 2.19.1 has no 3-descent
at all. (b) Minimal additional tool: Magma (`ThreeSelmerGroup`); a from-scratch full-E[3] descent is a
weeks-to-months methods project, not a bounded task. Memo-08's obstruction stands, now verified against
the actual installed Sage; one refinement (F1): a 3-isogeny exists exactly over the degree-4 3-division
field — verified — but this does not unblock the Q-Selmer computation. (c) The Tier-2 "degree-8 3-descent"
item is unblocked in obstruction-note shape (this memo); implementation shape stays open. Prototype done:
bounded local data block for E1 at p=3 (probe11/12); H¹(ℚ₃,E[3]) itself NOT REACHED — no primitive exists.**

---

## 1. Task 1 — What Sage 10.9 / PARI 2.19.1 actually offer for 3-Selmer WITHOUT a rational 3-isogeny

Every capability below was verified by an actual run or source inspection; log files cited.

### 1.1 Sage `three_selmer_rank` — EXISTS, but Magma-only (verified failure)

- Method present: `dir(E)` for 5077a1 lists `three_selmer_rank` (probe01_api.log).
- Source (installed tree, `.../site-packages/sage/schemes/elliptic_curves/ell_rational_field.py`
  line 1784): `def three_selmer_rank(self, algorithm='UseSUnits')` — docstring: "Return the 3-selmer rank
  of this curve, **computed using Magma**"; body (lines 1827–1829):
  `from sage.interfaces.magma import magma; E = magma(self); return Integer(E.ThreeSelmerGroup(...).Ngens())`.
- **Empirical run** (probe02_threemagma.log, 13:21:38→13:21:50Z): `EllipticCurve('5077a1').three_selmer_rank()`
  → `TypeError: unable to start magma because the command 'magma -n' failed: The command was not found
  or was not executable: magma.`
- Algorithms offered by the Magma wrapper: 'Heuristic', 'FindCubeRoots', 'UseSUnits' (docstring). No
  Sage-native fallback exists.
- Tree-wide grep (probe logs + direct): the ONLY 3-Selmer implementation in the installed Sage tree is
  this wrapper. `three_descent`, `selmer_3`, `3-descent`: no hits anywhere.

### 1.2 Other Selmer/descent surface in Sage 10.9 — 2-primary or Iwasawa-bounds only

- `E.selmer_group`: **does not exist** — `AttributeError: 'EllipticCurve_rational_field_with_category'
  object has no attribute 'selmer_group'` (probe03_misc.log).
- `E.selmer_rank` (ell_rational_field.py:2839): **2-Selmer only** ("Return the rank of the 2-Selmer
  group"), via PARI `ellrank` or mwrank.
- `E.two_descent`, `E.simon_two_descent`, `E.mwrank_curve()`, `sage.libs.eclib.interface`: all 2-descent
  (eclib interface docstring: "including the 2-descent program mwrank"; eclib binary itself not installed —
  `local/bin` contains only `mwrank`).
- `sage/rings/number_field/selmer_group.py` (Cremona 2005–2021): **p-Selmer group of a NUMBER FIELD**
  (units/ideals modulo p-th powers) — not an elliptic-curve Selmer group. Not applicable.
- `sage/rings/.../gal_reps.py`: mod-p Galois IMAGE data only (`image_type`, `is_surjective`, `is_ordinary`,
  ramification checks) — no cohomology.
- Galois cohomology / Kummer theory for elliptic curves: **absent** (grep: "kummer" hits only
  hyperelliptic Kummer surfaces; "galois_cohomology/cocycle" hits only unrelated chain-complex code).
- `E.sha()` (sha_tate.py) — the three bounding methods, all blocked for these curves:
  - `p_primary_order(3)` (line 712): requires good ORDINARY reduction at 3 + surjective representation +
    auxiliary-prime condition. E1–E4 and 5077a1 are supersingular at 3 (a₃=−3; verified probe11/12) → ValueError path.
  - `p_primary_bound(3)` (line 767): docstring conditions include "If p = 3, then the reduction at 3 must
    be good ordinary or split multiplicative, and the rank must be 0" — fails twice over (supersingular, rank 3).
  - `bound_kato()` (line 1065): requires L(E,1) ≠ 0; rank 3 forces L(E,1)=0 → returns False.
  These match memo-08 §5 (Iwasawa route killed by supersingularity) — now confirmed in the installed Sage source.

### 1.3 Sage→Magma and Magma installation

- Sage cannot call Magma: the `magma.py` interface exists but requires the binary; verified absent by
  filesystem search (probe log note: `ls /Applications`, `ls ~/Applications`, `mdfind -name magma`,
  `which magma` — no hits; plus the probe02 TypeError).
- Sage's bundled PARI is **2.17.1** (probe03: `pari.version() == (2,17,1)`) — older than the sprint's
  homebrew GP 2.19.1; neither has any p>2 Selmer facility (next section).

### 1.4 PARI/GP 2.19.1 — no 3-descent facility (verified four ways)

1. **Direct calls** (probe08_gp_existence.log): `ellsha(E)`, `ellselmer(E)`, `ell3descent(E)`,
   `elldescent(E)`, `ellthue3(E)` → all `*** not a function in function call` (same failure signature as
   the missing `polresultant`/`poldiscriminant` recorded in memo 08 §1).
2. **Library symbols** (probe09_pari_symbols.log): `strings` on
   `/opt/homebrew/Cellar/pari/2.19.1/lib/libpari.dylib` — Selmer-related symbols are exactly
   `Selmer rank: %ld` (ellrank's 2-descent print), `liftselmer_cover`, `nf2selmer_quad` — all 2-primary.
   No 3-Selmer/3-descent symbol exists.
3. **Help index** (probe09): `?selmer` and `?descent` → `unknown identifier`.
4. **What does exist**: `ellrank` (2-descent; calibrated probe05 on 37a1 curves → [1,1,0,pt]; on E1 →
   [3,3,0,[[-4,1],[-2,5],[0,1]]], probe06 — rank 3 ✓ matches memo 08), `ellisogeny`/`ellisomat`
   (isogeny-based; `ellisomat(E1,3,1)` → single representative = E1 itself, invariants
   [c4=768, c6=−864, j=28311552/16357] — cross-checked against c4/c6/j of E1 — plus Mat(1): **no rational
   3-isogeny**, confirming memo 08/17), `thue`/`thueinit` (per-covering cubic Thue solvability — a
   solvability tool, NOT a candidate enumerator; memo 08 §3).

**Task-1 verdict: the memo-08 statement "needs Magma/Sage" resolves to "needs Magma". Sage-as-installed
has no 3-descent primitive; PARI has none. There is no installed-tool route to dim Sel₃(E) for E1–E4/5077a1.**

## 2. Task 2 — The full-E[3] / "degree-8" 3-descent route: what it requires, honest size

### 2.1 What "general 3-descent without a rational 3-isogeny" means mathematically

Without ker φ = ⟨T⟩ rational, the isogeny exact sequences 0→⟨T⟩→E→E/⟨T⟩→0 (which turn Sel^φ into unit/Thue
equations in a controlled way — the sprint's `sha3_isogeny_descent.py` machinery) are unavailable. One must
work with the full 2-dimensional F₃-Galois module E[3] and the Kummer sequence 0→E[3]→E→0:

- **Sel₃(E) = ker[ H¹(ℚ,E[3]) → Π_v H¹(ℚ_v,E[3]) ]**, local conditions = images of the local Kummer maps
  E(ℚ_v)/3E(ℚ_v) → H¹(ℚ_v,E[3]).
- **Local step** (no isogeny formula needed, but real work): at good v≠3, E(ℚ_v)/3E(ℚ_v) from reduction +
  formal group; at **v=3 — good SUPERSINGULAR for all five curves (a₃=−3)** — the formal group has height 2
  over ℚ₃ and the inertia action on E[3] is RAMIFIED: verified today (probe11): ψ₃ is irreducible over ℚ₃
  (no linear factors; ψ₃ mod 3 = 2), Newton polygon a single slope-1/4 segment ⇒ 3 is **totally tamely
  ramified (e=4, f=1) in the 3-division field**, v₃(disc K)=3 (=e−1, matching memo 08's nfdisc). This is
  where supersingularity bites the LOCAL computation — the [3]-map on a height-2 formal group and the
  ramified-inertia H¹(ℚ₃,E[3]) are delicate, not routine good-ordinary arithmetic. Additive reduction at 2
  (E1–E4) adds Kodaira-type local analysis. H¹(ℚ_v,E[3]) and the local Tate-duality pairings needed for
  certification have **no installed primitive** (Sage: no Galois cohomology; PARI: none).
- **Global step (the hard part)**: enumerate the classes of H¹(ℚ,E[3]) satisfying the local conditions, with
  a PROVABLY exhaustive height/discriminant bound — no rational line, no eigen-decomposition (F2: full
  PGL(2,3), now verified as full GL₂(𝔽₃) by Sage, probe11), so no decomposition to descend along. Magma's
  `ThreeSelmerGroup` embodies this (Cremona/Stoll-lineage algorithm development); a naive bounded search is
  not a proof. Per-class global solubility then reduces to cubic Thue/norm equations — over ℚ: PARI `thue`
  ✓; **over cubic number fields: no installed solver** (PARI `thue` is over ℚ), an extra implementation piece.

### 2.2 The "degree-8" phrasing

Grep of the repo (`research_notes/`, whole tree): **no definition of "degree-8 3-descent" exists** in any
memo or code. Two defensible readings: (i) the general full-E[3] (2-dim Galois module) 3-descent assessed
above — the standard "3-Selmer without rational 3-isogeny" computation that Magma's ThreeSelmerGroup
implements, and the only reading consistent with the Tier-2 description ("general ... 3-descent"); (ii) some
degree-8 extension/covering variant — no standard published method for p=3 found; would need the owner's
spec before assessment. **Flagged for owner clarification.** The assessment below covers (i).

### 2.3 Refinement of memo-08 (F1): the isogeny exists at degree 4 — verified, but does not unblock

Memo 08 (F1): no 3-isogeny over any field of degree < 4 (ψ₃ irreducible, S₄). Consequence worth recording
precisely: since ψ₃ has a root in K = ℚ[x]/(ψ₃) (degree 4), E[3] contains a Gal_K-stable line over K
(the line ⟨P_a⟩; the kernel point itself is NOT K-rational — verified: the y²-value at a root a is not a
square in K), so **E acquires a 3-isogeny exactly over its 3-division field**. Verified computationally
(probe12_refine.log, 13:37:33→13:37:58Z): `E1.base_change(K).isogenies_prime_degree(3)` → exactly **1
isogeny, degree 3**. This sharpens F1 (the obstruction is exactly "degree < 4") but does NOT unblock:
Sel^φ(E/K) ≠ Sel₃(E/ℚ); transferring requires the inflation–restriction correction
H¹(Gal(K/ℚ), E[3](K̄)) (Gal(K/ℚ) ≅ S₃, order 6 — non-trivial) and worse local analysis at 3, which is
now ramified (e=4) in K/ℚ. Recorded as a mathematical observation; the Q-Selmer obstruction is unchanged.

### 2.4 Honest implementation size

Components (each non-trivial, none installed):
1. Local Kummer theory for full E[3] at all relevant v, including the height-2 formal group at supersingular
   3 and ramified-inertia cohomology, plus H¹(ℚ_v,E[3]) and Tate-duality certification — weeks alone;
2. Provably exhaustive global enumeration of H¹(ℚ,E[3]) without an isogeny — the research-grade core
   (Magma's implementation represents years of algorithm development);
3. Per-class solvability over cubic number fields (no installed Thue-over-number-fields solver);
4. Certification to sprint standard (interval p-adics, independent rerun — memo-19 rules).

**Estimate: a general, certified, isogeny-free 3-descent is a weeks-to-months expert project — the
"significant methods advance" claim is real. Bounded to these five curves it is still ~2–6 weeks with no
completion guarantee. NOT a bounded project for this sprint.** Complications map: S₄ monodromy (F2) bites
the GLOBAL step (no decomposition, no rational line); supersingularity at 3 (F3) bites the LOCAL step at 3
(height-2 formal group + ramified inertia, both verified today) — i.e., both ends bite, and the local bite
at 3 is now quantified (e=4 total tame ramification, ψ₃ irreducible over ℚ₃).

## 3. Task 3 — Bounded prototype (done): E1 local data block at p=3, all Sage-verified

Step 1 found no complete 3-descent primitive, so no full prototype was possible; per the task's example,
the bounded prototype computed E1's local/global input data at p=3 (probe11_proto_E1.log 13:32:59→13:33:45Z,
probe12_refine.log) — everything a from-scratch implementation would start from, and the first verified
piece of the local condition at 3:

```
E1 = y²=x³−16x+1; conductor 65428; 3 ∤ N (good reduction at 3)
ψ₃ = 3x⁴−96x²+12x−256 (matches memo 08); irreducible over ℚ: True
K = ℚ[x]/(ψ₃): degree 4; Galois closure order 24, solvable ⇒ S₄ (matches polgalois [24,−1,5,"S4"])
v₃(disc K) = 3; v₃(poly disc ψ₃) = 3        (matches memo 08 nfdisc v₃=3)
ψ₃ mod 3 = 2 (nonzero constant); ψ₃ over ℚ₃ = unit × irreducible quartic (no linear factors)
  ⇒ E[3](ℚ₃) = {O} trivial; Newton polygon slope 1/4 ⇒ 3 totally tamely ramified (e=4) in K
E(ℚ) torsion = 1 ⇒ E[3](ℚ) = 0
#E(𝔽₃) = 7; a₃ = −3; a₃ ≡ 0 mod 3 ⇒ supersingular at 3 (matches memo 08)
mod-3 Galois rep: image = all of GL₂(𝔽₃) (Sage image_type(3)); not ordinary at 3
E1/K: exactly 1 three-isogeny (degree 3)  — the F1 refinement of §2.3
5077a1: conductor 5077, rank 3, isogeny class size 1 (no rational isogeny of any degree, matches memo 17),
        #E(𝔽₃)=7, a₃=−3 ⇒ supersingular at 3 like E1–E4
```

**H¹(ℚ₃,E[3]) itself: NOT REACHED as a computation** — no installed primitive computes it (Sage has no
Galois-cohomology module for E[3]; PARI none; verified §1). The prototype therefore documents the
building blocks and the exact point where a from-scratch implementation would begin. A documented negative
is the deliverable here; nothing above claims a Selmer dimension or a Ш value.

Integrity note (transparency): an initial gp probe used `ellinit([0,0,1,-16,1])` = y²+y=x³−16x+1 by mistake
(conductor 261469, rank 0 — probe04/05 logs); corrected to `[0,0,0,-16,1]` (probe06) reproduces memo-08
data exactly (N=65428, rank 3, analytic rank 3, L₁=44.1788…, ellisomat = 1 class). Calibration curves
(37a1, probe05) confirmed the `ellrank` output format [lower, upper, s, points].

## 4. Task 4 — VERDICT for the owner

**(a) Can odd Ш[3] for E1–E4/5077a1 be computed with INSTALLED tools (Sage/PARI, no Magma)? NO.**
Sage's only 3-Selmer method (`three_selmer_rank`) is a Magma wrapper — verified to fail with
`TypeError: unable to start magma ... not found`. `E.selmer_group` does not exist; all other Selmer/descent
surface is 2-primary or Iwasawa-bound-based (blocked: supersingular at 3, rank 3, L(E,1)=0). PARI 2.19.1
has no 3-descent facility (five direct-call probes, library-symbol scan, help index — all negative). The
sprint's isogeny machinery requires a rational 3-isogeny (absent; re-verified via ellisomat + Sage isogeny
class of 5077a1). No installed-tool route exists to dim Sel₃.

**(b) Minimal additional tool / does it change sprint claims?**
- **Magma** is the minimal addition: `ThreeSelmerGroup(E)` (algorithms 'Heuristic'/'FindCubeRoots'/'UseSUnits')
  is the standard tool and would answer dim Sel₃ directly: dim 3 ⇒ Ш[3]=0; dim 5 ⇒ Ш[3]≅(ℤ/3)² (which would
  contradict #Sha_pred=1 and force analytic-side re-examination — memo 08 §7). Caveat: Magma runtime on
  rank-3, S₄-monodromy curves is unknown without Magma installed; NOT REACHED.
- **From-scratch full-E[3] descent**: weeks-to-months (§2.4) — a genuine methods advance, not a bounded task.
- **Sprint claims**: unchanged. Memo-08's obstruction statement stands and is now STRONGER (verified against
  the actually-installed Sage, not assumed). F1 refined (§2.3: isogeny exists exactly at degree 4, verified)
  — sharpens but does not remove the obstruction. No #Sha claim; BSD remains OPEN.

**(c) Tier-2 portfolio item ("General degree-8 3-descent implementation/obstruction note")**:
unblocked **in obstruction-note shape**: this memo + memo 08 together form the rigorous negative/methods
contribution — verified tool absence (Sage 10.9 + PARI 2.19.1), pinned mathematical obstruction (F1 refined,
F2 full GL₂(𝔽₃), F3 quantified: e=4 ramification at 3), honest effort estimate, and a verified bounded local
prototype. The **implementation shape stays open**: it requires Magma (cheap path) or the weeks-to-months
from-scratch project (the methods-advance path). The phrase "degree-8" is undefined in repo materials (§2.2)
— owner clarification requested before any implementation scoping.

## 5. Probe ledger (integrity, memo-19 rules)

| log | time (UTC) | content |
|---|---|---|
| probe00_startup.log | 13:19:57→13:20:14 | Sage 10.9 boots; version string |
| probe01_api.log | 13:20:59→13:21:11 | dir(E): three_selmer_rank present; no selmer_group |
| probe02_threemagma.log | 13:21:38→13:21:50 | three_selmer_rank() → TypeError, magma not found |
| probe03_misc.log | 13:24:30→13:24:52 | selmer_group AttributeError; bundled PARI 2.17.1 |
| probe04_gp.log | 13:25:19→13:25:37 | GP 2.19.1; first (wrong-curve) probe — see §3 integrity note |
| probe05_calibrate.log | 13:26:29 | ellrank calibration (37a1 rank 1) |
| probe06_E1.gp.log | 13:28:18 | E1 correct: N=65428, rank 3, analytic rank 3, ellisomat=1 class, torsion 1 |
| probe07_help_ellisomat.log | — | ellisomat semantics (representatives + degree matrix) |
| probe08_gp_existence.log | 13:29–13:30 | ellsha/ellselmer/ell3descent/elldescent/ellthue3 all absent |
| probe09_pari_symbols.log | 13:31 | libpari symbols: 2-Selmer only; ?selmer/?descent unknown |
| probe10_proto_api.log | 13:31:10→13:31:23 | prototype API availability |
| probe11_proto_E1.log | 13:32:59→13:33:45 | E1 p=3 local data block (§3) |
| probe12_refine.log | 13:36:36→13:37:58 | 5077a1 data; E1/K 3-isogeny (F1 refinement) |

NOT REACHED: H¹(ℚ₃,E[3]) computation (no primitive); Magma runtime estimates (no Magma); the
"degree-8" variant (undefined in repo — owner spec needed); Sel^φ(E/K)→Sel₃(E/ℚ) transfer analysis
(§2.3, math only, no computation).
