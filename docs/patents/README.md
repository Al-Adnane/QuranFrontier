# Provisional Patent Portfolio — PA-01 … PA-46

Drafting exercise for registered patent counsel. Each file is a complete
37 CFR 1.51(c) provisional application in LaTeX, compiled to PDF with
`tectonic` (XeTeX). Inventorship, assignorship and correspondence fields are
intentionally left blank for counsel to complete.

> **Not legal advice.** These documents are drafted artefacts produced from a
> research codebase. They have not been reviewed by a registered practitioner.

---

## Build

```bash
./build.sh            # regenerate every generated .tex, then compile all PDFs
./build.sh --check    # compile only (no regeneration)
```

Requires `tectonic` (`brew install tectonic`) and `python3`. The script reports
per-file error and overfull-box counts and exits non-zero on any failure.

## Layout

| Path | Role |
|---|---|
| `PORTFOLIO.pdf` | One-page index across all families: title, tagline, claim focus, repo grounding, claim/drawing counts |
| `PA-*.pdf` / `PA-*.tex` | The filings themselves |
| `_shared_preamble.tex` | Geometry, fonts, TikZ styles (`b` `g` `dm` `r` `n` `ar`), cover page, claims and abstract blocks, `\figpage` |
| `_spec.py` | The single `spec()` factory every family is declared through |
| `_builder.py` | Tranche A (PA-03 … PA-08) specs + the renderer + the portfolio index |
| `_specs_b.py` | Tranche B (PA-09 … PA-13) specs |
| `_specs_c.py` | Tranche C (PA-14 … PA-23) specs |
| `_specs_d.py` | Tranche D (PA-24 … PA-25) specs |
| `_specs_e.py` | Tranche E (PA-26 … PA-30) specs |
| `_specs_f.py` | Tranche F (PA-31 … PA-40) specs |
| `_specs_g.py` | Tranche G (PA-41 … PA-45) specs |
| `_specs_h.py` | Tranche H (PA-46) spec |
| `build.sh` | Regenerate + compile + sweep build artefacts |

PA-01 and PA-02 predate the generator and are maintained as standalone sources.
PA-03 … PA-46 are **generated** — edit the specs, not the `.tex`.

## The families

