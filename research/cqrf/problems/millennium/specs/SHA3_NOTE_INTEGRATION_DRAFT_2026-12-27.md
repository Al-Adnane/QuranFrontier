# SHA3 note integration draft — exact text blocks for the owner (T5, 2026-12-27)

Agent: T5 (BSD sprint). This file is the ONLY file written; the paper, README, FAMILY_RESULT,
ACTION_PLAN and every evidence file are untouched — the owner (or the parallel session writing the
note) applies the blocks below verbatim. BSD remains OPEN; no #Sha claim is made or implied here.

Integrity rules (memo 19, binding): every drafted sentence traces to a source memo/file (path cited
per block); no new mathematical claims; no invented citations; verbatim quotes are marked as such.
Machine load note: this is a reading/writing task; no gp was run.

Pending-dependency legend (used as markers inside the blocks):

- **PENDING T1/memo 31** — agent T1 is re-checking the DD2011/CFKS parity citation chain
  (in flight; memo not yet on disk). Blocks touching the product-formula citation accept either
  verified chain: route A = CFKS (Coates–Fukaya–Kato–Sujatha, J. Algebraic Geom. 19 (2010) 19–97,
  Thm 2.3, as invoked in Česnavičius, Crelle 719 (2016), §1.13) or route B = DD2011 (Crelle 658
  (2011) 39–64, Thm 5.2/5.7, Cor 5.8 — the chain currently written into FAMILY_RESULT.md line 18
  and sha3_family_note.tex line 178). Sources: memo 25 §3c/§3d/§6; memo 26 §7; task brief.
- **PENDING T2/memo 32** — the duality theorem's citable source for the direct-method completeness
  step (memo not yet on disk).
- **PENDING memo 30** — the full-family direct-method run and its duality-sum completeness write-up
  (in flight; `evidence/sha3_direct_family_2026-12-27/` holds in-progress chunks aa–ae,
  `sel_phi_direct.py`, `compare_direct_vs_ratio.py`; no RESULT file as of this draft).

Verified-before-drafting facts (so the owner need not re-check):

- Memo 27's reconciliation wording is ALREADY APPLIED to
  `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` §3 (line 36, "Reconciliation (memo 27, 2026-12-27)…").
  Verified this session; NOT duplicated in Block 3.
- `evidence/SHA3_NOTE_README.md` line 21 is ALREADY SYNCED with the CONTROLS_RESULT.md correction
  (it states the 11 split-(3,1) controls are decided by the rational-point computation, "(The earlier
  Cassels-Tate route for these 11 is no longer needed.)"). Verified this session; Block 4 covers it
  as "no action" plus the two locations that are still stale.
- The six main 3827→3563 framing locations (memo 29 §3) all carry the framing:
  SHA3_NOTE_README.md L6; SHA3_NOTE_ACTION_PLAN L6; FAMILY_RESULT.md L23;
  sha3_family_note.tex L38/L51/L61/L170; SHA3_DATA_NOTE_DRAFT L70;
  bsd_novelty_assessment_update L41-area. Verified by grep this session.

---

## Block 1 — Prior-work paragraph (Miller 2011 + Cremona–Mazur 2000 + search-honesty sentence)

**Target location:** `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` §7 "Prior work" (currently L62–66:
has a Miller bullet and a Creutz–Miller/Miller–Stoll bullet, no Cremona–Mazur bullet, no
search-honesty sentence). Secondary target: the note's prior-work/references section in `paper/`
(the paper's abstract sentence at sha3_family_note.tex L38 already states the Miller rank restriction
and "make no priority claim" — no action needed there). The two long drop-in citation paragraphs
below are for the data note's citation/references apparatus (memo 22 §8 header: "ready to drop into
the data note").

### 1a. Compact consolidated prior-work paragraph (drafted; apply as replacement/extension of §7)

