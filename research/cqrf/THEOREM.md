# A theorem about the n-gram monoid

**This document corrects a false claim in the shipped model.** Proposition P10 asserted
that the n-gram deck Φ_n is injective for n ≥ 2, with a "proof" citing a *unique* Eulerian
path. Eulerian paths in a multigraph with repeated edges are **not** unique, so P10 is
false — and it has been false since it was first written. The corrected statement is
below, with a proof, explicit witnesses, and a machine-checked verification.

---

## Setting

Let Σ be a finite alphabet, `w ∈ Σ*`, and fix `n ≥ 2`. Write

    ŵ = ⊳^{n-1} w ⊲^{n-1}          (distinct end sentinels, ⊳ ⊲ ∉ Σ)

for the sentinel-bracketed word, and

    Φ_n(w) = the multiset of n-grams of ŵ                    (the "deck")

Define the **n-gram multigraph** `G_n(w)`: vertices are the (n−1)-grams of ŵ, and for each
n-gram `g = c_1…c_n` there is a directed edge `c_1…c_{n-1} → c_2…c_n`. Multiplicities are
the multiplicities in the deck. The start vertex is `⊳^{n-1}` and the end vertex `⊲^{n-1}`.

## Theorem (corrected P10)

1. **Φ_n(w) determines w if and only if `G_n(w)` admits a unique Eulerian path**, from the
   start vertex to the end vertex.
2. Equivalently, **the number of words `u` with `Φ_n(u) = Φ_n(w)` equals the number of
   Eulerian paths in `G_n(w)`.**

The Theorem is proved in Lean 4 for every alphabet and every n ≥ 2: `P10`, `P10_word` and `P10_path` in
`research/math/formal/CoreModel.lean` (2026-12-25). The proof by hand:

### Proof

**(⇐)** Suppose `G_n(w)` has exactly one Eulerian path. Let `u` satisfy `Φ_n(u) = Φ_n(w)`.
The bracketed word `û` lists the n-grams of the deck in order, so it *is* an Eulerian path
in `G_n(w)`; its endpoints are `⊳^{n-1}` and `⊲^{n-1}`, which are determined by the deck.
By uniqueness, `û`'s path equals `ŵ`'s path, hence `û = ŵ` and `u = w`.

**(⇒)** Suppose `G_n(w)` has two distinct Eulerian paths from start to end. Each path is a
sequence of edges using every edge exactly once; reading the **last letter of each edge**
recovers a word, and the path's endpoint condition guarantees it is bracketed correctly.
Two distinct paths differ in at least one edge, hence in the n-gram at that position, hence
in the last letter at that position — so they yield **distinct** words. Both decks equal the
edge multiset. Hence Φ_n is not injective. ∎

### Corollary 1 — a sufficient condition

**If no two n-grams of ŵ begin with the same n−1 letters, then Φ_n determines w.**

*Proof.* Each vertex then has out-degree ≤ 1, so an Eulerian path never has a choice: it is forced from the
start vertex. The path is unique, and the Theorem applies. ∎ (Lean: `P10_when_starts_differ`.)

*Corrected 2026-12-25.* This corollary asked only that the n-grams differ from each other. That is not enough:
`abaca` and `acaba` have the same bigrams, each once, because the vertex `a` still leads to both `b` and `c`
(Lean: `P10_distinct_not_enough`).

### Corollary 2 — exact kernel size, computable in polynomial time

The kernel size is the number of Eulerian **trails** from start to end, and for an open
trail the BEST theorem (de Bruijn–van Aardenne-Ehrenfest–Smith, 1951) gives

    #trails(s→t) = t_t(G) · ∏_v (outdeg(v) − 1 + δ_{v,t})!

where `t_t(G)` is the number of arborescences oriented toward the terminal vertex `t`,
computed by the directed **Matrix-Tree theorem** (Tutte).

**This is no longer a citation — it is implemented and checked.** `deck_kernel_size` computes
it, and it agrees with exponential enumeration on **1836/1836** cases (|w| ≤ 7 over {a,b},
|w| ≤ 5 over {a,b,c}, n ∈ {2,3,4}). In the proof ledger, T5 moves from `cited` to
`machine_bounded`.

