# The CQRF Algorithm

*Source it or mark it absent.*

Given a corpus of text and retrievable scholarship about it, produce claims such that
**every claim is either retrieved, derived, formally verified, or explicitly marked
absent — and nothing else can be produced.**

That is the whole algorithm. Everything below is the mechanism, and the evidence for it
is the seventeen failures that produced it.

---

## 0. The invariant

Every field in every record carries one provenance tag, and the tag is enforced:

| tag | meaning | how it is produced |
|---|---|---|
| **retrieved** | transmitted content, verbatim | fetched, with source + locator + content hash |
| **derived** | a value of a stated map | computed from a published definition |
| **authored** | a modelling choice | declared, and kept out of the derived block |
| **categorical** | a level, never a number | e.g. Ω positions |
| **absent** | nothing was available | recorded as a value, never filled |

`assert_ledger_respected` refuses to serialise an authored quantity inside the derived
block. A quantity with no tag is a defect, not a default.

---

## 1. The pipeline

Seven phases. Each has a **gate**; a record that fails its gate does not ship.

### Phase 1 — Ingest with provenance
Retrieve sources. For every retrieved unit record: work, edition, locator, citation URL,
content SHA-256.
> **Gate G1.** No retrieved unit without a source, a locator and a hash.

### Phase 2 — Pin the convention
Normalisation is the most load-bearing decision in the system and must be **published,
versioned and single**. Here: Σ₂₈, dagger alif stripped, `ؤ→و`, `ئ→ي`, `ة→ه`.
> **Gate G2.** The convention is stated in one place, and a *second* implementation must
> reproduce the first. (This gate exists because two implementations diverged on
> `ؤ/ئ/ة` and produced letter counts differing by 2 on 7 of 10 verses while one
> docstring claimed they matched.)

### Phase 3 — Derive, never assert
Every number is the value of a named map:
```
ν : Text → Σ₂₈*        π : Σ₂₈* → ℕ²⁸        ρ : Text → R*
ℓ = 𝟙·π(ν(a))          α = A·π(ν(a))          S_letter = (ℓ, α) = L·π(ν(a))
Φ_n : the n-gram lift into the sliding-window monoid W_n
π_R : the root Parikh vector over the root inventory
```
> **Gate G3.** Recompute at serialisation and compare to what is shipped. A value that
> cannot be re-derived from its own definition is refused. (This gate caught a falsified
> `abjad_total` and the *phantom* `2217 vs 2220` — the latter was my probe's 27-entry
> weight vector, not the model.)

### Phase 4 — Contrast before reporting
A statistic with no baseline is unfalsifiable. Every reported statistic is accompanied by
a **null**, and the null must be the *right* one:

| statistic | correct null | wrong null and why |
|---|---|---|
| ℓ, α (order-invariant) | **corpus-frequency** | permutation — returns the observed value exactly (constant) |
| n-gram entropy, squares, runs, palindromes, abelian squares (order-sensitive) | **letter permutation** | uniform sampling — Arabic's letter distribution is not uniform |
| graph eigenvalue sums | the graph family itself | — |

> **Gate G4.** Report the *distribution* of the statistic, not just its value, and flag
> `discriminates: false` when the null makes it a constant.
> (G4 exists because a uniform-letter null put **99.7%** of verses below the 5th
> percentile — a tautology — and three separate status machines shipped as constants:
> v4.7's ikhtilāf detector fired on **100%** of its 297 verses, and my own reception
> status read `VERSE_SPECIFIC` for all 6,236 before the placeholder stub was excluded.)

### Phase 5 — Cite or abstain, per field
Every field that *could* carry a determination must either cite a source or say it has
none. Absence is a first-class value with its own name:

| situation | value | never |
|---|---|---|
| no variant recorded | `unverified` | `agrees` |
| no naskh study | `Unassessed` | `Muḥkam` |
| no source retrieved | `EPISTEMIC_SILENCE` | a filled citation |
| no lexical content | `{"defined": false}` | a noisy embedding |
| morphology unfetched | `unfetched` | a fallback table |

> **Gate G5.** No determination without a source. Enforced at construction — e.g.
> `QiraatVariant(status="agrees")` raises without a `source`; `ClassicalTafsirReference`
> with `naskh_status="Muḥkam"` raises without a `naskh_source`.
> (G5 exists because `differs=False` was the default for 275 of 286 verses,
> `naskhStatus: "Muḥkam"` was asserted on **1,144** citations with no source, and
> `revelation_type` was hardcoded `"Medinan"`, mislabelling al-Fātiḥa.)

### Phase 6 — Verify, and disclose the fraction
Formalise what a checker can carry; name what it cannot.

