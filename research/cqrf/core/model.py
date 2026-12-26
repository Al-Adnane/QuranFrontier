"""The formal core of CQRF: the maps, the derived/authored ledger, and the claims.

This module is the single place where the model's mathematics is *defined*, so
that every number in a record is a value of a stated map rather than an assertion.

Definitions
-----------
Σ₂₈ = the 28 canonical letters, in Abjad order (``normalizer.ARABIC_ALPHABET_28``).

  ν  : Text → Σ₂₈*             the normalisation map (``normalizer.normalize_sigma28``)
  π  : Σ₂₈* → ℕ²⁸              the Parikh map, π(w) = Σ_k e_{w_k}   (monoid homomorphism)
  v  = π ∘ ν                   a verse's letter-count vector
  ℓ  = 𝟙 · v                   the unweighted letter functional      (ℓ = letter count)
  α  = A · v                   the Abjad-weighted functional         (α = Abjad total)
  S_letter = (ℓ, α) = L · v    with L = [𝟙 ; A] : ℚ²⁸ → ℚ²  (rank 2)

  W_word(a) = |τ(a)|           τ = whitespace segmentation — the WORD monoid, a
                               different free monoid from Σ₂₈*; W_word is NOT a
                               functional of v and is therefore reported separately
                               from S_letter, never inside it.

Ledger
------
Every quantity is tagged DERIVED (a value of a stated map), SOURCE (retrieved
transmitted data), AUTHORED (a modelling choice), or CATEGORICAL (a level, not a
number). ``assert_ledger_respected`` refuses to let an AUTHORED quantity be
serialised inside the derived Level-4 block.

Theorems
--------
P1  π is a monoid homomorphism: π(u·w) = π(u) + π(w), π(ε) = 0.
P2  π(a) = π(b)  ⟺  a and b are anagrams: π is the canonical isomorphism
    Σ₂₈*/~ ≅ ℕ²⁸, where ~ is commutativity. Hence ker(π) = the anagram relation.
P3  rank(L) = 2 and dim ker(L) = 26. (A is not a scalar multiple of 𝟙: A(ا)=1,
    A(غ)=1000.) So S_letter is a rank-2 quotient of the 28-dimensional vector.
P4  S_letter is therefore NOT injective, and its collisions are not arbitrary:
    S_letter(a) = S_letter(b) is necessary (not sufficient) for a ~ b.
P5  α is a high-variance functional: changing one letter moves ℓ by ±1 but α by up
    to ±1000. ℓ and α are not commensurable summaries.
P6  The word monoid and the letter monoid are distinct: W_word is not a function
    of v (e.g. "اب" and "ا ب" have the same v, different W_word).
P7  α equals the Abjad total and ℓ equals the letter count — checked at build time,
    so the shipped numbers cannot drift from the definitions.
P8  On al-Baqarah, the non-trivial S_letter-equivalence classes are exactly the
    verbatim repetitions. The layer conflates a verse with its own repetition; the
    record says so and carries the verse key as its identity instead.

Each theorem has a check in ``cqrf/tests/test_model.py``. Nothing here is
interpretive: no map in this file touches meaning, ḥukm, or spiritual state.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from .abjad import ABJAD_MASHRIQI
from .normalizer import ARABIC_ALPHABET_28, normalize_sigma28

# --------------------------------------------------------------------------
# the alphabet and the two weight vectors
# --------------------------------------------------------------------------
SIGMA28: Tuple[str, ...] = tuple(ARABIC_ALPHABET_28)
DIM = len(SIGMA28)                       # 28
_INDEX = {c: i for i, c in enumerate(SIGMA28)}

ONE: Tuple[int, ...] = tuple(1 for _ in SIGMA28)              # the letter-count functional
A: Tuple[int, ...] = tuple(ABJAD_MASHRIQI[c] for c in SIGMA28)  # the Abjad weight functional

# the 14 letters used in the ḥurūf al-muqaṭṭaʿāt
MUQATTAAAT_LETTERS = frozenset("احر سصطعقكلمنهي".replace(" ", ""))

# --------------------------------------------------------------------------
# ledger: which quantities are derived, sourced, authored, or categorical
# --------------------------------------------------------------------------
DERIVED = "derived"          # a value of a stated map
SOURCE = "source"            # retrieved transmitted data
AUTHORED = "authored"        # a modelling choice, not a computation
CATEGORICAL = "categorical"  # a level, never a number

LEDGER: Dict[str, Dict[str, str]] = {
    "letterFunctionals.ell": {      # derived
        "kind": DERIVED, "definition": "ℓ = 𝟙·π(ν(a))"},
    "letterFunctionals.alpha": {
        "kind": DERIVED, "definition": "α = A·π(ν(a))"},
    "parikh": {
        "kind": DERIVED, "definition": "v = π(ν(a)) ∈ ℕ²⁸"},
    "ngramProfile": {
        "kind": DERIVED,
        "definition": "Φ_n(ν(a)) — an order-sensitive lift of π; injective iff the "
                       "n-gram multigraph has a unique Eulerian path (P10, corrected)"},
    "letterCount_sigma28": {
        "kind": DERIVED, "definition": "|ν(a)| = 𝟙·v"},
    "abjadValue": {
        "kind": DERIVED, "definition": "A·v (al-Ḥisāb al-Jumalī lookup applied by A)"},
    "charCount_uthmani": {
        "kind": DERIVED, "definition": "non-whitespace characters of the raw string"},
    "wordCount": {
        "kind": DERIVED, "definition": "W_word(a) = |τ(a)| over the WORD monoid"},
    "morphologicalRoots": {
        "kind": SOURCE, "definition": "roots retrieved from the morphology source"},
    "embedding": {
        "kind": DERIVED, "definition": "cosine of φ̂(a) to group centroids c_g"},
    "nullBaselines": {
        "kind": DERIVED,
        "definition": "percentile and z of ℓ/α vs a corpus-frequency null, and of bigram "
                       "entropy vs a letter-permutation null"},
    "reception": {
        "kind": DERIVED,
        "definition": "measured coverage: works present, disciplines covered/silent" },
    "rootProfile": {
        "kind": DERIVED,
        "definition": "the root-level rendering: pi_R over the root inventory and root "
                       "bigrams, from the retrieved morphology" },
    "quantumProfile": {
        "kind": DERIVED,
        "definition": "density matrix ρ from the letter-transition operator: von Neumann "
                       "entropy, purity, spectral gap, CHSH control (mathematics only)" },
    "wordProfile": {
        "kind": DERIVED,
        "definition": "order-sensitive word statistics: distinct squares, runs, max "
                       "exponent, distinct palindromes, abelian squares" },
    "ontologyAssignment": {
        "kind": AUTHORED,
        "definition": "M/K/N audience label over 2:2–2:20, verse ranges authored; the "
                      "division itself is reported from Mujāhid (al-Ṭabarī, Ibn Kathīr)"},
    "residualOmega": {
        "kind": CATEGORICAL, "definition": "categorical levels; the ghayb is not quantifiable"},
}

# keys that may appear in the derived Level-4 block
LEVEL4_ALLOWED_KINDS = {DERIVED, SOURCE}


def data_kind(name: str) -> str:
    """The ledger tag for a quantity path (e.g. ``letterFunctionals.alpha``).

    Accepts either an exact ledger key or a family prefix (``letterFunctionals``
    resolves via its ``letterFunctionals.ell`` / ``.alpha`` entries).
    """
    if name in LEDGER:
        return LEDGER[name]["kind"]
    for key, entry in LEDGER.items():
        if key.startswith(f"{name}."):
            return entry["kind"]
    return "unclassified"


# --------------------------------------------------------------------------
# the maps
# --------------------------------------------------------------------------
def nu(text: Any) -> str:
    """ν: the verse's letter string in Σ₂₈*."""
    return normalize_sigma28(text)


