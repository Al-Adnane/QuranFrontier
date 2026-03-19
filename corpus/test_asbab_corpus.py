"""
Tests for the authenticated asbab al-nuzul corpus.
Validates structure, content integrity, and scholarly accuracy.
"""
import json
import os
import pytest

CORPUS_PATH = os.path.join(os.path.dirname(__file__), "asbab_corpus.json")


@pytest.fixture(scope="module")
def corpus():
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def entries(corpus):
    return corpus["entries"]


@pytest.fixture(scope="module")
def metadata(corpus):
    return corpus["metadata"]


@pytest.fixture(scope="module")
def detailed_entries(entries):
    return {k: v for k, v in entries.items() if v.get("has_specific_sabab")}


@pytest.fixture(scope="module")
def general_entries(entries):
    return {k: v for k, v in entries.items() if not v.get("has_specific_sabab")}


# ========================================
# Structural tests
# ========================================

class TestCorpusStructure:

    def test_corpus_has_metadata(self, corpus):
        assert "metadata" in corpus

    def test_corpus_has_entries(self, corpus):
        assert "entries" in corpus

    def test_total_entries_is_6236(self, entries):
        assert len(entries) == 6236

    def test_metadata_total_matches(self, metadata, entries):
        assert metadata["total_entries"] == len(entries)

    def test_metadata_has_sources(self, metadata):
        assert "primary_sources" in metadata
        assert len(metadata["primary_sources"]) >= 5

    def test_metadata_has_methodology(self, metadata):
        assert "methodology" in metadata
        assert len(metadata["methodology"]) > 50

    def test_entries_keyed_by_verse_key(self, entries):
        for key, entry in list(entries.items())[:100]:
            assert entry["verse_key"] == key

    def test_verse_key_format(self, entries):
        for key in entries:
            parts = key.split(":")
            assert len(parts) == 2
            assert parts[0].isdigit()
            assert parts[1].isdigit()
            assert 1 <= int(parts[0]) <= 114


# ========================================
# Detailed asbab tests
# ========================================

class TestDetailedAsbab:

    def test_at_least_150_detailed_entries(self, detailed_entries):
        assert len(detailed_entries) >= 150, (
            f"Expected >= 150 detailed entries, got {len(detailed_entries)}"
        )

    def test_each_detailed_entry_has_sabab_summary(self, detailed_entries):
        for key, entry in detailed_entries.items():
            assert "sabab_summary" in entry, f"{key} missing sabab_summary"
            assert len(entry["sabab_summary"]) > 30, (
                f"{key} sabab_summary too short: {entry['sabab_summary'][:50]}"
            )

    def test_each_detailed_entry_has_hadith_source(self, detailed_entries):
        for key, entry in detailed_entries.items():
            assert "hadith_source" in entry, f"{key} missing hadith_source"
            assert len(entry["hadith_source"]) > 5, (
                f"{key} hadith_source too short"
            )

    def test_each_detailed_entry_has_authenticity(self, detailed_entries):
        valid_grades = {"sahih", "hasan", "da'if"}
        for key, entry in detailed_entries.items():
            assert "authenticity" in entry, f"{key} missing authenticity"
            assert entry["authenticity"] in valid_grades, (
                f"{key} invalid authenticity: {entry['authenticity']}"
            )

    def test_each_detailed_entry_has_narrator(self, detailed_entries):
        for key, entry in detailed_entries.items():
            assert "narrator" in entry, f"{key} missing narrator"
            assert len(entry["narrator"]) > 2, f"{key} narrator too short"

    def test_each_detailed_entry_has_period(self, detailed_entries):
        valid_periods = {"makkan", "madinan"}
        for key, entry in detailed_entries.items():
            assert "period" in entry, f"{key} missing period"
            assert entry["period"] in valid_periods, (
                f"{key} invalid period: {entry['period']}"
            )

    def test_each_detailed_entry_has_historical_context(self, detailed_entries):
        for key, entry in detailed_entries.items():
            assert "historical_context" in entry, f"{key} missing historical_context"

    def test_no_da_if_authenticity_in_detailed(self, detailed_entries):
        """Corpus should not include weak (da'if) narrations as detailed entries."""
        for key, entry in detailed_entries.items():
            assert entry["authenticity"] != "da'if", (
                f"{key} has da'if authenticity — should not be in detailed corpus"
            )


