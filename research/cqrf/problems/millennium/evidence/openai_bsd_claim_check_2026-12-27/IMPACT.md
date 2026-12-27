# Impact assessment: the external OpenAI/Sutherland BSD claim (2026-12-27)

Status: analysis only. Every consequence below is marked IF THE CLAIM HOLDS. This project has not verified the claim; two other agents are checking the formal statements and manuscripts. BSD remains OPEN in every project document until the owner decides otherwise. No file other than this one was edited.

The claim (as given to this task): math.mit.edu/~drew/openai-bsd/ (A. V. Sutherland, last updated 2026-12-24), repository github.com/openai/math at commit 25d68c071b48, scope document lean/docs/386.md. Lean-verified proofs of: (1) rank E(Q) = ord_{s=1} L(E,s) for every E/Q; (2) finiteness of Sha for every E/Q and for abelian varieties over number fields, with p-primary Selmer corank = Mordell-Weil rank for each p; (3) RH for elliptic-curve L-functions over Q; (4) full BSD over global function fields; (5) Tate conjecture for divisors on surfaces over finite fields. Not claimed: the BSD leading-coefficient formula over Q.

Sources read: sha3_family_2026-12-27/FAMILY_RESULT.md, paper/sha3_family_note.tex, specs/SHA3_NOTE_ACTION_PLAN, specs/SHA3_P3_PROOF, sha3_rank2_controls RESULT, sha3_positive_rank_controls CONTROLS_RESULT, specs/BSD.md, bsd_novelty_assessment_update, evidence/bsd_obligation_grid.json (55 cells), e5_cassels_tate_residual_ledger. No file named proof_ledger was found as a separate artifact; the ledger is the obligation grid plus the E5 residual ledger. (`bsd_evidence.json` exists; read only through the references in BSD.md.)

## 0. The one-paragraph answer

IF THE CLAIM HOLDS, it settles the weak form (rank) and finiteness of Sha, and it does not touch the numerical value of any Sha[p], nor the leading coefficient. Our Sha(E)[3] = 0 computation is not made redundant: finiteness never gave it, and the descent does not use finiteness (it gives Sha[3] = 0, and a 3-primary torsion group with trivial 3-torsion is zero, with no finiteness needed). What changes is (i) the context and the reading of "BSD stays OPEN" (see 1d, which needs an owner decision, because specs/BSD.md states BSD as exactly claim (1)); (ii) two assumptions our documents label "conditional" (finiteness of Sha; squareness via Cassels-Tate) would become consequences of the claim; (iii) two obligation-grid cells (general.rank_eq_an_ge2, general.sha_finite_ge2) would carry an "externally claimed" annotation.

## 1. What becomes redundant, what stays, what changes

### (a) "Sha(E)[3] = 0 for 3,827 curves"
- STAYS, in full. It is a specific vanishing of a specific finite group, obtained by descent with machine checks; finiteness of Sha does not give it. IF THE CLAIM HOLDS, the claim says nothing about which primes divide #Sha.
- STAYS: the argument in SHA3_P3_PROOF section 4 is already finiteness-free for excess 0. It does not become shorter.
- CHANGES (framing only): the family result goes from "partial computational data toward a conjecture whose finiteness is open" to "explicit data on a finite group known (by the claim) to be finite". Combined with ellrank s = 0 (Sha[2] = 0), IF THE CLAIM HOLDS, for each family curve Sha(E) is a finite group of order prime to 6, with order a square (see (c)). That is a slightly stronger sentence than the note now states, and it is conditional on the claim plus our conditional inputs.
- The note's statement "Nothing here bears on the finiteness of Sha ... or on BSD for these curves" stays literally true. The motivation sentences in the introduction (contribution toward BSD) would need a dated context sentence (section 3).
- Conditional inputs in the note (Schaefer lemma, Cassels ratio, ranks, PARI/Sage) are untouched by the claim. The direct Selmer cross-check (3,827 of 3,827) remains the strongest internal evidence.
- The p-parity backing (Dokchitser theorems) is a consistency check on local terms, not an ingredient of Sha[3] = 0. IF THE CLAIM HOLDS, parity follows from (1) and the functional equation sign, so the check remains as a code sanity check but its cited backing is no longer the only route.

