# 26 — Parallel proof audit: SHA3_P3_PROOF and the referee-entry artifacts (2026-12-27)

Auditor: parallel-proof-audit subagent (BSD sprint), spawned to audit the artifacts a concurrent
session wrote to close the crux gaps flagged by memo 20. Scope is THOSE artifacts only:
`specs/SHA3_P3_PROOF_2026-12-27.md`, `evidence/SHA3_NOTE_README.md`,
`specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md`,
`evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`, plus the script
`tooling/sha3_isogeny_descent.py` and reproduction artifacts needed to check claims against them.
Memo 23 (Q2) audits the original descent package separately; this memo does not duplicate it.
Read-only audit: no file was edited. BSD remains OPEN; no #Sha claim is made here.

Integrity rules honored (memo 19): every quote below is verbatim from a file read this session
(path + section given) or from a source fetched this session (URL + access date given). No
invented computations or quotes. Tool-existence: `gp` at `/opt/homebrew/bin/gp` (used for one
trivial E5 verification, sequential, `-s 1000000000`); Sage 10.9 is installed off PATH at
`~/Applications/SageMath-10-9.app/...` (not needed for this audit; the README's provenance
correction is noted where relevant).

## 0. What was audited, and the bottom line

The concurrent session wrote a proof file (`SHA3_P3_PROOF_2026-12-27.md`) whose §1 sketches
Schaefer's local lemma and whose §4 writes out the exact-sequence squeeze, plus a referee README,
a frozen claim (ACTION_PLAN), and rank-1 controls. The audit question: do these CLOSE the two crux
gaps memo 20 §2/§7 flagged, or restate them?

**Bottom line: Argument A is CLOSED (proved, checkable steps). Argument B is bypassed (not
needed, not restated). The Schaefer citation is correct and verified. README claims (a), (b), (c)
are all TRUE per the script and proof file, with no material overstatement. The one real defect
found is a stale UNDER-claim: README line 21 and proof-file §6 still say the 11 split-(1,3)
controls are "not proved", which a same-day correction in CONTROLS_RESULT.md (supported by
`paper/checks/alpha_T_check.out`) supersedes. The frozen claim does not overclaim; proposed
additions are in §6.**

## 1. Argument A — CLOSED, grade PROVED

Memo 20 §2 (Argument A) and §7 item 4 flagged the identity
`dim E'(Q)/φE(Q) + dim E(Q)/φ̂E'(Q) = dim E(Q)/3E(Q) = r+1` as "stated, not proved; I could not
re-derive it as a theorem" (memo 20, `20_review_rank3_descent.md`, §7 item 4). The proof file now
derives it.