# ========================================
# Coverage tests
# ========================================

class TestCoverage:

    def test_coverage_across_many_surahs(self, detailed_entries):
        surahs = set()
        for key in detailed_entries:
            surahs.add(int(key.split(":")[0]))
        assert len(surahs) >= 15, (
            f"Expected asbab from >= 15 surahs, got {len(surahs)}: {sorted(surahs)}"
        )

    def test_surah_2_well_represented(self, detailed_entries):
        """Al-Baqarah has many known asbab."""
        s2 = [k for k in detailed_entries if k.startswith("2:")]
        assert len(s2) >= 30, f"Expected >= 30 from Surah 2, got {len(s2)}"

    def test_surah_3_represented(self, detailed_entries):
        s3 = [k for k in detailed_entries if k.startswith("3:")]
        assert len(s3) >= 15, f"Expected >= 15 from Surah 3, got {len(s3)}"

    def test_surah_4_represented(self, detailed_entries):
        s4 = [k for k in detailed_entries if k.startswith("4:")]
        assert len(s4) >= 10, f"Expected >= 10 from Surah 4, got {len(s4)}"

    def test_surah_5_represented(self, detailed_entries):
        s5 = [k for k in detailed_entries if k.startswith("5:")]
        assert len(s5) >= 10, f"Expected >= 10 from Surah 5, got {len(s5)}"

    def test_surah_9_represented(self, detailed_entries):
        s9 = [k for k in detailed_entries if k.startswith("9:")]
        assert len(s9) >= 5, f"Expected >= 5 from Surah 9, got {len(s9)}"

    def test_late_surahs_represented(self, detailed_entries):
        """Should have asbab from surahs after surah 50."""
        late = [k for k in detailed_entries if int(k.split(":")[0]) > 50]
        assert len(late) >= 5, f"Expected >= 5 from late surahs, got {len(late)}"

    def test_makkan_and_madinan_both_present(self, detailed_entries):
        makkan = [e for e in detailed_entries.values() if e["period"] == "makkan"]
        madinan = [e for e in detailed_entries.values() if e["period"] == "madinan"]
        assert len(makkan) >= 5, f"Expected >= 5 Makkan asbab, got {len(makkan)}"
        assert len(madinan) >= 50, f"Expected >= 50 Madinan asbab, got {len(madinan)}"


# ========================================
# General entry tests
# ========================================

class TestGeneralEntries:

    def test_general_entries_have_period(self, general_entries):
        valid_periods = {"makkan", "madinan"}
        for key, entry in list(general_entries.items())[:500]:
            assert "period" in entry, f"{key} missing period"
            assert entry["period"] in valid_periods

    def test_general_entries_have_theme(self, general_entries):
        for key, entry in list(general_entries.items())[:500]:
            assert "theme" in entry, f"{key} missing theme"
            assert len(entry["theme"]) > 2

    def test_general_entries_not_marked_as_specific(self, general_entries):
        for key, entry in general_entries.items():
            assert entry["has_specific_sabab"] is False


# ========================================
# Specific well-known asbab verification
# ========================================