### (b) "Rank checks against tables"
- Our family ranks come from Cremona tables (mwrank), checked by PARI ellrank (lower = upper = table rank on all 3,827 curves). These are already proved ranks by 2-descent plus explicit points. They do not depend on analytic rank at all. The descent needs only rank >= r (explicit points). So (b) is STAYS for the family.
- Where analytic rank enters: the bounded rank survey (438 curves, ellanalyticrank with a 2^-64 threshold), the 4 certified-nonvanishing rank-3 curves (grid cells rank_equality), and the E5 BSD quotient. IF THE CLAIM HOLDS, analytic rank = algebraic rank for every curve, so:
  - Any analytic-rank-based inference of the rank becomes unconditional (a proved rank r gives ord_{s=1} L = r, so L^(k)(1) = 0 for k < r and L^(r)(1) != 0 are consequences, not checks).
  - Numerical ellanalyticrank outputs are still numerical: a threshold-based zero is not a certificate. The claim makes the equality true; it does not turn a floating-point zero into a proof. A rigorous certificate of L^(k)(1) = 0 is replaced by the theorem; a rigorous L^(r) != 0 certificate (our Arb cells) becomes redundant as a proof of the rank statement but remains a valuable test of the L-function pipeline.
  - The bounded survey in BSD.md ("establishes the rank part for this finite family only") becomes redundant as evidence for the rank statement. It stays as a pipeline regression test.
- Nothing about (b) changes the descent.