Exact passages where the argument is given (`specs/SHA3_P3_PROOF_2026-12-27.md`, §4 "The
dimension squeeze"):

> "The composite phihat o phi = [3] gives the exact sequence
>   0 -> E'(Q)[phihat]/phi(E(Q)[3]) -> E'(Q)/phi E(Q) -> E(Q)/3E(Q) -> E(Q)/phihat E'(Q) -> 0."

> "E'(Q)[phihat] = mu_3(Q) = 0, and dim E(Q)/3E(Q) = r + dim E(Q)[3] = r + 1. (In the family
> E(Q)[3] = Z/3; the torsion is recorded per curve.) Therefore
>   dim Sel^phi + dim Sel^phihat = r + 1 + dim Sha(E)[phi] + dim Sha(E')[phihat]."

> "The code's excess is the left side minus (r + 1). **Excess 0 forces Sha(E)[phi] =
> Sha(E')[phihat] = 0.** Finally, phi_* maps Sha(E)[3] into Sha(E')[phihat], with kernel
> Sha(E)[phi]. So Sha(E)[3] = 0, and symmetrically Sha(E')[3] = 0. No saturation of generators
> and no knowledge of E(Q) beyond its rank is needed."

Verification performed by this audit (by hand, elementary):

- **Exactness of the 4-term sequence.** Map `x' ↦ φ̂(x') mod 3E(Q)` is well-defined since
  `φ̂φ = [3]` gives `3E(Q) ⊆ φ̂E'(Q)`. Its kernel is
  `(E'(Q)[φ̂] + φE(Q))/φE(Q) ≅ E'(Q)[φ̂]/φ(E(Q)[3])` (if `φ̂(x') = 3z` then `x' − φ(z) ∈
  E'(Q)[φ̂]`; and `E'(Q)[φ̂] ∩ φE(Q) = φ(E(Q)[3])` since `φ̂φ(z) = 3z`). Image equals the kernel of
  the next map (`φ̂E'(Q)/3E(Q)`, using `3E(Q) ⊆ φ̂E'(Q)`). Cokernel `E(Q)/φ̂E'(Q)`. Exact. ✓
- **The sequence is a published theorem.** It is exactly equation (6.1) of Schaefer–Stoll, "How to
  do a p-descent on an elliptic curve", Trans. Amer. Math. Soc. 356 (2004) 1209–1231 (§6,
  `https://www.ams.org/journals/tran/2004-356-03/S0002-9947-03-03366-X/`, accessed 2026-12-27):
  `0 → E₀(K)[h₀]/h(E(K)[p]) → E₀(K)/hE(K) → E(K)/pE(K) → E(K)/h₀E₀(K) → 0` with `h = φ`,
  `h₀ = φ̂`, `p = 3`. So §4's key input is independently citable, not merely asserted. ✓
- **Dimension count.** With `E'(Q)[φ̂] = μ₃(Q) = 0` (automatic over Q: `x²+x+1` irreducible), the
  alternating sum gives `dim E'(Q)/φE(Q) + dim E(Q)/φ̂E'(Q) = dim E(Q)/3E(Q) = r + dim E(Q)[3]`. ✓
- **Cross-check against controls** (dimensions from `reproduce_sha3_note_run_2026-12-27.log`,
  block A): 1638j3 (r=0, split (0,3)) gives `dim E'(Q)/φE + dim E(Q)/φ̂E' = 1 + 0 = 1 = r+1` ✓;
  14a1 (r=0, split (1,0)) gives `0 + 1 = 1 = r+1` ✓. The identity holds on the controls where the
  Selmer dims are known.
- **Final kernel/image step.** For `x ∈ Sha(E)[3]`, `φ̂_*φ_*(x) = [3]_*(x) = 3x = 0`, so `φ_*(x) ∈
  ker φ̂_* = Sha(E')[φ̂]`; the kernel of `φ_*` on `Sha(E)[3]` is `Sha(E)[φ]` (since `E[φ] ⊆ E[3]`).
  Both zero ⟹ `Sha(E)[3] = 0`; symmetrically for `Sha(E')[3]`. ✓ (This is the step memo 20 §2
  already verified valid; §4 re-verifies it.)

**Grade: PROVED** — complete argument, checkable steps. This closes memo 20 §7 item 4. Caveats
(not defects): (i) the two Selmer exact sequences (`0 → E'(Q)/φE(Q) → Sel^φ → Sha(E)[φ] → 0` and
its dual) are stated as standard in §4 and not proved in the file — they are textbook (the φ-Selmer
sequence; cf. Schaefer 1996 and any descent reference), acceptable as cited standard facts; (ii)
the per-curve hypothesis `E(Q)[3] = Z/3` is used in "= r + 1" (the file hedges: "the torsion is
recorded per curve"); note the *implication* "excess 0 ⟹ Sha[3]=0" needs no torsion hypothesis —
if `dim E(Q)[3] ≥ 2` then `excess = (dim E(Q)[3] − 1) + dim Sha(E)[φ] + dim Sha(E')[φ̂] ≥ 1`, so
"excess 0" is impossible and the implication is vacuous; the family data (all excess 0) is
self-consistent only with `dim E(Q)[3] = 1` throughout, which the per-curve `torsion` field
records; (iii) this is a mathematical proof, not machine-verified.

The reviewer's own reduction to `dim E'(Q)/3E'(Q) + δ` (memo 20 §2) was a different, lossy route;
the 4-term-sequence route in §4 closes the gap. The reviewer's inability to re-derive is answered,
not contradicted.

## 2. Argument B — NOT ADDRESSED (bypassed; not needed)

Memo 20 §2 (Argument B) / §7 item 3 flagged the upper bound
`dim Sel₃ ≤ dim Sel^φ + dim Sel^φ̂` (local φ̂-Kummer compatibility "not closed") as stated-not-proved.

**The proof file never mentions Sel₃.** It neither proves, restates, nor relies on the upper bound.
Its route is Argument A's identity (now proved) plus the Cassels ratio; the conclusion `Sha[3] = 0`
follows without ever forming `Sel₃`. Memo 20's net ("the conclusion needs *either* the upper bound
(Arg B) *or* the identity (Arg A)") is therefore satisfied by Arg A alone, and Arg B's gap is not
a gap in the proof file.

Note for the owner (not a defect of the audited artifacts): the original verification file
(`evidence/sha3_isogeny_descent_verification_2026-12-27.md`, lines 15–17) still routes the
rank-3 curves through Argument B ("`dim Sel_3 <= 2 + 2 = 4 = rank + dim E[3](Q)`... hence
`dim Sha[3] = 0`"). That route remains stated-not-proved; it is superseded by §4 of the proof
file. Q2 (memo 23) owns the original package; this memo flags only that the two routes should not
be presented as co-equal.

## 3. Schaefer sketch and citations

**Citation: VERIFIED CORRECT.** Edward F. Schaefer, "Class groups and Selmer groups", J. Number
Theory 56 (1996) 79–114, arXiv:1507.08324 (`https://arxiv.org/abs/1507.08324`, accessed
2026-12-27). Lemma 3.8 exists and reads:

> "The order of the group A'(K)/φA(K) is |φ'(0)|^{-1} · #A(K)[φ] · #A'(K)/A'_0(K) / #A(K)/A_0(K)."

For elliptic curves `#A(K)/A_0(K) = c(A)` (Tamagawa number), so this is exactly the proof file's
Lemma 1 (`specs/SHA3_P3_PROOF_2026-12-27.md`, §1): "#B(K)/psi A(K) = ||psi'(0)||_K^{-1} *
#A(K)[psi] * c(B)/c(A)." Match confirmed.

A 2014 corrigendum exists (J. Number Theory 135 (2014) 390, doi 10.1016/j.jnt.2013.10.001; the
error was pointed out by Česnavičius and, per the arXiv v1 ack, "fixed in this version"). The
Lemma 3.8 statement verified here is from the corrected arXiv version. The printed corrigendum's
specific content: **NOT REACHED** (paywalled; not needed — the lemma statement is verified in the
corrected version).

**The §1 "Proof." is a CITATION-WITH-SKETCH (grade: SKETCH), not a full proof.** Its structure
follows Schaefer's actual snake-lemma argument (the `q(f) = #coker/#ker` device, formal-group
coordinates `A_n(K)`, index decomposition), and the cited lemma is correct regardless. But the
sketch has gaps:

1. "For n large, the formal logarithm is an isomorphism A_n(K) -> pi^n O_K" — needs the formal
   group isomorphic to Ĝ_a over O_K; true for good/multiplicative reduction, the additive case
   needs care (Schaefer's own proof states the analogous fact as a cited result).
2. The intermediate claim "The groups A~_ns(k) and B~_ns(k) have the same order... isogenous curves
   share split or nonsplit type, since they share a_p" (§1) is **not needed** by the actual Lemma
   3.8 (in Schaefer's proof the smooth-part factors cancel in the snake-lemma ratio), and its
   justification is incomplete at p = 3, where p | deg φ. Notably, Schaefer's own paper (the
   verified source) gives an example where 3-isogenous curves have **different component-group
   orders** at a bad prime: E: Y² = X³ − 189X + 1269 over Q₃₁ (split multiplicative,
   #E(Q₃₁)/E₀(Q₃₁) = 1) vs E′ = E/<φ>: Y² = X³ + 1431X − 12339 (split multiplicative, order 3)
   (Schaefer, arXiv:1507.08324, text following Lemma 3.8, accessed 2026-12-27). So "share a_p"-style
   reasoning needs care at p | deg φ. (The sketch's claim is about smooth parts #Ã_ns vs #B̃_ns, a
   different statement from component groups — but the justification given does not clearly cover
   p = 3.) The cited lemma itself is correct and verified; the sketch's weak intermediate step does
   not put it at risk.
3. The README's phrasing is honest about this: "proof sketched in the proof file, section 1"
   (`evidence/SHA3_NOTE_README.md`, "What is proved" bullet 2) — it says *sketched*.

**Other citations checked (bonus, both correct):**
- Cassels (§3; README bullet 3): J.W.S. Cassels, "Arithmetic on curves of genus 1. VIII. On
  conjectures of Birch and Swinnerton-Dyer", J. reine angew. Math. 217 (1965) 180–199,
  doi 10.1515/crll.1965.217.180 (`https://doi.org/10.1515/crll.1965.217.180`, accessed 2026-12-27).
  The Tamagawa-ratio / Selmer-ratio product formula is in this paper (Theorem 1.1 with equations
  (1.22), (3.4), per the secondary citations in Klagsbrun–Lemke Oliver and Kane–Thorne, accessed
  2026-12-27). Minor: the proof file says "Lemma" where the formula sits in Theorem 1.1 — trivial
  discrepancy, not a defect.
- "in the form used by Schaefer and Stoll" (§3): VERIFIED — Schaefer–Stoll, Trans. AMS 356 (2004)
  1209–1231, uses the Cassels Selmer-ratio formula in exactly the §3 form. A 2026 paper
  (Weiss–Zou, arXiv:2609.31330) likewise cites "[schaefer] Lem. 3.8" for the local Selmer ratio
  being the Tamagawa quotient, confirming the citation is the standard one.

## 4. README claims vs the script and proof file

Claims audited against `tooling/sha3_isogeny_descent.py` (sha256 6d8b48e0..., verified this
session) and `specs/SHA3_P3_PROOF_2026-12-27.md`.

**(a) "excess 0 ⇒ Sha(E)[3]=Sha(E')[3]=0 needs only the rank r, not generators or saturation, and
no finiteness hypothesis" — TRUE.** The squeeze is in proof-file §4 (quoted in §1 above); §4 ends:
"No saturation of generators and no knowledge of E(Q) beyond its rank is needed." The squeeze uses
the rank (via the excess definition and `dim E(Q)/3E(Q) = r + dim E(Q)[3]`) and the recorded
3-torsion; it proves `Sha[3] = 0` directly, with no finiteness hypothesis (the Selmer sequences
need no finiteness; `Sel^φ ⊆ (Z/3)^S` is finite). Minor wording nuance, not an error: "only the
rank r" omits the per-curve `E(Q)[3] = Z/3` hypothesis used in "= r + 1"; as shown in §1, the
implication is vacuously true when `dim E(Q)[3] ≥ 2`, so the hypothesis is not strictly needed for
the implication, only for the equation as written.

**(b) "Cassels-Tate is not used for excess-0 curves" — TRUE per the script.** The script computes
only the Cassels *ratio* formula (lines 307–313: `sum_c`, `ratio_exp`, `ratio_from_local`); there
is no Cassels–Tate pairing anywhere in `sha3_isogeny_descent.py`. Proof-file §6 agrees: "Excess-0
curves (the three named curves and the whole family): not used. Section 4 gives Sha[3] = 0
directly, with no finiteness hypothesis."

**(c) "local images realised exactly by sampled p-adic points at every prime of S; the size never
exceeded the formula (the code aborts if it does)" — TRUE, no overstatement.** Direction analysis
(the task's specific concern):

- The sampled span is a rigorous **lower bound** on the true image `alpha(E(Q_p))`: each sampled
  class is the class of an actual p-adic point, determined by finitely many digits — valuation +
  unit mod p for p ≠ 3, unit mod 9 for p = 3 (script `hdim`, `unit_class`, `class_vec`,
  `rational_class`, lines 148–181; sampling at O(p^24), lines 195–216). All are within the O(p^24)
  precision. A point with v(y) ≥ 24 would be skipped by the `ys[i]!=0` test, which only *lowers*
  the span (fails safe to INCOMPLETE, never to false exactness).
- Schaefer's Lemma 3.8 (verified, §3) gives `#image = formula` as an **equality**, not merely an
  upper bound.
- Span ⊆ image (image is a subgroup) and `#span = #formula = #image` ⟹ **span = image**. So
  "realised exactly" is justified, conditional on Schaefer — which the same README bullet cites.
  The task's caveat ("unless the formula is an upper bound AND the span meets it") is satisfied:
  here the formula is an equality and the span meets it. (Even an upper bound would suffice:
  span ⊆ image and #span ≥ #image force equality; only a strict lower bound would break it.)
- Abort/INCOMPLETE logic verified: script lines 286–287 `if len(sp) > need: raise RuntimeError(...)`
  (abort if the span exceeds the formula — which would contradict Schaefer); line 288
  `span_meets_formula = len(sp) == need`; line 329 conclusion "INCOMPLETE: a local span is below
  the formula size" when a span falls short. Fail-safe in both directions. ✓
- Memo 20 §7 item 5 had flagged sampling completeness as not fully machine-verified (only p = 37
  independently confirmed by random sampling). This is now closed for 237 curves by REPRO task 2's
  duality-completeness check (`evidence/sha3_repro_2026-12-27/REPRO_RESULT.md`, §5): "Both sampled
  spans are lower bounds, so they are both exact if and only if dim W_phi + dim W_phihat =
  dim H^1(Q_p, Z/3)" — local Tate duality (the two images are exact annihilators), independent of
  Schaefer. ✓

## 5. CONTROLS_RESULT.md — logged runs verified; calibration assessment

**Logged runs: VERIFIED.** In `evidence/sha3_positive_rank_controls_2026-12-27/`:
- `run.log`: "28 curves, 0 done, 28 to run / FINISHED / EXIT=0".
- `SHA256SUMS`: all 5 listed files re-verified OK this session (`shasum -a 256 -c`).
- `results.jsonl`: 28 lines. Programmatic check this session: **28/28** rows have `excess=2`,
  `spans_ok`, `parity_ok`, `rank=1`, `torsion=[3]`, conclusion starting "excess 2"; splits
  (0,4)×17 and (1,3)×11 — matches CONTROLS_RESULT.md's table and README line 21 exactly.
- `control_labels.tsv`: 28 labels, all with analytic Sha = 9; labels match `results.jsonl`.
- Script hashes: `sha3_isogeny_descent.py` = 6d8b48e0..., `sha3_family_run.py` = 775ba9ba... —
  identical to the family run's `INPUT_SHA256SUMS`, corroborating CONTROLS_RESULT.md's "both
  byte-identical to the family run" claim. ✓
- Reproduction log (`evidence/reproduce_sha3_note_run_2026-12-27.log`): "PASS on A 9/9, B 28/28
  and C 50/50", exit 0, and it records a negative test (block B FAIL on a removed label, block C
  FAIL on a flipped excess, exit 1) — matches README line 40. ✓

**alpha_T_check (the (1,3)-split correction): VERIFIED.** `paper/checks/alpha_T_check.gp` /
`.out` (read this session): the 11 checked curves are exactly the split-(1,3) controls; `.out`
shows `nonzero_class_found=1` for all 11 — 8 via `alpha(T) = 1/A3` not a cube (A3_cubefree ≠ []),
3 via a generator's y-class not a cube (296478o3, 344043j3, 395343g3). This supports the
CONTROLS_RESULT.md correction: "All 28 rank-1 controls are therefore proved by the descent alone,
with no finiteness assumption." The math checks out: a nonzero class in the 1-dimensional
Sel^φ̂ forces `Sha(E')[φ̂] = 0`, hence `dim Sha(E)[φ] = 2` and `Sha(E)[3] = Sha(E)[φ] = (Z/3)²`
via the §4 kernel/image sequence — no Cassels–Tate, no finiteness.

**STALE UNDER-CLAIM FOUND (the only real defect; conservative direction).** README line 21 and
proof-file §6 (last bullet) still carry the *pre-correction* statement about the 11 split-(1,3)
controls:
- README (`evidence/SHA3_NOTE_README.md`, "Calibration" bullet 2): "For the 11 with split (1, 3),
  the descent gives 1 <= dim Sha(E)[3] <= 2. Getting dim = 2 also needs Cassels-Tate plus
  finiteness of Sha(E)[3^inf], so those 11 are consistent with Sha_an = 9 but not proved."
- Proof file (`specs/SHA3_P3_PROOF_2026-12-27.md`, §6, last bullet): "those 11 controls are stated
  as consistent, not proved."

Both are superseded by the CONTROLS_RESULT.md correction (2026-12-27), which is supported by
`alpha_T_check.out` (verified above). This is an **under-claim** (the artifacts state *less* than
is now proved), so it is not an integrity problem — but the referee-entry artifacts are out of
sync with the controls result. **Owner action: sync README §Calibration and proof §6 with the
correction** (do not edit here; flagged for the owner).

**Calibration assessment (folded in).** Detection is now tested at:
- **rank 0**: 5 controls with Sha_an = 9 (1638j3, 1953g3, 2366d1, 4914n1, 5514a2), excess 2 each
  (repro log block A); plus 14a1 (Sha_an = 1), excess 0.
- **rank 1**: 28 controls with Sha_an = 9 and 3-torsion, excess 2 on 28/28 (verified from
  `results.jsonl`); all 28 proved by the descent alone per the correction.
- **rank ≥ 2: UNTESTED.** `evidence/sha3_family_2026-12-27/allbigsha_comparison.json` (read this
  session): 42 rank-≥2 entries in allbigsha, all with Sha_an = 4 (`rank_ge2_sha_values: {'4': 42}`,
  `rank_ge2_with_3_dividing_sha: []`); none in a family isogeny class. So no rank-≥2 curve with
  3 | Sha_an exists below conductor 500000, and detection at the family's actual rank cannot be
  calibrated end-to-end.

**What the rank-≥2 gap means for falsifiability.** The family result (Sha[3] = 0 for 3,827
rank-≥2 curves) cannot be falsified by an end-to-end positive control at rank ≥ 2 — there is no
such curve in the tables. If the pipeline had a rank-dependent failure mode (larger S, larger
(Z/3)^S space, more generator classes), the rank-0/1 controls would not catch it. Mitigants, in
order of strength: (i) the §4 squeeze is **rank-independent** — a theorem, machine-dependent only
through its inputs; (ii) per-curve input checks: every local span meets the formula at every prime
(FAMILY_RESULT.md: "sampled local span = Schaefer-formula size | every prime, every curve"), the
p = 3 inputs rechecked by Sage on all 3,827 curves with 0 mismatches
(`P3_FORMULA_CHECK.md`), ranks rechecked by `ellrank` on all 3,827 (lower = upper = table rank);
(iii) REPRO task 2's independent Selmer reconstruction (no Cassels ratio, no Schaefer, no
Tamagawa numbers) matches on 200 family curves + all 37 controls (237 curves), so for those 200
family curves the result does not depend on the cited lemmas at all. The remaining 3,627 family
curves rest on the original pipeline + the proved squeeze. This is an honest, stated limitation
(README "Open" item 1; CONTROLS_RESULT.md "Remaining gap"), **not an overclaim** — but the family
result's falsifiability at rank ≥ 2 rests on the per-curve input checks + the theorem + the 200-curve
independent reproduction, not on end-to-end controls.

## 6. Frozen claim (ACTION_PLAN) — overclaim assessment and proposed wording

The frozen claim (`specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md`, "The one claim (frozen)"; also the
manifest `claim` field) reads:

> "For all 3,827 Cremona curves of conductor < 500,000 with rank >= 2 and a rational point of
> order 3 (3,811 rank 2, 16 rank 3; 3,563 isogeny classes), the 3-isogeny descent gives excess 0,
> hence Sha(E)[3] = Sha(E/<T>)[3] = 0. This is conditional on the cited local formula (Schaefer),
> Cassels' Selmer ratio, ranks from two independent 2-descents (mwrank and PARI), and machine
> computation (PARI and Sage). The method is calibrated against 5 rank-0 and 28 rank-1 curves with
> analytic Sha = 9; it detected all 33. Not claimed: BSD, finiteness of Sha, #Sha = 1, or novelty
> of the method."

**Assessment: does NOT overclaim relative to what the proof file establishes.**
- "excess 0, hence Sha(E)[3] = Sha(E/<T>)[3] = 0" — supported by the proved §4 squeeze (§1 above).
- The condition list (Schaefer, Cassels, ranks, machine computation) is accurate; the §4 step is
  *proved*, not conditional, so omitting it from the condition list is correct.
- "calibrated against 5 rank-0 and 28 rank-1 curves... detected all 33" — accurate (verified §5);
  it does not claim calibration at rank ≥ 2.
- "Not claimed: BSD, finiteness of Sha, #Sha = 1, or novelty" — honest.

**Proposed corrections (for the owner; do not edit):**

1. *Transparency (recommended).* The frozen claim should state its own falsifiability limit, which
   currently lives only in README "Open" item 1. Append to the calibration sentence:
   "Detection at rank >= 2 is untested: no curve of rank >= 2 with 3 | analytic Sha exists below
   conductor 500000 (allbigsha_comparison.json)."
2. *Precision (optional).* Name the squeeze source so "hence" is not read as an assertion:
   "hence [by the exact-sequence squeeze proved in specs/SHA3_P3_PROOF_2026-12-27.md §4, using
   only the rank r and the recorded 3-torsion E(Q)[3] = Z/3, not generators or saturation, and no
   finiteness hypothesis] Sha(E)[3] = Sha(E/<T>)[3] = 0."
3. *Sync fix (not a claim change).* Align README line 21 and proof §6 with the CONTROLS_RESULT.md
   correction: the 11 split-(1,3) controls are proved by the descent alone (alpha_T_check), not
   "consistent, not proved" (§5 above).
4. *Proof-file clarification (optional).* In §4, note that "= r + 1" uses the per-curve hypothesis
   `dim E(Q)[3] = 1` (already hedged) and that the implication is vacuous when `dim E(Q)[3] ≥ 2`
   (§1 caveat ii).

**Proposed corrected frozen-claim wording (exact, for the owner):**

> "For all 3,827 Cremona curves of conductor < 500,000 with rank >= 2 and a rational point of
> order 3 (3,811 rank 2, 16 rank 3; 3,563 isogeny classes), the 3-isogeny descent gives excess
> dim Sel^phi(E) + dim Sel^phihat(E') - (r+1) = 0, hence (by the exact-sequence squeeze proved in
> specs/SHA3_P3_PROOF_2026-12-27.md §4, using only the rank r and the recorded 3-torsion
> E(Q)[3] = Z/3, not generators or saturation, and no finiteness hypothesis) Sha(E)[3] =
> Sha(E/<T>)[3] = 0. This is conditional on the cited local formula (Schaefer, J. Number Theory 56
> (1996), Lemma 3.8), Cassels' Selmer ratio (J. reine angew. Math. 217 (1965)), ranks from two
> independent 2-descents (mwrank and PARI), and machine computation (PARI and Sage). The method is
> calibrated against 5 rank-0 and 28 rank-1 curves with analytic Sha = 9; it detected all 33 (all
> 28 rank-1 controls are proved by the descent alone, per the CONTROLS_RESULT.md correction of
> 2026-12-27). Detection at rank >= 2 is untested: no curve of rank >= 2 with 3 | analytic Sha
> exists below conductor 500000. Not claimed: BSD, finiteness of Sha, #Sha = 1, or novelty of the
> method."

## 7. Verdict summary

| item | verdict | basis |
|---|---|---|
| Argument A (descent identity = r+1) | **PROVED** (closes memo 20 §7 item 4) | §4 4-term sequence = Schaefer–Stoll (6.1); exactness + dimension count verified by hand; cross-checked on controls |
| Argument B (Sel₃ upper bound) | **NOT ADDRESSED / bypassed** (not needed; not restated) | proof file never forms Sel₃; Arg A route suffices; original verification md's Arg B route superseded (Q2's scope) |
| Schaefer sketch (§1) | **CITATION-WITH-SKETCH (SKETCH)**; lemma correct | sketch follows Schaefer's snake-lemma structure but has gaps (formal log at additive reduction; unneeded "same order" smooth-part claim whose "share a_p" justification is incomplete at p=3); cited Lemma 3.8 verified |
| Schaefer citation | **VERIFIED CORRECT** | J. Number Theory 56 (1996) 79–114, arXiv:1507.08324, Lemma 3.8 statement matches (accessed 2026-12-27); 2014 corrigendum content NOT REACHED (paywalled), lemma verified in corrected arXiv version |
| Cassels citation | VERIFIED CORRECT | J. reine angew. Math. 217 (1965) 180–199; Selmer-ratio product formula therein (minor: "Lemma" vs Theorem 1.1) |
| README (a) squeeze needs only rank | **TRUE** (minor nuance re 3-torsion hypothesis) | §4 + script; implication vacuous if dim E(Q)[3] ≥ 2 |
| README (b) no Cassels-Tate for excess-0 | **TRUE** per script | script has no Cassels–Tate pairing; §6 agrees |
| README (c) images realised exactly | **TRUE, no overstatement** | span ⊆ image + Schaefer equality + span meets formula ⟹ span = image; abort/INCOMPLETE fail-safe; REPRO duality check closes completeness on 237 curves |
| CONTROLS_RESULT.md logged runs | **VERIFIED** | run.log FINISHED/EXIT=0; SHA256SUMS OK; 28/28 excess 2 (programmatic); script hashes match family INPUT_SHA256SUMS; alpha_T_check.out supports correction |
| Stale under-claim | **FOUND (conservative)** | README line 21 + proof §6 say 11 controls "not proved"; CONTROLS_RESULT.md correction (supported by alpha_T_check) proves them by descent alone; owner should sync |
| Frozen claim | **No overclaim**; proposed additions in §6 | "hence" supported by proved §4; condition list accurate; rank-≥2 untested is a stated limitation, not claimed |
| Overstatements found | **None material** | only staleness is an under-claim (README line 21, proof §6 re the 11 controls) |

BSD remains OPEN. No #Sha cardinality claim is made or supported by this audit. No file other than
this memo was created or modified.
