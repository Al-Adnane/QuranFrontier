# QuranMath ideas — technical note: ideas 1, 2, 6

**Status:** drafting note, not a release artifact. Nothing in this note is verified. Every claim below is labeled `BUILT` (exists in this repo), `DESIGN-ONLY` (exists in the QuranMath export, not in code), or `UNVERIFIED` (claimed somewhere, not run).

**Provenance of the source material:** `/Users/mac/.t3/userdata/attachments/dd61b9ac-ed71-4808-b229-931a2c9e27c6-4fb3ad16-318a-4abb-8e25-e77b9f15f554-rtf.rtf.txt` — an exported Claude.ai conversation (~10,330 lines), an unverified design sketch of the "QuranMath 31-layer architecture." It contains the author's unrelated personal content at the end; none of it is reproduced or published here. Do not publish it as-is. The repo is the only place to look for built work; the export is the only place to look for the idea shapes.

**What this note does NOT do:** it does not re-verify the 31-layer architecture; it does not claim any QuranMath component is implemented; it does not reproduce the export's finale ("Sound, Complete, and Fully Certified") which is unsupported — the same export records its own failing receipt (7.4, three failing tests) and its own admission that institution morphisms and loss witnesses are absent.

---

## Idea 1 — Tawātur min-cut + curated `IsIndep` predicate

**Where it lives (export):** Gate 2 (~line 1330), the `Thubūt` vector at line 1323, the Q4 gap at line 1463–1476.

**The idea, stated honestly:** replace a scalar/enum tawātur grade with a stratified vertex min-cut over isnād/ṭabaqah slices,

```
κ_stratified(φ) = min { mincut(L₀→L₁), mincut(L₁→L₂), … }
Tawātur_m(φ) ⟺ κ_stratified(φ) ≥ k_m  ∧  IsIndep_m(Paths(φ))
```

where `k_m` is school-relative (2 for Ḥanafī mashhūr bounds; 4–5 for Shāfiʿī/Ḥanbalī). The computation is split in two, and the split is the honest part:

- **Min-cut is a property of the graph.** It is computable, deterministic, replayable. It is necessary — no independent attestation exists below the cut — but it is not sufficient.
- **`IsIndep_m` is not a graph property.** Independence of attestation is not derivable from paths: two narrators with disjoint chains can share a hidden madār upstream of the cut. So `IsIndep_m` must be stated as an explicit, curated, provenance-anchored annotation — not a checkbox. The export itself says this (Q4): "min-cut is computable; `IsIndep_m` is not", and offers two honest resolutions: (a) annotation + curated gate, or (b) drop it and publish min-cut as necessary-not-sufficient. The honest shape of the gate is (a) with (b) as the published caveat.

**Why it is the right call:** it converts "the transmission grade was tawātur" from a hand-graded verdict into a typed gate with a computable necessary condition and an explicitly curated sufficiency claim. A madār hidden inside a fat ṭabaqah is exactly the failure mode that a scalar/enum thubūt is blind to, and exactly the failure mode this split exposes.

**Overclaims to reject:**

- "3.7M laundering opportunities" (export line 62, 412, 565) is rhetoric, not a count. It is rhetorically useful ("no human reads 3.7M cells; computed grades beat hand-assigned grades") but it is not a number and must not be published as one.
- "the min-cut finds a madār that a published grading missed" is the **required empirical demonstration, not yet run**. It is an untested claim, not a finding. Until one instance is run and reported, this idea stays at DESIGN-ONLY.

**Required demonstration (not run):** take one claim with a known published transmission grade and a visible isnād graph (e.g., a fatiha-relevant isnād or an established madhhab-disputed claim with a published thubūt grade); compute `κ_stratified`; compare against the published grade. Report the discrepancy or the agreement as an empirical fact, not an aesthetic.

**Status:** DESIGN-ONLY in the export; not built anywhere in the repo. The RH receipt pattern (`research/cqrf/problems/number_theory/rh.py`) shows the honest shape: a typed gate, a kernel-checked receipt, an explicit `establishes`/`doesNotEstablish` split — that is the template to copy.