### (c) Positive-rank and rank-2 detection controls (analytic Sha as oracle)
- These controls use "Sha_an" = L^(r)(E,1)/r! * #tors^2 / (Omega * Reg * prod c_p) as an oracle for the 3-part of Sha, and compare it with the descent excess. That is BSD-conditional by construction.
- Does weak BSD alone make "analytic Sha" an unconditional invariant? IF THE CLAIM HOLDS: partly. Then L^(r)(E,1) != 0 with r = rank is a theorem, so the quantity Sha_an is a well-defined positive real number for every curve, with the true rank and a true regulator (the regulator still needs a proved basis of E(Q)/tors, i.e. saturation, which the project handles per curve). That is all. What is NOT implied:
  - #Sha(E) = Sha_an(E) (the leading-coefficient formula; explicitly not claimed).
  - Sha_an is a rational number, a positive integer, or a perfect square (rationality is unproved at rank >= 2; Miller's BSD(E,3) includes it).
  - Any divisibility statement about Sha_an by 3 reflects Sha[3] (that is the prime-3 part of the formula).
  - Finite Sha plus known rank still gives no equation relating #Sha to an L-value. Finiteness is a bound-free statement about the group; the formula is an identity of numbers.
  So the controls stay what they are: consistency tests of the descent against a conjectural prediction. Their wording "BSD-conditional oracle" remains correct.
- What improves, IF THE CLAIM HOLDS: for the 11 rank-1 controls with split (1,3) and for the rank-2 detection controls, SHA3_P3_PROOF section 5 says pinning dim Sha[3] = 2 "rests on a finiteness assumption, so those 11 controls are stated as consistent, not proved." Finiteness (from the claim) plus the alternating Cassels-Tate pairing (p odd) gives #Sha[3^inf] a square, so dim Sha(E)[3] = 2 exactly. The statements become consequences of the claim plus our descent. They remain conditional on the claim.
- The 10 rank-2 oracle positives: the descent gives, unconditionally on BSD, excess 2, so Sha(E)[3] or Sha(E')[3] is nonzero for those curves (split (1,4) or (4,1)). That is a rank-2 nonvanishing statement the claim does not touch. It is not in the paper (spec decision 7: not changed without owner approval).

### (d) "BSD stays OPEN" in our documents and in the owner's standing rules
- Where it lives: the owner's global CLAUDE.md contains no BSD rule. The rule is in the project memory file project_bsd_track_state.md ("BSD stays OPEN in every document"), in the header of nearly every evidence file, and in the constraints of this task.
- DECISION POINT FOR THE OWNER (conflicting-source rule: do not resolve silently). specs/BSD.md "Statement" is the rank equality; its "What would count as a solution" is exactly claim (1) (a proof for every E/Q); its "Status basis" is "Clay lists it unsolved". IF THE CLAIM HOLDS, the statement written in BSD.md is claimed proved by an external group, while our "OPEN" rests on (i) Clay's list and (ii) this project's own non-verification. These are different grounds. Note (from memory, not checked here): the Clay problem text is, as I recall, the rank form; if that is right, the claim, if valid, would address the Clay statement itself, and what would remain "open" in the Clay sense is the prize process (publication, waiting period, committee), not the mathematics. This must be checked against the Clay statement before any wording is chosen.
- Recommendation: keep "OPEN" everywhere now (project has verified nothing), and add the dated external-claim note (section 3). If the owner later decides to record the split, use "BSD, rank part: externally claimed, not verified here; BSD, leading-coefficient formula over Q: open (not in the claim's scope)".
- Strict statement of what stays open regardless of the claim: the leading-coefficient formula over Q (#Sha = Sha_an, rationality of Sha_an), BSD for each specific curve's value, and every per-curve p-part (Sha[p] for specific p).

### (e) Novelty positioning in the note
- The positioning in the note ("computer-assisted family computation; method standard; no priority claim for the 8 curves below 5000; limited search") is not weakened by the claim. Finiteness theorems do not compute Sha[3].
- Possible indirect effects: (i) if the OpenAI work includes effective bounds or an algorithm for Sha, explicit Sha[p] tables might become less novel: check lean/docs/386.md for effectivity before assuming anything; (ii) a referee may ask why a "BSD-adjacent" computation matters if the rank part is settled; the note's answer is that it is explicit data on Sha[3] for named curves, consistent with the prime-3 part of the formula (not proved), which is what the claim omits.
- The abstract sentence "Nothing here bears on the finiteness of Sha, on #Sha = 1, or on BSD for these curves" should stay.

### (f) BSD obligation grid (evidence/bsd_obligation_grid.json, 55 cells; counts PROVED 30, OPEN 3, CONDITIONAL 6, DERIVED 4, UNMODELED 8, NUMERICAL 4)

Affected, IF THE CLAIM HOLDS (project status stays; propose a note only):
| cell id | current status | effect |
|---|---|---|
| general.rank_eq_an_ge2 | OPEN | externally claimed settled (claim 1). Project status unchanged until verified. |
| general.sha_finite_ge2 | OPEN | externally claimed settled (claim 2). Same. |
| general.parity | CONDITIONAL | would follow from (1) plus the functional equation sign ((-1)^rank = root number). Still conditional here. |
| general.p_part_an_le1 | CONDITIONAL | not covered: the p-part of the order formula is not in the claim. Unchanged. |
| general.full_leading_coefficient | OPEN | not covered. Unchanged; this is the open item. |
| curve(-16,1), (-13,4), (14,1), (19,16) .rank_equality (4 cells) | PROVED (machine, CERTIFIED_NONVANISHING) | still PROVED; the claim would make the equality a corollary of the proved rank; the certificate becomes an independent confirmation. |
| the same four curves .analytic_rank (4 cells) | PROVED | unchanged. |
| the same four curves .sha_pred (4 cells) | NUMERICAL | unchanged: a prediction, not #Sha. |
| curveE5.sha_3 | CONDITIONAL | unchanged. Blocked by the local-image completeness lemma (hand argument), which the claim does not address. |
| curveE5.selmer_phi, .selmer_phihat, .dim_Sel3_lower_bound | CONDITIONAL | unchanged for the same reason. |

Unaffected: general.analytic_continuation, general.rank_eq_an0, general.rank_eq_an1, general.sha_finite_an_le1 (all PROVED, theoretical); curve*.rank, .selmer2, .sha_2inf (DERIVED), .root_number, .saturation, .padic_L (UNMODELED), curve*.sha_3 (UNMODELED, four cells), curveE5.rank, curveE5.saturation.

Related ledger entry: e5_cassels_tate_residual_ledger assumes (1) Sha(E5) finite and (2) Cassels-Tate nondegenerate to get #Sha(E5) in {1, 25, 49, 121, ...} (square, prime to 6). IF THE CLAIM HOLDS, assumption (1) is discharged and the residual becomes a consequence (still conditional on the claim and on the E5 local-image lemma at 3). The E5 BSD quotient = 1 stays numerical; proving #Sha(E5) = 1 would need Sha[p] = 0 for every p >= 5, which neither the claim nor our pipeline provides.

Other pieces of the claim (RH for elliptic-curve L-functions, function-field BSD, Tate for surfaces) touch no obligation-grid cell. RH for L(E,s) is a different statement from the project's Riemann hypothesis track; the BSD->RH "shares_methods" edge in specs/BSD.md is unaffected.

## 2. What to build next

Cost scale: S = hours to 1 day, M = a few days, L = weeks or more.

### If the claim holds
1. Finish and circulate the Sha[3] family note (owner's Weeks 4 to 6 plan). Cost S. Value: highest; the only concrete, checkable output, untouched by the claim. Add one dated external-claim paragraph and the Cassels-Tate squareness remark for the (1,3) controls (section 3). This is the recommendation.
2. Run the remaining rank-2 queue from the detection-control generator (16,472 certified rank-2 curves with 3-torsion beyond the table range; 5,400 evaluated). Cost S to M (the descent takes seconds per curve). Value: moderate; extends the data from 3,827 to about 16,000 curves and may produce more rank-2 curves with Sha[3] != 0. Requires owner approval to change the note's scope. Not touched by the claim.
3. Per-curve Sha[p] database. Finiteness does not compute Sha[p]. Feasible now: p = 2 (ellrank s over the same families, cost S) and p = 3 for curves with a rational 3-isogeny (done for the family). p >= 5 with a 5-isogeny (rank >= 2, small family) is the next natural extension with the same method; cost M for porting the code; value low to moderate. A general p-Selmer for p >= 5 without an isogeny needs Magma or equivalent, which is not available here. Do not attempt.
4. Cassels-Tate pairing item for E5. IF THE CLAIM HOLDS its main purpose (avoiding the finiteness assumption) disappears; the residual becomes a consequence. Cost M to L; value low. Deprioritise. If the claim fails, it stays open and unchanged in value.
5. Leading-coefficient checks for individual curves (the part the claim leaves open). The pipeline exists (4 curves with Arb-certified L-values; E5 quotient 1). Extending to a table of certified intervals for Sha_an on rank >= 2 curves costs S to M and gives a clean statement: "the interval for Sha_an encloses an integer, with 3-part consistent with the descent." It is evidence, not proof: it proves neither rationality nor #Sha = Sha_an. For a single curve to prove the formula, Sha[p] = 0 would be needed for every prime p; no effective bound is available (unless lean/docs/386.md gives one: check). Value: moderate as data; zero as proof. Do it only for curves where Sha[3] and Sha[2] are already known.
6. Lean-side link. Only if the OAI project exposes Sha and Selmer definitions (check lean/docs/386.md and the repository). Then a bounded step could state our finite Selmer dimensions as Lean-checkable data against those definitions. Cost L (our evidence is PARI/Sage numerics; local Kummer images would have to be formalised); value uncertain. Do not start without confirming the definitions exist and are usable. Also, specs/BSD.md records "formalStatement: null" and warns of autoformalisation error: any proxy statement would repeat that risk.
7. Extending the 3-isogeny family: curves with a rational 3-isogeny whose kernel is neither Z/3 nor mu_3 (non-trivial quadratic character). The present family already covers every curve whose 3-isogeny kernel is Z/3 or mu_3, through its dual (both curves have the same conductor and rank). The twisted case needs a different Selmer construction. Cost M; value low.

### If the claim does not hold
1. Same item 1 (finish and circulate the note). Unchanged; here the note's finiteness caveats stay as written.
2. Cassels-Tate pairing for E5 and for the (1,3) controls becomes more valuable: it would give dim Sha[3] = 2 without a finiteness assumption. Cost M to L; value moderate.
3. Items 2, 3, 5 above unchanged. Item 6 (Lean) moot.
4. Keep the rank-2 detection data as the only unconditional rank-2 Sha[3] != 0 evidence.

### Recommendation
Do item 1 now, in both worlds. In parallel, ask the verifying agents one question: does lean/docs/386.md give an effective bound or algorithm for #Sha (or only finiteness), and does it define Sha and Selmer groups in a form usable from outside? That answer decides whether items 5 and 6 are worth any time. Do not build new infrastructure on the claim until it is independently verified; the Sha[3] family does not depend on it.

## 3. Proposed wording (proposed text only; no file edited)

Form to record: "external claim, not independently verified by this project".

A. For specs/BSD.md, under Status (append, keep the existing lines):
> External claim noted 2026-12-27, not independently verified by this project: A. V. Sutherland's page (math.mit.edu/~drew/openai-bsd/, last updated 2026-12-24) reports Lean-verified proofs, in the repository github.com/openai/math (commit 25d68c071b48, scope document lean/docs/386.md), of the rank part of BSD for every elliptic curve over Q and of finiteness of Sha. The scope document does not list the leading-coefficient formula over Q. This project has not checked the claim. The status above is unchanged: OPEN.

B. For the paper (sha3_family_note.tex), a sentence at the end of the introduction or in Related work:
> After this work was completed, an external claim of Lean-verified proofs of the rank part of BSD and of finiteness of Sha over Q was reported (Sutherland, math.mit.edu/~drew/openai-bsd/, 2026-12-24); we have not verified it and nothing here depends on it. Finiteness of Sha would not by itself give the vanishing of Sha[3] for the curves studied here, and the formula for the leading coefficient is not part of the claim.
Optional, only if the owner wants the Cassels-Tate point: "If Sha(E) is finite, the Cassels-Tate pairing is alternating for odd p and #Sha(E)[3^inf] is a square; for the 11 rank-1 controls with split (1,3) this would give dim Sha(E)[3] = 2."

C. For FAMILY_RESULT.md and the novelty assessment, a dated bullet:
> 2026-12-27 (external claim, not independently verified by this project): see evidence/openai_bsd_claim_check_2026-12-27/IMPACT.md. No result in this file changes. Sha(E)[3] = 0 for these curves is not implied by finiteness of Sha, and is not used by the claim.

D. For bsd_obligation_grid.json note field (cells keep their status; text only, to be added by the tool that owns the file, not by hand):
> Cells general.rank_eq_an_ge2 and general.sha_finite_ge2: external claim recorded 2026-12-27, not independently verified by this project; status unchanged (OPEN).

E. For e5_cassels_tate_residual_ledger, under "Conditional residual":
> External claim (2026-12-27, not independently verified): if finiteness of Sha over Q is proved as reported, assumption 1 above would hold; the list of possible orders would then follow from assumption 2 alone. Status here unchanged.

F. Owner decision to record later (not now): whether to split the standing rule "BSD stays OPEN" into "BSD rank part" and "BSD leading-coefficient formula". Until then the rule is unchanged.

## 4. Caveats on this assessment
- Everything about the claim's content is taken from the task description, not read from the source. Statements about what the claim implies assume it is true and as stated.
- The recollection about the Clay statement being the rank form is unverified.
- I did not re-run any computation. Quoted numbers come from the files named above.
