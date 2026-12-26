"""Dataset invariants for the batch-built CQRF slice.

Frozen evaluation: letter/Abjad recomputation, guardrail cleanliness, level
separation, and byte-for-byte reproducibility of the build.
"""
import json
from pathlib import Path

import pytest

from research.cqrf.core.abjad import calculate_abjad
from research.cqrf.core.guardrails import validate_record, scan_for_violations
from research.cqrf.core.normalizer import count_chars_uthmani, count_letters_sigma28
from research.cqrf.tools.build_corpus import build
from research.cqrf.tests._gates import requires_corpus

_ROOT = Path(__file__).resolve().parents[2]
_DATASET = _ROOT / "cqrf" / "data" / "surah_002_1_286_cqrf.json"


@pytest.fixture(scope="module")
def doc():
    if not _DATASET.exists():
        pytest.skip("dataset not built; run python3 -m cqrf.tools.build_corpus 2")
    return json.loads(_DATASET.read_text(encoding="utf-8"))


def test_scope(doc):
    assert doc["manifest"]["recordCount"] == 286
    keys = [r["verseKey"] for r in doc["records"]]
    assert keys[0] == "2:1" and keys[-1] == "2:286"
    assert len(keys) == 286 and len(set(keys)) == 286


def test_letter_and_abjad_invariants(doc):
    """Every record's stored metrics must recompute exactly from its text."""
    bad = []
    for r in doc["records"]:
        t = r["level1_textualFoundation"]["textUthmani"]
        m = r["level4_auxiliaryMetrics"]
        if m["letterCount_sigma28"] != count_letters_sigma28(t):
            bad.append(("letters", r["verseKey"]))
        if m["abjadValue"]["total"] != calculate_abjad(t)[0]:
            bad.append(("abjad", r["verseKey"]))
        if m["charCount_uthmani"] != count_chars_uthmani(t):
            bad.append(("chars", r["verseKey"]))
    assert not bad, f"{len(bad)} invariant failures: {bad[:5]}"


def test_canonical_readings_are_twenty(doc):
    for r in doc["records"]:
        reads = r["level1_textualFoundation"]["canonicalReadings"]
        assert len(reads) == 20, r["verseKey"]
        for x in reads:
            assert x["status"] in ("differs", "agrees", "unverified"), x
            # differs must be the derived image of status, never free-floating
            if x["status"] == "differs":
                assert x["differs"] is True
            elif x["status"] == "agrees":
                assert x["differs"] is False and x["source"]
            else:
                assert x["differs"] is None, "unverified must not claim False (agreement)"


def test_guardrails_clean_on_every_record(doc):
    for r in doc["records"]:
        assert scan_for_violations(r) == [], r["verseKey"]
        assert r["epistemologicalCompliance"] == "VERIFIED_DYNAMIC"


def test_level_separation_and_disclaimer(doc):
    for r in doc["records"]:
        validate_record(r)                                   # raises if malformed
        assert "disclaimer" in r["level4_auxiliaryMetrics"]


def test_provenance_present(doc):
    for r in doc["records"]:
        p = r.get("provenance")
        assert p and p.get("text") and p.get("tafsir")


@requires_corpus
def test_build_is_reproducible(doc):
    """Re-running the offline build must yield the same dataset hash.

    Needs the corpus: the stored document records qirāʾāt verdicts (`agrees`/`differs`)
    derived from `qeraat_info` inside the Tafsir Center database. Without that store a
    rebuild is honest but different — it reports those readings `unverified` — so the hash
    can only be compared when the inputs are the same. Determinism of the code itself is
    pinned separately, by `test_build_is_deterministic_given_its_inputs`.
    """
    rebuilt = build(2, 1, 286)
    assert rebuilt["manifest"]["datasetSha256"] == doc["manifest"]["datasetSha256"]


def test_build_is_deterministic_given_its_inputs():
    """Two builds in a row agree byte for byte on the hashed body.

    `generatedAt` is excluded from the hash (build_corpus.py:479), so a wall-clock stamp
    cannot make a reproducible build look irreproducible. This holds with or without the
    corpus — it is a property of the code, not of the environment.
    """
    a, b = build(2, 1, 2), build(2, 1, 2)
    assert a["manifest"]["datasetSha256"] == b["manifest"]["datasetSha256"]


def test_known_values_in_dataset(doc):
    by = {r["verseKey"]: r for r in doc["records"]}
    m22 = by["2:2"]["level4_auxiliaryMetrics"]
    # v1.2: dagger alifs are counted, so 2:2 is 28 letters / 2222 (was 26 / 2220)
    assert m22["letterCount_sigma28"] == 28 and m22["abjadValue"]["total"] == 2222
    m21 = by["2:1"]["level4_auxiliaryMetrics"]
    assert m21["abjadValue"]["total"] == 71
    # 2:9 carries documented variants. 2:2 is now settled by the per-word qirāʾāt store
    # (core/record_layers): Ibn Kathīr's ṣila of the hāʾ in فِيهِ differs from Ḥafṣ, and
    # every 'agrees' names the store that establishes it — never agreement by default.
    n29 = sum(1 for x in by["2:9"]["level1_textualFoundation"]["canonicalReadings"]
              if x["status"] == "differs")
    reads22 = {(x["reader"], x["transmission"]): x
               for x in by["2:2"]["level1_textualFoundation"]["canonicalReadings"]}
    assert n29 >= 1
    assert reads22[("Ibn Kathīr", "al-Bazzī")]["status"] == "differs"
    assert reads22[("ʿĀṣim", "Ḥafṣ")]["status"] == "agrees"
    assert all(x["source"] for x in reads22.values() if x["status"] == "agrees")
    assert by["2:2"]["level1_textualFoundation"]["qiraatSummary"]["unverified"] == 0