class TestKnownAsbab:
    """Verify presence and accuracy of well-known asbab al-nuzul."""

    def test_2_142_qibla_change(self, detailed_entries):
        assert "2:142" in detailed_entries
        e = detailed_entries["2:142"]
        assert "qibla" in e["sabab_summary"].lower() or "jerusalem" in e["sabab_summary"].lower()

    def test_2_187_ramadan_nights(self, detailed_entries):
        assert "2:187" in detailed_entries
        e = detailed_entries["2:187"]
        assert "umar" in e["sabab_summary"].lower() or "ramadan" in e["sabab_summary"].lower()

    def test_2_196_kab_ibn_ujrah(self, detailed_entries):
        assert "2:196" in detailed_entries
        e = detailed_entries["2:196"]
        assert "ka'b" in e["sabab_summary"].lower() or "lice" in e["sabab_summary"].lower()

    def test_2_207_suhayb(self, detailed_entries):
        assert "2:207" in detailed_entries
        e = detailed_entries["2:207"]
        assert "suhayb" in e["sabab_summary"].lower()

    def test_2_256_no_compulsion(self, detailed_entries):
        assert "2:256" in detailed_entries
        e = detailed_entries["2:256"]
        assert "compulsion" in e["sabab_summary"].lower() or "ansar" in e["sabab_summary"].lower()

    def test_3_61_mubahala(self, detailed_entries):
        assert "3:61" in detailed_entries
        e = detailed_entries["3:61"]
        assert "mubahala" in e["sabab_summary"].lower() or "najran" in e["sabab_summary"].lower()

    def test_3_92_bayruha(self, detailed_entries):
        assert "3:92" in detailed_entries
        e = detailed_entries["3:92"]
        assert "talha" in e["sabab_summary"].lower() or "bayruha" in e["sabab_summary"].lower()

    def test_4_95_ibn_umm_maktum(self, detailed_entries):
        assert "4:95" in detailed_entries
        e = detailed_entries["4:95"]
        assert "blind" in e["sabab_summary"].lower() or "maktum" in e["sabab_summary"].lower()

    def test_5_3_farewell_pilgrimage(self, detailed_entries):
        assert "5:3" in detailed_entries
        e = detailed_entries["5:3"]
        assert "arafat" in e["sabab_summary"].lower() or "farewell" in e["sabab_summary"].lower() or "perfected" in e["sabab_summary"].lower()

    def test_5_90_alcohol_prohibition(self, detailed_entries):
        assert "5:90" in detailed_entries
        e = detailed_entries["5:90"]
        assert "alcohol" in e["sabab_summary"].lower() or "wine" in e["sabab_summary"].lower() or "prohibition" in e["sabab_summary"].lower()

    def test_9_40_cave_of_thawr(self, detailed_entries):
        assert "9:40" in detailed_entries
        e = detailed_entries["9:40"]
        assert "cave" in e["sabab_summary"].lower() or "abu bakr" in e["sabab_summary"].lower()

    def test_9_118_three_who_stayed_behind(self, detailed_entries):
        assert "9:118" in detailed_entries
        e = detailed_entries["9:118"]
        assert "ka'b" in e["sabab_summary"].lower() or "tabuk" in e["sabab_summary"].lower()

    def test_24_11_ifk_slander(self, detailed_entries):
        assert "24:11" in detailed_entries
        e = detailed_entries["24:11"]
        assert "ifk" in e["sabab_summary"].lower() or "slander" in e["sabab_summary"].lower() or "aisha" in e["sabab_summary"].lower()

    def test_33_37_zayd_zaynab(self, detailed_entries):
        assert "33:37" in detailed_entries
        e = detailed_entries["33:37"]
        assert "zayd" in e["sabab_summary"].lower() or "zaynab" in e["sabab_summary"].lower()

    def test_33_53_hijab_verse(self, detailed_entries):
        assert "33:53" in detailed_entries
        e = detailed_entries["33:53"]
        assert "hijab" in e["sabab_summary"].lower() or "curtain" in e["sabab_summary"].lower() or "screen" in e["sabab_summary"].lower()

    def test_49_6_verify_news(self, detailed_entries):
        assert "49:6" in detailed_entries
        e = detailed_entries["49:6"]
        assert "walid" in e["sabab_summary"].lower() or "verify" in e["sabab_summary"].lower() or "mustaliq" in e["sabab_summary"].lower()

    def test_58_1_khawla_zihar(self, detailed_entries):
        assert "58:1" in detailed_entries
        e = detailed_entries["58:1"]
        assert "khawla" in e["sabab_summary"].lower() or "zihar" in e["sabab_summary"].lower()

    def test_60_1_hatib(self, detailed_entries):
        assert "60:1" in detailed_entries
        e = detailed_entries["60:1"]
        assert "hatib" in e["sabab_summary"].lower() or "letter" in e["sabab_summary"].lower()

    def test_80_1_blind_man(self, detailed_entries):
        assert "80:1" in detailed_entries
        e = detailed_entries["80:1"]
        assert "blind" in e["sabab_summary"].lower() or "maktum" in e["sabab_summary"].lower()

    def test_96_1_first_revelation(self, detailed_entries):
        assert "96:1" in detailed_entries
        e = detailed_entries["96:1"]
        assert "hira" in e["sabab_summary"].lower() or "first" in e["sabab_summary"].lower() or "iqra" in e["sabab_summary"].lower()

    def test_108_1_kawthar(self, detailed_entries):
        assert "108:1" in detailed_entries
        e = detailed_entries["108:1"]
        assert "abtar" in e["sabab_summary"].lower() or "cut off" in e["sabab_summary"].lower()

    def test_111_1_abu_lahab(self, detailed_entries):
        assert "111:1" in detailed_entries
        e = detailed_entries["111:1"]
        assert "abu lahab" in e["sabab_summary"].lower() or "safa" in e["sabab_summary"].lower()

    def test_112_1_describe_lord(self, detailed_entries):
        assert "112:1" in detailed_entries
        e = detailed_entries["112:1"]
        assert "describe" in e["sabab_summary"].lower() or "monotheism" in e["sabab_summary"].lower() or "one" in e["sabab_summary"].lower()


