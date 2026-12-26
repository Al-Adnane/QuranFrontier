# The Parikh–Abjad map on Sūrat al-Baqarah

**Structural and lexical mathematics of the longest sūrah**, written in the format of the
attached analytic-number-theory notes: notation, a generating function, a lemma, a
theorem with proof, computed examples, exercises, references.

Read from `research/cqrf/data/surah_002_1_286_cqrf.json`, manifest
`datasetSha256 = b741d4aa24da273ba42c419c10b3adf3c057b60640ea86da85de62f75a0c0772`,
on 2026-12-12. The hash changes when the dataset is rebuilt; the figures below belong to
that build.

**Epistemic status.** This note treats the sūrah as a word over the 28-letter alphabet and
computes structural invariants of it. It makes no claim about meaning, *ḥukm*, or spiritual
state, and no claim of inimitability: the framework's own limit is textual (Q 18:109,
Q 6:59, Q 17:88; see `MODEL.md`). A count is not an argument for anything but itself.

---

## 1. Notation

Let $\Sigma_{28}=\{\text{ا},\text{ب},\ldots,\text{ي}\}$ be the 28 letters in Abjad order and let

$$
A=\{1,2,\ldots,9,\;10,20,\ldots,90,\;100,200,\ldots,900,\;1000\}
$$

be their Abjad weights (al-Ḥisāb al-Jumalī) — 28 distinct values, exactly the decimal
place values. For $w\in\Sigma_{28}^{*}$ let $v(w)\in\mathbb{N}^{28}$ be its Parikh vector and

$$
S(w)=(\ell(w),\alpha(w))=\Bigl(\textstyle\sum_i v_i,\ \sum_i a_i v_i\Bigr)\in\mathbb{N}^2,
\qquad H=S(\Sigma_{28}^{*})=\langle(1,a_i)\rangle .
$$

Two monoids are kept apart: $\ell$ and $\alpha$ live on the *letter* monoid. The word count
$W_{\text{word}}$ lives on the *word* monoid and is never folded into $S$ (`MODEL.md`).

Let $W_2=w_1w_2\cdots w_{286}$ be the sūrah, the concatenation of its 286 verses in order.

## 2. The generating function (the Euler-product analogue)

For $\ell,\alpha\ge 0$ put $f(\ell,\alpha)=\#\{v\in\mathbb{N}^{28}:\sum v_i=\ell,\ \sum a_i v_i=\alpha\}$.

**Theorem 1** (MACHINE-CHECKED, `Sigma28Letter.lean`, no axiom, no `sorry`).

$$
\sum_{\ell,\alpha\ge 0} f(\ell,\alpha)\,x^{\ell}y^{\alpha}
=\prod_{a\in A}\frac{1}{1-x y^{a}} .
$$

Compare Euler:

$$
\zeta(s)=\sum_{n\ge1}n^{-s}=\prod_{p\ \text{prime}}\frac{1}{1-p^{-s}} .
$$

The shape is the same; the objects are not. The "primes" here are the 28 letters and the
character is two-dimensional, $x^{\ell}y^{\alpha}$, instead of $n^{-s}$. Two consequences,
one positive and one negative:

**(i) The checksum.** Setting $y=1$ gives $\prod_a(1-x)^{-1}=(1-x)^{-28}$, hence

$$
\sum_{\alpha} f(\ell,\alpha)=\binom{\ell+27}{27},
$$

the stars-and-bars count of all Parikh vectors of length $\ell$. This pins the whole table
(`checksum_stars_and_bars`, tested).

**(ii) The reciprocal identity, and what it is not.** Substituting
$(x,y)\mapsto(x^{-1},y^{-1})$ into each factor gives
$1-x^{-1}y^{-a}=x^{-1}y^{-a}(1-xy^{a})$, hence

$$
F(x^{-1},y^{-1})=x^{28}\,y^{\,\sum_a a}\,F(x,y),\qquad \sum_a a=5995 .
$$

This is exact, but it is only the reflection of each factor into itself. It is not a
Riemann-type functional equation: the notes' $\xi(s)=\xi(1-s)$ comes from a self-dual
Poisson summation on $\mathbb{R}$, and a finite letter set has no counterpart to the
archimedean place that makes that symmetry non-trivial. No $s\leftrightarrow1-s$ symmetry
of the completed type is known here, and none is claimed.