def test_records_agree_with_the_measured_state(doc):
    """The shipped records once said qirāʾāt/iʿrāb/tajwīd were silent everywhere while
    measured_state counted them at 6,236. Each record must now carry that evidence."""
    for r in doc["records"]:
        per = r["level2_classicalScholarship"]["reception"]["perDiscipline"]
        for d in ("qiraat", "irab", "tajwid"):
            assert per[d] == "covered", (r["verseKey"], d)
        assert "layers" in r


def test_naskh_is_recorded_as_discussion_never_as_abrogation(doc):
    """Guidance from ansari.chat (2026-10-23): a verse discussed in naskh works is
    'discussed', not 'mansūkh'; 2:106 is the verse that speaks about naskh."""
    for r in doc["records"]:
        nl = r["layers"]["naskhLiterature"]
        assert nl["determination"] is None
        assert nl["status"] in ("discussed_in_naskh_literature", "not_discussed_in_sources_held")
    by = {r["verseKey"]: r for r in doc["records"]}
    assert by["2:180"]["layers"]["naskhLiterature"]["status"] == "discussed_in_naskh_literature"


def test_revelation_type_is_sourced_not_asserted(doc):
    """Revelation place is read from pinned chapter metadata, never hardcoded.

    A single hardcoded value would mislabel al-Fatiha (Makkan) as Medinan — it did,
    until this test existed."""
    ch = json.loads((Path(__file__).resolve().parents[1] / "data" / "chapters.json")
                    .read_text(encoding="utf-8"))["chapters"]
    assert ch["1"]["revelationPlace"] == "Makkan"
    assert ch["2"]["revelationPlace"] == "Medinan"
    got = {r["level1_textualFoundation"]["revelationType"] for r in doc["records"]}
    assert got == {"Medinan"}, "al-Baqarah must be Medinan per the source"
    for r in doc["records"]:
        assert r["level1_textualFoundation"]["revelationType"] == ch["2"]["revelationPlace"]


def test_no_mis_attributed_spans(doc):
    """A span cited for many verses must be marked passage-shared, not verse-specific.

    Grouped-commentary works return one passage for a run of verses; recording the
    requested verse as the locator mis-attributes it. A duplicate SHA may appear for
    several verses only when at most one of them claims to be verse-specific (the
    passage's own opening verse)."""
    from collections import defaultdict
    by_sha = defaultdict(list)
    for r in doc["records"]:
        for c in r["level2_classicalScholarship"]["classicalTafsir"]:
            by_sha[(c["editionId"], c["contentSha256"])].append(
                (r["verseKey"], c["verseSpecific"], c["attributedTo"], c["locator"]))
    for (ed, sha), items in by_sha.items():
        if not sha or len(items) < 2:
            continue
        specific = [v for v, s, _a, _l in items if s]
        assert len(specific) <= 1, \
            f"{ed} {sha[:8]} claimed verse-specific by {sorted(specific)}"
    # locator must always equal the source's attribution
    for r in doc["records"]:
        for c in r["level2_classicalScholarship"]["classicalTafsir"]:
            if c["attributedTo"]:
                assert c["locator"] == c["attributedTo"], (r["verseKey"], c)
            assert isinstance(c["verseSpecific"], bool)


def test_level2_coverage_counts_distinct_spans(doc):
    lc = doc["manifest"]["level2Coverage"]
    assert lc["citations"] == sum(lc["perEdition"][e]["attributions"] for e in lc["perEdition"])
    assert lc["distinctSpans"] < lc["citations"], "grouped works must repeat spans"
    for ed, v in lc["perEdition"].items():
        assert v["distinct"] <= v["attributions"], ed
        assert v["verseSpecific"] + v["passageShared"] == v["attributions"], ed


def test_no_interpretive_label_in_level2(doc):
    """The M/K/N audience assignment is authored (Level 3), never classical scholarship."""
    for r in doc["records"]:
        assert "ontologicalCategory" not in r["level2_classicalScholarship"], r["verseKey"]
        oa = r["level3_methodology"].get("ontologyAssignment")
        if oa is not None:
            assert oa["dataKind"] == "authored"
            assert "circularity" in oa and "basis" in oa


def test_citations_are_located_or_declare_pending(doc):
    for r in doc["records"]:
        for c in r["level2_classicalScholarship"]["classicalTafsir"]:
            assert c["citationStatus"] in ("located", "locator_pending", "not_retrieved")
            assert c["summaryKind"] == "retrieval_coverage", "Level 2 must not carry exegesis"