---

## Idea 2 — Extension-set deliverable (the right call)

**Where it lives (export):** lines 11–60 (deliverable definition, certificate, attack surface), lines 94–98 (poset vs. chain).

**The idea, stated honestly:** the deliverable is the extension set; ijmāʿ, ikhtilāf, and shādhdh are views on it. Concretely:

- `ijmāʿ = ⋂ E_adm` (skeptical consequence)
- `ikhtilāf = ⋃ E_adm ∖ ⋂ E_adm` (credulous minus skeptical)
- `shādhdh = ¬⋃ E_adm` (defeated in every extension)

The certificate is a pair: `hash(frame)` and `hash(extension set)`. Frame is hashed so the input is fixed; extension set is hashed so the output is fixed. Given the frame, anyone re-runs the extension semantics and gets the set. That is the test that the certificate is real, not decorative. A solver call returning `PROVED` for a disputed proposition is doing interpretive violence — it collapses the extension set to one element before output.

**Why it is the right call:** it makes disagreement a first-class object rather than an invisible thresholded residual. It also gives the honest ontology for what an answer is: not "the truth is X" but "the extension set is Σ_E, and the views on it are …". For a subject-matter where ikhtilāf *is* the tradition's texture, this is the correct choice of deliverable.

**Overclaims to reject:**

- The frame-hash test is **necessary, not sufficient**: hashing the frame freezes the input, but does not verify that the frame's *extraction* is correct. The 3.7M-claim extraction ("each claim carries `(locus, span, φ, layer, school, grade, extractor@v)`") needs a statistical error bound over sampled claims, not a certificate that says "extracted".
- The 3.7M figure is rhetoric (see idea 1). The certificate's honest scope is: "given this frame, this extension set follows". It is not "the extension set is complete".

**Unresolved obligations (export line 272–275, left unresolved in the conversation):**

1. **Preference lifting** — elitist vs. democratic vs. last-link vs. disjunctive gives different extension sets on the same frame. Nothing in the poset or `μ(m)` forces a choice. Declare it in the spec and test the difference; do not pretend it is forced.
2. **|M| granularity** — imām/riwāya level vs. four-school level is undecided; too fine makes "school disagreement" indistinguishable from "individual jurist disagreement", erasing the classical category structure.
3. **Undercutter admission** — school-relative (`undercutters_m ∈ μ(m)`) vs. universal is the genuinely hard case; the choice determines whether "school disagreement about naskh" is represented as `undercutters_m` differing, or as universal `undercutters` being applied differently. The tradition gestures both ways. The Ḥanafī mashhūr category is the test case.
4. **Certificate scope** — needs an explicit statement of what "the certificate is real" certifies (frame fixed, extension set replayable) and what it does not certify (extraction correctness, preference adequacy).

**Status:** DESIGN-ONLY in the export. Built in this repo: nothing that is an extension set, a certificate, or an extension-semantics engine. The repo's built additive artifact (`fatiha_exhaustive.py`) partitions cells into EXACT/OPEN/Ω — a five-level status, not an extension set with views. It is a useful honest scaffold but is not idea 2.

---

## Idea 6 — Loss witnesses (institution morphisms)

**Where it lives (export):** lines ~838–857 (morphism mapping, lossy translation), line ~900 (satisfaction condition), line 3992 (explicit admission that it is absent), line ~3129 (`lifting: ASPIC+ preference lifting (declared)`).

**The idea, stated honestly:** all school signatures are strict institutional extensions of a shared base `Σ₀` (`ι_m : Σ₀ ↪ Σ_m`); the cross-school comparison space is the categorical pushout `Σ_{m₁ × m₂} = Σ_{m₁} +_{Σ₀} Σ_{m₂}`; the morphism maps sorts injectively for `Σ₀` and quotients school-specific sorts with a formal projection loss witness, e.g.