def pi(letters: Any) -> Tuple[int, ...]:
    """π: the Parikh vector, v ∈ ℕ²⁸ (letter counts in Σ₂₈ order)."""
    v = [0] * DIM
    for ch in nu(letters):
        v[_INDEX[ch]] += 1
    return tuple(v)


def vec_add(u: Sequence[int], w: Sequence[int]) -> Tuple[int, ...]:
    return tuple(a + b for a, b in zip(u, w))


def dot(u: Sequence[int], w: Sequence[int]) -> int:
    return sum(a * b for a, b in zip(u, w))


def letter_functionals(v: Sequence[int]) -> Dict[str, int]:
    """S_letter = (ℓ, α) = (𝟙·v, A·v)."""
    return {"ell": dot(ONE, v), "alpha": dot(A, v)}


def sparse_parikh(v: Sequence[int]) -> Dict[str, int]:
    """The non-zero components of v as {letter: count} — the informative object."""
    return {c: v[i] for i, c in enumerate(SIGMA28) if v[i]}


def parikh_digest(v: Sequence[int]) -> str:
    """A stable digest of the full 28-vector (identifies a letter multiset)."""
    return hashlib.sha256(json.dumps(list(v), separators=(",", ":")).encode()).hexdigest()


def structural(text: Any) -> Dict[str, Any]:
    """Both monoids for one text, with their provenance made explicit."""
    v = pi(text)
    lf = letter_functionals(v)
    return {
        "letterMonoid": {
            "definition": "v = π(ν(a)) ∈ ℕ²⁸; S_letter(a) = (𝟙·v, A·v)",
            "parikh": {"dim": DIM, "nonzero": sparse_parikh(v), "digest": parikh_digest(v)},
            "letterFunctionals": {**lf, "namespace": "letters"},
            "note": "ℓ and α are two linear functionals on ONE vector v; "
                    "they are a rank-2 image, not an injective fingerprint",
        },
        "wordMonoid": {
            "definition": "W_word(a) = |τ(a)|, τ = whitespace segmentation",
            "wordCount": word_count_of(text),
            "note": "a different free monoid from Σ₂₈*; NOT a functional of v",
        },
        "orderSensitive": ngram_profile(text, 2),
        "dataKind": {
            "letterFunctionals": DERIVED, "parikh": DERIVED, "wordCount": DERIVED,
            "ngramProfile": DERIVED,
        },
    }


def word_count_of(text: Any) -> int:
    """W_word: tokens of the normalised text that carry at least one Σ₂₈ letter."""
    from .normalizer import word_count as _wc
    return _wc(text)