# ========================================
# Anti-fabrication tests
# ========================================

class TestNoFabrication:
    """Ensure no fabricated asbab are present."""

    def test_surah_1_no_specific_sabab(self, entries):
        """Al-Fatihah has no well-documented specific sabab al-nuzul
        for individual verses (the whole surah is early Makkan)."""
        for ayah in range(1, 8):
            key = f"1:{ayah}"
            if key in entries and entries[key].get("has_specific_sabab"):
                # This would be fabricated
                pytest.fail(f"Al-Fatihah verse {ayah} should not have specific sabab")

    def test_no_detailed_without_summary(self, entries):
        """No entry should be marked specific without a summary."""
        for key, entry in entries.items():
            if entry.get("has_specific_sabab"):
                assert "sabab_summary" in entry and len(entry["sabab_summary"]) > 20, (
                    f"{key} marked as specific but missing adequate summary"
                )

    def test_sahih_source_mentions_known_books(self, detailed_entries):
        """Hadith sources should reference known collections."""
        known_sources = [
            "bukhari", "muslim", "tirmidhi", "dawud", "nasa'i",
            "majah", "ahmad", "wahidi", "tabari", "kathir",
            "qurtubi", "hisham", "malik", "hakim", "suyuti"
        ]
        for key, entry in detailed_entries.items():
            source_lower = entry["hadith_source"].lower()
            found = any(src in source_lower for src in known_sources)
            assert found, (
                f"{key} hadith_source doesn't reference known collection: {entry['hadith_source']}"
            )

    def test_no_duplicate_summaries(self, detailed_entries):
        """Each sabab should be unique — no copy-paste templates."""
        summaries = [e["sabab_summary"] for e in detailed_entries.values()]
        unique = set(summaries)
        assert len(unique) == len(summaries), (
            f"Found {len(summaries) - len(unique)} duplicate summaries"
        )
