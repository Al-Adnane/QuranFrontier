# BSD sprint — consolidated final accounting (2026-12-27)

Ten agents, two server restarts, one coordinator. BSD remains **OPEN**. Nothing committed.
This is the honest bottom line, including where the sprint did **not** deliver.

**Addendum (post-first-draft, all coordinator-verified):**
- Agent 2's re-dispatch completed and **removed its own blocker**: the explicit degree-3
  isogeny φ:E→E₂ is now derived and verified as rational functions
  (u=(12x³+49x²−588x+588)/12x², v=(2y−7x+7)(x³+49x−98)/2x³; ker φ=⟨(0,0)⟩; quotient
  invariants match E₂). The Selmer box / dim_F₃ bound is still **not computed** — the
  per-d local-solubility table is mechanical but unrun. `02_phi_descent.md` (155 lines)
  supersedes the rigorous-stop version; prior versions in `reconciled_current/`.
- **Leading odd-`Ш[3]` candidate found and verified: N=201042** =
  `[1,−1,0,−3516,81116]` — rank 3, torsion **Z/3**, s=0, w=−1, **2 isogeny classes
  (rational 3-isogeny)**, j=6594961443777/1434596 (coordinator PARI run, 2026-12-27).
  First curve in the sprint that is rank 3 AND has a rational 3-isogeny — the one
  setting here where a φ-descent `Ш[3]` bound is plausibly reachable in PARI.
- **05 memo discrepancy resolved:** the on-disk `05_second_batch.md` (N=201042, general
  Weierstrass census) is the *correct and more valuable* record; agent 5's re-dispatch
  report (278532/44860/90644) searched a narrower short-Weierstrass box and missed it.
  Both candidate sets independently verified by the coordinator; 278532/44860/90644 are
  real but have no 3-isogeny (obstructed like cycle-1).
- **Agent 5 second-batch run completed (both runs now in); candidates coordinator-verified:**
  - **N=201042** `[1,−1,0,−3516,81116]`: rank 3, torsion **Z/3** (generator (37,7)), s=0,
    w=−1, **rational 3-isogeny** (2 classes), odd Tamagawa c₃=c₁₇=3. Breaks *both* cycle-1
    patterns (has a rational 3-isogeny AND nontrivial odd c_p). Primary φ-descent target.
  - **N=308691** `[0,0,1,306,2135]`: rank 3, torsion Z/3, s=0, w=−1, rational 3-isogeny
    (2 classes), c₃=c₃₇=3. Second viable target.
  - **N=5077** `[0,0,1,−7,6]` = 5077.a1: smallest-conductor rank-3 curve over Q; rank 3,
    torsion 1, no 3-isogeny — the calibration anchor (cf. plan item C1, Bühler–Gross–Zagier).
  - Rank-3 begins at conductor 5077; N≤3000 sweeps reached max analytic rank 2.
- **#Sha normalization UNRESOLVED for the second batch (agent 5's honest flag):** its
  independent BSD-quotient floats give 12.000… for 5077 and 201042 but a different value
  for cycle-1 (−16,1), so the real-period/regulator normalization is not pinned by these
  floats; **no `#Sha` value is asserted** (numerical only). Consistent with the grid's own
  caveat that cycle-1 `#Sha_pred=1` is "a consistency reading, not a pinned cardinality,"
  but it means the second batch's `#Sha_pred` is genuinely open, not 1. Resolving the
  Ω-vs-Ω+ / short-vs-general-Weierstrass normalization is a prerequisite to any #Sha claim.

## Headline verdict

The sprint **did not produce a new `Ш[3]` theorem, a Selmer bound, or a p-adic BSD
leading term.** Every route to odd-primary `Ш` is obstructed in PARI/GP 2.19.1 absent
Magma/Sage. What it *did* produce: a hardened certification of the rank-equality theorem,
rigorous obstruction proofs, a parity constraint, saturation bounds, working tooling, and
— critically — it **caught and corrected a partner misidentification that the coordinator
had propagated.** Knowing precisely what is out of reach is the real output.

## Goal-by-goal scorecard (against the 2026-12-27 plan)

| Goal | Outcome |
|---|---|
| Lock in the certified rank-3 theorem | **DONE + hardened** (H1 rigorous \|Γ\| bound; all four balls exclude zero, overlap G4) |
| Prove an odd-primary `Ш` descent result | **NOT DONE** — φ-descent rigorous-stopped (agent 2); φ̂ needs μ₃-coverings + Cassels–Tate (agents 2/3); cycle-1 four hard-obstructed (agent 8) |
| Test p-adic BSD at rank 3 | **NOT DONE** — conductor-dead in PARI (agent 1); `ellpadicL` and `msinit` overflow for N ≳ 25000 |
| Push regulator/saturation to global | **PARTIAL** — index 1 for primes <10⁴ (all four), <10⁵ (two curves); no global proof (agent 4) |
| Second certified batch | **NOT CERTIFIED** — 3 rank-3 candidates with nontrivial odd Tamagawa found (agent 5), but no certified nonvanishing yet; all have irreducible ψ₃ (obstructed) |

## What is solid

- **Certified rank equality** (four curves, rank 3 = analytic rank 3): G0–G4 + **H1**
  rigorous Arb \|1/Γ\| bound (no 0.99 float factor). All four certified balls exclude zero
  and overlap G4. L‴(E,1) = 44.1789 / 46.5958 / 45.8761 / 101.7539.