# --------------------------------------------------------------------------
# the n-gram layer: an order-sensitive lift of the Parikh map
# --------------------------------------------------------------------------
# π (the unigram Parikh map) is a commutative image: it cannot see order, so it
# conflates anagrams (P2) and collapses to a rank-2 summary (P3). Lifting to
# letter n-grams recovers order.
#
# CORRECTION (this was stated wrongly on first draft): for n > 1 the n-gram count
# map is NOT a monoid homomorphism Σ* → ℕ^(Σⁿ), because n-grams straddle the
# concatenation boundary. It IS a homomorphism into the sliding-window monoid
#
#     W_n = Σ^{n-1} × ℕ^(Σⁿ) × Σ^{n-1},   (p, c, s) ⊗ (p', c', s') = (p, c + c' + β(s, p'), s')
#
# where β(s, p') counts the n-grams spanning the join of s·p' that lie wholly in
# neither side. So Φ_n(u·w) = Φ_n(u) ⊗ Φ_n(w), with Φ_n(w) = (head, counts, tail).
# That is P9 below. Injectivity is P10: with distinct end sentinels, Φ_n is
# CORRECTED: injectivity holds iff the n-gram multigraph of the bracketed word has a
# UNIQUE Eulerian path. It is not unconditional — Eulerian paths in a multigraph with
# repeated n-grams are not unique. Witness: aaaabaa ~ aaabaaa ~ aabaaaa at n=3.
# The exact kernel size is the Eulerian path count (BEST theorem). See THEOREM.md.

_SENT_L = "\x02"      # start sentinel, not in Sigma-28
_SENT_R = "\x03"      # end sentinel
MAX_N = 4


def ngram_counts(letters: str, n: int) -> "Counter":
    """Counts of the n-grams of ``letters`` (no sentinels). n=1 gives the Parikh map."""
    if n < 1:
        raise ValueError("n must be >= 1")
    w = nu(letters)
    return Counter(w[i:i + n] for i in range(max(0, len(w) - n + 1)))


def ngram_counts_padded(letters: str, n: int) -> "Counter":
    """n-gram counts of the word bracketed by distinct sentinels: ^(n-1) w $(n-1)."""
    w = _SENT_L * (n - 1) + nu(letters) + _SENT_R * (n - 1)
    return Counter(w[i:i + n] for i in range(max(0, len(w) - n + 1)))


def _head(w: str, n: int) -> str:
    return w[:n - 1]


def _tail(w: str, n: int) -> str:
    return w[-(n - 1):] if n > 1 and len(w) >= n - 1 else (w if n > 1 else "")


def cross_counts(tail: str, head: str, n: int) -> "Counter":
    """The n-grams spanning a concatenation join: those of tail·head in neither part."""
    if n <= 1:
        return Counter()
    j = tail + head
    L = len(tail)
    return Counter(j[i:i + n] for i in range(max(0, L - n + 1), L)
                   if i >= 0 and i + n <= len(j))


class WindowState:
    """An element of the sliding-window monoid W_n: (head, counts, tail)."""

    __slots__ = ("head", "counts", "tail", "n")

    def __init__(self, head: str, counts: "Counter", tail: str, n: int) -> None:
        self.head, self.counts, self.tail, self.n = head, counts, tail, n

    def __mul__(self, other: "WindowState") -> "WindowState":
        if self.n != other.n:
            raise ValueError("n mismatch")
        counts = self.counts + other.counts + cross_counts(self.tail, other.head, self.n)
        head = self.head if len(self.head) == self.n - 1 else _head(self.head + other.head, self.n)
        tail = other.tail if len(other.tail) == self.n - 1 else _tail(self.tail + other.tail, self.n)
        return WindowState(head, counts, tail, self.n)

    def __eq__(self, other: object) -> bool:
        return (isinstance(other, WindowState) and self.n == other.n
                and self.head == other.head and self.tail == other.tail
                and dict(self.counts) == dict(other.counts))

    def __repr__(self) -> str:
        return f"WindowState(head={self.head!r}, tail={self.tail!r}, grams={sum(self.counts.values())})"


def phi(w: str, n: int) -> WindowState:
    """Φ_n(w) = (head, n-gram counts, tail) — the order-sensitive lift."""
    s = nu(w)
    return WindowState(_head(s, n), ngram_counts(s, n), _tail(s, n), n)


def ngram_profile(text: Any, n: int = 2) -> Dict[str, Any]:
    """The order-sensitive profile of a verse, with its own digest."""
    s = nu(text)
    padded = ngram_counts_padded(s, n)
    body = sorted(padded.items())
    digest = hashlib.sha256(json.dumps(body, ensure_ascii=False, separators=(",", ":"))
                            .encode("utf-8")).hexdigest()
    return {
        "n": n,
        "definition": "Φ_n(w) = (head, counts of n-grams of ^(n-1) w $(n-1), tail); "
                      "a homomorphism into the sliding-window monoid W_n (P9); "
                      "injective iff the n-gram multigraph has a unique Eulerian path (P10)",
        "distinctGrams": len(padded),
        "totalGrams": sum(padded.values()),
        "digest": digest,
        "conflatesAnagrams": (n == 1),
    }