**Remark (the pole).** At $(x,y)=(1,1)$ the product has a pole of order 28, one per letter,
whereas $\zeta$ has a simple pole at $s=1$. The order-28 pole is why the total
$\sum_\alpha f=\binom{\ell+27}{27}$ grows like $\ell^{27}/27!$, while a single fiber at
$\alpha=t\ell$ grows like $\ell^{26}$ (`docs/PARIKH_ABJAD_CORE.md`, §4).

## 3. The image staircase

Write $d=\alpha-\ell$ (the *excess*), $E=\{a-1:a\in A\}=\{0,1,\ldots,8,9,19,\ldots,99,199,\ldots,899,999\}$, and

$$
c(d)=\min\{m:\ d=e_1+\cdots+e_m,\ e_j\in E\setminus\{0\}\},\qquad c(0)=0 .
$$

**Lemma (PROVED).** For all $\ell\ge1$, $d\ge0$:

$$
(\ell,\ell+d)\in H \iff \ell\ge c(d).
$$

*Proof.* ($\Rightarrow$) If $v$ represents $(\ell,\ell+d)$ then
$d=\sum_i v_i(a_i-1)$ over at most $\ell$ non-zero $v_i$, so $d$ is a sum of at most
$\ell$ elements of $E$, hence $c(d)\le\ell$.
($\Leftarrow$) If $\ell\ge c(d)$, write $d$ as $c(d)$ coins from $E$, use the corresponding
letters, and pad with $\ell-c(d)$ alifs (excess $0$). $\square$

Exhaustively verified against the exact fibers for $\ell\le8$, $d\le400$.

**Corollary 1 (PROVED).** The strip $\ell\le\alpha\le1000\ell$ is necessary but **not
sufficient**. Since $999\in E$, $c(x)\le\lceil x/999\rceil$, so every point of the strip
lies in the saturation of $H$; but $H$ is not normal. The smallest hole is
$(1,11)$: no single letter weighs 11.

**Corollary 2 (MACHINE-CHECKED, `TopBoundary.lean`).** $1900$ and $2000$ are sums of two
letter weights, while $1901,\ldots,1999$ are not; equivalently $c(1898)=2$, $c(1899)=3$,
$c(1998)=2$.

## 4. Al-Baqarah, measured

| quantity | value |
|---|---|
| verses | 286 |
| words | 6,117 |
| letters ($\ell$) | 26,568 |
| Abjad total ($\alpha$) | 1,825,640 |
| excess ($d=\alpha-\ell$) | 1,799,072 |
| letters of $\Sigma_{28}$ used | 28 of 28 |
| longest verse | 2:282 — 128 words, 557 letters, $\alpha=39{,}242$ |
| shortest verse | 2:1 — 1 word, 3 letters, $\alpha=71$ |

Parikh vector of the whole sūrah, most frequent letters:
alif $5{,}169$, lām $3{,}198$, mīm $2{,}192$, wāw $2{,}129$, nūn $2{,}019$, yāʾ $1{,}868$,
hāʾ $1{,}413$, tāʾ $970$; every one of the 28 letters occurs at least once.

**Staircase slack.** For each verse, $\ell-c(\alpha-\ell)\ge0$ by the lemma (every verse is
a word). Measured:

| verse | $\ell$ | $\alpha$ | $d$ | $c(d)$ | slack $\ell-c(d)$ |
|---|---|---|---|---|---|
| 2:1 (الم) | 3 | 71 | 68 | 2 | **1** |
| 2:18 | 19 | 807 | 788 | 2 | 17 |
| 2:192 | 24 | 2,335 | 2,311 | 5 | 19 |
| 2:2 | 28 | 2,222 | 2,194 | 5 | 23 |
| 2:147 | 27 | 1,949 | 1,922 | 4 | 23 |
| 2:282 | 557 | 39,242 | 38,685 | 41 | **516** |

Distribution: exactly one verse has slack 1 (2:1); none has slack 2; the remaining 285 have
slack $\ge3$. So 2:1, the opening verse, sits closest to a hole of the semigroup in the
whole sūrah, and the longest verse sits farthest above the staircase.

## 5. Fibers of the words

Over the 6,117 letter-bearing words (the longest word has 10 letters):

| fiber $f(\ell,\alpha)$ | 1 | 2 | 3 | 4 | $\ge5$ |
|---|---|---|---|---|---|
| words | 953 | 50 | 82 | 403 | 4,629 |

Largest fibers:

