# Sūrat al-Baqarah: meaning into mathematics

**What this document can and cannot be.** The CQRF stack's own rule is in
`ALGORITHM.md` §4: *"It cannot interpret. Every derivation maps form. S never includes
meaning."* And `NON_GOALS.md`: it will not generate tafsīr, will not present a Level-4
metric as meaning, and enforces the hierarchy **text → tradition → disciplines →
evidence → mathematics**, with mathematics last and auxiliary.

So "meaning into math" is done here in exactly one honest way: **meaning that the sources
already state is encoded as mathematics** (arithmetic, inequalities, state machines,
Boolean lattices), and every step is attributed. Nothing is derived from letter counts.
Where the sūrah has no formalizable semantic content, that is recorded as absent, not
invented (Q 18:109, 6:59, 17:88).

Read from `research/cqrf/data/surah_002_1_286_cqrf.json`
(`datasetSha256 = b741d4aa…0772`), 2026-12-12.

---

## 1. The attestation algebra: a Boolean lattice with a measure

Each verse carries, per discipline, an attested state from the corpus's reception layer:
`covered` or `silent`. Over the 20 disciplines present for this sūrah:

| state | disciplines | count |
|---|---|---|
| covered for **every** verse | aḥkām, balāgha, gharīb, iʿrāb, munāsabāt, qirāʾāt, tafsīr mathūr, tafsīr raʾy, tajwīd | 9 |
| silent for **every** verse | aqsām, faḍāʾil, ḥadīth, iʿjāz, mawḍūʿī, muḥkam, qiṣaṣ, wujūh | 8 |
| **varies** | **asbāb al-nuzūl, nāsikh, amthāl** | 3 |

Since only three coordinates vary, the per-verse profile is a point of the Boolean cube
$\mathbb{B}^3$, and the map *verse ↦ profile* factors through $\mathbb{B}^3$. Measured
image:

$$
\varnothing:\ 182\ \text{verses},\quad \{a\}:\ 68,\quad
\{a,n\}:\ 21,\quad \{n\}:\ 14,\quad \{m\}:\ 1,
$$

where $a$ = asbāb, $n$ = nāsikh, $m$ = amthāl. Five of the eight points are realized; the
three missing ones ($\{m\}$ together with $a$ or $n$) are absent from the data, not from
the tradition. The unique amthāl verse is **2:266**.

This is an equivalence relation on verses (same attested sciences), a measure on the
five classes, and its entropy is

$$
H=-\sum p\log_2 p = \mathbf{1.4259}\ \text{bits},
$$

about 62% of the maximum $\log_2 5=2.32$ for five classes. The incidence matrix
(286 × 20) has rank **4**; restricted to the varying coordinates, rank **3**.

**Two naskh attestations, kept apart.** The reception layer marks 35 verses `nāsikh`; the
Ibn Ḥazm audit (`core/naskh_audit.py`) holds determinations for **8** verses of this sūrah,
and the two sets intersect in **6**. They are different claims from different sources
(declared coverage vs. graded rows), so they are reported side by side, never merged —
exactly the per-school rule applied to two works.

## 2. The arithmetic the sūrah states, formalized

These are verses whose content *is* mathematical. Each encoding is attributed: the verse's own
statement is quoted in the equation; anything added from another source is named.

**Inheritance (2:180).** The verse orders the estate:

$$
E = D + B + \sum_{i} S_i,
$$

$E$ estate, $D$ debts, $B$ bequest, $S_i$ heirs' shares: the bequest is taken *before* the
shares ("after a bequest or debt"). The verse imposes **no numerical cap** on $B$; the
one-third limit is a prophetic determination from ḥadīth, not this verse. The shares
themselves are the algebra of 4:11–12, implemented exactly in
`core/islamic/qf_core/fiqh/faraid.py` (ʿawl, radd, ʿaṣaba with exact rationals).

**Waiting periods (a small arithmetic of iddah).**