# --------------------------------------------------------------------------
# structural facts about the model (P3, P5)
# --------------------------------------------------------------------------
def rank_of_L() -> Dict[str, Any]:
    """rank([𝟙 ; A]) over ℚ, and the dimension of its kernel."""
    assert len(ONE) == len(A) == DIM
    distinct = len(set(A))
    rank = 2 if distinct > 1 else 1
    return {
        "shape": f"2x{DIM}",
        "rank": rank,
        "kernel_dim": DIM - rank,
        "witness": {"A_min_letter": SIGMA28[A.index(min(A))], "A_min": min(A),
                    "A_max_letter": SIGMA28[A.index(max(A))], "A_max": max(A)},
        "consequence": ("S_letter fixes at most a 2-dimensional slice of the 28-dimensional "
                        "letter distribution; it is not injective."),
    }


def alpha_sensitivity() -> Dict[str, Any]:
    """How far one letter moves each functional (P5)."""
    return {
        "ell_per_letter": 1,
        "alpha_max_per_letter": max(A),
        "alpha_min_per_letter": min(A),
        "consequence": ("α is dominated by its heaviest letters (غ=1000, ظ=900, ض=800); "
                        "a single such letter outweighs 800 words' worth of letter count. "
                        "ℓ and α are not commensurable summaries."),
    }


def is_anagram(a: Any, b: Any) -> bool:
    """a ~ b (P2): same letter multiset, order ignored."""
    return pi(a) == pi(b)


def is_nonlexical_opening(verse_key: str, text: Any) -> bool:
    """True for a surah's opening muqaṭṭaʿāt — a verse with no lexical content.

    Rule (structural, no lookup table): verse 1 of a surah, ≤5 letters, all drawn
    from the 14 muqaṭṭaʿāt letters. The embedding layer is UNDEFINED for these
    verses; assigning them a nearest group would report noise as signal.
    """
    try:
        surah, ayah = verse_key.split(":")
        if int(ayah) != 1:
            return False
    except (ValueError, AttributeError):
        return False
    letters = nu(text)
    return 0 < len(letters) <= 5 and set(letters) <= MUQATTAAAT_LETTERS


# --------------------------------------------------------------------------
# the claims registry — each claim is checked by a named test
# --------------------------------------------------------------------------
CLAIMS: List[Dict[str, str]] = [
    {"id": "P1", "kind": DERIVED,
     "statement": "π is a monoid homomorphism: π(u·w) = π(u) + π(w), π(ε) = 0.",
     "checkedBy": "test_P1_pi_is_a_monoid_homomorphism"},
    {"id": "P2", "kind": DERIVED,
     "statement": "π(a) = π(b) ⟺ a ~ b (anagram); π is the isomorphism Σ₂₈*/~ ≅ ℕ²⁸.",
     "checkedBy": "test_P2_kernel_is_the_anagram_relation"},
    {"id": "P3", "kind": DERIVED,
     "statement": "rank([𝟙;A]) = 2, dim ker = 26; S_letter is a rank-2 quotient.",
     "checkedBy": "test_P3_rank_and_kernel_of_L"},
    {"id": "P4", "kind": DERIVED,
     "statement": "S_letter is not injective; equal S_letter does not imply anagram.",
     "checkedBy": "test_P4_S_is_not_injective_and_not_sufficient"},
    {"id": "P5", "kind": DERIVED,
     "statement": "α moves by up to ±1000 per letter while ℓ moves by ±1.",
     "checkedBy": "test_P5_alpha_is_high_variance"},
    {"id": "P6", "kind": DERIVED,
     "statement": "W_word is not a function of v (word monoid ≠ letter monoid).",
     "checkedBy": "test_P6_word_monoid_is_independent_of_v"},
    {"id": "P7", "kind": DERIVED,
     "statement": "α = Abjad total and ℓ = letter count, on every shipped record.",
     "checkedBy": "test_P7_shipped_numbers_equal_the_definitions"},
    {"id": "P8", "kind": DERIVED,
     "statement": "On al-Baqarah the non-trivial S_letter-classes are exactly the "
                  "verbatim repetitions; the layer cannot separate a verse from its repeat.",
     "checkedBy": "test_P8_S_equivalence_is_verbatim_repetition"},
    {"id": "P9", "kind": DERIVED,
     "statement": "The n-gram lift Φ_n is a homomorphism into the sliding-window monoid "
                  "W_n = Σ^(n-1) × ℕ^(Σⁿ) × Σ^(n-1), not into ℕ^(Σⁿ) — n-grams straddle "
                  "the join. Φ_1 reduces to π.",
     "checkedBy": "test_P9_ngram_lift_is_a_sliding_window_homomorphism"},
    {"id": "P10", "kind": DERIVED,
     "statement": "CORRECTED. Φ_n is injective on w IFF the n-gram multigraph of the "
                  "sentinel-bracketed word admits a UNIQUE Eulerian path; the number of "
                  "words sharing the deck equals the Eulerian path count (BEST theorem). "
                  "It is NOT injective in general: the earlier claim ('injective for "
                  "n ≥ 2, unique Eulerian path') was FALSE — Eulerian paths in a "
                  "multigraph with repeated n-grams are not unique. Witness at n=3: "
                  "aaaabaa ~ aaabaaa ~ aabaaaa. See THEOREM.md.",
     "checkedBy": "test_P10_refuted_unconditional_injectivity_is_false"},
]