```
σ_Ḥanafī→Shāfiʿī(Mashhūr) = Āḥād  with Witness(Loss = EpistemicDefinitiveness)
σ_Mālikī→Shāfiʿī(ʿAmalMadīnah) = ⊥   with Witness(Status = RejectedCategory)
```

and the satisfaction condition `M_{m₂} ⊨ σ_{m₁→m₂}(φ) ⟺ σ*(M_{m₂}) ⊨ φ` carries invariant semantic truth across translation.

**Why it is the right call:** an honest morphism that silently deletes a sort destroys the account; a morphism that silently upgrades one (mashhūr → qaṭʿī, or `ʿAmal Madīnah` → something) hides a category error. The loss witness is the minimal honest object that says "this translation lost something, here is what". It is the only principled way to compare schools without pretending the comparison is lossless.

**Why it is NOT done (and must not be claimed done):** the export admits this is absent (line 3992). No `σ_{m→m′}`, no pushout `Σ_Ḥ +_{Σ₀} Σ_Sh`, no loss witnesses exist — anywhere. The paper examples (Mashhūr→Āḥād, ʿAmal Madīnah→⊥) are illustrative, not formal: nothing tells you what the loss witness *is* (a structured tuple? a tagged cell? a predicate over the morphism?), how it is typed, or how it composes across multiple school morphisms. The pushout guarantee is a design claim: "by defining all school signatures as strict extensions, the pushout is forced" is not a theorem until the construction of `ι_m` and the morphism is given and checked.

**Overclaims to reject:**

- "The satisfaction condition is the provenance-integrity property" — the satisfaction condition is a design goal; whether it is *the* provenance-integrity property, and whether it holds, is unverified.
- The pushout construction is not "guaranteed" by the assertion that all schools extend `Σ₀`; the `ι_m` must actually be strict (injective, full on the `Σ₀` fragment) and the morphism must actually exist — neither is shown.

**Required design (not done):** (1) the typed loss-witness object — what sorts does it carry, what does it assert? (2) the morphism `σ_{m→m′}` with its domain and codomain, on the real `Σ₀`-extensions used by the four schools; (3) the satisfaction condition as a stated theorem over that construction, not a claim; (4) one worked example (e.g., the mashhūr case) with the loss witness typed and proved.

**Status:** DESIGN-ONLY in the export; line 3992 confirms it is absent. This is the least built of the three ideas and the one most likely to be confused with "implemented" by a casual reader.

---

## Cross-cutting caveats (not ideas 1/2/6, but they condition the reading)

1. **The confluence engine (ARS) is not sound as proved.** Knaster–Tarski does not apply: the monotonicity proof in §C is inverted (Q1, line 1428). Under static scopes, confluence holds trivially (no fixed-point machinery needed); under state-dependent scopes, it fails. The Q2 line (1448) is correct. Any use of the ARS apparatus as evidence should be treated as unsound until repaired.
2. **The silence atlas (Gate 4) has an ambiguity the export itself flags** (Q2 of the "four subtle bugs", line ~1400): universal POS/NEG vs. existential FLAG/UNMODELED vs. Cross-Disputed — must be evaluated in strict priority order. Property tests are the minimal fix.
3. **Preference lifting, |M| granularity, undercutter admission** are unresolved (export lines 272–275, 510). The architecture does not force a choice; declaring one in the spec is the honest move.
4. **Gibbard is a real constraint on any derived aggregated view** (export line 253–256): quasi-transitive strict part + Pareto + IIA ⇒ oligarchy. If a derived aggregated view is wanted (e.g., "the dominant position"), Gibbard says it will be oligarchic; the display must say which schools form the oligarchy, not paper over it. This is not an ornament; it is an honest boundary on what "summary" means.
5. The 31-layer/20-layer count drift, the finale's "Sound, Complete, and Fully Certified" overclaim, and the unreproducible "28-passed" receipts are known defects of the export (see the prior-session audit). None of them is fixed by this note.

---

## Required empirical demonstrations (not run)