$$
\text{widow (2:234)}:\ T=4\ \text{months}+10\ \text{days};\qquad
\text{illāʾ oath (2:226)}:\ T=4\ \text{months};
$$
$$
\text{divorce (2:228)}:\ T=3\ \text{qurūʾ};\qquad
\text{nursing (2:233)}:\ T\le 2\ \text{years};\qquad
\text{widow's provision (2:240)}:\ T\le 1\ \text{year}.
$$

These are heterogeneous units (solar months, lunar months, cycles, years) and the verse
does not convert between them; no conversion is asserted here.

**Ḥajj (2:196).** $3$ days during ḥajj $+$ $7$ on return $= 10$ complete:
$3+7=10$. A *tamattuʿ* pilgrim who cannot sacrifice fasts these 10 days; the verse's own
arithmetic is the identity, not the fiqh of when it starts.

**Multiplication (2:261).** "Seven ears, in each ear a hundred grains":

$$
7\times 100 = 700 .
$$

The verse states the figure as an example of divine multiplication; the equality is the
only formal content.

**Witness weights (2:282).** The verse states an *equivalence*: if two men are not
available, one man and two women. With $w(\text{man})=1$ this forces

$$
2\cdot w(m)=w(m)+2\cdot w(f)\ \Longrightarrow\ w(f)=\tfrac12,
$$

so the stated rule is "total witness weight $\ge 2$, with at least one man". The ratio is
forced by the verse's own substitution, not imposed from outside.

**Mahr (2:236–237).** A case distinction:
$$
\text{divorced before consummation and before mahr specified} \Rightarrow \text{mutʿa};
$$
$$
\text{mahr specified} \Rightarrow
\begin{cases}
\tfrac12\,\text{mahr}, & \text{before consummation},\\
\text{full mahr}, & \text{after}.
\end{cases}
$$

**Divorce as a bounded state machine (2:229–230).** Two revocable divorces, each followed
by either retention with honour or release; a third makes her unlawful to him "until she
marries a husband other than him". Formally: a counter $k\in\{0,1,2\}$ for revocable
transitions, and $k=3$ is absorbing without an intervening marriage. The verse's structure
is a state machine, not a number.

**Intoxicants and gambling (2:219).** The verse states a comparison, an inequality:

$$
\bigl|\text{harm}(\text{khamr})\bigr| > \bigl|\text{benefit}(\text{khamr})\bigr|
$$

and *no* numeric value; any scoring that pretends otherwise would be a forbidden
"certainty of meaning" field.

## 3. What cannot be put into mathematics, and why

The remaining verses are creed, narrative, polemic, parable, law without arithmetic, and
exhortation. Their meaning is *not* a formal object this framework can hold: it is not
exhaustible by enumeration (Q 18:109), and any equation I invented for them would be my
tafsīr, not the text's. The stack's answer is to name the absence:

| category | representation | example |
|---|---|---|
| legal ruling without arithmetic | `not_representable` | 2:275 (ribā) |
| narrative | `not_representable` | 2:67–71 (the cow) |
| creed | `not_representable` | 2:255 |
| parable | `not_representable` | 2:26 |
| exhortation | `not_representable` | 2:152 |

The honest summary is: **the sūrah's formalizable meaning is a thin layer** (a
three-coordinate Boolean measure and a handful of explicit arithmetic), and the rest is
held by the tradition, not by this mathematics. That is the shape of the tradition, and
the framework says so rather than filling the gap with equations.

## References

- `research/cqrf/ALGORITHM.md` §4; `research/cqrf/NON_GOALS.md`.
- Qurʾān 18:109, 6:59, 17:88 (the limit quoted in `MODEL.md`).
- `core/islamic/qf_core/fiqh/faraid.py` (exact-rational inheritance).
- `research/cqrf/data/surah_002_1_286_cqrf.json` (all measured figures above).
- `research/cqrf/core/naskh_audit.py` (the 8 graded verses and their schools).