- **Independent corroboration** (agents 1, 10): `lfuncreate`/`ellanalyticrank` confirms
  analytic rank 3 and BSD quotient = 1 to ≥50–60 digits (NUMERICAL, never PROVED, no #Sha
  claim). LMFDB + PARI `elldata` agree on every invariant for all five curves.
- **Parity constraint** (agent 10, Cassels 1962): *if* `Ш(E/Q)[3]` is finite — open at
  rank 3 — then `dim_F3 Ш[3]` is even and `#Ш[3]` a perfect square, so `Ш[3] ≅ Z/3` is
  impossible; smallest nontrivial 3-part is `(Z/3)²`.
- **Saturation** (agent 4): index 1 for primes <10⁴ (all four), <10⁵ ((−16,1),(−13,4)).
- **Tooling** (agent 9): `bsd_auto.py` (1127 lines, 9 bounded stages, refusal checks R1–R7),
  verified additive, 24 BSD tests green.
- **Track T** (agent 6): conditional theorem for N=65428, p=5, with H1/H2/H3 explicit;
  cites verified primary sources, flags unverifiable ones.

## What is obstructed (no theorem possible in PARI)

- **Cycle-1 four, odd `Ш[3]`** (agent 8): no rational 3-isogeny, ψ₃ irreducible (none over
  any field of degree <4), `polgalois=S₄`, all supersingular at 3, rank 3 beyond
  Kolyvagin/Rubin, parity only sees dim mod 2. Only general 3-descent via Magma/Sage.
- **Candidate E, odd `Ш[3]`** (agents 2/3): φ-descent rigorous-stopped (explicit isogeny
  φ:E→E₂ not closed in PARI); φ̂-descent needs μ₃-twisted 3-coverings + Cassels–Tate,
  absent from PARI 2.19.1.
- **p-adic BSD at rank 3** (agent 1): `ellpadicL`/`msinit` conductor-dead for N=65428–274784;
  method verified sound at N=11/17. Needs Sage/Magma or >6 GB.

## Corrections made (owned)

1. **Partner misidentification — propagated by the coordinator.** The candidate E's
   3-isogenous partner was stated (in the agent prompts, and "verified" by the coordinator
   against agent 3's memo) as `y²=x³−3577/48x+214669/864`, with agent 3's minimal model
   `y²+xy+y=x³−75x+242`. **Both are isomorphic to E** (j = −19061833/76 for E, that curve,
   and agent 3's model). The coordinator's "verification" of agent 3's E′_min was circular —
   it checked E's own invariants without computing j. **The true partner is
   E₂: y²=x³+(8183/48)x+1128421/864** (j = 228215687/438976, N=1862, rank 2, **trivial
   torsion**). Caught independently by agent 2 and flagged by agent 10; confirmed by the
   coordinator's j-invariant computation. Agent 3's memo now carries a correction banner;
   its structural obstruction survives (E₂[φ̂] ≅ μ₃, proved by agent 2) but its curve-specific
   numbers are for E, not E₂.
2. **Cohomology direction — the prompts had it backwards.** For the rational-kernel φ,
   `H¹(Q,E[φ]) = Hom(G_Q, Z/3)`, which is **not** Q*/Q*³ (that is H¹(Q,μ₃)). The Q*/Q*³ box
   belongs to the **φ̂**-descent (kernel E₂[φ̂] ≅ μ₃). Agent 2 proved E₂[φ̂] ≅ μ₃ and fixed
   this. The original prompts' "E[φ] rational ⇒ H¹=Q*/Q*³" was wrong.
3. **Duplicate agent runs.** The coordinator re-dispatched agents 1, 6, 9, 10 whose
   background-results were already in flight (mistake: inferring "not done" from a missing
   file). Versions backed up (`agent01_v2/`, `agent09_v1/`, `06_track_t_memo_v1.md`); richer
   versions kept. No work lost.

## What would actually unblock the remaining goals

Magma or Sage — specifically `SelmerGroup(E,3)`, isogeny/3-descent, the Cassels–Tate
pairing, and p-adic L-function machinery (`ellpadicL` at these conductors, or Sage's
`E.padic_lseries`). Neither is installed; the box has 8.6 GB RAM and PARI overflows on
modular symbols for N ≳ 25000. Without one of these, odd-primary `Ш[3]` and the p-adic BSD
leading term at rank 3 are **not reachable in this environment.**

## File inventory (research_notes/bsd_10_agents/)

00_direct_session_progress.md (coordinator log) · 01_padic_modsym.md (335) ·
02_phi_descent.md (223, rigorous stop) · 03_phihat_descent.md (178 + correction banner) ·
04_saturation.md (84) · 05_second_batch.md (139) · 06_track_t_memo.md (448, + v1 backup) ·
07_H1_summary.md (68) · 08_cycle1_sha3_routes.md (158) · 09_auto_pipeline.md (165 + 3 json) ·
10_crosscheck.md (189) · agent01_v2/ · agent09_v1/ · 06_track_t_memo_v1.md.

Grid: `bsd_obligation_grid.json` digest `5973e689…` (regenerated after H1 + parity +
obstruction folds), `--check` ok, 24 BSD tests pass. `instrument_guard` still red on
`receipt_m16.md` (epoch 0 vs 1; rebuild fails check O2) — audit lane frozen per plan, and
nothing in the certified rank-equality theorem depends on it.
