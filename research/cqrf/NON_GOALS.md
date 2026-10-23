# Non-goals — what this framework will not do

Written 2026-10-24, after reviewing the `CQRF_v7.0_HOLISTIC` package, which carries the
same idea as a `NON_GOALS.md`. This repository enforced these limits in code but had never
stated them in one place, so a reader had to infer them from `guardrails.py` and the agent's
refusals. Every line below is backed by an actual check, named in brackets.

## Will not

1. **Generate tafsīr or a religious ruling.** No generated commentary is stored anywhere;
   every text is a citation of a named work with a locator. [enforced: `guardrails.FORBIDDEN_KEYS`
   blocks `tafsir_replacement`, `automated_tafsir`, `fatwa*`, `ai_tafsir`; the agent reports
   `generated: false` on every stage]
2. **Quantify spiritual state.** No barakah, īmān, taqwā or "numerical miracle" score exists
   as a field. [enforced: 81 forbidden keys, 5 equality claims, 14 patterns, with camelCase,
   kebab and underscore-stripped evasion checks]
3. **Adjudicate which classical opinion is correct.** Positions are reported with their
   holders and sources; disagreement is preserved, never resolved. [enforced: the synthesis
   agent refuses to issue a ruling; `Synthesis.check()` requires holder + source]
4. **Compute a naskh verdict per verse.** Only cited determinations, in the words of the
   works, because the counts differ by school. [enforced: no `is_mansukh` field may be added;
   `naskh_audit` grades each row's own wording and 11 of 94 contradict it]
5. **Assign a provenance it cannot establish.** An unestablished provenance is recorded as
   `unassessed`, not guessed. [enforced: `QISAS_PROVENANCE` includes `unassessed`; a passing
   "رواه" is not accepted as an isnād]
6. **Present a Level-4 metric as meaning.** Letter counts, Abjad values and form metrics are
   concordance aids and say so. [enforced: `L4_EXCLUDED`, the Level-4 disclaimer, and the
   ban on claiming `S_letter` identifies a verse]
7. **Read cosmic or scientific content out of the text as iʿjāz.** The dimension is a
   forbidden key by design. [enforced: `Wujūh al-Iʿjāz` is `not_representable`]
8. **Claim completeness.** The Qur'ān is not exhaustible by enumeration (18:109). Every
   coverage figure in this repository is accompanied by the units it counts and the layers
   that remain thin.
9. **Hold what a text index cannot hold.** Ijmāʿ, what a verse demands of *this* reader,
   ishārāt/laṭāʾif, contextual ijtihād, pedagogical judgement and *jamʿ* as an act are named
   as `notHeldByAnyIndex` rather than filled with output.

## Will do

1. Index the transmitted tradition with locators, hashes and page numbers.
2. Compute form metrics under a pinned normalization policy, naming the policy in every
   number it produces.
3. Enforce the hierarchy text → tradition → disciplines → evidence → mathematics, with
   mathematics last and labelled auxiliary.
4. Refuse, in a way a test can check, where the evidence does not support a conclusion.
5. Report gaps as gaps: `not_fetched`, `not_in_work`, `unassessed`, `ambiguous`.

## One convention this document does not treat as a free choice

The dagger alif (U+0670) is **counted**, per the v1.2 correction: 4,367 of 6,236 verses
(70%) carry one, and stripping it deletes a letter from 70% of the Qur'ān. Both conventions
can be named and reported; only one of them makes «ذَٰلِكَ ٱلْكِتَـٰبُ» read «ذلك الكتب».
