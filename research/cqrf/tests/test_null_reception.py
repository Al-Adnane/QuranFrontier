"""Nulls and reception: the two features where v4.7 returned a constant.

These tests exist to make the *degeneracy* detectable. A statistic that returns the
same answer for every input looks like a result but is a tautology, so each test here
asserts the discriminating property, and one asserts that the failure mode is
reproducible (so it cannot silently return).
"""
from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path

import pytest

from research.cqrf.core import nulls
from research.cqrf.core.model import SIGMA28
from research.cqrf.core.reception import PASSAGE_ONLY, SILENT, VERSE_SPECIFIC, reception, summary

DATA = Path(__file__).resolve().parents[1] / "data" / "surah_002_1_286_cqrf.json"
ALPHABET = tuple(SIGMA28)


@pytest.fixture(scope="module")
def doc():
    return json.loads(DATA.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def freq(doc):
    return nulls.letter_frequencies(r["level1_textualFoundation"]["textUthmani"]
                                    for r in doc["records"])


def _texts(doc, n=40):
    return [r["level1_textualFoundation"]["textUthmani"] for r in doc["records"][:n]]


# --------------------------------------------------------------------------
# the frequency null must be CALIBRATED
# --------------------------------------------------------------------------
def test_frequency_null_is_calibrated(doc, freq):
    """Under a correct null the percentile distribution is roughly uniform: median
    near 0.5 and few verses pinned at either end."""
    ps = []
    for t in _texts(doc, 60):
        r = nulls.frequency_null(t, freq, ALPHABET, n_samples=200, seed=1)
        if r.get("percentile") is not None:
            ps.append(r["percentile"])
    assert len(ps) > 40
    assert 0.3 <= statistics.median(ps) <= 0.7, f"median {statistics.median(ps)}"
    assert sum(1 for p in ps if p < 0.05) / len(ps) < 0.20, "too many pinned low"
    assert len({round(p, 1) for p in ps}) >= 5, "percentile does not vary"


def test_uniform_letter_null_would_be_degenerate(doc):
    """Reproduces the v4.7 failure as a regression guard: sampling letters UNIFORMLY
    pins ~all verses below the 5th percentile, so the statistic carries no contrast."""
    from research.cqrf.core.abjad import calculate_abjad
    from research.cqrf.core.normalizer import normalize_sigma28

    ps = []
    for t in _texts(doc, 25):
        letters = normalize_sigma28(t)
        if not letters:
            continue
        rng = random.Random(7)
        obs = calculate_abjad(letters)[0]
        s = [calculate_abjad("".join(rng.choices(ALPHABET, k=len(letters))))[0]
             for _ in range(200)]
        ps.append(sum(1 for x in s if x <= obs) / len(s))
    pinned = sum(1 for p in ps if p < 0.05) / len(ps)
    assert pinned > 0.80, f"expected the uniform null to be degenerate, got {pinned:.2f}"


def test_permutation_null_percentile_saturates_but_z_discriminates(doc):
    """Natural text is more ordered than a shuffle of its own letters, so the
    percentile sits low for ~all verses. The z-score still varies — that is what
    discriminates, and the record says so."""
    zs, ps = [], []
    for t in _texts(doc, 60):
        r = nulls.permutation_null(t, n_samples=200, seed=2)
        if r.get("defined") and r.get("zScore") is not None:
            zs.append(r["zScore"])
            ps.append(r["percentile"])
    assert all(r.get("percentileSaturated") is True
               for r in [nulls.permutation_null(t, n_samples=20, seed=3)
                         for t in _texts(doc, 5)] if r.get("defined"))
    assert sum(1 for p in ps if p < 0.10) / len(ps) > 0.5, "expected saturation"
    assert max(zs) - min(zs) > 3.0, "z-score must vary to be usable"
    assert len({round(z, 1) for z in zs}) >= 8


def test_nulls_are_deterministic_and_flagged(doc, freq):
    """Same verse, same seed, same answer — else the dataset hash would drift."""
    t = doc["records"][0]["level1_textualFoundation"]["textUthmani"]
    a = nulls.contrast("2:1", t, freq, ALPHABET, n_samples=50)
    b = nulls.contrast("2:1", t, freq, ALPHABET, n_samples=50)
    assert a == b
    assert a["frequency"]["degenerate"] is False


# --------------------------------------------------------------------------
# reception must DISCRIMINATE
# --------------------------------------------------------------------------
def test_reception_status_machine_semantics():
    def _c(**kw):
        base = {"verseSpecific": True, "scholarName": "al-Ṭabarī", "editionId": "ar-tabari",
                "discipline": "tafsir_mathur", "citationStatus": "located", "contentChars": 100}
        base.update(kw)
        return base
    verse_specific = [_c()]
    grouped = [_c(verseSpecific=False, scholarName="al-Kashshāf", editionId="ar-kashaf",
                  discipline="balagha")]
    stub = [_c(citationStatus="locator_pending", contentChars=0)]
    # a content-free stub is NOT coverage
    assert reception("2:2", stub)["status"] == SILENT
    assert reception("2:2", verse_specific)["status"] == VERSE_SPECIFIC
    assert reception("2:2", grouped)["status"] == PASSAGE_ONLY
    assert reception("2:2", [])["status"] == SILENT


def test_reception_reports_silence_rather_than_filling_it():
    rec = reception("2:1", [{"verseSpecific": True, "scholarName": "al-Ṭabarī",
                             "editionId": "ar-tabari", "discipline": "tafsir_mathur",
                             "citationStatus": "located", "contentChars": 500}])
    assert "asbab" in rec["disciplinesSilent"], "no asbāb retrieved -> must be silent"
    assert rec["perDiscipline"]["asbab"] == "silent"
    assert rec["perDiscipline"]["tafsir_mathur"] == "covered"


def test_reception_discriminates_on_the_corpus(doc):
    """The single status may be constant (full work coverage); the per-discipline
    pattern must vary, or reception carries no information."""
    s = summary(doc["records"])
    assert s["verses"] == 286
    assert s["discriminates"] is True
    # 1.2.0: gharib is now covered at every verse (word meanings), so it no longer
    # discriminates; naskh does — 35 verses of al-Baqarah are discussed in the naskh
    # literature (Makkī / confirmed Ibn Ḥazm) — and one confirmed mathal.
    # 2026-12-25: local-source evidence adds partial-coverage disciplines to the set —
    # waqf (265 verses), rasm (279), mutashabih_lafz (30), wujuh (1) — and asbab rises
    # from 89 to 94 through ayah_content_nozool and the static asbāb dataset.
    assert set(s["discriminatingDisciplines"]) == {
        "asbab", "nasikh", "amthal", "waqf", "rasm", "mutashabih_lafz", "wujuh",
        # 2026-12-26: these now need the passage to use the subject's terms, so they vary
        "amm_khass", "aqadi", "jadal", "mujmal_mubayyan", "mantuk_mafhum"}
    assert s["discriminatingDisciplines"]["asbab"] == 94
    assert s["discriminatingDisciplines"]["nasikh"] == 35
    # and where coverage is in fact uniform, the report says so rather than claiming signal
    assert s["statusIsConstant"] is True
    assert s["statusCounts"] == {VERSE_SPECIFIC: 286}


def test_reception_summary_flags_a_uniform_corpus():
    """If nothing varies, `discriminates` must be False — the v4.7 trap, caught."""
    flat = [{"verseKey": f"1:{i}",
             "level2_classicalScholarship": {"reception": reception(
                 f"1:{i}", [{"verseSpecific": True, "scholarName": "X",
                             "editionId": "e", "discipline": "tafsir_mathur",
                             "citationStatus": "located", "contentChars": 10}])}}
            for i in range(1, 8)]
    assert summary(flat)["discriminates"] is False


def test_null_and_reception_ride_in_every_record(doc):
    for r in doc["records"]:
        nb = r["level4_auxiliaryMetrics"]["nullBaselines"]
        assert set(nb) == {"frequency", "permutation"}
        assert nb["frequency"]["percentile"] is not None
        rec = r["level2_classicalScholarship"]["reception"]
        assert rec["status"] in (VERSE_SPECIFIC, PASSAGE_ONLY, SILENT)
        assert "ikhtilāf" in rec["note"] or "ikhtilaf" in rec["note"]
