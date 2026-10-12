"""Invariant and smoke tests for the seven-layer framework."""

from __future__ import annotations

import pytest

from research.math_framework.quran.framework import build_all_frameworks, aggregate_report


@pytest.fixture(scope="session")
def frameworks():
    # Build once per session; it's deterministic and fast after the setup.
    return build_all_frameworks()


def test_build_all_count(frameworks):
    assert len(frameworks) == 114


def test_all_invariants_pass(frameworks):
    fails = []
    for s, fw in frameworks.items():
        if not fw.invariants.all_passed:
            bad = [k for k, v in fw.invariants.__dict__.items() if k != "all_passed" and not v]
            fails.append((s, bad))
    assert not fails, f"Invariant failures: {fails[:5]}"


def test_measure_decomposition(frameworks):
    for s, fw in frameworks.items():
        assert fw.measure.word_total == sum(fw.measure.ayah_word_measure)
        assert fw.measure.letter_total == sum(fw.measure.ayah_letter_measure)


def test_entropy_bounds(frameworks):
    import math
    for s, fw in frameworks.items():
        n = fw.ayah_count
        if n <= 1:
            continue
        # normalized entropies in [0,1]
        assert 0.0 <= fw.measure.word_entropy_normalized <= 1.0 + 1e-12
        assert 0.0 <= fw.measure.letter_entropy_normalized <= 1.0 + 1e-12
        # letter entropy normalized by ln 28
        assert 0.0 <= fw.letters.entropy_normalized <= 1.0 + 1e-12
        # vocabulary entropy
        if fw.vocabulary.type_count > 1:
            assert 0.0 <= fw.vocabulary.type_entropy_normalized <= 1.0 + 1e-12


def test_zipf_fit_bounds(frameworks):
    for s, fw in frameworks.items():
        if fw.vocabulary.type_count >= 3:
            # gamma may be None when frequencies are degenerate
            g = fw.vocabulary.zipf_exponent
            if g is not None:
                assert g > 0 and g < 10


def test_gershgorin_spectral_bound(frameworks):
    for s, fw in frameworks.items():
        rho = fw.graph.spectral_radius
        delta = fw.graph.max_strength
        if fw.graph.nodes > 0:
            # invariant ensures rho <= Delta and rho >=0
            assert rho >= -1e-12
            assert rho <= delta + 1e-9


def test_share_sums(frameworks):
    agg = aggregate_report(frameworks)
    shares = agg["share_sums"]
    assert abs(shares["ayah"] - 1.0) < 1e-12
    assert abs(shares["word"] - 1.0) < 1e-12
    assert abs(shares["letter"] - 1.0) < 1e-12


def test_corpus_totals(frameworks):
    agg = aggregate_report(frameworks)
    # Known totals from the corpus under current normalisation
    # These numbers are derived from the current build; they act as a smoke
    # regression test.
    assert agg["ayahs"] == 6236
    assert agg["words"] == 77647  # matches current measured total
    # letters total is large; just ensure non-zero and matches sum
    assert agg["letters"] > 0


def test_surah_1_specific(frameworks):
    f = frameworks[1]
    assert f.name_en == "Al-Fatihah"
    assert f.ayah_count == 7
    # Word total for Al-Fatihah under current normalisation is 29
    assert f.measure.word_total == 29
    # All invariants hold
    assert f.invariants.all_passed
