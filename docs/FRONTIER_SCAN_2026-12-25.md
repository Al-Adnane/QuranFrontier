# Frontier-idea scan — 2026-12-25

**Scope:** the whole workspace (completed 2026-12-25, second pass). **Method:** (1) docstring inventory of
2,252 code/doc files ([full_inventory.json](/Users/mac/Desktop/QuranFrontier/docs/_audit/full_inventory.json));
(2) deep reads of `research/cqrf` + `research/math` by the author; (3) parallel deep passes over `core/` (679 files),
`research/science`+algorithms+bulma+scripts (365 files), and Lean/`deliverable/`/`docs/`/`data/*.py` (18 Lean + 60 + 113 md + 303 py).
Spot-verified by execution: `test_frontier + test_deck_kernel + test_word_combinatorics + test_quantum_info +
test_morph_parikh + test_problem_rh + test_axiom_audit` → **88 passed, 1 skipped**; Lean oleans for the 9-file
`CQRFMath` lakefile target confirmed present in `.lake/build/lib/lean/`. Prior whole-repo scan:
[IDEA_SCAN.md](/Users/mac/Desktop/QuranFrontier/docs/IDEA_SCAN.md).

**Caveat (inherited from IDEA_SCAN, still true):** a repo scan cannot certify novelty against prior art.
Below, "unique" means *distinctive combination not found elsewhere in this repo and, where the module
itself says so, explicitly contrasted with the standard approach* — not a legal novelty opinion.

Status key: **BUILT+TESTED** = code + passing tests found this run or in the named test file.
**BUILT** = code present, tests not re-run this scan. **DESIGN-ONLY** = docs/export only.

---

## Tier A — distinctive, built, honest about its own limits