| grade | here |
|---|---|
| **smt_proved** (Z3, SMT-LIB2, re-dischargeable with any solver) | P3 rank L = 2 · P4 S_letter not injective (with witness) · P5 Abjad extremes · CHSH classical bound |
| computation_verified | P7 shipped = definitions · P8 corpus collisions |
| **unformalized — needs Lean** | P1, P2, P6, P9, P10 (word-level) |

**54.5% formalized, disclosed.** The unformalized five have passing tests and no
machine-checked proof; they could have issues.
> **Gate G6.** Publish the percentage, and never present a tested claim as a proved one.

### Phase 7 — Declare scope
Output states what it covers and what it does not, per discipline and per layer, measured
rather than asserted.
> **Gate G7.** Every layer reports its own coverage; every absent item carries its reason.
> No completeness claim is permitted, because it is not possible (18:109, 31:27).

---

## 2. The three laws

The seventeen failures are not unrelated bugs. They are instances of three laws.

### Law 1 — The Confident Default
> Any value supplied by the builder where the source is silent **will** be read as a
> finding.

Nine instances: qirāʾāt `agrees` · `naskhStatus: Muḥkam` ×1144 · `revelation_type`
`Medinan` · the root fallback table · `certaintyOfMeaning` per-verse · Ω `tafwīḍ`
maximal · a circular M/K/N label · `iʿrāb` graded "covered" while its own note said
"partial" · a fetch that overwrote instead of merged.

**Countermeasure: G5.** Absence gets a name and a guard.

### Law 2 — The Constant
> Any statistic that returns the same value for every input is a tautology, not a
> measurement — however sophisticated its formula.

Instances: the uniform-letter null (99.7% below p05) · v4.7's ikhtilāf detector (100% of
verses) · my reception status (6,236/6,236) · and three false-positive *extractors*: a
`surah:ayah` regex that mined **volume:page footnotes**, a sunflower scan that grouped by
identical petal (finding duplicate sets, not sunflowers), and an abelian-square counter
that compared empty vectors on Latin test strings.

**Countermeasure: G4.** Report the distribution. Flag the constant.

### Law 3 — The Unverified Claim
> A claim without a machine-checked proof may be wrong, and a paper that does not say
> which of its claims are verified is asking to be believed.

**Countermeasure: G6.** Publish the fraction. Name the gap.

---

## 3. The formal core

```
algebra      π_R is a monoid homomorphism on root sequences, as π is on letters
             Φ_n(u·w) = Φ_n(u) ⊗ Φ_n(w) in W_n = Σ^{n-1} × ℕ^{Σⁿ} × Σ^{n-1}
             (for n > 1 the lift is NOT additive in ℕ^{Σⁿ} — n-grams straddle the join)
injectivity  π collapses anagrams; Φ_n is injective IFF the n-gram multigraph has a
             UNIQUE Eulerian path — NOT unconditionally (P10 was false; see THEOREM.md)
rank         L = [𝟙; A] : ℚ²⁸ → ℚ² is rank 2, kernel 26 — S_letter is a rank-2 shadow
invariance   ℓ, α are order-invariant; Φ_n, squares, runs, palindromes, abelian squares
             are order-sensitive. Mixing the two classes is how a null becomes a constant.
```

Measured on 6,236 verses: `S_letter` collisions on al-Baqarah are exactly the verbatim
repeats (2:47/2:122, 2:134/2:141) — **and the root level, computed independently, finds
the same pair**. Sūrat al-Raḥmān's refrain (31 verses, 55:13–55:77) was found unaided by
the root-level rendering. 1,642 distinct roots, 416 hapax. 2,748 citation edges mined
from the commentary itself.

---

## 4. What the algorithm cannot do

- **It cannot interpret.** Every derivation maps *form*. `S` never includes meaning.
- **It cannot translate.** A generated rendering is tafsīr; the guardrails must refuse it.
- **It cannot be exhaustive.** The meanings are inexhaustible (18:109).
- **It cannot verify word-level claims** without a prover that reasons about sequences.
- **Its silence is not the tradition's silence.** No retrieved source means *we* did not
  retrieve, never that nothing exists.

---

## 5. Run it

```bash
python3 -m pytest cqrf/tests -q            # 154 tests
python3 -m cqrf.tools.build_corpus --all   # 114 surahs, offline, hash-pinned
python3 -m cqrf.tools.formalize            # discharge the SMT claims
z3 cqrf/data/smt/chsh_classical_bound.smt2 # unsat — proved, outside our code
python3 -m cqrf.tools.mine_sources         # cross-references + root concordance
python3 -m cqrf.tools.package              # the holistic artefact
```

**The transferable part is not the Qur'anic model. It is Laws 1–3 and their gates.** They
apply to any computational work that makes claims about a body of scholarship: pin your
conventions, source or abstain, contrast against a null, disclose what you could not
verify. The Qur'an is the test case. The algorithm is the result.