| verse | word | $\ell$ | $\alpha$ | $f$ |
|---|---|---|---|---|
| 2:186 | فليستجيبوا | 10 | 602 | **55,453** |
| 2:235 | ستذكرونهن | 9 | 1,491 | 33,050 |
| 2:137 | فسيكفيكهم | 9 | 325 | 17,369 |
| 2:155 | ولنبلونكم | 9 | 234 | 16,514 |
| 2:191 | ثقفتموهم | 8 | 1,171 | 9,924 |

There are $28^{10}=296{,}196{,}766{,}695{,}424$ words of length 10, but their image under $S$
has at most $\binom{37}{27}=348{,}330{,}136$ possible values: $S$ compresses $3\times10^{14}$
words into at most $3.5\times10^{8}$ pairs, and a single fiber holds $55{,}453$ of them. Only
953 of the sūrah's words have a fiber of one, i.e. a Parikh class of their own.

## 6. The transmitted layers anchored in al-Baqarah

| layer | in sūrah 2 | source / status |
|---|---|---|
| waqf marks | 471 — jāʾiz 179, waṣl awlā 161, waqf awlā 117, mamnūʿ 6, muʿānaqa 4, lāzim 4 | printed muṣḥaf, six marks (`core/waqf_marks.py`) |
| qirāʾāt variants | 11 verses, 28 variants | `data/corpus/qiraat_variants_selected.json` |
| classical records anchored | wujūh 65 · naskh 9 · amthāl 3 · qiṣaṣ 1 | classical corpus |
| naskh grades | 5 confirmed · 4 number-only | `core/naskh_audit.py` |
| naskh by school | Ibn Ḥazm 7 · Ibn ʿAbbās 1 · Ibn ʿUmar 1 | verses 2:7, 2:9, 2:115, 2:180, 2:184, 2:187, 2:215, 2:228 |
| fawāṣil (al-Dānī) | **not available in this run** | the store `data/external/quran_tafsircenter.db` is absent from the tree (only `-shm`/`-wal` remain); no sūrah-2 figure is asserted |

Each row keeps its own citation; none is averaged into a single verdict, and the fawāṣil
row is reported as a gap rather than filled from memory.

## 7. What is not claimed

- No meaning, no *ḥukm*, no spiritual state: the guardrails forbid such keys.
- No miracle or iʿjāz score. Large or small counts are not evidence of anything beyond
  themselves, and this sūrah is not claimed to be mathematically exceptional: the same
  construction applies to all 6,236 verses.
- No claim that a numerical coincidence is a proof. The only proved statements here are
  the lemma and its corollaries; everything else is a measured table.

## 8. Exercises

1. Prove the lemma of §3, and show that the strip is the saturation of $H$.
2. Compute $c(68)$ and explain why 2:1 (الم, $\ell=3$) has slack 1.
3. From Theorem 1 with $y=1$, verify $\sum_\alpha f(10,\alpha)=\binom{37}{27}$.
4. Show that $(1,11)$ is a hole: no letter has weight 11. Find the next hole.
5. Compute the Parikh vector of 2:255 and check $\sum v_i=\ell$.
6. Prove the reciprocal identity of §2(ii), and explain why it is trivial rather than
   Riemann-type.
7. Derive a recurrence for $f(\ell,\alpha)$ from Theorem 1.
8. Explain where the archimedean factor enters Riemann's proof of the functional equation,
   and why the finite letter set has no analogue.
9. For 2:282, give a heuristic for why the slack is maximal while 2:1 has the minimum.
10. Open: a closed form for $c(d)$; asymptotic log-concavity of $\alpha\mapsto f(\ell,\alpha)$
    (the pointwise statement is false: $f(2,2)=f(2,3)=1$, $f(2,4)=2$).

## References

- Qurʾān 18:109, 6:59, 17:88 (the epistemic limit quoted in `MODEL.md`).
- `research/cqrf/MODEL.md` — the maps and the ledger.
- `docs/PARIKH_ABJAD_CORE.md` — the staircase theorem, the Ehrhart coefficient, and the refuted log-concavity conjecture.
- `research/math/suites/frontier/fibercount.py`; `research/math/formal/Sigma28Letter.lean`, `TopBoundary.lean`.
- B. Riemann, *Ueber die Anzahl der Primzahlen unter einer gegebenen Grösse*, 1859.
- M. Beck and S. Robins, *Computing the Continuous Discretely* (Ehrhart theory).
- R. P. Stanley, *Enumerative Combinatorics* I (generating functions).
- The attached Math 229 notes, as the model of form.