These are the three claims that, if run, would convert ideas 1, 2, 6 from DESIGN-ONLY to verified-for-scope:

| # | Idea | Demonstration |
|---|------|---------------|
| 1 | Min-cut | One claim with a known published thubūt grade and a visible isnād graph; compute `κ_stratified`; compare against the published grade. Report the discrepancy as fact. |
| 2 | Extension set | One disputed proposition, genuinely split across schools; produce the extension set and the three views (ijmāʿ / ikhtilāf / shādhdh); check the certificate-hash test on the frame and the set. |
| 6 | Loss witness | One morphism (e.g., σ_Ḥ→Sh on mashhūr); typed loss witness; satisfaction condition stated and checked for one worked example. |

If these three are run, ideas 1/2/6 graduate to "built for scope". Until then, they are designs.

## Recommended build order

1. **Idea 2 first** — the extension-set deliverable is the load-bearing scaffold. It is also the most testable (hash tests, view-on-set algebra, refusal of `PROVED`-for-dispute). It is also the thing the other two ideas are about.
2. **Idea 1 second** — the min-cut/IsIndep split is the sharpest falsifiable claim, but its honest shape is "necessary-not-sufficient". Run the one demonstration, then publish it with the caveat.
3. **Idea 6 last** — the loss witness rides on the pushout, which rides on the base, which rides on ideas 2 and 1. Building it before the base is real is the same failure mode as building a proof before the definitions.

## What this note does NOT claim

- Nothing here is verified. Idea 2 is DESIGN-ONLY. Idea 1 is DESIGN-ONLY (the RH receipt is a useful *template*, not evidence that QuranMath works). Idea 6 is DESIGN-ONLY.
- The 3.7M figure, the "finds a madār" claim, the "pushout is guaranteed" claim, and the finale's certification language are rejected as rhetorical or unsupported.
- The QuranMath export is an unverified design sketch. It is not cited as a theorem source.
- The personal-content sections of the export are excluded and never published.

---

## Addendum (2026-12-25): missing elements built as additive modules

At the owner's direction ("test and develop all missing elements"), the absent
machinery now exists as additive, tested modules — **not** wired into
`fatiha_model.build()` or `fatiha_package.py`, and nothing is committed:

- **Idea 1 (min-cut):** [isnad_menger.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/ml/isnad_menger.py) —
  stratified vertex cut by max-flow; independence only via typed
  `IndependenceWitness` (strings/bools raise `SpecViolation`); cut alone →
  `NECESSARY_ONLY`. The madār demonstration is on synthetic graphs only:
  **no isnād dataset is on file**, so the empirical demonstration against a
  published thubūt grade remains open.
- **Idea 6 (loss witnesses):** [institution.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/ml/institution.py) —
  typed `LossWitness`, morphisms that must map every core sort, pushout sort
  count over Σ₀, satisfaction *checked* (violations reported, not asserted).
- **ARS confluence:** [ars_confluence.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/ml/ars_confluence.py) —
  the honest replacement for the unsound Knaster–Tarski claim: static-scope
  confluence over all permutations, plus an exhibited state-dependent
  counterexample with two normal forms. No Lean/Coq proof is claimed.
- **Typed dispatch:** [typed_dispatch.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/ml/typed_dispatch.py) —
  five codomains enforced per layer; unknown codomains (`AUTOMATA`) and
  category errors raise.
- **Silence atlas:** [silence_atlas.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/ml/silence_atlas.py) —
  strict precedence FLAG > UNMODELED > Cross-Disputed > unanimous > SILENT;
  terminal statuses; SILENT never defaults to mubāḥ.
- **Extraction bounds:** [extraction_bounds.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/ml/extraction_bounds.py) —
  one-sided Clopper–Pearson upper bound from an actually-checked sample;
  no sample → unbounded; no population on file → stated on the report.
  No sampling pipeline over real extracted claims exists yet, so no bound
  over any real population is claimed.

Tests: [test_missing_elements.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/tests/test_missing_elements.py) — 25 passed.
