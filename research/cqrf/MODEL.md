# CQRF — the model, its propositions, and its limits

This file defines the mathematics that produces every number in a CQRF record, states
the propositions the model rests on, and names the test that checks each one. If a
proposition loses its test, or a test fails, the model is no longer sound — that is the
purpose of the arrangement.

Nothing here interprets. No map in this file touches meaning, *ḥukm*, or spiritual state.

## Why this is an auxiliary layer, in the Qur'ān's own words

The model is a concordance and indexing aid, and the tradition's own reasons for saying a
computational layer cannot stand in the place of meaning are textual. Adopted 2026-10-23 from
a review of the model's epistemological framing:

| verse | what it says about a closed system |
|---|---|
| **18:109** | "If the ocean were ink for the words of my Lord, it would run out before the words were finished" — the meaning is not exhaustible by enumeration. |
| **6:59** | "With Him are the keys of the unseen; none knows them except Him" — the unseen is not a computable field. |
| **17:88** | "If mankind and the jinn gathered to produce the like of this Qur'ān, they could not" — inimitability is not a metric this layer may score. |

These three are why Level 4 is last, narrowed, and labelled auxiliary, and why the forbidden
keys in `core/guardrails.py` exist as enforcement rather than advice.

---

## 1. The maps

Let `Σ₂₈` be the 28 canonical letters in Abjad order (`normalizer.ARABIC_ALPHABET_28`).

| map | type | definition |
|---|---|---|
| `ν` | Text → Σ₂₈* | normalisation: folds alef/hamza forms, drops combining marks and tatweel |
| `π` | Σ₂₈* → ℕ²⁸ | Parikh map, `π(w) = Σ_k e_{w_k}` — the letter-count vector |
| `v` | — | `v = π(ν(a))` for a verse `a` |
| `ℓ` | ℕ²⁸ → ℕ | `ℓ = 𝟙 · v` — the unweighted letter functional |
| `α` | ℕ²⁸ → ℕ | `α = A · v` — the Abjad-weighted functional (`A` = al-Ḥisāb al-Jumalī weights) |
| `S_letter` | ℕ²⁸ → ℕ² | `S_letter = (ℓ, α) = L · v` with `L = [𝟙 ; A] : ℚ²⁸ → ℚ²` |
| `W_word` | Text → ℕ | `W_word(a) = # { t ∈ τ(a) : ν(t) ≠ ε }`, `τ` = whitespace segmentation, `ν` = the Σ₂₈ normalization: a token counts as a word iff it carries at least one Σ₂₈ letter (standalone waqf marks do not count) |

**Two monoids, kept apart.** `ν`, `π`, `ℓ`, `α`, `S_letter` live on the *letter* monoid
`Σ₂₈*`. `W_word` lives on the *word* monoid of `τ`. `W_word` is **not** a functional of
`v`, so it is reported separately and never folded into `S_letter`. (An earlier draft
wrote `S = (w, ℓ, α)` with `w` inside; that conflated two monoids — fixed.)

**A verse's identity is its verse key.** `S_letter` is a structural summary, never an
identifier or fingerprint. See P4, P8.

### The ledger

Every shipped quantity is tagged in `model.LEDGER`:

| tag | meaning | examples |
|---|---|---|
| `derived` | a value of a stated map | `letterFunctionals`, `parikh`, `wordCount`, `abjadValue`, `embedding` |
| `source` | retrieved transmitted data | `morphologicalRoots` |
| `authored` | a modelling choice | `ontologyAssignment` (M/K/N verse ranges over 2:2–2:20; the division itself cited to Mujāhid) |
| `categorical` | a level, never a number | `residualOmega` |

`assert_ledger_respected` refuses to serialise an `authored` or `categorical` quantity
inside the derived Level-4 block. `ontologyAssignment` and `residualOmega` therefore live
in Level 3, where authored content belongs.

`ontologyFusion` (μ_min_M = min(μ_ghayb, μ_revelation, μ_ākhirah)) was **removed
2026-10-23**. It was a rule with no values and no use. ansari.chat (claim O1, 3/3) holds
numeric degrees on such categories acceptable only as a transparent method whose criteria
are sourced from the classical works, and this index has no such criteria. The embedding's
`nearest_group` label was removed for the same reason (claim O2). Its centroids are fitted
to the verses they would label, so the label cannot be verified. See `ANSARI_REVIEW.md`.

---

## 2. Propositions

### P1 — `π` is a monoid homomorphism

`π(u·w) = π(u) + π(w)`, `π(ε) = 0`.

*Proof.* `π(u·w) = Σ_{c ∈ u·w} e_c = Σ_{c ∈ u} e_c + Σ_{c ∈ w} e_c`. ∎
*Check:* `test_P1_pi_is_a_monoid_homomorphism`.

### P2 — the kernel of `π` is the anagram relation

`π(a) = π(b)` ⟺ `a ~ b`, where `~` says `a` and `b` have the same letter multiset.
Equivalently, `π` is the isomorphism `Σ₂₈*/~ ≅ ℕ²⁸`.

*Proof.* `π` is the unique monoid homomorphism `Σ₂₈* → ℕ²⁸` sending `c_i ↦ e_i`. Since
`ℕ²⁸` is the free commutative monoid on 28 generators, `π` factors as
`Σ₂₈* → Σ₂₈*/~ → ℕ²⁸`, and the second arrow is an isomorphism (it maps the class of a
word to its count vector, whose coordinates recover the multiset). Hence `ker(π) = ~`. ∎
*Check:* `test_P2_kernel_is_the_anagram_relation`.

### P3 — `S_letter` is a rank-2 quotient of ℕ²⁸