# --------------------------------------------------------------------------
# P10, corrected: the EXACT kernel of the n-gram lift
# --------------------------------------------------------------------------
def ngram_multigraph(w: str, n: int) -> Tuple["Counter", str, str]:
    """The n-gram multigraph of the bracketed word: (edge multiplicities, start, end).

    Vertices are (n−1)-grams; each n-gram is a directed edge. This is the object the
    corrected P10 is about.

    ``w`` is a word over ANY alphabet and is NOT normalised: the theorem is about words,
    not about Σ₂₈. (An earlier version applied ν here, which silently emptied any
    non-Arabic witness — Latin 'aaaabaa' normalised to the empty word and reported a
    kernel of 1.) Callers working with verse text apply ν themselves.
    """
    s = _SENT_L * (n - 1) + str(w) + _SENT_R * (n - 1)
    edges: Counter = Counter(s[i:i + n] for i in range(max(0, len(s) - n + 1)))
    return edges, s[:n - 1], s[-(n - 1):]


def eulerian_path_count(w: str, n: int = 2) -> int:
    """Number of words sharing w's deck = number of Eulerian paths in its n-gram graph.

    By the corrected P10 this is the EXACT kernel size of Φ_n at w. The count is the
    Eulerian path count, which the BEST theorem computes in polynomial time via an
    arborescence count; the direct recursion here is exponential and intended for
    small words. `1` means the deck determines the word.
    """
    edges, start, end = ngram_multigraph(w, n)

    def rec(v: str) -> int:
        if not any(edges.values()):
            return 1 if v == end else 0
        total = 0
        for g in list(edges):
            if edges[g] > 0 and g[:n - 1] == v:
                edges[g] -= 1
                total += rec(g[1:])
                edges[g] += 1
        return total

    return rec(start)


def deck_determines_word(w: str, n: int = 2) -> bool:
    """True iff Φ_n(w) determines w (equivalently: a unique Eulerian path)."""
    return eulerian_path_count(w, n) == 1


def model_report() -> Dict[str, Any]:
    """The ledger, the claims, and the structural facts — for embedding in outputs."""
    return {
        "ledger": {k: v["kind"] for k, v in LEDGER.items()},
        "claims": CLAIMS,
        "rank": rank_of_L(),
        "alphaSensitivity": alpha_sensitivity(),
        "identityNotice": ("A verse's identity is its verse key. S_letter is a structural "
                           "summary, never an identifier or fingerprint of meaning."),
        "scopeNotice": SCOPE_NOTICE,
    }


# --------------------------------------------------------------------------
# ʿulūm al-Qurʾān coverage ledger
# --------------------------------------------------------------------------
# Ansari (2026-10-08) named these, with al-Zarkashī's al-Burhān (47 anwāʿ) and
# al-Suyūṭī's al-Itqān (80 disciplines) as the classical taxonomies. The framework
# reports which it covers and which it does not. It must never claim exhaustiveness:
# on 18:109 and 31:27 the Quran's meanings are inexhaustible, and a claim of
# completeness would be theologically wrong and contrary to adab al-ʿilm.
SCOPE_NOTICE = ("NOT exhaustive, and cannot be: the Quran's meanings are inexhaustible "
                "(18:109, 31:27). This is comprehensive only within a defined scope — "
                "the respects listed in disciplineCoverage — with everything outside "
                "that scope declared absent.")

