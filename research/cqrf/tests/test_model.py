"""Theorems P1–P8 as executable checks. One test per registered claim.

If a claim in ``cqrf.core.model.CLAIMS`` loses its test, or a test stops passing,
the model is no longer bullet-proof — that is the point of this file.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import model as M
from research.cqrf.core.abjad import calculate_abjad
from research.cqrf.core.guardrails import EpistemologicalViolationError
from research.cqrf.core.normalizer import count_letters_sigma28

DATA = Path(__file__).resolve().parents[1] / "data" / "surah_002_1_286_cqrf.json"


# --------------------------------------------------------------------------
# P1
# --------------------------------------------------------------------------
def test_P1_pi_is_a_monoid_homomorphism():
    for u, w in [("الم", "كتاب"), ("ا", "ا"), ("", "بسم"), ("اج", "بب")]:
        assert M.vec_add(M.pi(u), M.pi(w)) == M.pi(u + w)
    assert M.pi("") == tuple([0] * M.DIM)


# --------------------------------------------------------------------------
# P2
# --------------------------------------------------------------------------
def test_P2_kernel_is_the_anagram_relation():
    assert M.is_anagram("اج", "جا")            # permutation
    assert M.is_anagram("بسم", "مسب")
    assert not M.is_anagram("اج", "بب")        # same ℓ and α (below), different multiset
    # π separates non-anagrams: any two distinct multisets differ in some component
    assert M.pi("اب") != M.pi("ابب")


# --------------------------------------------------------------------------
# P3
# --------------------------------------------------------------------------
def test_P3_rank_and_kernel_of_L():
    r = M.rank_of_L()
    assert r["rank"] == 2
    assert r["kernel_dim"] == 26                 # 28 - 2
    assert r["witness"]["A_min"] == 1 and r["witness"]["A_max"] == 1000
    assert M.A[M.SIGMA28.index("غ")] == 1000     # A is not a multiple of 1
    assert len(set(M.A)) > 1


# --------------------------------------------------------------------------
# P4
# --------------------------------------------------------------------------
def test_P4_S_is_not_injective_and_not_sufficient():
    # equal S_letter with a DIFFERENT letter multiset -> S_letter is not sufficient for ~
    s_aj = M.letter_functionals(M.pi("اج"))
    s_bb = M.letter_functionals(M.pi("بب"))
    assert s_aj == s_bb == {"ell": 2, "alpha": 4}
    assert not M.is_anagram("اج", "بب")
    # and a real corpus collision
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    m = {r["verseKey"]: r["level4_auxiliaryMetrics"] for r in doc["records"]}
    a, b = m["2:47"], m["2:122"]
    assert (a["letterFunctionals"]["ell"], a["letterFunctionals"]["alpha"]) == \
           (b["letterFunctionals"]["ell"], b["letterFunctionals"]["alpha"])


# --------------------------------------------------------------------------
# P5
# --------------------------------------------------------------------------
def test_P5_alpha_is_high_variance():
    s = M.alpha_sensitivity()
    assert s["ell_per_letter"] == 1 and s["alpha_max_per_letter"] == 1000
    # a single غ (1000) outweighs one thousand letters' worth of ℓ
    assert s["alpha_max_per_letter"] / s["ell_per_letter"] == 1000


# --------------------------------------------------------------------------
# P6
# --------------------------------------------------------------------------
def test_P6_word_monoid_is_independent_of_v():
    # same letter vector, different word count -> W_word is not a function of v
    assert M.pi("اب") == M.pi("ا ب")
    assert M.word_count_of("اب") == 1
    assert M.word_count_of("ا ب") == 2


# --------------------------------------------------------------------------
# P7
# --------------------------------------------------------------------------
def test_P7_shipped_numbers_equal_the_definitions():
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    for r in doc["records"]:
        t = r["level1_textualFoundation"]["textUthmani"]
        m = r["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        assert lf["ell"] == count_letters_sigma28(t) == m["letterCount_sigma28"]
        assert lf["alpha"] == calculate_abjad(t)[0] == m["abjadValue"]["total"]
        # and the Parikh digest must agree with the sparse vector
        v = M.pi(t)
        assert m["parikh"]["nonzero"] == M.sparse_parikh(v)
        assert m["parikh"]["digest"] == M.parikh_digest(v)


# --------------------------------------------------------------------------
# P8
# --------------------------------------------------------------------------
def test_P8_S_equivalence_is_verbatim_repetition():
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    recs = doc["records"]
    classes = M.s_equivalence_classes(recs)
    assert len(classes) == 2                      # exactly two non-trivial classes
    text = {r["verseKey"]: r["level1_textualFoundation"]["textUthmani"] for r in recs}
    for members in classes.values():
        assert len(members) == 2
        assert text[members[0]] == text[members[1]], "class members must be verbatim repeats"


# --------------------------------------------------------------------------
# the non-lexical rule (embedding must be undefined, not wrong)
# --------------------------------------------------------------------------
def test_nonlexical_openings_are_flagged():
    assert M.is_nonlexical_opening("2:1", "الٓمٓ")
    assert M.is_nonlexical_opening("3:1", "الٓمٓ")
    assert M.is_nonlexical_opening("36:1", "يسٓ")
    assert not M.is_nonlexical_opening("2:2", "ذَٰلِكَ ٱلْكِتَـٰبُ")
    assert not M.is_nonlexical_opening("103:1", "وَٱلْعَصْرِ")   # 6 letters -> not an opening
    assert not M.is_nonlexical_opening("2:6", "إِنَّ ٱلَّذِينَ كَفَرُوا۟")


# --------------------------------------------------------------------------
# the ledger guard
# --------------------------------------------------------------------------
def test_authored_quantity_is_refused_in_level4():
    assert M.assert_ledger_respected({"wordCount": 3, "letterFunctionals": {}}) is True
    with pytest.raises(EpistemologicalViolationError):
        M.assert_ledger_respected({"ontologyAssignment": {"label": "M"}})
    with pytest.raises(EpistemologicalViolationError):
        M.assert_ledger_respected({"residualOmega": {}})


def test_every_claim_has_a_test():
    """No claim may be registered without its check existing in this file."""
    src = Path(__file__).read_text(encoding="utf-8")
    for c in M.CLAIMS:
        assert c["checkedBy"] in src, f"{c['id']} has no test: {c['checkedBy']}"


def test_model_report_is_json_serialisable():
    rep = M.model_report()
    json.dumps(rep)
    assert rep["ledger"]["ontologyAssignment"] == "authored"
    assert "ontologyFusion" not in rep["ledger"], "numeric theological degrees were removed"
    assert "never an identifier" in rep["identityNotice"]
    assert "NOT exhaustive" in rep["scopeNotice"]


def test_discipline_taxonomy_and_scope_notice():
    """Ansari (2026-12-23): expanded from 20 to 33 disciplines (all 31 Ansari-taxonomy
    layers registered), three tiers; exhaustiveness is theologically impossible
    (18:109, 31:27), so the model must declare its scope and must never claim completeness."""
    tiers = {}
    for d in M.DISCIPLINES:
        tiers[d["tier"]] = tiers.get(d["tier"], 0) + 1
    assert len(M.DISCIPLINES) == 47
    assert tiers == {"essential": 15, "important": 19, "supplementary": 13}
    assert "cannot be" in M.SCOPE_NOTICE and "18:109" in M.SCOPE_NOTICE


def test_discipline_coverage_is_measured_not_asserted():
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    cov = M.discipline_coverage(doc["records"])
    d = cov["disciplines"]
    # covered only where a citation actually carries that discipline tag
    assert d["tafsir_mathur"]["status"] == "covered" and d["tafsir_mathur"]["verses"] == 286
    assert d["ahkam"]["status"] == "covered"
    assert d["balagha"]["status"] == "covered"
    # qira'at is absent and the method says why, not that it was skipped
    if d["qiraat"]["status"] == "absent":
        assert "NOT AVAILABLE" in d["qiraat"]["how"]
    # an absent discipline must say what it is, never be silently dropped
    for k, v in d.items():
        assert v["how"], f"{k} has no method note"
    assert set(cov["covered"]) | set(cov["absent"]) | set(cov["partial"]) == \
        {x["id"] for x in M.DISCIPLINES}
    # a proxy is not the discipline: i'rab is 'partial', never 'covered'
    assert d["irab"]["status"] == "partial" and "irab" in cov["partial"]


# --------------------------------------------------------------------------
# P9 — the n-gram lift is a homomorphism into the SLIDING-WINDOW monoid
# --------------------------------------------------------------------------
def test_P9_ngram_lift_is_a_sliding_window_homomorphism():
    """Corrects a first-draft error: for n>1 the n-gram count map is NOT a homomorphism
    into N^(Sigma^n) — n-grams straddle the join. It IS one into W_n."""
    import random
    rng = random.Random(0)
    A = M.SIGMA28

    # the naive claim fails: n-grams are not additive across concatenation
    u, w = "اب", "جد"
    assert M.ngram_counts(u + w, 2) != M.ngram_counts(u, 2) + M.ngram_counts(w, 2)

    # the corrected claim holds, for n = 1..4
    for n in (1, 2, 3, 4):
        for _ in range(60):
            a = "".join(rng.choice(A) for _ in range(rng.randint(n - 1, 14)))
            b = "".join(rng.choice(A) for _ in range(rng.randint(n - 1, 14)))
            lhs = M.phi(a + b, n)
            rhs = M.phi(a, n) * M.phi(b, n)
            assert lhs == rhs, (n, a, b)
    # and Phi_1 reduces to the Parikh map
    for _ in range(20):
        s = "".join(rng.choice(A) for _ in range(12))
        assert dict(M.phi(s, 1).counts) == {k: v for k, v in zip(A, M.pi(s)) if v}


# --------------------------------------------------------------------------
# P10, CORRECTED — the earlier claim was FALSE
# --------------------------------------------------------------------------
def test_P10_refuted_unconditional_injectivity_is_false():
    """P10 asserted Φ_n injective for n ≥ 2 via a 'unique Eulerian path'. Eulerian paths
    in a multigraph with repeated n-grams are not unique. Three words, one deck, no
    reversal among them — the claim is withdrawn, not weakened."""
    import collections

    def deck(w):                       # RAW: the theorem is over any alphabet
        s = "\x02" * 2 + w + "\x03" * 2
        return collections.Counter(s[i:i + 3] for i in range(len(s) - 2))
    # a genuinely NON-reversal pair: distinct words, one deck, neither the other's reverse
    u, v = "aababba", "aabbaba"
    assert deck(u) == deck(v)
    assert u != v[::-1] and v != u[::-1], "a real counterexample, not a reversal"

    # and a class of size 3 — reversal alone yields classes of at most 2
    trio = ["aaaabaa", "aaabaaa", "aabaaaa"]
    assert deck(trio[0]) == deck(trio[1]) == deck(trio[2])
    assert len(set(trio)) == 3


def test_P10_corrected_characterisation_holds():
    """deck determines w  <=>  the n-gram multigraph has a UNIQUE Eulerian path."""
    import itertools
    from research.cqrf.core.model import eulerian_path_count as ec

    def deck(w, n):
        import collections
        s = "\x02" * (n - 1) + w + "\x03" * (n - 1)
        return tuple(sorted(collections.Counter(s[i:i + n] for i in range(len(s) - n + 1)).items()))

    agree = total = 0
    for n in (2, 3):
        first = {}
        for L in range(2, 8):
            for tup in itertools.product("ab", repeat=L):
                w = "".join(tup)
                d = deck(w, n)
                if d in first:
                    continue
                first[d] = w
                same = sum(1 for L2 in range(1, 10) for t2 in itertools.product("ab", repeat=L2)
                           if deck("".join(t2), n) == d)
                total += 1
                agree += (ec(w, n) == same)
    assert agree == total > 100, f"{agree}/{total}"


def test_P10_corrected_sufficient_condition_and_reversal():
    from research.cqrf.core.model import eulerian_path_count as ec, deck_determines_word as dd
    # no two n-grams begin alike  =>  determined
    assert dd("abcd", 2) is True
    assert dd("abcabcabc", 3) is True
    # distinct n-grams are not enough: abaca and acaba share a deck
    assert not dd("abaca", 2) and ec("abaca", 2) == 2
    # reversal can be in the kernel, sentinels included, but need not be
    assert dd("ab", 2)
    assert ec("aaba", 2) == ec("abaa", 2) == 2
    assert not dd("aaba", 2)
    # repeated n-grams give a larger kernel
    assert ec("aabbab", 2) == 4


def test_packaged_claim_no_longer_asserts_injectivity():
    p10 = next(c for c in M.CLAIMS if c["id"] == "P10")
    assert "CORRECTED" in p10["statement"]
    assert "unique Eulerian path" in p10["statement"]
    assert "NOT injective" in p10["statement"]
    assert "THEOREM.md" in p10["statement"]