`rank(L) = 2` and `dim ker(L) = 26`.

*Proof.* `rank(L) = dim span{𝟙, A}`. `A ∉ span{𝟙}` because `A` is not constant — it has
28 distinct values, witnessed by `A(ا) = 1` and `A(غ) = 1000`. So the two rows are
independent, `rank = 2`, and `dim ker = 28 − 2 = 26`. Since `S_letter = L ∘ π`, we get
`ker(S_letter) ⊇ ker(π)`, with the 26-dimensional kernel acting mod commutativity. ∎
*Check:* `test_P3_rank_and_kernel_of_L`.

**Consequence.** `S_letter` fixes at most a 2-dimensional slice of the 28-dimensional
letter distribution. It is a lossy projection, not a fingerprint.

### P4 — `S_letter` is not injective, and equal `S_letter` is not sufficient for `~`

*Proof.* Non-injectivity is immediate from P3 (`ker L ≠ 0`). Sufficiency fails already
on multisets: `{ا, ج}` and `{ب, ب}` both have `ℓ = 2` and `α = 4`, yet are not
permutations of each other. ∎
*Check:* `test_P4_S_is_not_injective_and_not_sufficient` (synthetic witness, plus the
real corpus witness 2:47 / 2:122).

### P5 — `α` is a high-variance functional

One letter moves `ℓ` by ±1 and `α` by up to ±1000.

*Proof.* `α = Σ_c A_c v_c`, so `∂α/∂v_c = A_c`, and `max A = 1000` (`غ`), `min A = 1`
(`ا`); `ℓ`'s coefficients are all `1`. ∎
*Check:* `test_P5_alpha_is_high_variance`.

**Consequence.** `ℓ` and `α` are not commensurable summaries. A single `غ` outweighs a
thousand letters of `ℓ`. `α` is dominated by its heaviest letters.

### P6 — the word monoid is independent of `v`

`W_word` is not a function of `v`.

*Proof.* Witness `"اب"` vs `"ا ب"`: `ν` drops the space, so `π` is equal, while `τ`
splits them, so `W_word` is `1` vs `2`. Two texts with equal `v` and different `W_word`
means no function of `v` can compute `W_word`. ∎
*Check:* `test_P6_word_monoid_is_independent_of_v`.

### P7 — the shipped numbers equal the definitions

On every record, `ℓ = |ν(a)| = letterCount_sigma28` and `α = Abjad total = A·v`.

*Enforcement (not just a check).* `CQRFVerseRecord.to_dict()` recomputes `ℓ`, `α` and
`W_word` from the definitions and asserts equality with the stored integers **before
serialising**. A falsified count cannot leave the system.

```python
rec.abjad_total = 2221          # falsify
rec.to_dict()                   # AssertionError: α=A·π(ν(a))=2220 disagrees with 2221
```
*Check:* `test_P7_shipped_numbers_equal_the_definitions`.

### P8 — the S-classes on al-Baqarah are exactly the verbatim repetitions

On 2:1–286, the non-trivial `S_letter`-equivalence classes are exactly two, and both
consist of two verbatim-identical verses:

| class `(ℓ, α)` | members | relation |
|---|---|---|
| `(55, 4822)` | 2:47, 2:122 | identical text |
| `(53, 3826)` | 2:134, 2:141 | identical text |

*Consequence.* `S_letter` cannot separate a verse from its own repetition — precisely
the *takrīr* that carries rhetorical weight at 2:122. The layer is blind to it. The
record therefore identifies a verse by its key and labels `S_letter` a summary, and
`guardrails.py` blocks any field claiming otherwise (`*_fingerprint`, `unique_verse_*`,
`meaning_hash`, …).
*Check:* `test_P8_S_equivalence_is_verbatim_repetition`.

### P9 — the n-gram lift is a homomorphism into the *sliding-window* monoid

**This corrects a first-draft error.** I initially claimed lifting the Parikh map to
letter n-grams "preserves P1–P2, still a monoid homomorphism". That is false for n > 1.
Counterexample: `ngram_counts("اب"+"جد", 2) ≠ ngram_counts("اب",2) + ngram_counts("جد",2)`,
because `بج` straddles the join and belongs to neither side.

The correct statement: define the **sliding-window operation** (heads and tails hold *up to* n−1 letters,
so that short words are covered; it is associative on the images of words)