# Arabic first: `nameAr` is the primary label, `name` its transliteration.
DISCIPLINES: List[Dict[str, str]] = [
    {"id": "tafsir_mathur", "nameAr": "التفسير بالمأثور", "name": "Tafsīr bi-l-maʾthūr", "tier": "essential"},
    {"id": "asbab", "nameAr": "أسباب النزول", "name": "Asbāb al-nuzūl", "tier": "essential"},
    {"id": "nasikh", "nameAr": "الناسخ والمنسوخ", "name": "al-Nāsikh wa-l-mansūkh", "tier": "essential"},
    {"id": "muhkam", "nameAr": "المحكم والمتشابه", "name": "al-Muḥkam wa-l-mutashābih", "tier": "essential"},
    {"id": "qiraat", "nameAr": "علوم القراءات", "name": "ʿUlūm al-qirāʾāt", "tier": "essential"},
    {"id": "gharib", "nameAr": "غريب القرآن واللغة", "name": "Gharīb al-Qurʾān wa-l-lugha", "tier": "essential"},
    {"id": "irab", "nameAr": "الإعراب (النحو والصرف)", "name": "al-Iʿrāb (naḥw/ṣarf)", "tier": "essential"},
    {"id": "balagha", "nameAr": "البلاغة (المعاني والبيان والبديع)", "name": "al-Balāgha (maʿānī/bayān/badīʿ)", "tier": "essential"},
    {"id": "munasabat", "nameAr": "المناسبات", "name": "al-Munāsabāt", "tier": "essential"},
    {"id": "ahkam", "nameAr": "أحكام القرآن", "name": "Aḥkām al-Qurʾān", "tier": "essential"},
    {"id": "tafsir_ray", "nameAr": "التفسير بالرأي", "name": "Tafsīr bi-l-raʾy", "tier": "important"},
    {"id": "wujuh", "nameAr": "الوجوه والنظائر", "name": "al-Wujūh wa-l-naẓāʾir", "tier": "important"},
    {"id": "ijaz", "nameAr": "إعجاز القرآن", "name": "Iʿjāz al-Qurʾān", "tier": "important"},
    {"id": "hadith", "nameAr": "علوم الحديث (الإسناد)", "name": "ʿUlūm al-ḥadīth (isnād)", "tier": "important"},
    {"id": "tajwid", "nameAr": "التجويد", "name": "al-Tajwīd", "tier": "important"},
    {"id": "fadail", "nameAr": "فضائل السور", "name": "Faḍāʾil al-suwar", "tier": "important"},
    {"id": "mawdui", "nameAr": "التفسير الموضوعي", "name": "al-Tafsīr al-mawḍūʿī", "tier": "supplementary"},
    {"id": "qisas", "nameAr": "القصص والأخبار", "name": "al-Qiṣaṣ wa-l-akhbār", "tier": "supplementary"},
    {"id": "amthal", "nameAr": "الأمثال", "name": "al-Amthāl", "tier": "supplementary"},
    {"id": "aqsam", "nameAr": "الأقسام", "name": "al-Aqsām", "tier": "supplementary"},
    # --- Ansari-taxonomy additions (2026-12-23) ---
    # Layer 3 (Ansari): syntactic pauses determine grammatical dependencies and legal meaning
    {"id": "waqf", "nameAr": "الوقف والابتداء", "name": "al-Waqf wa-l-ibtidāʾ", "tier": "essential"},
    # Layer 4 (Ansari): Uthmanic script, archaic spelling, calligraphic signs
    {"id": "rasm", "nameAr": "رسم المصحف والضبط", "name": "Rasm al-muṣḥaf wa-l-ḍabṭ", "tier": "important"},
    # Layer 5 (Ansari): verse endings, rhyme cadences, rhetorical alignment
    {"id": "fawasil", "nameAr": "الفواصل ورؤوس الآيات", "name": "al-Fawāṣil wa-ruʾūs al-āyāt", "tier": "important"},
    # Layer 14 (Ansari): chronological framework; Makkan vs. Medinan contextualization
    {"id": "makki_madani", "nameAr": "المكي والمدني", "name": "al-Makkī wa-l-Madanī", "tier": "essential"},
    # Layer 20 (Ansari): general/specific, absolute/qualified — foundational hermeneutics
    {"id": "amm_khass", "nameAr": "العام والخاص / المطلق والمقيد", "name": "al-ʿĀmm wa-l-khāṣṣ / al-Muṭlaq wa-l-muqayyad", "tier": "essential"},
    # Layer 22 (Ansari): higher objectives of Islamic law — the teleological reading layer
    {"id": "maqasid", "nameAr": "مقاصد الشريعة", "name": "Maqāṣid al-sharīʿah", "tier": "important"},
    # Layer 23 (Ansari): divine attributes, Tawhid, predestination, eschatology
    {"id": "aqadi", "nameAr": "التفسير العقدي / الكلامي", "name": "al-Tafsīr al-ʿaqadī / al-kalāmī", "tier": "important"},
    # Layer 24 (Ansari): rational proofs, cosmological arguments, anti-skepticism
    {"id": "jadal", "nameAr": "الجدل والبراهين", "name": "al-Jadal wa-l-barāhīn", "tier": "supplementary"},
    # Layer 26 (Ansari): macro-structure, ring composition, central theme per surah (ʿAmūd)
    {"id": "nazm", "nameAr": "نظم القرآن / التناظر", "name": "Naẓm al-Qurʾān / ring composition", "tier": "important"},
    # Layer 28 (Ansari): personal transformation, the Qur'an as direct address to the reader's soul
    {"id": "tadabbur", "nameAr": "التدبر والتزكية", "name": "al-Tadabbur wa-l-tazkiyah", "tier": "important"},
    # Layer 29 (Ansari): spiritual allusions bounded by orthodox outer text — Ishari layer
    {"id": "ishari", "nameAr": "التفسير الإشاري", "name": "al-Tafsīr al-ishārī", "tier": "supplementary"},
    # Layer 30 (Ansari): Qur'an as dynamic guide for societal reform — Abduh/Rida/Ibn Ashur tradition
    {"id": "adabi_ijtimaii", "nameAr": "التفسير الأدبي الاجتماعي", "name": "al-Tafsīr al-adabī al-ijtimāʿī", "tier": "supplementary"},
    # Layer 31 (Ansari): cosmological/biological/geological Quranic signs — requires caution on scientific claims
    {"id": "ijaz_ilmi", "nameAr": "الإعجاز العلمي والكوني", "name": "al-Iʿjāz al-ʿilmī wa-l-kawnī", "tier": "supplementary"},
    # Zarkashī / Suyūṭī gap-fill (2026-12-23) ─ 14 disciplines absent from the 33-entry list
    {"id": "muarrab", "nameAr": "الألفاظ المعربة", "name": "al-Muʿarrab / Non-Arabic vocabulary", "tier": "important"},
    {"id": "lughat", "nameAr": "لغات القرآن", "name": "Lughāt al-Qurʾān / Arabic dialects", "tier": "important"},
    {"id": "mujmal_mubayyan", "nameAr": "المجمل والمبين", "name": "al-Mujmal wa-l-mubayyan", "tier": "essential"},
    {"id": "mantuk_mafhum", "nameAr": "المنطوق والمفهوم", "name": "al-Manṭūq wa-l-mafhūm", "tier": "essential"},
    {"id": "mubhamat", "nameAr": "المبهمات", "name": "al-Mubhamāt / Unnamed persons and places", "tier": "important"},
    {"id": "fawatih_suwar", "nameAr": "فواتح السور", "name": "Fawātiḥ al-suwar / Surah openings", "tier": "important"},
    {"id": "mushkil", "nameAr": "مشكل القرآن", "name": "Mushkil al-Qurʾān / Apparent contradictions", "tier": "important"},
    {"id": "mutashabih_lafz", "nameAr": "متشابه اللفظ", "name": "al-Mutashābih al-lafẓī / Similar-sounding verses", "tier": "important"},
    {"id": "adab_tilawah", "nameAr": "آداب التلاوة", "name": "Ādāb al-tilāwah / Etiquette of recitation", "tier": "supplementary"},
    {"id": "jam_quran", "nameAr": "جمع القرآن وترتيبه", "name": "Jamʿ al-Qurʾān wa-tartībuh / Compilation", "tier": "important"},
    {"id": "khawas_quran", "nameAr": "خواص القرآن", "name": "Khawāṣṣ al-Qurʾān / Special properties and ruqyah", "tier": "supplementary"},
    {"id": "shurut_mufassir", "nameAr": "شروط المفسر وآدابه", "name": "Shurūṭ al-mufassir / Conditions of the exegete", "tier": "supplementary"},
    {"id": "tabaqat_mufassirin", "nameAr": "طبقات المفسرين", "name": "Ṭabaqāt al-mufassirīn / Generations of commentators", "tier": "supplementary"},
    {"id": "asmaa_suwar", "nameAr": "أسماء السور", "name": "Asmāʾ al-suwar / Names of chapters", "tier": "supplementary"},
]