| # | Title | Claim focus | Grounding |
|---|---|---|---|
| PA-01 | Confidence-gated delegation with normative veto and auditable authority | Conjunctive authorisation gate over a tier-ordered evidence vector | `nomos/consciousness/consciousness/{evidence,consensus,calibration,metacognitive}.py` |
| PA-02 | Self-modifying type universe under proof-carrying rule substitution | Type hierarchy extended under proof-carrying rule substitution | `nomos/consciousness/architecture/self_modifying_hott.py` |
| PA-03 | Emergent inter-substrate communication protocol by mutual-information maximization | Mutual-information-maximising protocol discovery between substrates | `nomos/consciousness/architecture/emergent_language.py` |
| PA-04 | Inter-substrate entanglement protocol with CHSH verification and fidelity-decayed swapping | CHSH verification and fidelity-decayed swapping as a coupling test | `nomos/consciousness/architecture/entanglement.py` |
| PA-05 | Substrate failure lifecycle with live state migration and reintegration | Graded health states, quarantine, live migration, reintegration | `nomos/consciousness/architecture/lifecycle.py` |
| PA-06 | Veto-fusion of vector-valued domain scalars under applicability filtering | Weighted geometric mean with an applicability-conditioned veto | `nomos/applications/normative_engine/engine.py` |
| PA-07 | Adversarial-corroboration certification with dynamic confidence thresholding | Dynamic confidence threshold that rises with source contention | `research/frontier_neuro_symbolic/ijaz_discriminator/` |
| PA-08 | Ranked abrogation detection under an ordering constraint with temporal admissibility | Ranked supersession gated by a monotone deontic ordering | `research/frontier_neuro_symbolic/quranic_topos/` |
| PA-09 | Morphological equivariance as an architectural constraint with a measured violation score | Root symmetry built into the feature map, not penalised in loss | `research/frontier_neuro_symbolic/sheaf_nn/equivariance.py` |
| PA-10 | Homological characterisation of an interpretation space by persistence and stability | Betti numbers, persistence and stability of an interpretation space | `research/frontier_neuro_symbolic/dag_naskh/cohomology.py` |
| PA-11 | Transmission-chain authenticity computed over a typed graph of speakers and links | Link-typed transmission graph with a weakest-link gate | `research/frontier_neuro_symbolic/isnad_gnn/` |
| PA-12 | Typed normative category with composition verification and natural-transformation checking | Deontically typed category with a pre-formation composition gate | `nomos/applications/normative_engine/engine.py` |
| PA-13 | Temporal attribution by decay-weighted relation accumulation with excitation-suppressed evidence | Decay-binned accumulation with excitation-suppressed evidence | `research/frontier_neuro_symbolic/temporal_graph/` |
| PA-14 | Liquid time-constant recurrent cell for character-level morphological classification | Sigmoid-adaptive timescale; dwell record marks root consonants | `products/arabic_nlp/liquid_cell.py:119-189` |
| PA-15 | Computerised heir-share determination by maximum of three grandfather options with zone exclusion | Max(A=1/6, B=1/3 remainder, C=brother-share); 2/3-zone sisters excluded | `deliverable/apps/faraid-engine/src/lib/calc/special-cases.ts:336-585` |
| PA-16 | Two-layer Arabic root resolution with verified-stemmer acceptance and fewest-strips selection | Irregulars first, verified stems only, unresolved otherwise | `deliverable/physical_products/common/root_resolver.py:98-138` |
| PA-17 | Deterministic generation of geometric art parameters from verse structure statistics | Letter count → fold, root count → layers, word count → depth | `deliverable/physical_products/ayah_pattern/pattern_engine.py:77-79` |
| PA-18 | Triggered redistribution of a combined grandfather-sibling share after proportional reduction | Awl fires + grandfather/sister present → re-split 2:1 | `deliverable/apps/faraid-engine/src/lib/calc/special-cases.ts:203-259` |
| PA-19 | Cross-domain structural analogy by role-based subgraph isomorphism with analogy discount | 0.4/0.4/0.2 weighting, ×0.90 discount, thresholded caveats | `products/analogy_engine/engine.py:229-244` |
| PA-20 | Spouse-priority remainder override for maternal share in presence of father | Mother = 1/3 of remainder after spouse; fixed triples | `deliverable/apps/faraid-engine/src/lib/calc/special-cases.ts:31-109` |
| PA-21 | Multi-dimensional model evaluation with sample-count-invariant normalisation and multiplicative hallucination penalty | Equal-weight categories; trust = accuracy × (1 − hallucination); Wilson intervals | `infra/deploy/huggingface_space/src/mizan_score.py:71-80,108-110` |
| PA-22 | Quantum circuit encoding of verse semantics as rotation angles with entanglement and category readout | θᵢ = π·feature; CNOT ladder; bitstring → category table | `products/quantum_tafsir/circuit_builder.py:99-175` |
| PA-23 | Query-type-conditioned defensibility scoring of language-model output with liability-coverage mapping | Base scores +0.05/−0.15; tiers at 0.85/0.70/0.50; gate at 0.70 | `research/bulma_engine/core/defensible_llm.py:314-350` |
| PA-24 | Abrogation-resolved contradiction checking in a deontic knowledge base | Verdicts violated / abrogated / consistent with an audit trail | `research/frontier_neuro_symbolic/dag_naskh/naskh_solver.py` |
| PA-25 | School incompatibility via commutator norm of tafsir POVMs | Non-commuting observables; interference preserves multiple meanings | `research/frontier_neuro_symbolic/quantum_tafsir/__init__.py` |
| PA-26 | Bayesian hadith authentication with collection-prior knowledge | Posterior from chain strength, corroboration, textual consistency | `hadith/src/hadith_math/authentication.py` |
| PA-27 | Isnad graph centrality analysis for identification of key narrators | Degree/betweenness/closeness/PageRank over the transmission network | `hadith/src/hadith_math/isnad_analysis.py:29-31` |
| PA-28 | Isnad chain strength computation with temporal validity checking | Product of narrator reliability, edge weights, temporal bonus | `hadith/src/hadith_math/isnad_analysis.py:42-253` |
| PA-29 | Matn ruling vector classification of hadith text | 5-dimensional ruling vector over obligation…permissibility | `hadith/src/hadith_math/transformer.py:317-323` |
| PA-30 | Hadith theme classification hierarchy via token-to-theme mapping | Hierarchical classification into Islamic knowledge categories | `hadith/src/hadith_math/transformer.py:144` |
| PA-31 | Adaptive-curvature hyperbolic embeddings for hierarchical Quranic concepts | Per-depth curvature with joint loss and per-depth distortion report | `islamic/quran_core/reasoning/hyperbolic_embeddings/` |
| PA-32 | Arity-preserving hypergraph knowledge base for multi-verse relationships | n-ary hyperedges with provenance; worst-constituent gating | `islamic/quran_core/reasoning/hypergraph_kb/` |
| PA-33 | Complexity-adaptive liquid neural networks with a reported reasoning budget | Input-complexity-driven time constants with budget regression gate | `islamic/quran_core/reasoning/liquid_network/` |
| PA-34 | Structured multi-agent debate with verifier gate for religious determinations | Evidence gate + consensus threshold; unresolved status withheld | `islamic/quran_core/reasoning/multi_agent/` |
| PA-35 | Ambiguity-preserving tafsir via superposed interpretation states | Normalised reading amplitudes; interference; deferred collapse | `islamic/quran_core/reasoning/quantum_tafsir/` |
| PA-36 | Topos-theoretic consistency analysis of a religious corpus | Global-section test localising local-to-global inconsistency | `islamic/quran_core/reasoning/quranic_topos/` |
| PA-37 | Tensor network clustering of Quranic chapters by entanglement signature | MPS decomposition; clustering by entanglement spectra across cuts | `islamic/quran_core/reasoning/sura_clustering_tool/` |
| PA-38 | Sheaf neural networks for glocal context with a gap report | Learned restriction maps; per-overlap consistency gap as conflict site | `islamic/quran_core/reasoning/sheaf_nn/` |
| PA-39 | Rhetoric-preserving information bottleneck for stylistic text | Preservation score vs gold annotation; capacity chosen on evidence | `islamic/quran_core/models/balaghah_bottleneck.py` |
| PA-40 | Traceable formalization of biological process descriptions into executable models | Span-level provenance per model element; coverage score + simulation check | `islamic/quran_core/models/biological_genetic_formalization.py` |
| PA-41 | Toroidal resonator scoring by integer topological charge and spectral coherence | Charge from dominant/min-positive frequency ratio; bounded score with bound verification | `_archive/science_generated/qalb_field_theory/` |
| PA-42 | Discrete orthogonal split of a sampled vector field with a harmonic-fraction score | Mean + gradient projection + rotational residual; unit-interval score + marker | `_archive/science_generated/tajalli_hodge_decomposition/` |
| PA-43 | Block-parity iterative correction of a binary state with efficiency and gain reporting | Fixed-size parity rounds; before/after fractions, efficiency, floored gain | `_archive/science_generated/istighfar_error_correction/` |
| PA-44 | Deformation path length as a contractibility score between two representation states | Sampled interpolation path length → bounded contractibility × direction | `_archive/science_generated/mithaq_covenant_homotopy/` |
| PA-45 | Regime-selected damped return with a Lyapunov certificate and a return score | Damping-ratio regime selection; Lyapunov certificate + clamped return score | `_archive/science_generated/sukun_dynamical_equilibrium/` |
| PA-46 | Learned multi-valued logic apparatus with a first-class contradiction verdict | Trainable k×k / k×k×k operator tensors contracted over an outer product; both and neither are negation fixed points; contradiction and indeterminacy emitted as distinct output states | `islamic/traditions/analysis/catuskoti_network.py`, `islamic/traditions/analysis/jain_seven_valued_network.py`, `products/interfaith/tradition_loader.py` |