$$W_n \;=\; \Sigma^{n-1} \times \mathbb{N}^{(\Sigma^n)} \times \Sigma^{n-1},
\qquad (p,c,s)\otimes(p',c',s') \;=\; \bigl(p,\; c + c' + \beta(s,p'),\; s'\bigr)$$

where `β(s, p')` counts the n-grams of the join `s·p'` lying wholly in neither part, and
`Φ_n(w) = (head, counts of n-grams of w, tail)`. Then `Φ_n(u·w) = Φ_n(u) ⊗ Φ_n(w)`, and
`Φ_1` reduces to `π`.

*Proof.* The n-grams of `u·w` split into those inside `u`, those inside `w`, and those
crossing the join. Every crossing n-gram lies in the window `tail(u)·head(w)` and is
counted by β; conversely every gram counted by β crosses. The head of `u·w` is the head
of `u` and its tail is the tail of `w` whenever `|u|, |w| ≥ n−1`. The target operation is
associative because concatenation is, and `Φ_1` counts single letters, i.e. `π`. ∎
*Check:* `test_P9_ngram_lift_is_a_sliding_window_homomorphism` (also asserts the *false*
naive form fails, so the correction cannot be silently reverted).

### P10, CORRECTED — the earlier statement was false

**The shipped claim is withdrawn.** P10 read *"with distinct end sentinels, Φ_n is injective
for n ≥ 2"*, proved by a "unique Eulerian path". **Eulerian paths in a multigraph with
repeated n-grams are not unique**, so the claim is false and has been since it was written.

**Counterexample (n = 3, sentinels included; reversal alone would give at most two words):**

```
aaaabaa  ~  aaabaaa  ~  aabaaaa       three words, one deck
deck = { ⊳⊳a, ⊳aa, aa⊳, a⊳⊳, aaa, aab, aba, baa }
```

Exhaustive search over |w| ≤ 11 on a two-letter alphabet: at n = 2, **3,632** collisions, of which
**3,468 are non-reversal**; at n = 3, **2,358**, of which **2,106 are non-reversal**. A word and its
reverse *can* share a deck (`aaba`, `abaa`) but need not (`ab`, `ba`). *Corrected 2026-12-25: this said
"96, all reversals" at n = 2, and that reversal is always in the kernel. Lean refutes the second.*

**The corrected theorem** (full statement, proof and verification in
[`THEOREM.md`](THEOREM.md)):

> Φ_n(w) determines w **iff** the n-gram multigraph of the bracketed word admits a **unique
> Eulerian path**. The number of words sharing a deck equals the Eulerian path count, which
> the **BEST theorem** computes in polynomial time via an arborescence count.

**Corollary (sufficient condition).** If no two n-grams of the bracketed word begin with the same n−1 letters,
the path never has a choice, and Φ_n determines the word (Lean: `P10_when_starts_differ`). *Corrected
2026-12-25: this asked only that the n-grams differ from each other, which is not enough: `abaca` and `acaba`
have the same bigrams, each once (Lean: `P10_distinct_not_enough`).*

Verified: the Eulerian path count equals the colliding-word count on **938/938** distinct
decks (words of length 2–9, alphabet {a,b}). Computed in the package by
`model.eulerian_path_count`.

**What is NOT affected.** P9 (the sliding-window homomorphism) stands — this concerns
injectivity, not additivity. No corpus value changes: the corpus uses Φ_n as a *feature* and
reports a digest; it never emitted an injectivity claim. The falsehood was in the stated
proposition, not in the data.

### The full scan

Four registers were scanned — the Wikipedia lists of unsolved problems in mathematics
and in computer science, the WORDS-conference open-problems collection (Néraud,
arXiv:1705.04055), and the Erdős Problems database (1,221 problems). That is
**≈1,541 problems across four sources**, of which **19 carry any contact** with this
framework: **11 testable**, **2 analogies**, and **6 recorded as no-contact**. Eleven
probes are implemented.

The contact is **not** spread evenly, and that is the finding: **7 of the 19 come from
combinatorics on words** — where the objects *are* words, as ours are — and **4 from
additive combinatorics** of the Parikh vectors. The remaining ~1,520 problems, including
all 576 in the Erdős number-theory tag, have none.

### Word combinatorics: the quantities we can actually compute

Because our object is a set of words over a 28-letter alphabet, the WORDS register is
the one place where the open problems are about *our* objects rather than analogous ones.
Measured on **400 sampled verses** (`cqrf/core/word_combinatorics.py`):

| problem | claim | result |
|---|---|---|
| **Square conjecture** | a word of length n has ≤ n distinct squares | **0 violations**, worst ratio **0.118** |
| **Runs conjecture** | ≤ n runs (stated for *binary* alphabets) | 0 violations, worst ratio **0.211** — **not testable** in a 28-letter alphabet, and reported as such |
| Palindrome bound | ≤ n distinct palindromic factors | 0 violations |
| Factor complexity | p(k), and p(k)/k | max p(k)/k ≈ 76 |
| Max exponent | Dejean-type repetition threshold statistic | max **3.0** |

**Passing a bound is consistency, not proof.** A finite word can refute such a bound with
one counterexample and can never establish it. The Runs claim is stated for binary
alphabets, so our corpus cannot test it — the measurement is reported, the claim is not.

**Recorded as not implemented (OP7, word-representable graphs).** This is the one listed
area whose objects are words *by definition* rather than by analogy, and it is
deliberately absent: the definition turns on a parity condition for alternation that the
tertiary summaries do not pin down — the naive readings give only clique-like graphs,
which contradicts C₄ being representable. Rather than reconstruct the definition from
memory and ship a wrong probe, it is marked as requiring the primary source.



---

## 9. On "L20" and "quantic": what was there, and what is real

v4.7 shipped an "L1–L20" architecture and a module called `quantic_agents`. Both need
stating plainly:

* **"Quantic" means QUANTITATIVE.** The module's own docstring says so: *"'Quantic' here
  means quantitative formal indices (measurable formulas), NOT quantum-mystical or
  spiritual scores."* A grep of that file for `hilbert`, `density`, `entangle`,
  `superpos`, `amplitude`, `phase`, `tensor`, `commut`, `unitary`, `operator` returns
  **zero hits**. Its mathematics is `cosine`, Shannon entropy, a marker density and
  `1 − exp(−α·density)`.
* **L5–L20 are stubs.** The architecture document says *"Stub/schema: L5–L20 with typed
  placeholders"*, and the JSON contains `"stub"` 16 times. L1–L4 are implemented; the
  rest are names.

So there was no quantum layer to inherit, and adding "L20" would mean adding a name to an
empty scaffold. What follows is instead a real layer, named for what it is.

### The layers actually implemented

| layer | mathematics | status |
|---|---|---|
| L1 textual | text, qirāʾāt tri-state, sourced revelation place | implemented |
| L2 classical | located citations with locators + SHA; measured reception | implemented |
| L3 methodology | cited rhetoric; Ω positions; per-claim dalālah | implemented |
| L4 structural | ν, π, S_letter, Parikh, n-gram lift Φ_n, Abjad, morphology | implemented |
| **contrast** | corpus-frequency + permutation nulls | implemented |
| **word combinatorics** | squares, runs, max exponent, palindromes, abelian squares | implemented |
| **quantum information** | density matrix, von Neumann entropy, purity, spectral gap, fidelity, CHSH control | implemented |
| reception / silence | coverage status, per-discipline silence | implemented |
| open-problem probes | P1–P10 tests, Brouwer, sunflower, Frankl, Sidon, scan register | implemented |

A further layer would be added the same way: name the mathematics, state what it computes,
report it against a null, and say what it cannot do. Naming a level without mathematics is
not a layer.

### The quantum-information layer (mathematics only)

`cqrf/core/quantum_info.py` uses quantum information theory as a **linear-algebraic tool
on text**:

* **Density matrix** ρ = MM†/tr(MM†) from the row-stochastic letter-*transition* operator M.
  Positive semidefinite, unit trace. Built from transitions, so it is not diagonal.
* **Von Neumann entropy** S(ρ) = −tr(ρ log₂ ρ). This must generalise the Shannon entropy
  already in the model — and it does: for diagonal ρ they coincide exactly (unit-tested).
  On real verses S(ρ) **differs** from the diagonal (Shannon) value by **0.65–1.13 bits**,
  which is the evidence that the layer carries *order* rather than restating letter counts.
* **Purity** tr(ρ²) and the **spectral gap** of the transition operator (mixing rate).
* **Fidelity** between two surahs' states — F(ρ,ρ)=1 exactly, and distinct surah pairs give
  distinct values (F(1,112)=0.282, F(1,36)=0.336, F(112,36)=0.228): a principled similarity
  rather than a cosine on counts.
* **CHSH (Bell) statistic** on a bipartition of each verse. Text is a classical system, so
  |S| ≤ 2 **must** hold. Measured: max |S| = **0.769** over 285 verses, **0 violations**.
  This is a *negative control* — it verifies the formalism is applied correctly. A violation
  would indicate an implementation error, not a discovery, and the bound check is unit-tested
  with correlators that *do* give S = 4, so it is not a rubber stamp.

**No physical claim.** No verse is a quantum system; "quantum" here names a branch of linear
algebra and probability. `quantumProfile.noPhysicalClaim` says so in every record.

---

## 11. Formal verification, and what is NOT formally verified

Modelled on `openai/math`, which publishes 719 manuscripts of which ~42% carry Lean
formalizations and states plainly that *"some of the unformalized results could have
issues."* That disclosure is the standard adopted here.

**Lean 4 is the last word.** One `lake build` (core Lean, no Mathlib) checks everything below. No theorem uses
`sorry`, `native_decide` or an axiom of ours; `#print axioms` is asked for each one.

* `research/math/formal/`: the mathematics of the model, written by hand.
* `research/cqrf/qmath/lean/`: the logic of the Qurʾān model, generated from its data by
  `python -m research.cqrf.ml.certify`.

Z3 finds the proofs and Lean checks them. While the model is built for all 20 readings, every question put to Z3
is recorded, and each answer must follow from a Lean theorem: a proof when formulas cannot hold together, a small
finite world when they can. `certify --check` fails and names the gap otherwise, so a new sura needs its Lean
proofs to pass.

| claim | grade | theorem |
|---|---|---|
| **P1** π is a monoid homomorphism | **lean_proved** | `parikh_append` |
| **P2** kernel of π is the anagram relation; π is onto ℕ²⁸ | **lean_proved** | `P2_kernel`, `P2_onto` |
| **P3** rank L = 2, dim ker L = 26 | **lean_proved** | `P3_independent`, `P3_kernel` |
| **P4** S_letter not injective | **lean_proved** | `S_letter_non_injective`, `S_not_injective`, `S_has_nontrivial_kernel` |
| **P5** α moves by ≤1000, ℓ by 1 | **lean_proved** | `abjadVal_bounds_all` |
| **P6** the word count is no function of v | **lean_proved** | `P6` |
| **P7** stored numbers equal their definitions | computation_verified | a statement about files, asserted when they are written |
| **P8** S-classes on al-Baqarah | **lean_proved** | `P8_letters`, `P8_values`, `P8_pairs`, `P8_verbatim`: ℓ and α computed by Lean from the letters |
| **P9** the n-gram lift | **lean_proved** | `P9`, `P9_assoc`, `P9_one`, `P9_not_additive` |
| **P10** a deck determines its word iff it has one Eulerian path; words and paths correspond one to one | **lean_proved**, every alphabet, every n ≥ 2 | `P10`, `P10_word`, `P10_path`, `P10_when_starts_differ`; refutation of the first draft: `phi_three_not_injective` |
| **CHSH** classical bound, any finite distribution | **lean_proved** | `CHSH` |

**Not in Lean.** (1) That the BEST formula counts the Eulerian paths: a cited theorem, checked here against
enumeration on small cases. (2) That a formula is the right translation of a verse, and that a quotation is in its
source. (3) ν, the reduction of the written text to 28 letters, which is Python.

*(Corrected 2026-12-25: this section named a `native_decide` proof that no longer exists, and listed P2, P6 and P9
as unformalized.)*

**The P4 witness, machine-found and then re-verified by hand.** Z3 produced two distinct
letter multisets with identical (ℓ, α):

```
u = {ب:1748, ت:1, خ:1, ع:1, غ:1, ل:1, و:1, ي:1}     Σ = 1755,  A·u = 5612
w = {ا:1736, ث:1, ج:1, ح:1, … }                     Σ = 1755,  A·w = 5612
```

A test recomputes both sums independently rather than trusting the solver's model.

**One query was initially refuted, and it was my encoding that was wrong.** I asserted a
single non-negative vector v with Σv = 0 and v ≠ 0, which is contradictory. Z3 returned
`unsat`, and it *looked like a refutation of our own P4*. The kernel is signed; the honest
formulation is two multisets, which discharges with the witness above.

---

## 12. Source mining: reading the tradition, not just indexing it

Everything before this indexed the retrieved sources. This reads them. Two structures
are derived from what we already hold, and neither is our judgement about the text.

### The tradition's own cross-reference graph

Every commentary span is text, and mufassirūn cite *other verses* when explaining one.
Extracting those citations yields **the tradition's own map of which verses belong
together** — al-munāsabāt as the commentators practised it.

**The extraction had to be fixed, and the first attempt is worth recording.** A naive
`\d+:\d+` pattern produced 10,337 "edges" whose sampled contexts were *bibliographic*:
`تاريخ الطبري 8 : 160`, `التهذيب 10 : 88` — volume and page. A marker heuristic still
admitted `معاني القرآن 1 : 10`. Only **sūrah-name anchoring** — matching `سورة <name>`
against our own `chapters.json` — removed the ambiguity, because a book title cannot be
mistaken for a sūrah name.

Measured on 9,581 spans:

| quantity | value |
|---|---|
| verses whose commentary cites another verse | 995 |
| citation instances | 2,882 |
| distinct directed edges | 2,748 |
| median same-sūrah citation distance | 11 verses |
| distance profile | 28% adjacent · 21% near · 27% mid · **23% distant (>50)** |

The tradition's intra-sūrah citations are **spread across all distances**, not dominated
by adjacency — a measured property, and one no amount of mathematics would have produced.
Most-cited verses include **9:5**, **4:176** (the inheritance verse) and **57:13**.

*Caution held throughout:* absence of an edge means we did not retrieve that citation,
not that the tradition is silent.

### Root concordance

Morphology is complete, so the framework can index by root across the whole Qurʾān:

| quantity | value |
|---|---|
| distinct roots | **1,642** |
| verse-root tokens | 44,430 |
| hapax roots (one verse only) | **416 (25.3%)** |
| verses indexed | 6,214 |
| top roots | اله (1,879), قول (1,383), كون (1,176), ربب (871), علم (728) |

The distinct-root count lands in the ~1,600–1,700 range usually cited for the Qurʾān —
an **external cross-check** that the retrieved morphology is sound, which is the kind of
validation the rest of the package cannot self-supply.

---

## 13. The mathematical translation, at both levels

The framework's original purpose is to render a surah **as mathematics**. For most of this
project that rendering covered **only the letter level**:

```
ν : Text → Σ₂₈*        π : Σ₂₈* → ℕ²⁸        S_letter = (ℓ, α) = L·π(ν(a))      Φ_n
```

Word boundaries are discarded by ν, and the morphology we retrieved — roots, lemmas,
stems — sat *beside* the model as an annotation rather than *inside* it. So the
mathematical translation stopped exactly where lexical meaning begins: at the root.

**The root level is now part of the rendering**, with the same construction one level up:

```
ρ   : Text → R*          the ordered root sequence, from the retrieved morphology
π_R : R* → ℕ^|R|         the root Parikh vector over the 1,642-root inventory
Φ₂^R : adjacent roots     the morphological analogue of the n-gram lift
```

The theorems transfer because the construction is the same: π_R is a monoid homomorphism
on root sequences, exactly as π is on letters. What does **not** transfer is Abjad — a
letter-level scribal notation — and no root-level weight vector is invented.

| verse | letter level | root level |
|---|---|---|
| 2:2 | `v ∈ ℕ²⁸`, support 14, `S_letter = (26, 2220)` | 4 root tokens: كتب · ريب · هدي · وقي |
| 2:255 | — | 28 root tokens, 23 distinct: اله · اله · حيي · قوم · أخذ … |

**A cross-level consistency check fell out of it.** At the *letter* level the collision
classes on al-Baqarah were 2:47/2:122 and 2:134/2:141 (P8). At the *root* level,
independently, the largest root-multiset collision class is again **2:47, 2:122**. The
repetition surfaces at a completely different level of representation.

**And on the whole Qur'an the root level found Sūrat al-Raḥmān's refrain unaided**: the
largest root-multiset collision class is **31 verses, 55:13–55:77** — the repeated
*"So which of the favours of your Lord would you deny?"*. 186 collision classes involve
483 verses in total.

**One correction recorded.** The first note said the root *bigram* digest "separates" the
multiset collisions. Measured, it splits **6 of the 186**; the other 180 stay intact
because their verses share the roots **in the same order** — verbatim repeats. The bigram
separates genuine *reorderings*, not repetitions, and the note now says so.

---

## 14. Every dimension, not just the countable ones

The framework rendered the countable layers and treated **tafsīr, asbāb and qirāʾāt as
mere text**. That was wrong. Each of those is a *relation on verses*, and every relation
has a matrix representation — the corpus is a **multiplex**, one incidence structure per
dimension, and the mathematics of a multiplex is the mathematics of its matrices.

**Updated 2026-10-23 against the rebuilt dataset (cqrfVersion 1.2.0).** The first version
of this table was measured on the v1.1 build, which read none of the per-verse stores; its
qirāʾāt, tafsīr and absent rows were superseded the moment the stores were read
(`core/record_layers.py`, called by `tools/build_corpus.py`).

| dimension | kind | covered | share | source |
|---|---|---|---|---|
| letters (π(ν(a))) | measure | 6,236 | 100% | computed |
| roots (π_R) | measure | 6,236 | 100% | morphology |
| revelation place | categorical | 6,236 | 100% | chapters.json |
| revelation order | ordinal | 6,236 | 100% | chapters.json |
| theme | categorical | 6,082 | 97.5% | verse matrix |
| tafsīr works present | measure | 6,236 | 100% | 17 works, 81,050 spans |
| qirāʾāt, all twenty riwāyāt settled | set | 6,152 | 98.7% | qeraat_info (124,004 of 124,720 riwāya-verse cells; 716 unverified) |
| tawjīh of a variant | text | 1,426 | 22.9% | qeraat_info notes + al-Kirmānī |
| iʿrāb · tajwīd | text | 6,236 | 100% | tafsircenter store |
| fawāṣil (counting) | categorical | 6,236 | 100% | al-Dānī per sūrah; fāṣila computed per verse |
| mutashābih lafẓī | relation | 545 + 276 | — | computed pairs + verbatim repeats |
| uṣūlī form signals | set | 2,709 | 43.4% | word iʿrāb; never a verdict |
| aḥkām | text | 6,232 | 99.9% | al-Qurṭubī; + al-Jaṣṣāṣ 972, Ibn al-ʿArabī 787 |
| discussed in naskh literature | boolean | 201 | 3.2% | Makkī + quotation-confirmed Ibn Ḥazm; **never "mansūkh"** |
| citations received (in) | measure | 1,456 | 23.4% | cross-reference graph |
| citations made (out) | measure | 986 | 15.8% | cross-reference graph |
| a specific sabab | boolean | 201 | 3.2% | ayah_content_nozool |
| wujūh · amthāl (confirmed) | boolean | 2 · 1 | — | OCR-damaged editions; number-only rows not counted |
| waqf tier (monograph) | categorical | 3,739 | 60.0% | al-Sarrāj, Manāzil al-Qurʾān fī al-Wuqūf (read in full; 6,315 pauses) |
| waqf mark (printed muṣḥaf) | categorical | 2,637 | 42.3% | the text's six pause marks; meanings from printed works |
| **ḥadīth (graded) · iʿjāz · aqsām** | **absent** | — | — | named |

**The naskh row follows guidance obtained from ansari.chat (2026-10-23).** A verse that a
naskh work discusses is recorded as *discussed*, not as *mansūkh*, because those works also
discuss verses in order to reject a claim of abrogation. Q 2:106 is the verse that speaks
about naskh, not an abrogated verse.

**In the v1.1 build: 18 dimensions declared, 12 with data, 6 named absent.** Now: three
named absent. An absent dimension is *named
with its reason*, never zero-filled — a zero would read as "measured, and nothing there",
which is a different and unsupported claim.

**Two corrections recorded.**

1. **Qirāʾāt is 247 verses, not 11.** An earlier pass reported 11 after checking only
   Sūrah 2. It is 247 verses **across all 114 surahs**, each naming the differing readers
   and the *type* of divergence (e.g. `vowel_length`).
2. **The citation dimension was under-counted 30×** because the builder read the 50-edge
   *inspection sample* instead of the full edge list. Corrected to full per-verse degrees:
   15.8% / 23.4%, not 0.5% / 0.8%.

**The multiplex as mathematics** (measured on the v1.1 build and not recomputed since the
stores were added; it will rise). Dimensional richness (how many dimensions carry a value
per verse) is `min 4 · median 6 · max 11`, with **11 distinct values** — so it
discriminates rather than collapsing to a constant. Richest verses are the long Medinan
legal āyāt (2:125, 2:177, 2:219, 2:259, 2:282). It is reported as a *coverage* measure
with no significance claimed: it is not a null-tested statistic.

**And iʿjāz is blocked by design.** The dimension is marked absent with the reason
*"blocked: miracle scoring is a forbidden key"* — because rendering the Qurʾān into
physics or "science" is the iʿjāz move, and the guardrail refuses it.

---

## 15. The 31-layer taxonomy of Qur'anic understanding

Classical encyclopedists documented the full scope of Qur'anic sciences: al-Zarkashī's
*al-Burhān* (47 disciplines) and al-Suyūṭī's *al-Itqān* (80 disciplines). The Ansari
taxonomy (consulted 2026-12-23) synthesises these into 31 practical layers. Every layer
is registered in `DISCIPLINES` in `core/model.py`. The table below maps each to its
discipline ID and coverage status. Absent ≠ unimportant — it means named, with reason.

**Measured status.** `qmath/output/COVERAGE.md` counts all 57 sub-disciplines over 6,236 verses, from
the verse records only. Stores outside the records (al-Sarrāj's pause tiers, for example) are not in
those counts, so a figure below can be higher. *Corrected 2026-12-24:* tajwīd and wujūh were listed here as
"named absent", which the records contradict.

The framework can never be exhaustive: 18:109 and 31:27 state that the Quran's meanings
are inexhaustible, and a completeness claim would be theologically wrong.

| # | Ansari layer | Arabic name | Discipline ID | Status |
|---|---|---|---|---|
| **I. Auditory, Textual & Orthographic** | | | | |
| 1 | Tajwīd (phonetics, makhārij, sifāt) | التجويد | `tajwid` | partial — statements on file for 6,219 verses; no phonetic model |
| 2 | Qirāʾāt & Aḥruf (10 canonical readings) | علوم القراءات | `qiraat` | partial — data exists in qeraat_info (20 riwāyāt, 6,152 verses); no API exposes the full set directly |
| 3 | Waqf wa Ibtidāʾ (pausal marks) | الوقف والابتداء | `waqf` | partial — al-Sarrāj *Manāzil* tiers present (3,739 verses); six printed marks (2,637 verses); full syntactic analysis absent |
| 4 | Rasm al-Muṣḥaf (Uthmanic script) | رسم المصحف والضبط | `rasm` | named absent |
| 5 | Fawāṣil & Ruʾūs al-Āyāt (verse endings) | الفواصل ورؤوس الآيات | `fawasil` | partial — fāṣila computed per verse (6,236); cadence not formally analysed |
| **II. Linguistic & Philological** | | | | |
| 6 | Ṣarf & Ishtiqāq (morphology, derivation) | الصرف والاشتقاق | `irab` | partial — morphology gives root/lemma/stem/POS via `irab` (nahw/sarf merged); full derivational analysis absent |
| 7 | Naḥw & Iʿrāb (syntax, parsing) | النحو والإعراب | `irab` | partial — same proxy as Layer 6 |
| 8 | Gharīb al-Qurʾān (archaic lexis) | غريب القرآن واللغة | `gharib` | covered — cited: Ibn Qutaybah |
| 9 | al-Wujūh wa-l-Naẓāʾir (polysemy) | الوجوه والنظائر | `wujuh` | partial, very thin — attested in 2 verse records; 475 corpus records, largely number-only references |
| **III. Rhetorical & Literary** | | | | |
| 10 | ʿIlm al-Maʿānī (expressive precision) | علم المعاني | `balagha` | covered — maʿānī/bayān/badīʿ merged; cited: al-Kashshāf |
| 11 | ʿIlm al-Bayān (figurative language) | علم البيان | `balagha` | covered (merged, see Layer 10) |
| 12 | ʿIlm al-Badīʿ (literary aesthetics) | علم البديع | `balagha` | covered (merged, see Layer 10) |
| 13 | Iʿjāz al-Qurʾān (inimitability) | إعجاز القرآن | `ijaz` | named absent — blocked by design; miracle scoring is a forbidden key |
| **IV. Historical, Contextual & Transmitted** | | | | |
| 14 | Makkī wa Madanī (chronology) | المكي والمدني | `makki_madani` | partial — revelationPlace in L1 carries FACTUAL/ABSTAIN status; full chronological ordering present |
| 15 | Asbāb al-Nuzūl (occasions of revelation) | أسباب النزول | `asbab` | covered — cited: al-Wāḥidī; 201 verses with specific sabab |
| 16 | al-Nāsikh wa-l-Mansūkh (abrogation) | الناسخ والمنسوخ | `nasikh` | partial — 201 verses discussed in naskh literature (never labelled mansūkh; quotation-confirmed method) |
| 17 | Tafsīr bi-l-Maʾthūr (transmitted exegesis) | التفسير بالمأثور | `tafsir_mathur` | covered — cited: al-Ṭabarī, Ibn Kathīr; 6,236 verses |
| 18 | Qiṣaṣ al-Anbiyāʾ & Isrāʾīliyyāt | القصص والأخبار | `qisas` | named absent (Isrāʾīliyyāt authentication not modelled) |
| **V. Jurisprudential & Hermeneutical** | | | | |
| 19 | Āyāt al-Aḥkām (legal verses) | أحكام القرآن | `ahkam` | covered — cited: al-Qurṭubī (6,232 verses); + al-Jaṣṣāṣ, Ibn al-ʿArabī |
| 20 | al-ʿĀmm wa-l-Khāṣṣ / al-Muṭlaq wa-l-Muqayyad | العام والخاص / المطلق والمقيد | `amm_khass` | named absent — uṣūl form signals present (2,709 verses) but not formally tagged |
| 21 | al-Muḥkam wa-l-Mutashābih | المحكم والمتشابه | `muhkam` | named absent — field present, not assessed; dalalahClaims empty by design |
| 22 | Maqāṣid al-Sharīʿah | مقاصد الشريعة | `maqasid` | named absent |
| **VI. Theological & Philosophical** | | | | |
| 23 | Tafsīr ʿAqadī / Kalāmī (creedal) | التفسير العقدي / الكلامي | `aqadi` | named absent |
| 24 | Jadal wa Barāhīn (rational proofs) | الجدل والبراهين | `jadal` | named absent |
| **VII. Structural, Coherence & Thematic** | | | | |
| 25 | ʿIlm al-Munāsabāt (inter-verse coherence) | المناسبات | `munasabat` | covered — cited: al-Biqāʿī, *Naẓm al-Durar*; cross-reference graph (2,748 edges) |
| 26 | Naẓm al-Qurʾān / Ring composition (ʿAmūd al-Sūrah) | نظم القرآن / التناظر | `nazm` | named absent — macro-structural detection is an open research problem; munasabat is a proxy |
| 27 | al-Tafsīr al-Mawḍūʿī (thematic synthesis) | التفسير الموضوعي | `mawdui` | named absent (not modelled) |
| **VIII. Spiritual, Psychological & Modern** | | | | |
| 28 | Tadabbur & Tazkiyah (contemplation) | التدبر والتزكية | `tadabbur` | named absent — personal transformation is not a computational output |
| 29 | Tafsīr Ishārī (spiritual allusion) | التفسير الإشاري | `ishari` | named absent — falls outside ABSTAIN-enforced scope |
| 30 | al-Tafsīr al-Adabī al-Ijtimāʿī (socio-reformist) | التفسير الأدبي الاجتماعي | `adabi_ijtimaii` | named absent — modern commentary corpora not yet integrated |
| 31 | al-Iʿjāz al-ʿIlmī wa-l-Kawnī (cosmological signs) | الإعجاز العلمي والكوني | `ijaz_ilmi` | named absent — caution: fleeting scientific hypotheses must not be imposed on definitive revelation |

**Coverage summary (of the 31 Ansari layers):**
- Covered: 6 layers (8, 10–12, 15, 17, 19, 25) — count includes merged balagha sub-layers
- Partial: 7 layers (2, 3, 5, 6/7, 14, 16, 20)
- Named absent: 18 layers (1, 4, 9, 13, 18, 21–24, 26–31)

The absent layers are not gaps to paper over — they are the accurate boundary of what a computational framework can do. Layers 28–31 (tadabbur, ishari, adabi-ijtima'i, cosmological i'jaz) involve the reader's heart, the community's history, and spiritual dimensions that are properties of persons, not of texts. They belong in this table as named and respected, not as zeros.

### 15b. Additional Zarkashī/Suyūṭī disciplines (gap-fill 2026-12-23)

Comparing the Ansari API's full listing of al-Zarkashī's 47 and al-Suyūṭī's 80 against the 33-entry taxonomy revealed 14 classical disciplines not yet registered. All are now named in `DISCIPLINES` (bringing the total to 47).

| Discipline ID | Arabic name | Name | Source | Tier | Status |
|---|---|---|---|---|---|
| `muarrab` | الألفاظ المعربة | Non-Arabic/Arabized vocabulary | Zarkashī #12; Suyūṭī #38 | important | named absent — specialised lexicographic tagging not yet integrated |
| `lughat` | لغات القرآن | Arabic dialects in the Quran | Zarkashī #11; Suyūṭī #37 | important | named absent — multi-ahruf dialect corpus not yet integrated |
| `mujmal_mubayyan` | المجمل والمبين | Concise and detailed expressions | Zarkashī #41; Suyūṭī #47 | essential | named absent — requires usul al-fiqh rule classification |
| `mantuk_mafhum` | المنطوق والمفهوم | Explicit and implicit meanings | Zarkashī #42; Suyūṭī #50 | essential | named absent — mafhūm inference requires cross-verse semantic reasoning |
| `mubhamat` | المبهمات | Unnamed persons and places | Zarkashī #36; Suyūṭī #68 | important | named absent — named-entity resolution for Quranic allusions not yet implemented |
| `fawatih_suwar` | فواتح السور | Surah openings (ḥurūf muqaṭṭaʿah etc.) | Suyūṭī #60 | important | named absent — opening typology tracked as metadata but not formally analysed |
| `mushkil` | مشكل القرآن | Apparent contradictions and reconciliation | Zarkashī #34; Suyūṭī #49 | important | named absent — apparent-contradiction detection requires cross-verse logical reasoning |
| `mutashabih_lafz` | متشابه اللفظ | Similar-sounding verses | Zarkashī #16; Suyūṭī #63 | important | named absent — string-similarity detection is tractable but not yet implemented |
| `adab_tilawah` | آداب التلاوة | Etiquette of recitation | Zarkashī #38; Suyūṭī #35 | supplementary | named absent — normative/behavioural, not a text property |
| `jam_quran` | جمع القرآن وترتيبه | Compilation and arrangement of the text | Zarkashī #9; Suyūṭī #18 | important | named absent — historical-SOURCE layer, not computable from text |
| `khawas_quran` | خواص القرآن | Special properties and ruqyah | Suyūṭī #72 | supplementary | named absent — normative/spiritual designation, not computable |
| `shurut_mufassir` | شروط المفسر وآدابه | Conditions and etiquette of the exegete | Zarkashī #47; Suyūṭī #75 | supplementary | named absent — meta-disciplinary (about scholars, not text) |
| `tabaqat_mufassirin` | طبقات المفسرين | Generations of commentators | Suyūṭī #77 | supplementary | named absent — biographical/generational historiography |
| `asmaa_suwar` | أسماء السور | Names of Quranic chapters | Zarkashī #10; Suyūṭī #17 | supplementary | named absent — etymology data not yet ingested |

**Total DISCIPLINES after gap-fill: 47** (matching al-Zarkashī's count of *anwāʿ* by coincidence, not by design).
The model does not claim to have implemented 47 disciplines — it claims to have *named* them all, with honest status for each.

---

## 16. Reproduce

Paths are from the repository root.


```bash
python3 -m pytest research/cqrf/tests/test_model.py -q          # the propositions
python3 -m pytest research/cqrf/tests -q                        # everything, incl. Lean
python3 -m research.cqrf.tools.build_corpus 2                   # rebuild one sūrah
python3 -m research.cqrf.tools.build_corpus --all               # rebuild all 114 + index
python3 -m research.cqrf.tools.cqrf_cli state                   # measured layer evidence
```

`test_dataset.py::test_build_is_reproducible` rebuilds al-Baqarah and requires the same
`datasetSha256` as the shipped file, so a build that drifts from the data on disk fails.

The build embeds `model_report()` (ledger, claims, rank, α-sensitivity, identity notice)
in the dataset manifest, so the definitions travel with the data they produced. The build
needs the local stores, which are not in git: `data/external/quran_tafsircenter.db`,
`research/data/tafsir_app/` and `research/data/tafsir_app_json/` (refetch with
`tools/fetch_tafsir_app.py` and `tools/fetch_tafsir_app_json.py`). Without them the
store-dependent tests skip rather than fail.