# disciplines where a PROXY exists but the discipline itself does not. Counted separately
# so the report cannot claim more than it holds.
#   irab: morphology gives root/lemma/stem/POS, not full parsing
#   waqf: al-Sarrāj tiers + printed marks present; full syntactic analysis absent
#   fawasil: fāṣila per verse computed; cadence not formally analysed
#   makki_madani: revelationPlace field present (FACTUAL/ABSTAIN); full chronology absent
#   nasikh: discussed-in-naskh-literature flag present; not assessed as mansūkh/ghair-mansūkh
#   amm_khass: uṣūl form signals present (2,709 verses); not formally tagged
PARTIAL_DISCIPLINES = {"irab", "waqf", "fawasil", "makki_madani", "nasikh", "amm_khass"}

# disciplines the framework computes or cites directly, and how
DISCIPLINE_METHOD: Dict[str, str] = {
    "tafsir_mathur": "cited: al-Ṭabarī, Ibn Kathīr",
    "ahkam": "cited: al-Qurṭubī",
    "balagha": "cited: al-Kashshāf",
    "asbab": "cited: al-Wāḥidī, Asbāb al-Nuzūl",
    "munasabat": "cited: al-Biqāʿī, Naẓm al-Durar",
    "gharib": "cited: Ibn Qutaybah, Gharīb al-Qurʾān",
    "tafsir_ray": "cited: al-Jalālayn and further editions",
    "irab": "partial: morphology gives root/lemma/stem/POS, not full iʿrāb",
    "nasikh": "partial: 201 verses discussed in naskh literature (never labelled mansūkh; quotation-confirmed); assessment deferred",
    "muhkam": "not assessed; dalalahClaims is empty by design",
    "qiraat": "NOT AVAILABLE: neither quran.com nor ansari.chat exposes qirāʾāt",
    "wujuh": "not modelled", "ijaz": "not modelled (and no miracle scoring permitted)",
    "hadith": "not modelled; hadith are not an integer", "tajwid": "not modelled",
    "fadail": "not modelled", "mawdui": "not modelled", "qisas": "not modelled",
    "amthal": "not modelled", "aqsam": "not modelled",
    # Ansari-taxonomy additions (2026-12-23)
    "waqf": "not modelled; requires waqf-mark edition (al-Sarrāj tiers are a proxy at the surah level only)",
    "rasm": "not modelled; Uthmanic orthographic variants require a specialised corpus",
    "fawasil": "partial: verse-ending rhyme detectable from transliteration; cadence not formally analysed",
    "makki_madani": "partial: revelationPlace field in L1 carries FACTUAL/ABSTAIN status (sourced from quran.com metadata)",
    "amm_khass": "not modelled; requires usul al-fiqh rule tagging beyond current scope",
    "maqasid": "not modelled; objectives-based tagging not yet implemented",
    "aqadi": "not modelled; creedal tagging requires a dedicated theological taxonomy",
    "jadal": "not modelled; polemical passages identifiable thematically but not formally tagged",
    "nazm": "not modelled; ring-composition / ʿAmūd detection is an open research problem; munasabat cites al-Biqāʿī as a proxy",
    "tadabbur": "not modelled; personal transformation is not a computational output",
    "ishari": "not modelled; spiritual allusion tagging falls outside the ABSTAIN-enforced scope",
    "adabi_ijtimaii": "not modelled; socio-reformist reading requires modern commentary corpora not yet integrated",
    "ijaz_ilmi": "not modelled (and scientific i'jaz scoring is not permitted — caution: fleeting hypotheses must not be imposed on definitive revelation)",
    # Zarkashī / Suyūṭī gap-fill (2026-12-23)
    "muarrab": "not modelled; identifying foreign-origin vocabulary requires specialised lexicographic tagging (distinct from gharib)",
    "lughat": "not modelled; dialectal variant analysis requires a multi-ahruf corpus not yet integrated",
    "mujmal_mubayyan": "not modelled; concise/detailed tagging requires usul al-fiqh rule classification beyond current scope",
    "mantuk_mafhum": "not modelled; mafhum al-muwafaqah and mafhum al-mukhalafah require semantic inference not yet implemented",
    "mubhamat": "not modelled; named-entity resolution for Quranic allusions (unnamed persons/places) requires dedicated corpus",
    "fawatih_suwar": "not modelled; ḥurūf muqaṭṭaʿah and surah-opening typology tracked as metadata but not formally analysed",
    "mushkil": "not modelled; apparent-contradiction detection requires cross-verse logical reasoning",
    "mutashabih_lafz": "not modelled; similar-sounding verse detection is tractable computationally (string similarity) but not yet implemented",
    "adab_tilawah": "not modelled; recitation etiquette is a normative/behavioural discipline, not a text property",
    "jam_quran": "not modelled; compilation history is SOURCE-layer historiography, not a computable property of the text",
    "khawas_quran": "not modelled; special properties are a normative/spiritual designation, not computable",
    "shurut_mufassir": "not modelled; conditions of the exegete are meta-disciplinary (about scholars, not the text)",
    "tabaqat_mufassirin": "not modelled; biographical/generational classification of commentators is historiography",
    "asmaa_suwar": "not modelled; chapter-name etymologies are SOURCE-layer data not yet ingested",
}