## Drafting conventions

* Every filing states its own **technical field**, then frames the background as
  *deficiencies of existing arrangements* rather than as a generic statement of
  the art.
* Independent claims are drafted as **methods**. The last two claims of every
  generated family are an **apparatus** claim and a **non-transitory
  computer-readable medium** claim.
* Claims target the **combination**, never a component in isolation — the
  prediction mechanisms themselves are left unclaimed.
* Aggregate scores are stated alongside their **minimum** or their **worst
  constituent**, so a determination cannot be carried by a favourable average.
* Refusals and failed compositions are **retained** and made reportable, rather
  than discarded.
* Figures sit on their own sheets and are referenced by number in the detailed
  description.

## Adding a family

Append a `spec(...)` call to the tranche module for the next free number
(`_specs_g.py` and `SPECS_G` currently) and add its number to that tranche's
list. The renderer handles numbering, section headings, claim enumeration,
abstract, and drawing sheets.

```python
PA14 = spec(
    num="PA-14",
    slug="short-kebab-slug",
    title="TITLE IN CAPS",
    tagline="One-line summary for the cover page.",
    field="This disclosure relates to ...",
    background=["deficiency 1", "deficiency 2", ...],
    summary=["method step 1", ...],
    figures=[("Figure Caption", r"""
\node[b] (a) at (0,0) {first node};
\node[g,below=9mm of a] (b) {$x=1$};
\draw[ar] (a)--(b);
""")],
    sections=[("1. Terminology", ["**Term.** definition,"]),
              ("2. Mechanism (FIG. 1)", ["prose ..."])],
    claims=["A computer-implemented method ...", ...],
    abstract="One paragraph.",
    embodiments=["In an embodiment, ..."],
    advantages=["bullet 1"],
)
```

Available TikZ styles inside a `figures` entry: `b` (blue block), `g` (green
emphasis), `dm` (yellow diamond), `r` (red / negative branch), `n` (plain note),
`ar` (arrow). Coordinates may use `right=8mm of x`, `below=9mm of x`, `at (x,y)`.

**Gotcha.** Inside a raw `r"""…"""` figure body, write LaTeX macros with a
*single* backslash (`\theta`, `\dfrac`, `\tau`) and use `\\` only for a line
break inside node text. Doubling a macro's backslash silently inserts a line
break and turns the macro into literal letters.

## Verified state

All 14 documents compile with **zero errors and zero overfull boxes** under
`tectonic`. Residual `Underfull \hbox` warnings occur on the cover page and in
the brief-description-of-drawings block; both are cosmetic and arise from
short, unstretchable lines.