**Two corrections were required, and both were found by calibrating against brute force
rather than trusting the theorem:**

1. **Self-loops.** The Laplacian diagonal is `outdeg − a_ii`, not `outdeg`. An `aa`-type
   n-gram is a self-loop; leaving it on the diagonal inflated the count — `w = "aabb"`
   returned 4 instead of 1.
2. **Parallel edges are indistinguishable to a word.** BEST counts trails in which parallel
   edges are distinct objects; a word cannot tell two copies of the same n-gram apart.
   Dividing by `∏ (m_uv)!` closes it — `w = "aaa"` returned 2 instead of 1, and
   `w = "abcabcabc"` returned 24 instead of 1.

Neither correction appears in the theorem as usually stated, because it is stated for
edge-*labelled* graphs. Both are artefacts of asking a *word* question of a graph theorem —
which is the kind of gap a citation cannot reveal and a computation can.

---

## The refutation, with witnesses

Exhaustive search over `|w| ≤ 11` on a two-letter alphabet, sentinels included. Each word after the first
in its deck counts once, as a reversal if it is that first word reversed:

| n | total collisions | reversals | **non-reversal** |
|---|---|---|---|
| 2 | 3,632 | 164 | **3,468** |
| 3 | 2,358 | 252 | **2,106** |

At n = 3 the kernel is far larger than reversal — this is what falsifies P10:

```
aaaabaa  ~  aaabaaa  ~  aabaaaa          (three words, one deck)
deck = { ⊳⊳a, ⊳aa, aa⊳, a⊳⊳, aaa, aab, aba, baa }

aaabaab  ~  aabaaab
aababba  ~  aabbaba
```

The first row is the cleanest: three distinct words share one deck, while reversal alone gives at
most two. P10's "unique Eulerian path" step fails precisely here — the trigram `aaa`
repeats, giving the path a choice.

**Reversal is sometimes in the kernel, not always.** `aaba` and `abaa` share a deck. `ab` and `ba` do
not: only the first has the bigram `⊳a`. Lean: `P10_reversal_not_always` (`CoreModel.lean`).

*Corrected 2026-12-25.* This section said that `w ~ w^R` for every `w`. That was false: reversing ŵ also
exchanges ⊳ and ⊲, so the marks do not give the same n-grams. The n = 2 row said 96, 96 and 0.

## Verification (machine-checked, reproducible)

The Theorem's part (2) was tested by comparing two independent computations for every
distinct deck over words of length 2–9 on a two-letter alphabet:

* **Eulerian path count** — direct recursive enumeration with edge-multiset backtracking.
* **Colliding word count** — exhaustive enumeration over `|u| ≤ 11`.

```
agreement: 938 / 938 decks
```

So on that domain the characterization holds exactly, and no counterexample to the Theorem
exists there.

## Consequences for the model

* **P10 is withdrawn.** The claim "Φ_n is injective for n ≥ 2" and its proof are removed.
* **P9 stands.** The sliding-window homomorphism is unaffected — this is about injectivity,
  not additivity.
* **What remains true, and is now the claim:** the deck determines the word **iff** its
  n-gram multigraph has a unique Eulerian path; the kernel size is the Eulerian path count,
  given by the BEST theorem; and no-repeated-n-gram is a sufficient condition.
* **No corpus claim is affected.** The corpus uses Φ_n as a *feature* and reports a digest;
  it never claimed injectivity in the shipped data. The falsehood was in the stated
  proposition, not in any emitted value.

## Why this is the honest kind of result

The project's whole discipline is *source it or mark it absent*, and its failure ledger
records seventeen times a confident claim turned out to be wrong. This is the eighteenth —
except that this time the claim was **mathematical**, not a default, and it was caught by
attacking it rather than by measuring it: the brute-force search for a counterexample found
one in the first few thousand words. A proposition is not trustworthy because it has a
proof-shaped paragraph attached; it is trustworthy when someone has tried to break it.