> Prior work. Miller (LMS J. Comput. Math. 14 (2011) 327–350, arXiv:1010.2431) proves BSD(E, p) for
> curves of conductor N < 5000 of analytic rank at most 1. The published Theorem 8.2 (p. 342) carries
> the rank clause explicitly ("If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then BSD(E, 3) is
> true"); the arXiv v3 statement of the same theorem (Thm 7.2) omits it; and the published scope
> sentence ("Throughout, E will denote an elliptic curve defined over Q of analytic rank zero or
> one.", p. 329), the achievement count 16714/16725 (= 7914 rank-0 + 8811 rank-1 isogeny classes,
> p. 342), and the paper's own statement that #X(Q, E)an "is not even known to be a rational number
> for a single curve such that ran(E/Q) > 1" (p. 328) together confirm that nothing is proved at
> rank 2 — the paper records only the approximate observation "Every rank-two curve in this range
> has #X(Q, E)an ≈ 1.000000" (p. 342). The label "1862" occurs nowhere in either version (text
> search of the fetched arXiv v3 and published PDFs, 2026-12-27), 1862a1 is not among the 31 curves
> of published Table 2 (all of rank 0, independently verified with PARI 2.19.1 + Cremona elldata),
> and 1862a1 has rank 2; consequently our conditional result is not anticipated by Miller 2011.
> Cremona–Mazur (Experiment. Math. 9 (2000) 13–28) list 1862A (= 1862a1, the Γ₀(N)-optimal curve of
> class 1862a), 2366E (= 2366e1), 4396C (= 4396c1) and 4655C (= 4655c1) as rank-2 "explanatory"
> congruent curves F with trivial analytic Š ("trivial X but Mordell-Weil rank 2", p. 14); that data
> is explicitly conditional on BSD (p. 13: "Let us therefore officially assume the truth of the
> Birch and Swinnerton-Dyer conjecture for the rest of this article") and based on an unchecked
> saturation assumption (p. 14: "We have only checked this in some cases"). It is therefore
> BSD-conditional analytic-order data for four family curves, not a proof or certified computation of
> Ш[3] = 0. Search honesty: these searches are limited — paywalled journals beyond the fetched items
> were not searched, MathSciNet was accessed only via web search, and the full texts of Miller–Stoll,
> Creutz–Miller, Creutz's thesis, Schaefer–Stoll (published), Groen–Top and the 2026 rank-2 papers
> were not read (abstracts/snippets only); absence of evidence from these searches is not proof of
> novelty.

**Rationale + source:** the Miller clause is a condensation of memo 22 §8.1 (quotes there are
verbatim from the fetched texts, logged memo 22 §1/§3/§9); the Cremona–Mazur clause is a condensation
of memo 22 §8.2 (verbatim quotes from the fetched PDF, logged memo 22 §1 #12, §7.3); the honesty
sentence condenses memo 22 §7.6 final paragraph and §9 NOT-REACHED list. No new claim: "not
anticipated by Miller 2011" is memo 22 §0 item 3 / §5 verdict; the conditional status is memo 17 §3
and memo 22 §6.

### 1b. Verbatim drop-in citation paragraph — Miller 2011 (for the data note's citation apparatus)

Source: `research_notes/bsd_10_agents/22_miller_2011_resolution.md` §8.1 — quote the following
paragraph VERBATIM (it is marked as a ready-to-drop citation there; quoted here as-is, including its
bracketed uncertainty note):

> Miller, R. L., "Proving the Birch and Swinnerton-Dyer conjecture for specific elliptic curves of
> analytic rank zero and one", LMS J. Comput. Math. 14 (2011) 327–350, doi:10.1112/S1461157011000180
> (arXiv:1010.2431v3). The published paper's main theorem restricts to analytic rank ≤ 1: Theorem 1.2
> (p. 328): "Suppose that E/Q is an elliptic curve of conductor N < 5000 and (analytic) rank at most
> one. If p is a prime such that E[p] is irreducible, then BSD(E, p) holds. If E[p] is reducible and
> the pair (E, p) is not one of the eleven pairs appearing in Table 10, then BSD(E, p) holds." The
> p = 3 case is Theorem 8.2 (p. 342): "If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then BSD(E, 3) is
> true." The rank hypothesis appears in the published statement; it is absent from the corresponding
> arXiv v3 Theorem 7.2 (arXiv p. 16: "If E/Q has conductor N < 5000, then BSD(E, 3) is true."), but the
> published version's proof, the paper's scope sentence ("Throughout, E will denote an elliptic curve
> defined over Q of analytic rank zero or one.", p. 329), the abstract's count ("16714 of the 16725
> such curves", where 16725 = 7914 rank-0 + 8811 rank-1 isogeny classes with N < 5000, p. 342), and
> the explicit statement that "#X(Q, E)an is not even known to be a rational number for a single curve
> such that ran(E/Q) > 1" (p. 328) — part (iii) of the paper's own Definition 1.1 (p. 327) — all
> confirm that the proved scope is analytic rank ≤ 1. For the 589 rank-2 isogeny classes with N < 5000
> the paper records only that "Every rank-two curve in this range has #X(Q, E)an ≈ 1.000000" (p. 342)
> — an approximate numerical value — and proves nothing. The label "1862" occurs nowhere in either
> version (verified by text search of the fetched arXiv v3 and published PDFs, 2026-12-27); 1862a1 is
> not among the 31 curves of published Table 2 (all of rank 0, independently verified with PARI 2.19.1
> + Cremona elldata on 2026-12-27), and 1862a1 has rank 2 (same source). Consequently our conditional
> result Ш(1862a1/Q)[3] = 0 is not anticipated by Miller 2011. [Uncertainty: the arXiv v3 statement of
> Thm 7.2 lacks the rank clause; we treat the published version as authoritative (peer-reviewed; its
> proof machinery — Thms 4.4, 5.1–5.4, Stein–Wuthrich — is rank ≤ 1 throughout). No erratum explaining
> the preprint→published change was located (NOT REACHED); the difference is documented here solely by
> comparison of the two fetched texts.]

### 1c. Verbatim drop-in citation paragraph — Cremona–Mazur 2000 (same section)

Source: `research_notes/bsd_10_agents/22_miller_2011_resolution.md` §8.2 — quote VERBATIM:

> Cremona, J. E., Mazur, B., "Visualizing elements in the Shafarevich-Tate group", Experiment. Math. 9
> (2000) no. 1, 13–28 (fetched PDF, 2026-12-27). Their Tables 1–2 list, for all optimal curves of
> conductor N ≤ 5500 with nontrivial analytic Š, "explanatory" congruent curves F; four F-entries
> involve our family: 1862A (= 1862a1, the Γ₀(N)-optimal curve of class 1862a, per LMFDB), 2366E
> (= 2366e1), 4396C (= 4396c1), 4655C (= 4655c1), each described as having "trivial X but Mordell-Weil
> rank 2" (p. 14). This data is explicitly conditional: "The values of the orders of X ... are in all
> cases the so-called 'analytic order' of X ... hence this data ... should be taken as conditional on
> this conjecture. Let us therefore officially assume the truth of the Birch and Swinnerton-Dyer
> conjecture for the rest of this article" (p. 13), and "for optimal curves of positive rank r, our
> claim that the analytic order of X is trivial is based upon the assumption that the r independent
> points we have ... do generate the full Mordell-Weil group modulo torsion ... We have only checked
> this in some cases" (p. 14). It therefore states BSD-conditional analytic-order data (Š_an = 1) for
> four family curves, not a proof or certified computation of Ш[3] = 0; our conditional Ш(E5/Q)[3] = 0
> result remains distinct in kind and status. [Uncertainty: whether the four remaining family curves
> (2666e1, 4123c1, 4123c2, 4355c1) appear anywhere in the paper as F-entries was not exhaustively
> checked beyond the tables and label greps; Miller's own paper cites Cremona–Mazur as "computations"
> (published p. 340).]

---

## Block 2 — Residual-gaps paragraph (what the note must state)

**Target location:** `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` §6 "Open before circulation"
(append as new items after L60) — or, equivalently, the note's Limitations section in `paper/`
(sha3_family_note.tex §\ref{sec:limitations}, items 1–6, which already cover conditional inputs,
direct-vs-ratio, no rank-≥2 detection, local types, standard method, review; the items below add the
NOT-REACHED/citation-chain specifics the paper does not currently state).

### Drafted text (apply verbatim)

> Residual gaps (stated for the record; none is a defect of the argument, each is a disclosed limit):
>
> 1. Cassels' original paper (J. reine angew. Math. 217 (1965)) was NOT REACHED (paywalled); the
>    Selmer-ratio formula is cited via Miller–Stoll, "Explicit isogeny descent on elliptic curves"
>    (arXiv:1010.3334, §6, reached), which attributes it to Cassels. The exact internal lemma/theorem
>    number within Cassels is unverified and is deliberately not numbered anywhere in this work.
>    (Memo 23 §3; paper/CITATION_CHECK.md L7 records the page-range situation: 180–199 per the
>    BES/Kane–Klagsbrun bibliographies vs 180–189 as printed in Miller–Stoll and Creutz–Miller.)
> 2. The standard book source for the exact sequence 0 → E(Q)/3E(Q) → Sel₃ → Ш[3] → 0 — Silverman,
>    *The Arithmetic of Elliptic Curves*, 2nd ed. (GTM 106), Ch. 10 — was NOT REACHED; the sequence
>    is cited via Miller–Stoll's introduction (reached) and re-derived step-by-step in memo 23 §4. A
>    community pointer ("pg. 331 onwards", 2nd ed.) exists but is unverified. (Memo 23 §4.)
> 3. The §1 "Proof." of `specs/SHA3_P3_PROOF_2026-12-27.md` is a citation-with-sketch (audit grade
>    SKETCH), not a full proof: two gaps are disclosed — (i) the formal-logarithm isomorphism claim
>    needs care at additive reduction, and (ii) the intermediate "same order for smooth parts" claim
>    is not needed by the cited lemma and its "share a_p" justification is incomplete at p = 3, where
>    p | deg φ. The cited lemma itself (Schaefer, J. Number Theory 56 (1996) 79–114, Lemma 3.8) is
>    verified in the author's corrected arXiv version (arXiv:1507.08324); the 2014 corrigendum's
>    printed content is NOT REACHED (paywalled) and was not needed. (Memo 26 §3; memo 23 §1.)
> 4. Ranks are machine-bounded: family ranks come from Cremona's tables (mwrank provenance) as lower
>    bounds witnessed by the tabulated generators, rechecked with PARI `ellrank` on all 3,827 curves
>    (lower = upper = table rank, 0 conflicts, s = 0 everywhere). Both are 2-descents —
>    implementations of the same method, not mathematically independent. (FAMILY_RESULT.md "Rank
>    provenance"; memo 23 §8; sha3_family_note.tex L180.)
> 5. Detection at rank ≥ 2 is untested: Cremona's `allbigsha` files (243,527 entries) contain 42
>    rank-≥2 entries, all with analytic Ш = 4, none with 3 | Ш_an and none in a family isogeny class,
>    so no end-to-end positive control exists at the family's actual rank; the family result's
>    falsifiability at rank ≥ 2 rests on the per-curve input checks + the proved squeeze + the 202-
>    curve direct reproduction, not on end-to-end controls. (Memo 26 §5; FAMILY_RESULT.md
>    allbigsha section; CONTROLS_RESULT.md "Remaining gap".)
> 6. The duality-sum completeness argument for the direct method (dim W_φ + dim W_φ̂ =
>    dim H¹(Q_p, Z/3), local Tate duality — the two images are exact annihilators, independent of
>    Schaefer; closed on 237 curves by REPRO task 2) is being extended to a full-family direct run;
>    that run is in flight. **PENDING memo 30** (evidence/sha3_direct_family_2026-12-27/ chunks in
>    progress; no RESULT file as of this draft). **PENDING T2/memo 32** for the duality theorem's
>    citable source. (Memo 26 §4(c); memo 28 §2.2; REPRO_RESULT.md.)

**Rationale + source:** each item above is traceable to the memo/section cited in it; nothing new is
asserted. Item 6's "closed on 237 curves" is memo 26 §4(c) quoting REPRO_RESULT.md §5; the
in-flight status of the full-family run is the task brief + the directory listing verified this
session (chunks aa–ae, no RESULT file).

---

## Block 3 — Effective-N paragraph (family framing + the "triply supported" correction)

**Target location:** the note's family-statement section and its rank-3 / named-curve discussion
(`specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` §8 — the family Effective-N sentence at L70 is already
correct and need NOT be re-added; what follows is the per-curve support-count correction for
201042o1 and 308691b1, for §3's rank-3 discussion or the note's named-curve section). The memo 27
reconciliation wording is already applied at §3 L36 (verified; not duplicated).

### 3a. Family effective-N sentence (already applied in the six locations — reference form)

Source wording (memo 29 §3, verbatim; already present at FAMILY_RESULT.md L23, README L6,
ACTION_PLAN L6, sha3_family_note.tex L61, DATA_NOTE_DRAFT L70, bsd_novelty_assessment_update):

> The 3,827 curves span 3,563 isogeny classes: the 264 same-class curves are dependent (duplicate)
> verifications, so the effective independent content is counted by classes — isogenies of degree
> prime to 3 induce isomorphisms on the 3-primary part of Ш, and each descent proves both sides of
> its 3-isogeny pair.

### 3b. Per-curve support-count correction (drafted; NEW — apply verbatim)

> Support counts for the two rank-3 named curves (the "triply supported" correction): runs sharing
> inputs are NOT independent verification paths, and the prose must state which axis each count
> uses. For 201042o1, Ш[3] = 0 rests on (1) the descent agent's computation; (2) the reviewer's
> fresh reproduction, which shares the script and is therefore a reproducibility axis, not an
> independent path; and (3) the reconciliation's independent lattice/local/ratio recomputation,
> which shares the gp build and some inputs. The true independent-path count is ≈ 2, with
> reproducibility on a separate axis. For 308691b1, the count is three computations — the descent
> agent, A-308691's independent exact script (a genuinely independent implementation), and the
> reconciliation — with no conflict between them (both Mordell–Weil bases are saturated, index 1,
> and the lattice is (2,2)). (Memo 28 §2.2; memo 27 §0/§6/§7. Recorded caveat for A-308691: its
> script uses h = 3 at 37/103, flagged in memo 20 §6; this affects its Selmer bookkeeping, not the
> lattice, and creates no side-1 conflict.)

**Rationale + source:** the independent-path/reproducibility/class-count distinction is memo 28 §2.2
(the worked 201042o1 example and the 308691b1 count are stated there); the 201042o1 verdict
(side 1 right; side 2's lattice wrong via an unsaturated E₂ basis of saturation index 3) and the
308691b1 no-conflict verdict are memo 27 §0/§6/§7; the A-308691 h=3 caveat is memo 27 §6. The
family sentence is memo 29 §3 (applied, verified).

---

## Block 4 — Sync-fix wording: the 11 split-(1,3) controls under-claim

**Status verified this session:**

- `evidence/SHA3_NOTE_README.md` line 21 — ALREADY SYNCED (states the rational-point computation in
  `paper/checks/alpha_T_check.out` decides all 11; "(The earlier Cassels-Tate route for these 11 is
  no longer needed.)"). **No action.**
- `specs/SHA3_P3_PROOF_2026-12-27.md` §6, last bullet — STILL STALE. **Action needed.**
- `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` §10 (L82) — STILL STALE (same under-claim inside the
  superseded-record draft). **Action needed if the owner keeps the draft as a record.**

### 4a. SHA3_P3_PROOF §6 last bullet — current text (verbatim, for the find/replace)

> - Excess-2 controls with split (1, 3): the descent gives 1 <= dim Sha(E)[3] <= 2. Pinning dim = 2 uses Cassels–Tate: the pairing is alternating for p odd, so if Sha(E)[3^inf] is finite its order is a square. That rests on a finiteness assumption, so those 11 controls are stated as consistent, not proved.

### 4b. Replacement (drafted; apply verbatim)

> - Excess-2 controls with split (1, 3): the descent gives 1 <= dim Sha(E)[3] <= 2. A rational-point
>   computation (`paper/checks/alpha_T_check.gp`, `.out`; correction of 2026-12-27 in
>   `evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`) shows
>   dim E(Q)/phihat E'(Q) >= 1 for all 11: for 8 of them alpha(T) = 1/A3 is not a cube; for the other
>   3 (296478o3, 344043j3, 395343g3), the y-class of a generator is not a cube. Hence
>   E(Q)/phihat E'(Q) fills the 1-dimensional Sel^phihat(E'), so Sha(E')[phihat] = 0 and
>   Sha(E)[3] = Sha(E)[phi] = (Z/3)^2 by the kernel/image sequence of section 4. All 28 rank-1
>   controls are therefore proved by the descent alone, with no finiteness assumption; the earlier
>   Cassels–Tate route for these 11 is no longer needed.

**Rationale + source:** the correction text is CONTROLS_RESULT.md "Correction (2026-12-27): all 28
controls are proved by the descent" (quoted there: "for 8 of them alpha(T) = 1/A3 is not a cube, and
for 3 of them a generator's y-class is not a cube (paper/checks/alpha_T_check.gp, .out). So
E(Q)/phihat E'(Q) fills Sel^phihat, Sha(E')[phihat] = 0, and Sha(E)[3] = Sha(E)[phi] = (Z/3)^2. All
28 rank-1 controls are therefore proved by the descent alone, with no finiteness assumption.");
memo 26 §5 verified alpha_T_check.out (nonzero_class_found=1 for all 11; 8 via alpha(T), 3 via the
generator y-class, naming 296478o3/344043j3/395343g3); memo 26 §6 item 3 is the sync instruction
("the 11 split-(1,3) controls are proved by the descent alone (alpha_T_check), not 'consistent, not
proved'"). This is an under-claim fix (conservative direction), not a claim change.

### 4c. SHA3_DATA_NOTE_DRAFT §10 (L82) — optional same-pattern fix (superseded-record draft)

Current fragment (verbatim): "11 with split (1,3), where dim 2 needs Cassels–Tate plus finiteness of
Sha[3^inf]". Suggested replacement fragment:

> 11 with split (1,3), where dim Sha(E)[3] = 2 is proved by the descent alone via a rational-point
> computation (`paper/checks/alpha_T_check.out`; 2026-12-27 correction in CONTROLS_RESULT.md).

---

## Block 5 — Trust-inventory placeholder for the direct-vs-ratio section (PENDING memo 30 / T2-memo 32)

**Target location:** `paper/sha3_family_note.tex` §Limitations item 2 (L295, "$\Sel^\phi$ is not
built directly in the main computation") and/or the data note's methods/trust section. This block is
a PLACEHOLDER: the full-family direct run is in flight (**PENDING memo 30**), and the duality
theorem's citable source is pending (**PENDING T2/memo 32**). Do not submit the trust inventory
until both land; the structure below is ready to receive the numbers.

### Drafted placeholder (apply verbatim, keeping the PENDING markers)

> Trust inventory, direct method vs ratio method (delta structure). For the curves where both Selmer
> groups were rebuilt directly over K = Q(ζ₃) — classes in K*/K*³ with local conditions realised by
> sampled points — the dependency structure changes as follows.
>
> - **Eliminated** (for those curves): the Cassels/Schaefer/Tamagawa chain. The direct rebuild uses
>   neither Cassels' formula, nor Schaefer's lemma, nor Tamagawa numbers. (sha3_family_note.tex
>   L295; REPRO_RESULT.md L51: "the directly built Sel^phi (approach (a)) agrees with the Cassels-
>   ratio value … This independently confirms the Cassels step and the local images on 237 curves".)
> - **Added:** one duality theorem — completeness of the local conditions via local Tate duality,
>   dim W_φ + dim W_φ̂ = dim H¹(Q_p, Z/3) (the two images are exact annihilators), which is
>   independent of Schaefer — **source PENDING T2/memo 32**; plus machine-checked dimension sums
>   (`compare_direct_vs_ratio.py`; agreement on every field of every tested curve).
> - **Unchanged:** rank/generators from the tables (mwrank provenance + `ellrank` recheck), PARI
>   arithmetic, sampled p-adic points for the local conditions, and software correctness.
> - **Coverage (current):** 202 distinct family curves (the 200-curve sample already contains
>   201042o1; 1862a1 and 308691b1 were added as named curves) + 6 rank-0 controls + 28 rank-1
>   controls + the 3 named curves (REPRO_RESULT.md L58; sha3_family_note.tex L295). For the other
>   3,625 family curves the result still rests on Cassels' formula (eq. \eqref{eq:cassels}).
> - **PENDING memo 30:** the full-family direct run (evidence/sha3_direct_family_2026-12-27/;
>   chunks in progress, no RESULT file as of this draft). When it lands, replace the coverage line
>   with the full-family count and re-state the delta as family-wide.

**Rationale + source:** the delta structure is exactly as specified in the task brief and grounded
in: sha3_family_note.tex L295 (direct rebuild, "without Cassels' formula, Schaefer's lemma or
Tamagawa numbers", 202/3625 counts); REPRO_RESULT.md L8/L51/L58 (237-curve agreement; 202-vs-200
correction; "The other 3,627 family curves were not rerun by this method" — corrected to 3,625 by
NUMBER_AUDIT/FAMILY_RESULT L56); memo 26 §4(c) (duality closure independent of Schaefer, on 237
curves); memo 28 §2.2 (DAG bookkeeping: runs sharing inputs are not independent paths). The
in-flight status of memo 30 and the absence of memo 32 on disk were verified this session
(`ls research_notes/bsd_10_agents/` shows memos through 29; the direct_family directory holds
INPUT_SHA256SUMS, SCRIPT_SHA256.txt, chunks aa–ae, sel_phi_direct.py, compare_direct_vs_ratio.py).

---

## Block 6 — "Claims we can submit" (consolidated; merges memo 24 §1 with post-memo-24 corrections)

**Target location:** the note's abstract/intro claim paragraph and any outreach/summary text
(replaces memo 24 §1's paragraph, `research_notes/bsd_10_agents/24_novelty_audit.md` §1, which is
stale in five respects — see the change list below).

### Drafted paragraph (apply verbatim)

> We report a reproducible, machine-bounded verification that Ш(E)[3] = Ш(E/⟨T⟩)[3] = 0 for all
> 3,827 curves in Cremona's tables with conductor < 500,000, rank ≥ 2 and a rational 3-torsion point
> (3,811 of rank 2, 16 of rank 3, spanning 3,563 isogeny classes; the 264 same-class members are
> dependent verifications, so the effective independent content is counted by classes), computed by
> φ/φ̂ 3-isogeny descent, with excess = 0 on all 3,827 curves, parity checks passing everywhere,
> detection calibrated on 7 rank-0 controls (excess 2 on all seven with Ш_an = 9) and 28 rank-1
> controls (excess 2 on 28 of 28; all 28 are proved by the descent alone, per the 2026-12-27
> correction in CONTROLS_RESULT.md supported by paper/checks/alpha_T_check.out), an independent PARI
> `ellrank` rank recheck on all 3,827 curves (lower = upper = table rank; s = 0 everywhere), full
> checksums, and consistency with Cremona's analytic-Ш tables (no rank ≥ 2 curve in the range has
> 3 | Ш_an; allbigsha: 42 rank-≥2 entries, all Ш_an = 4). The p = 3 local inputs are cross-checked
> by two independent implementations (PARI and Sage). The step excess 0 ⇒ Ш[3] = 0 is a proved
> exact-sequence squeeze (specs/SHA3_P3_PROOF_2026-12-27.md §4; audited PROVED in memo 23 §5b and
> memo 26 §1), needing only the rank r and the recorded 3-torsion, not generators or saturation, and
> no finiteness hypothesis. The result is machine-bounded and internal: conditional on the cited
> local formulas (Schaefer's lemma; Cassels' formula via Miller–Stoll §6), on two 2-descent rank
> implementations (mwrank, PARI — the same method, not independent), and on software correctness;
> external review is pending. It is not a proof of BSD — BSD remains OPEN for every one of these
> curves — and we make no claim about the cardinality, finiteness, or value #Ш = 1 of Ш; the method
> is standard. Prior work: Miller's published theorem (LMS J. Comput. Math. 14 (2011), Thm 8.2,
> p. 342) restricts to analytic rank ≤ 1 and does not cover the rank-2 family curves; we found no
> published per-curve statement for them and make no priority claim; Cremona–Mazur (Experiment.
> Math. 9 (2000)) lists 1862A/2366E/4396C/4655C as rank-2 explanatory curves with trivial analytic
> Š, explicitly BSD-conditional and based on an unchecked saturation assumption — conditional data,
> not proof (memo 22 §8). The certified analytic-rank-3 items (E1–E4) and the exact MW bases/
> regulators item (M1) are replication plus independent certification: the values are on record
> (LMFDB/Cremona; LMFDB describes analytic rank as rigorous for r_an ≤ 3, N ≤ 500,000; 5077a1 has a
> published proof since 1985), our Arb contour certificates are a second, independent certification,
> and M1 remains floating-point cross-checked (a candidate Arb bound certificate exists but is
> unreviewed and is not an exact-regulator certificate). The only novelty-potential item is the
> family-wide Ш[3] = 0 record — the literature search found no prior statement for the 8 curves
> below 5000 — and until external review lands, present it as a family-verification / data-note
> candidate, not a theorem.
>
> [Parity-citation sentence — **PENDING T1/memo 31**: do not submit any product-formula citation
> (route A CFKS/Česnavičius §1.13 vs route B DD2011 Thm 5.2/5.7/Cor 5.8) until the T1 verdict
> names the verified chain; the parity check itself — w(E) = (−1)^r and the parity of the local-
> factor product, 3,827/3,827 — is unaffected by which chain is verified.]

### Change list vs memo 24 §1 (each correction sourced)

1. "five curves" → "7 rank-0 controls": the rank-0 search returns seven curves, not five (2709b3
   and 5859e1 added in the number audit; both excess 2, split (3,0)). Sources: FAMILY_RESULT.md
   "Correction from the number audit" (L55–57); SHA3_NOTE_README.md L20; sha3_family_note.tex L253
   ("seven curves"). Consequence: "detected all 33" → 35 controls with 3 | Ш_an (7 + 28; README
   L22). **Flag for owner:** the ACTION_PLAN frozen claim (L6) still says "5 rank-0 and 28 rank-1
   … detected all 33" — stale relative to the number-audit correction; owner sync item (memo 26 §6
   predates the correction and repeats 33; do not apply memo 26's frozen-claim wording to the
   control count without this fix).
2. Added: all 28 rank-1 controls proved by the descent alone (CONTROLS_RESULT.md Correction;
   memo 26 §5; alpha_T_check.out).
3. Miller "pending resolution (memo 22/Q1)" → resolved statement (memo 22 §0/§5/§8.1; data note §7
   bullet + CORRECTION banner; README Open item 3). Memo 22 now exists on disk (verified).
4. "the two crux links pending a dedicated audit, memo 23/Q2" → CLOSED: the Argument-A identity is
   PROVED (four-term exact sequence; memo 23 §5b; memo 26 §1) and Argument B is bypassed/not needed
   (memo 26 §2; memo 23 §5a). Memo 23 now exists on disk (verified).
5. Added: effective-N / 3,563-class framing (memo 29 §3; FAMILY_RESULT L23).
6. Added: Cremona–Mazur 2000 BSD-conditional data (memo 22 §8.2).
7. "200 curves" direct check → 202 distinct family curves; Cassels-only count 3,625 (FAMILY_RESULT
   L56; REPRO_RESULT.md L58; sha3_family_note.tex L295).
8. Added: the squeeze is a proved theorem modulo cited theorems + machine data (memo 23 §5/§6;
   memo 26 §1; memo 26 §6 proposed wording item 2).
9. Parity citation marked PENDING T1/memo 31 (memo 25 §3c/§6; task brief).
10. Certification framing (replication + independent certification; LMFDB rigorous r_an ≤ 3 for
    N ≤ 500,000; 5077a1 published since 1985) — memo 17 §2.4 and §5 verdict table; memo 24 §1
    already had it, retained.

**Rationale:** memo 24 §1 was written before memos 22/23 landed and before the number audit; the
consolidated paragraph keeps every constraint memo 24 §1 honored (BSD OPEN; no #Sha; machine-
bounded/internal/review-pending; no novelty claim until review) and updates the five stale points
above. The Ш[3] = 0 framing "via the audit memos" is items 3–4 + 8: the squeeze is PROVED modulo
citations/machine data, the prior-art threats are resolved (Miller: not covered; Cremona–Mazur:
conditional data), and the result remains a family-verification candidate pending external review.

---

## Block 7 — Consistency sweep: "3,827 curves" locations without the isogeny-class framing

Method (run this session): `grep -rlE '3,?827' --include='*.md' --include='*.tex' specs evidence
paper` (22 files), then checked each for `3,?563` framing. Results:

### Already framed — the six main locations (memo 29 §3), verified, no action

1. `evidence/SHA3_NOTE_README.md` L6 (frozen claim) — framed.
2. `specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md` L6 (frozen claim) — framed.
3. `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md` L23 ("Effective N" paragraph) — framed.
4. `paper/sha3_family_note.tex` L38, L51, L61, L170 — framed (statement, family set, results, data).
5. `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` L70 (§8 Effective-N framing) — framed.
6. `evidence/bsd_novelty_assessment_update_2026-12-27.md` (family row) — framed.

### Stragglers needing framing (family-content claim stated without the class framing)

| # | Location | Current text (excerpt) | Severity | Suggested fix |
|---|---|---|---|---|
| S1 | `specs/SHA3_OUTREACH_DRAFTS.md` L26 (review-request email template) | "For all 3,827 curves in Cremona's tables with conductor below 500,000, rank at least 2 and a rational 3-torsion point, the 3-isogeny descent leaves no excess." | **Primary** (external-facing) | Append: "(spanning 3,563 isogeny classes; the 264 same-class members are dependent verifications)". |
| S2 | `specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md` L6 (background restatement of the family claim) | "…for 3,827 curves (3,811 rank 2, 16 rank 3) with a rational 3-torsion point and conductor < 500,000." | Moderate | Append: "(3,563 isogeny classes)". L15 ("the 3,827-curve family") is acceptable shorthand; no change needed. |
| S3 | `evidence/m0_novelty_check_2026-12-27.md` L6 (post-family pointer) | "family run (3,827 curves; `sha3_family_2026-12-27/`)" | Minor (pointer) | Optional: "3,827 curves in 3,563 isogeny classes". |
| S4 | `evidence/SHA3_STALE_SWEEP_2026-12-27.md` L25, L30, L32 (supersession markers) | "the 3,827-curve family" / "the 3,827-curve family result" | Minor (shorthand inside correction markers) | Optional; leave as shorthand if the owner prefers markers concise. |

### Checked and clear (per-check/row counts, not family-content claims — no framing needed)

- `paper/NUMBERS.md` — L10 is a raw count row ("3827 | curves in F"); the file carries the framing
  at L77 ("3827 curves in 3563 classes") and the 202/3,625 correction at L83. Optional: annotate L10
  with "(3,563 classes)". **Not a straggler in the claim sense.**
- `paper/NUMBER_AUDIT.md` — framed (L77); other hits are per-check counts. Clear.
- `specs/SHA3_ADVERSARIAL_REVIEW_2026-12-27.md` L31, L55 — test counts ("all 3827 family curves
  meet the formula"; "all 3827 labels"). Clear (task named this file; checked).
- `specs/SHA3_MILLER_2011_SCOPE.md` L41 — "8 of 3,827" subset count. Clear.
- `specs/BSD_MULTIVERSE_FAILURE_MODE_AUDIT.md` L78 — Sage cross-check count. Clear.
- `evidence/INDEX.md` L11/14/16; `evidence/sha3_family_2026-12-27/INDEX.md` L12/23/38/41;
  `P3_FORMULA_CHECK.md` L3/34; `n2_audit.md` (audit counts);
  `evidence/sha3_code_hardening_2026-12-27/HARDENING_RESULT.md` L7/8/68/81 (reproduction counts);
  `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md` L17/35 (rerun counts);
  `evidence/sha3_repro_2026-12-27/REPRO_RESULT.md` L8/51/58 (sample construction; 3,625/3,627
  arithmetic — the corrected 3,625 is stated at L58);
  `evidence/sha3_out_of_sample_2026-12-27/OUT_OF_SAMPLE_RESULT.md` L32 (overlap statement). All
  clear.

### Adjacent stale-count finding (not a 3827-framing issue; flagged for the same sweep pass)

- `specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md` L7: "calibrated at rank 0 (5 controls, …)" —
  stale; the number audit made it 7 rank-0 controls (FAMILY_RESULT L55–57; README L20). Same owner
  sync item as Block 6 change 1 (ACTION_PLAN L6 "5 rank-0 … 33").

**Sweep summary:** 4 stragglers need framing (S1 primary; S2 moderate; S3/S4 minor) + 1 optional
annotation (NUMBERS.md L10); 6 main locations verified framed; all other hits are per-check counts
and clear; 2 stale "5 controls" counts flagged (ACTION_PLAN L6, RANK2_DETECTION_SPEC L7).

---

## Integrity statement (T5)

- Every drafted sentence above traces to a cited source memo/file (memo 17, 22, 23, 24, 25, 26, 27,
  28, 29; FAMILY_RESULT.md; CONTROLS_RESULT.md; SHA3_NOTE_README.md; SHA3_P3_PROOF; DATA_NOTE_DRAFT;
  sha3_family_note.tex; REPRO_RESULT.md; CITATION_CHECK.md), each path given in its block.
- Verbatim quotes (memo 22 §8.1/§8.2 drop-ins; the CONTROLS_RESULT.md correction text; the current
  stale texts in 4a/4c) are marked as such; drafted text is clearly separated from quoted text.
- No new mathematical claims; no invented citations; every NOT REACHED / in-flight item is marked.
- Pending-dependency markers used: PENDING T1/memo 31 (parity citation chain — Block 6), PENDING
  T2/memo 32 (duality-theorem source — Blocks 2 item 6, 5), PENDING memo 30 (full-family direct run
  — Blocks 2 item 6, 5). None of memos 30/31/32 exists on disk as of this draft (verified:
  `research_notes/bsd_10_agents/` lists memos through 29).
- BSD remains OPEN. No #Sha claim is made or implied anywhere in this file.
- Only this file was written; the paper, README, FAMILY_RESULT, ACTION_PLAN and all evidence files
  are untouched.

**A4. Block 5 (trust inventory) — UNBLOCKED (memos 30 + 32 landed; both PENDING markers cleared).**
The duality-theorem source is pinned (memo 32 §1): Miller–Stoll, *Explicit isogeny descent on
elliptic curves*, Math. Comp. 82 (2013) 513–529, §3 (verbatim annihilator statement + dimension
sum; arXiv:1010.3334v2 accessed; AMS published text NOT REACHED); underlying duality: Milne ADT
2nd ed. Cor. I.2.3 + I.3.4 and NSW 2nd ed. (7.2.6) + Ch. VII §1 (both reached verbatim). Caveat
scoping: Miller–Stoll's §2 ℓ=3/no-IV-IV* remark covers their Thm 7.1 kernel machinery, not the
duality fact. Code-vs-theorem: CONSISTENT (memo 32 §2 — the script uses only the dimension-sum
consequence; the Tate pairing is never computed). Drop-in wording: memo 32 §5; measurements:
memo 30. **TWO full-family direct-run directories exist and agree exactly** (3,827/3,827 matched,
0 mismatches, identical script sha256 b936ae91…; coordinator cross-check in memo 30 §7): the
paper cites `sha3_direct_selmer_full_2026-12-27/` (tex L295); the coordinator's independent
rerun is `sha3_direct_family_2026-12-27/`. Recommended citation: the paper's directory as primary,
the rerun as an independent exact-agreeing reproducibility artifact. The trust inventory can now
be submitted (Block 5 structure, with memo 32 §5 wording + memo 30 numbers).

---

## Addendum (post-T5, 2026-12-27 later) — two insertions for the owner, from memos that landed after this draft

**A1. Block 2 addition (residual gaps / scope) — cycle-1 odd Ш[3] (source: memo 35, agent T6):**

> The odd Ш[3] of the cycle-1 four (E1–E4, 5077a1 — no rational 3-isogeny) is NOT COMPUTABLE with
> installed tools: Sage 10.9's only 3-Selmer method (`three_selmer_rank`) is a Magma wrapper
> (verified to fail — Magma absent; filesystem search clean); PARI/GP 2.19.1 has no 3-descent
> (direct-call probes, libpari symbol scan, help index — all negative); a from-scratch full-E[3]
> descent is a weeks-to-months methods project, not a bounded task. The obstruction recorded in
> memo 08 stands, now verified against the installed Sage. Minimal additional tool: Magma
> (`ThreeSelmerGroup`; runtime on rank-3 S₄ curves untested). (Memo 35.)

**A2. Family-claim strengthening (source: memo 33, agent T3; ratio distribution independently
recomputed by the coordinator from results.jsonl — exact match):**

> At stratum level the method is not blind: `cassels_ratio_exp` takes six values
> {−3: 981, −1: 1980, 0: 12, 1: 817, 2: 4, 3: 33}, varying within 27 of the 30 primary strata
> (Kodaira pairs at p=3); dim α at 3 is constant within all 41 refined local types and reproduces
> the P3 contrasts (100/77, 99/157, φ′(0)_N 3105/722); parity, rank-parity and span flags are true
> 3,827/3,827 in every stratum; root numbers are theorem-forced given rank and Ш[3^∞]=0
> (w = (−1)^rank on every record). Zero count mismatches against P3_FORMULA_CHECK, the 41-type
> table, FAMILY_RESULT splits (within all five stratifications) and the audit.
> (`evidence/sha3_stratum_diag_2026-12-27/`; memo 33.)

**A3. Block 6 parity chain — RESOLVED (source: memo 31, agent T1; supersedes memo 25's CFKS proposal):**
The correct chain is **DD2010 Thm 1.4 + DD2011 Thm 5.2** — DD2011 = T.–V. Dokchitser, "Root numbers
and parity of ranks of elliptic curves", J. reine angew. Math. 658 (2011) 39–64, arXiv:0906.1815,
doi 10.1515/crelle.2011.060, whose **Thm 5.2 is titled "Cassels' formula"** and IS the product
formula (−1)^{rk_p} = ∏_v σ_φ with NO reduction hypothesis (verified via arXiv HTML full text +
Crossref + Česnavičius cross-citations). Self-sufficient for all 3,827 curves incl. the 1,502
additive-at-3. The CFKS/Česnavičius chain (memo 25's proposal) is valid but **redundant**; memo 25
carries a correction note. **Applied** (memo 31 §6, verified fixes): tex L141 misidentification
removed — DD2011 Thm 5.2 states the parity product formula, NOT the Selmer-dimension formula;
WeissZou (1.1) alone carries the displayed ratio (the comment records the change); tex L178 Option A
precision wording (each theorem labeled; Option B revertible); FAMILY_RESULT bundle labeling fixed.
PDF rebuilt. Block 6's PENDING marker can be dropped.