| # | Idea | Where | Status |
|---|------|-------|--------|
| 1 | **Parikh fiber combinatorics** — exact (ℓ, α) image strip, Ehrhart asymptotics, fiber counts with stars-and-bars checksum, Z3-certified preimage witnesses | [fibercount.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/frontier/fibercount.py), [z3witness.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/frontier/z3witness.py) | BUILT+TESTED |
| 2 | **Deck kernel in polynomial time** — BEST-theorem formula for words sharing an n-gram deck; closes a "cited-only" theorem by computation; two real corrections (self-loops on the Laplacian diagonal; parallel edges indistinguishable to a word) found by brute-force calibration over 1,836 cases | [deck_kernel.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/deck_kernel.py) | BUILT+TESTED |
| 3 | **Word-combinatorics measurements on the corpus** — square/run/Dejean bounds, factor & palindromic complexity, Abelian squares; passing = consistency only, a finite word can refute but never prove | [word_combinatorics.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/word_combinatorics.py) | BUILT+TESTED |
| 4 | **Root-level Parikh lift** — same algebra one level up (root sequences, root bigrams); explicitly refuses to invent a root Abjad weight vector | [morph_parikh.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/morph_parikh.py) | BUILT+TESTED |
| 5 | **Quantum information as negative control** — density matrix from letter transitions, von Neumann entropy, fidelity; CHSH must satisfy \|S\| ≤ 2 on classical text, so a violation would mean the code is broken, not revolutionary | [quantum_info.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/quantum_info.py) | BUILT+TESTED |
| 6 | **Null-baseline discrimination** — frequency null vs permutation null matched to the statistic; diagnoses the degenerate uniform null that made 99.7% of verses "significant" | [nulls.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/nulls.py) | BUILT |
| 7 | **Machine-checked Fātiḥa theory** — signature + axioms each cited to a named mufassir; theorem is PROVED only when axioms ∧ ¬statement is unsat; tautological axioms excluded by rule | [fatiha_theory.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/fatiha_theory.py) | BUILT+TESTED |
| 8 | **Classical epistemic rules as hard refusals** — thubūt/dalālah/purpose checks R1–R4 enforced in code (ẓannī may not override qaṭʿī; ḍaʿīf never ḥujjah; no invented third view); guardrails reject unsafe fields on sight | [epistemic.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/agent/epistemic.py), [guardrails.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/guardrails.py) | BUILT+TESTED |
| 9 | **Naskh audit grading** — confirmed / number-only / contradicted per record; lowered the count 94 → 26 supported after finding a verse-count sentence read as a reference; granules carry citations, no `is_mansukh` boolean may exist | [naskh_audit.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/naskh_audit.py), [granular_sciences.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/granular_sciences.py) | BUILT+TESTED |
| 10 | **Waqf tiers resolved from a full monograph** — (ayah, phrase) matching against local text, ambiguity refused not guessed; the printed muṣḥaf's six marks kept as a *separate* taxonomy, never merged | [waqf_tiers.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/waqf_tiers.py), [waqf_marks.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/waqf_marks.py) | BUILT+TESTED |
| 11 | **Mutashābih lafẓī computed, tawjīh not derived** — verbal pairs classified (ibdāl, ziyāda, ṣīgha, …) with `explanationsDerived: 0` | [mutashabih.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/mutashabih.py) | BUILT+TESTED |
| 12 | **57-discipline map with NOT_REPRESENTABLE as a result** — reader-state disciplines recorded as unrepresentable by design; per-verse taxonomy derives 7 verdicts (SERVED…BLOCKED) from data, distinguishing APPLICABLE-silence from structural NOT_APPLICABLE | [discipline_map.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/discipline_map.py), [per_verse_taxonomy.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/per_verse_taxonomy.py) | BUILT+TESTED |
| 13 | **Classical frameworks read from editions** — all 80 Itqān anwāʿ + 47 Burhān anwāʿ with volume/page, each given one auditable status against this index | [frameworks.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/frameworks.py) | BUILT+TESTED |
| 14 | **Reception without fake ikhtilāf** — coverage status + discipline silence measured; explicitly refuses to call hash-differences "disagreement" | [reception.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/reception.py) | BUILT+TESTED |
| 15 | **Uṣūlī form signals, verdict null** — ṣīgha (amr, sharṭ, istithnāʾ…) read from iʿrāb; dalālah never derived | [usul_signals.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/usul_signals.py) | BUILT |
| 16 | **Multiplex dimensions** — every corpus dimension as an incidence matrix; named absence instead of zero-fill | [dimensions.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/dimensions.py) | BUILT+TESTED |
| 17 | **Balāgha tagging only where named** — word-boundary + proximity rules learned from a failed first attempt that invented devices via substring matches | [balagha.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/balagha.py) | BUILT+TESTED |
| 18 | **Open-problem ledger with establishes/doesNotEstablish receipts** — RH, P vs NP, BSD, Yang–Mills, Collatz: finite probes only, each stating what it cannot prove; no PARIKH-vector-touches-RH claims | [open_problem_ledger.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/open_problem_ledger.py), [rh.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/number_theory/rh.py) | BUILT+TESTED |
| 19 | **WARRANT-M status algebra** — lemma warrant ⟨S,A,D,P,K,C⟩, exactly one status, composition = weakest-link join, numerical evidence never upgraded by composition | [warrant.py](/Users/mac/Desktop/QuranFrontier/research/math/general/warrant_m/warrant.py) | BUILT+TESTED |
| 20 | **Primon-gas spectral profiles** — Euler product ζ(β) with truncation bound; generalised to arbitrary multisets and proves the finite case has *no* Hagedorn pole (Schottky peak instead) | [primon_gas.py](/Users/mac/Desktop/QuranFrontier/research/math/general/primon_gas/primon_gas.py) | BUILT+TESTED |
| 21 | **Frontier status lattice + honest neuro-symbolic bridge** — 15 statuses, nothing upgrades silently; TDA descriptors tagged DESCRIPTIVE, never VALIDATED-from-topology; own GF(2) Vietoris–Rips implementation; Z3 MaxSAT ontology consistency where the solver does real work | [conjectures.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/frontier/conjectures.py), [bridge.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/frontier/bridge.py), [ontology.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/frontier/ontology.py), [ph.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/frontier/ph.py) | BUILT+TESTED |
| 22 | **Constitutional prover / MCTS with Lean in the loop** — heuristic generation proposes, Lean certifies; status never reaches MACHINE_CHECKED without a real `lake env lean` exit-0; speculative sandbox quarantined | [constitutional_prover.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/prover/constitutional_prover.py), [lean_bridge.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/prover/lean_bridge.py), [mcts.py](/Users/mac/Desktop/QuranFrontier/research/math/suites/prover/mcts.py) | BUILT |
| 23 | **Fātiḥa exhaustive partition** — 7×31 grid partitioned EXACT/OPEN/Ω with stable digest and `--check` gate; nothing wired into the release build | [fatiha_exhaustive.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/ml/fatiha_exhaustive.py) | BUILT+TESTED |
| 24 | **Hermeneutic registers made explicit** — ẓāhir/taʾwīl/ishāra tagged per claim instead of silently operating in one register | [hermeneutics.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/core/hermeneutics.py) | BUILT+TESTED |
| 25 | **Isnād-typed provenance** — four epistemic tiers on every agent claim (SOURCE append-only, never inferred from below) | [isnad.py](/Users/mac/Desktop/QuranFrontier/research/math/quran/isnad.py) | BUILT |