def discipline_coverage(records: Iterable[Dict[str, Any]],
                        asbab_verses: int = 0) -> Dict[str, Any]:
    """Per-discipline coverage measured from the records themselves.

    A discipline is 'covered' when at least one verse carries a citation tagged with
    it; the evidence is the count and the works cited. Nothing here is asserted.
    """
    counts: Dict[str, set] = {}
    works: Dict[str, set] = {}
    for r in records:
        l2 = r.get("level2_classicalScholarship", {})
        for c in (l2.get("classicalTafsir") or []):
            d = c.get("discipline")
            if not d:
                continue
            counts.setdefault(d, set()).add(r["verseKey"])
            works.setdefault(d, set()).add(c.get("scholarName"))
        if l2.get("asbabCitations"):
            counts.setdefault("asbab", set()).add(r["verseKey"])
            for a in l2["asbabCitations"]:
                if a.get("sourceWork"):
                    works.setdefault("asbab", set()).add(a["sourceWork"].split(" — ")[0])
    counts["irab"] = {r["verseKey"] for r in records
                      if (r.get("level4_auxiliaryMetrics") or {}).get("morphologicalRoots")}

    out = {}
    for d in DISCIPLINES:
        did = d["id"]
        n = len(counts.get(did, ()))          # DISTINCT VERSES, not citation instances
        if not n:
            status = "absent"
        elif did in PARTIAL_DISCIPLINES:
            status = "partial"                # a proxy exists, not the discipline itself
        else:
            status = "covered"
        out[did] = {
            "name": d["name"], "tier": d["tier"],
            "status": status,
            "verses": n,
            "how": DISCIPLINE_METHOD.get(did, ""),
            "works": sorted(works.get(did, [])),
        }
    return {
        "disciplines": out,
        "covered": [k for k, v in out.items() if v["status"] == "covered"],
        "partial": [k for k, v in out.items() if v["status"] == "partial"],
        "absent": [k for k, v in out.items() if v["status"] == "absent"],
        "scopeNotice": SCOPE_NOTICE,
    }


def assert_ledger_respected(level4: Dict[str, Any]) -> bool:
    """No AUTHORED quantity may appear in the derived Level-4 block."""
    offenders = []
    for key, value in level4.items():
        kind = data_kind(key)
        if kind == AUTHORED or kind == CATEGORICAL:
            offenders.append(f"{key} ({kind})")
        if isinstance(value, dict) and value.get("dataKind") == AUTHORED:
            offenders.append(f"{key}.dataKind")
    if offenders:
        from .guardrails import EpistemologicalViolationError
        raise EpistemologicalViolationError(
            "AUTHORED/CATEGORICAL quantities inside the derived Level-4 block: "
            + ", ".join(offenders) + " — these belong to Level 3.")
    return True


def s_equivalence_classes(records: Iterable[Dict[str, Any]]) -> Dict[str, List[str]]:
    """Group verse keys by S_letter = (ℓ, α); return only the non-trivial classes."""
    buckets: Dict[Tuple[int, int], List[str]] = {}
    for r in records:
        m = r.get("level4_auxiliaryMetrics", {})
        lf = m.get("letterFunctionals") or {}
        ell = lf.get("ell", m.get("letterCount_sigma28"))
        alpha = lf.get("alpha", (m.get("abjadValue") or {}).get("total"))
        buckets.setdefault((ell, alpha), []).append(r["verseKey"])
    return {f"{k[0]},{k[1]}": v for k, v in buckets.items() if len(v) > 1}
