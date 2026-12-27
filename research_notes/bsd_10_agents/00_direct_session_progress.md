# BSD sprint — direct-session progress (2026-12-27)

Status log. The 10-agent parallel run produced **no output**: every subagent died with
`Free usage limit reached` (workspace quota, not a math failure). Fix is owner-side:
`/connect` → OpenCode Go → `/models`. This note records what was completed **directly**
in the coordinator session instead. BSD remains OPEN; nothing here proves BSD or `#Sha`.

## 1. p-adic BSD at rank 3 — both routes resource-blocked (Phase 1)

Goal was a non-obvious bypass of the known `ellpadicL` stack overflow. Tested the
overconvergent modular-symbols route `msinit → mspadicinit → mspadicmoments → mspadicL`.

| Route | Target | Result |
|---|---|---|
| `ellpadicL(E,5,n,0,0)`, E: y²=x³−16x+1 (N=65428) | n=1, s=0/1, r=0/3 | stack overflow at parisizemax = 1 GB, 2 GB, 4 GB |
| `ellpadicL(ellinit([0,-1,1,-10,-20]),5,5,0,0)` (conductor 11) | n=5 | **succeeds**: `5 + 4·5² + 4·5³ + O(5⁵)` in 6 ms |
| `msinit(65428,2)` (first step of the modular-symbols route) | weight 2 | stack overflow at parisizemax = 1 GB, 2 GB, 4 GB, **6 GB** (machine has 8.6 GB) |

Conclusion: the boundary is conductor/modular-symbol driven, not a broken function, and
**neither route reaches p=5 on these conductors in this environment**. Phase 1 needs
Sage/Magma or a >6 GB envelope. Recorded in the grid's `.padic_L` cells (2 blockers each)
and `evidence/padic_bsd_diagnostic_2026-12-27.md`. No leading term, order, or normalization
obtained; graded `UNMODELED`, never PROVED.

## 2. Saturation strengthened (Phase 3) — index 1 out to 10000 / 100000

The grid claimed `[E(Q):L]` has no prime factor < 100. Pushed `ellsaturation(E,L,B)`:

| Curve | B=1000 | B=10000 | B=100000 | index² (regulator ratio) |
|---|---|---|---|---|
| (−16,1) N=65428 | 132 ms | 3199 ms | 152520 ms | **1.000…** (38 digits) |
| (−13,4) N=66848 | 150 ms | 3016 ms | 150520 ms | **1.000…** |
| (14,1) N=88024 | 127 ms | 3765 ms | — | **1.000…** |
| (19,16) N=274784 | 199 ms | 3175 ms | — | **1.000…** |

All four: index 1 for primes ≤ 10000. Curves (−16,1) and (−13,4): also ≤ 100000.
Read off the **regulator ratio** `matdet(H_s)/matdet(H_L) = 1.000…`, not list equality —
`ellsaturation` returns a reordered/re-signed basis, so an earlier `s==L` flag of False for
(−16,1),(−13,4) was a comparison artifact, not a hidden index. Grid `.saturation` cells
updated to <10000 (all four) / <100000 ((−16,1),(−13,4)). Still machine-bounded, still
**not** a global saturation proof against arbitrary-height points.

## 3. Candidate 3-torsion structure pinned (Phase 2 prep)

Candidate for explicit φ-descent: **E: y² − 7xy + 7y = x³**, a-invariants `[-7,0,7,0,0]`,
N=1862, root number +1, torsion Z/3 = ⟨(0,0)⟩, rank 2 (saturated <100), rational 3-isogeny
to `E': y² = x³ − 3577/48 x + 214669/864`.

3-division polynomial: `3x⁴ + 49x³ − 147x² + 147x = x·(3x³ + 49x² − 147x + 147)`.
The rational root x=0 is the rational 3-torsion point. The cubic factor is **irreducible**
with Galois group **S₃** (order 6, `polgalois = [6,-1,2,"S3"]`). So `E(Q)[3] = Z/3` and
`E[3]` is a **non-split** extension: `E[φ̂] ≅ E[3]/E[φ]` is a nontrivial Galois module.
This confirms the φ̂-descent obstruction recorded in
`evidence/sha3_3isogeny_probe_2026-12-27.md`.

## 4. Negative 3-isogeny check on cycle 1 (Phase 2 Track 2B)

`ellisomat(E,3,1)` and `ellisomat(E,0,1)` both return 1 class for all four cycle-1 curves:
**no rational 3-isogeny, no rational isogeny at all**. Their `.sha_3` cells stay `UNMODELED`
with this recorded as part of the blocker. No 3-descent faked.

## 5. Grid state

`bsd_obligation_grid.json` regenerated, digest `135575c9…`, `--check` ok, 24 BSD tests pass.
Cells touched this session: `.rank_equality` (4, owner-approved CERTIFIED_NONVANISHING +
six caveats + G4 hashes), `.analytic_rank` (cross-reference), `.sha_3` (negative 3-isogeny),
`.padic_L` (p=5/7 correction + msinit boundary), `.saturation` (<10000/<100000).

## 6. E' (3-isogenous curve) invariants — φ-descent prerequisite

Computed directly with PARI/GP 2.19.1 (gp script 2026-12-27) on E': y² = x³ − 3577/48 x + 214669/864:

| invariant | value |
|---|---|
| conductor | **1862** (same as E, consistent with a 3-isogeny) |
| root number | **+1** |
| torsion | **Z/3**, rational generator (49/12, 7/2) |
| rank | **2** |
| rational 3-isogeny | **yes** — `ellisomat(E',3,1)` = 2 classes, degree `[1,3; 3,1]` (the dual φ̂) |

Subtle point for the descent: E' has a rational 3-torsion point, but it is **not** the
dual-isogeny kernel E'[φ̂]. If E'[φ̂] were pointwise rational then E[3]/E[φ] ≅ E'[φ̂] would be
a trivial module, forcing E(Q)[3] ⊇ Z/3×Z/3 — contradicting `elltors(E) = Z/3`. So E'[φ̂] is
Galois-**stable but not pointwise rational**, and the φ̂-descent Kummer map lands in a
*quadratically twisted* Q*/Q*³, not the plain one. This is the concrete form of the φ̂
obstruction and confirms the φ-descent alone cannot pin Sel_3(E).

Boundary hit: `ellsaturation(E',L,100)` / `ellheightmatrix(E',·)` error on this curve because
E' was fed as a non-integral (rational-coefficient) model. A minimal integral model is needed
before saturation/height on E' — flagged for agents 2/3.

## 7. The long pole — not done

**Explicit φ-descent / Sel^φ for the candidate, and the φ̂ / Cassels–Tate half.** This is
the first actual 3-Selmer / `Ш[3]` result the plan demands. It requires deriving the explicit
Kummer covering equations for the degree-3 isogeny and testing local solubility at the bad
primes, 3, and infinity — substantial, verifiable work that has **not** been started here.
PARI 2.19.1 has no built-in 3-descent; Sage/Magma are absent. Until it is done and
independently checked, no `Ш[3]` claim is made and `general.sha_finite_ge2` stays OPEN.