## Tier B — built, but standard formalism / descriptive (do not oversell)

- **`research/science/` mappings (corrected count, second pass)** — of 210 substantive modules: 71 (34%) verse→textbook-formalism, 15 (7%) standalone textbook science, 57 (27%) AI formalism-stacking, 54 (26%) infra/audit/tooling, 13 (6%) one-template aggregators. The prior scan's "857 mappings, majority verse→formalism" is refuted literally (34%, not a majority) but verified in spirit (68% formalism-first). `NotImplementedError` scaffolding is negligible (<1%, 3 files); the real weaknesses are mock cores inside large files and dead solver paths (see second-pass science section).
- **21 formal-logic tradition networks** in `core/islamic/traditions/analysis/` (catuskoti, jain seven-valued, p-adic, i-ching, kabbalah sefirot…) — the one area with no PA-family coverage; combinations unexamined, novelty unverified.
- **20 neuro-symbolic architectures** in `research/science/ai/frontier_neuro_symbolic/` (`dag_naskh`, `isnad_gnn`, `sheaf_nn`, `ijma_monitor`, `deontic_verification`…) — 12 already ground PA families per IDEA_SCAN; rest uncovered.
- **`nomos/` stack, faraid engine (TS), quran_math_translator** — real systems; the translator is an honest indexing instrument (formal layer exact, meaning layer learned, `scholarlyReview: not performed`), not a tafsīr generator.

## Tier C — design-only / do not cite as built

- **QuranMath export ideas 1/2/6** (stratified min-cut + curated `IsIndep`, extension-set-as-deliverable in the export's sense, institution morphisms with loss witnesses) — DESIGN-ONLY; see [QURANMATH_IDEAS_NOTE.md](/Users/mac/Desktop/QuranFrontier/docs/QURANMATH_IDEAS_NOTE.md). The repo's `dispute.py` preferred extensions and `fatiha_cosmic` views are real but much thinner than the export's machinery.
- **Cosmic bootstrap novelty** — ascending-ladder prior art exists (Freudenthal/Lincos 1960); only Ω-transmission is arguably new. Not claimed as novel in repo docstrings.
- **PA-01…PA-25 patent coverage** — compile-clean documents, not a novelty/freedom-to-operate opinion.

## Second pass — `core/` (679 real files; 781 via symlinks, duplicates de-duplicated)

New Tier-A-grade finds not already listed above:

| Idea | Where | Status |
|------|-------|--------|
| **Qiraat consequence graph** — variant → grammatical mechanism → juristic/semantic consequence (the missing edge set between Tanzil variants and rulings), `needs_verification` flags kept | [qiraat_graph.py](/Users/mac/Desktop/QuranFrontier/core/islamic/qf_core/verify/qiraat_graph.py) | BUILT+TESTED |
| **Quran↔Hadith evidence linker** — 15k+ graded hadith verse-linked with isnad chain-strength, queryable by ayah | [quran_hadith_linker.py](/Users/mac/Desktop/QuranFrontier/core/islamic/qf_core/verify/quran_hadith_linker.py) | BUILT+TESTED |
| **Grounded conversation audit loop** — retrieve → provenance audit + confidence fusion → per-sentence citations with epistemic tier; refuses to issue fatwa | [engine.py](/Users/mac/Desktop/QuranFrontier/core/islamic/corpus_conversation/engine.py) | BUILT+TESTED |
| **Qiraat Byzantine-fault-tolerance framing** — mutawātir certification as tolerated corrupt chains `f_max = ⌊(n−1)/3⌋` (framing original, formula textbook; related to but distinct from the export's min-cut idea) | [qiraat_bft.py](/Users/mac/Desktop/QuranFrontier/core/islamic/qf_core/verify/qiraat_bft.py) | BUILT+TESTED |
| **Products engine quartet** — interpretation-distribution scanner (no single-answer picking), multi-path DAG claim provenance, per-step reasoning audit, VF2 structural analogy | [products/](/Users/mac/Desktop/QuranFrontier/core/products/) | BUILT+TESTED (smoke-level) |
| **Sheaf NN real layer** — restriction maps + gluing-axiom validator + root-equivariance (the `core/products/papers/` copy degrades to a plain Linear stub on import failure) | via symlink to `research/science/ai/frontier_neuro_symbolic/sheaf_nn` | BUILT+TESTED |
| **DAG-naskh / embodied tajweed / MPS qiraat clustering** — derived-stack-flavoured heuristics, Gray-Scott vocal-tract PDE, Hilbert-space readings; built numpy/torch sims with tests, mechanisms are metaphors made computational, not the named mathematics | via symlink to `research/science/ai/frontier_neuro_symbolic/` | BUILT+TESTED (as heuristics) |
| **Catuskoti 4-valued network** — learnable soft truth tables over {True, False, Both, Neither} | [catuskoti_network.py](/Users/mac/Desktop/QuranFrontier/core/islamic/traditions/analysis/models/frontier/catuskoti_network.py) | BUILT+TESTED (smoke) |
| **Three-world fusion + RQL hypergraph KB** — neural/Z3/Heyting-sheaf worlds with MoE router; parser→compiler→executor | via symlink to `research/science/ai/frontier_neuro_symbolic/` | BUILT+TESTED |
| **Hadith mathematics suite** — isnad DAG, Bayesian authentication, narrator-token OCR filtering. Warning: sibling `scripts/extract/*15_enhancements*` fabricate metrics with `np.random` — not evidence | [hadith_math/](/Users/mac/Desktop/QuranFrontier/core/hadith/src/hadith_math/) | BUILT+TESTED (one integration test) |

**Explicitly not frontier in `core/`:** 96 template-scaffolding files (one generic `nn.Linear` forward renamed per domain), 65 empty `.py` files, the nomos consciousness-substrate simulations (textbook models, imaginative composition), the FrontierQu Lean files (5 `sorry` + 7 axioms, near-tautological definitions — DESIGN-ONLY), and textbook qf_core rule modules (faraid exact fractions, qibla great-circle — sound and tested, standard work).

## Second pass — `research/science/` + algorithms/bulma/scripts (365 files)

Distinctive mechanisms found, with their defects stated:

| Idea | Where | Status |
|------|-------|--------|
| **Repo-as-measure-space + weakest-link geometric-mean fusion** with audit hash and self-verifying primitive proofs (theorems trivial; novelty is the meta-audit composition) | [unified_model/model.py](/Users/mac/Desktop/QuranFrontier/research/science/ai/unified_model/model.py) | BUILT+TESTED |
| **Exhaustive recomputation audit A1–A8** over all 114 surah datasets, exit 1 on any violation | [verify_math_translation.py](/Users/mac/Desktop/QuranFrontier/research/scripts/verify_math_translation.py) | BUILT (is itself a verifier) |
| **Defensible-LLM enforcement → liability mapping** — RULE/PRACTICE/VERIFY routing + defensibility score + audit trail per answer, then audit presence mapped to insurance premium tier/coverage | [defensible_llm.py](/Users/mac/Desktop/QuranFrontier/research/bulma_engine/core/defensible_llm.py), [coverage_engine.py](/Users/mac/Desktop/QuranFrontier/research/bulma_engine/insurance/coverage_engine.py) | BUILT-PARTIAL, untested |
| **Reality-check harness** — instantiates every science module and classifies PASS/FAIL/STUB/SKIP by actually calling `compute()` | [run_reality_check.py](/Users/mac/Desktop/QuranFrontier/research/science/ops/run_reality_check.py) | BUILT |
| **Patent-coverage audit** — which modules are grounded in none of the 45 filings, ranked | [patent_coverage_audit.py](/Users/mac/Desktop/QuranFrontier/research/science/ops/tools_scripts/patent_coverage_audit.py) | BUILT |
| **QFBench generators** for capabilities IslamicMMLU does not cover (qiraat, asbāb, ring, cross-links) | [qfbench.py](/Users/mac/Desktop/QuranFrontier/research/science/ops/benchmark/qfbench.py) | BUILT |
| **Isnad-authenticity GNN** — P(authentic \| narrator/edge features, chain structure); standard GNN on a real task | `frontier_neuro_symbolic/isnad_gnn/__init__.py` | BUILT, untested |
| **Ijma consensus monitor** — entropy of tafsir clusters with operational thresholds (C>0.9 established / 0.5–0.9 disputed) | `frontier_neuro_symbolic/ijma_monitor/__init__.py` | BUILT, untested |

**Decorative implementations found (do not cite):** the deontic verification checker encodes Z3 constraints but never calls `solver.check()`; the multi-agent debate verifier is a stub returning `satisfiable: True`; the 537-line Lean interface always returns a simulated success even when Lean is present (`_simulate_lean_execution`). Two concepts (`tahrif_detection`, `liquid_network`) have divergent double implementations. Seven substantive implementations hide inside `__init__.py` files >13KB.

## Second pass — Lean, `deliverable/`, `docs/`, `data/*.py`

| Idea | Where | Status |
|------|-------|--------|
| **Kernel-built DeckKernel/GapLaw/Sigma28** — 10 `decide` theorems in Lean *refuting* CQRF's own P10 deck-injectivity claim; general-ℓ gap law by excess peeling; zero `sorry` in the 9 lakefile files (oleans present). One honest stub: `fiber_generating_function := True` in Sigma28Letter | [DeckKernel.lean](/Users/mac/Desktop/QuranFrontier/research/math/formal/DeckKernel.lean), [GapLaw.lean](/Users/mac/Desktop/QuranFrontier/research/math/formal/GapLaw.lean) | KERNEL-BUILT |
| **Axiom-audit gate** — Alpöge/RH-replay 3-stage discipline (pinned toolchain → `#print axioms` whitelist → fresh-kernel `leanchecker`) as a repo script; catches real defects (Mathlib tactic under core-only toolchain) | [axiom_audit.py](/Users/mac/Desktop/QuranFrontier/research/math/formal/axiom_audit.py), [VERIFICATION_ALIGNMENT.md](/Users/mac/Desktop/QuranFrontier/docs/VERIFICATION_ALIGNMENT.md) | BUILT |
| **Z3-minimal-core → Lean theorem pipeline** — 39 generated theorems, each taking one minimal Z3 core as hypothesis, closed `by grind`. **Orphan:** in no lakefile, no olean | [QuranKernel.lean](/Users/mac/Desktop/QuranFrontier/research/cqrf/qmath/lean/QuranKernel.lean), generated by [lean.py](/Users/mac/Desktop/QuranFrontier/research/cqrf/qmath/lean.py) | BUILT-NOT-IN-LAKE |
| **OpenProblems.lean anti-autoformalization stance** — statements only, zero theorems, explicit refusal to fake an RH stand-in under a ℂ-free toolchain | [OpenProblems.lean](/Users/mac/Desktop/QuranFrontier/research/math/formal/OpenProblems.lean) | KERNEL-BUILT (as non-proof) |
| **Faraid TS engine** — exact fraction arithmetic incl. ʿumariyya, mushtāraka, ʿawl, akdariyya, radd, grandfather-siblings; 134 external test cases. Library only (no `src/app/`, no `node_modules`) — cannot `next build` as shipped | [faraid-engine](/Users/mac/Desktop/QuranFrontier/deliverable/apps/faraid-engine/) | BUILT, test-file present (not run in scan) |
| **Root resolver + physical-product pipelines** — replaces the corpus's "first 3 chars" root field with verified irregulars table + attested-stemmer, every output tagged method+confidence; ayah-pattern geometry computed from verse statistics (not fixed calligraphy) | [root_resolver.py](/Users/mac/Desktop/QuranFrontier/deliverable/physical_products/common/root_resolver.py), [pattern_engine.py](/Users/mac/Desktop/QuranFrontier/deliverable/physical_products/ayah_pattern/pattern_engine.py) | BUILT+TESTED |
| **Bulk-assignment detector + tier ceilings** — detects the pipeline's own overclaiming (e.g. "gravitation" bulk-assigned to ~897 verses); demotes pulsar/egg-earth verses to Tier 3; uncertainty engine with Brier target and confidence ceilings 0.85/0.75/0.60 | [bulk_assignment_detector.py](/Users/mac/Desktop/QuranFrontier/data/quran/corpus_extraction/framework/bulk_assignment_detector.py), [uncertainty_engine.py](/Users/mac/Desktop/QuranFrontier/data/quran/corpus_extraction/uncertainty/uncertainty_engine.py) | BUILT |
| **FrontierQu Lean** — sheaf-gluing tafsīr, qiraat univalence, Pareto maqāṣid: distinctive ideas, axiom-stub formalizations (5 files with `sorry`, nonexistent import, no aggregator, invalid lakefile.toml) — cannot build as-is | [FrontierQu/](/Users/mac/Desktop/QuranFrontier/core/nomos/formal/FrontierQu/) | DESIGN-ONLY |
| **ND-ECG proposals** — "Isnād of Care" chain-of-attention instrument; Verified Qurʾān + Receipt Standard for religious AI + custodian council. No counterpart code | [proposals/nd-ecg-2028](/Users/mac/Desktop/QuranFrontier/docs/proposals/nd-ecg-2028/) | DESIGN-ONLY |
| **Explorer engine** — disagreement-as-output idea, but its three data paths do not exist in the repo; cannot run | [engine.py](/Users/mac/Desktop/QuranFrontier/deliverable/apps/explorer/engine.py) | BLOCKED/STUB-HEAVY |

## Coverage accounting (whole workspace)

14,211 files excluding `.git`/`build`/`.lake`/`node_modules`: 1,932 `.py`, 267 `.md`, 19 `.lean` (incl. lakefile),
34 TS/JS — all parsed/inventoried; idea-bearing candidates read in depth in every tree
(`research/`, `core/`, `data/*.py`, `deliverable/`, `docs/`). Remaining by design: 11,268 JSON corpus files
inventoried by directory (reference data, 281MB under `data/`), 76 PDFs + 58 `.tex` (patent/report artifacts),
`_archive/` (156 files, incl. the quarantined pseudoscience tree), `dist/` build output, `.claude/` skills (76 files,
tooling not project ideas), and `build/lib/` shadow copies. Git history and working-tree deletions not inventoried.

## Top unique frontier ideas (ranked)

1. **Deck-kernel BEST computation with brute-force-found corrections** (#2) — the clearest "cited theorem → verified computation" closure in the repo, now strengthened: the Lean `DeckKernel.lean` kernel-*refutes* the deck-injectivity claim by `decide`, and the axiom-audit gate (second-pass Lean section) is the repo's distinctive verification protocol.
2. **Epistemic refusal machinery** (#8, #14, #15) — classical rules as executable refusals; silence and absence as typed values everywhere.
3. **Quantum negative control** (#5) — a framework whose Bell statistic is designed to fail, on purpose.
4. **Naskh/waqf source audits that lower their own counts** (#9, #10) — self-correcting scholarly data layers.
5. **Status lattices that cannot upgrade silently** (#19, #21, #18) — WARRANT-M join, frontier lattice, establishes/doesNotEstablish receipts.
6. **NOT_REPRESENTABLE as a first-class result** (#12) — records what the instrument must refuse to model.
7. **Parikh fiber + root-Parikh + word-combinatorics refutation bounds** (#1, #3, #4) — exact finite mathematics with the proof/refutation asymmetry stated.
8. **Lean-gated MCTS prover** (#22) — speculation quarantined, kernel decides.
9. **Machine-checked Fātiḥa theory from named sources** (#7).
10. **Primon-gas spectral profiles** (#20) — textbook identity generalised with an honest finite-case distinction.
