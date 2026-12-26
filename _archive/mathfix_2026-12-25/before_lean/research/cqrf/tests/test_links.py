"""Verse links to quoting hadiths and to declaring science models."""
import json

import pytest

from research.cqrf.core import analyse_all, ansari_live, links
from research.cqrf.tools import build_links as B


@pytest.fixture(scope="module")
def hadith():
    return json.loads(links.HADITH_TABLE.read_text("utf-8"))


@pytest.fixture(scope="module")
def science():
    return json.loads(links.SCIENCE_TABLE.read_text("utf-8"))


def test_tables_rebuild_identically(hadith, science):
    assert B.hadith_table() == hadith and B.science_table() == science
    assert hadith["counts"]["links"] == 1082 and science["counts"]["links"] == 46


def test_every_quotation_is_in_the_verse_and_in_the_hadith(hadith):
    verses = B.verse_words()
    texts = {h["id"]: h for h in json.loads(B.HADITH.read_text("utf-8"))["hadiths"]}
    has = lambda words, part: f" {part} " in f" {' '.join(words)} "  # noqa: E731
    for key, rows in hadith["quotations"].items():
        for r in rows:
            assert len(r["matched"].split()) == B.N
            assert has(verses[key], r["matched"]), (key, r["id"])
            assert has(B.words(texts[r["id"]]["hadith_text"]), r["matched"]), (key, r["id"])
            assert sum(has(w, r["matched"]) for w in verses.values()) == 1, (key, r["id"])


def test_citation_numbers_lead_back_to_the_same_text(hadith):
    texts = {h["id"]: h for h in json.loads(B.HADITH.read_text("utf-8"))["hadiths"]}
    by_number = {}
    for source, (path, field) in B.EDITIONS.items():
        for e in json.loads(path.read_text("utf-8"))["hadiths"]:
            standard = e.get("arabicnumber")
            kind = "standard" if standard is not None else "edition running number"
            num = str(standard if standard is not None else e["hadithnumber"])
            by_number.setdefault((source, kind, num), []).append(B._plain(e["text"]))
    for rows in hadith["quotations"].values():
        for r in rows:
            h = texts[r["id"]]
            field = B.EDITIONS[h["source"]][1]
            assert B._plain(h[field]) in by_number[h["source"], r["numbering"], r["number"]], r["id"]


def test_rejected_sources_are_not_used(hadith):
    assert "synthetic" not in json.dumps(hadith).lower()
    assert not any("verse_to_hadith_index" in s["file"] or "hadith_links" in s["file"] for s in hadith["sources"])
    assert len(hadith["quotations"]) == 355  # the rejected field reaches only 19 verses


@pytest.mark.parametrize("key,quoted,declared", [("17:85", 6, 0), ("2:178", 2, 1), ("2:183", 0, 0), ("2:255", 0, 0)])
def test_blocks(key, quoted, declared):
    h, s = links.hadith_block(key), links.science_block(key)
    assert h.get("count", 0) == quoted and s.get("count", 0) == declared
    assert (h["status"] == "computed") == bool(quoted) and (s["status"] == "computed") == bool(declared)
    assert quoted or "does not mean no hadith exists" in h["reason"]
    assert ("sharedPassages" in h) == (key == "2:255") or key in ("17:85", "2:178")


def test_missing_tables_are_reported(monkeypatch, tmp_path):
    monkeypatch.setattr(links, "HADITH_TABLE", tmp_path / "no.json")
    monkeypatch.setattr(links, "SCIENCE_TABLE", tmp_path / "no.json")
    assert "build_links" in links.hadith_block("2:178")["reason"] and "build_links" in links.science_block("2:178")["reason"]


def test_analysis_carries_both_blocks():
    out = analyse_all.analyse("كتب عليكم القصاص في القتلى", verse_key="2:178")
    assert out["total"] == 17
    assert out["frameworks"]["F16_hadith_quotations"]["count"] == 2
    assert out["frameworks"]["F17_science_models"]["models"][0]["model"] == "QisasRetributionOptimal"


def test_ansari_reference_list_is_read():
    """Shortened from Ansari's reply for 2:183 on 2026-12-25; it used to yield no pointer at all."""
    reply = ("1. **Sunan Abi Dawud, Hadith 2179** (Grade: **Hasan Sahih**) [1]\n\n**Citations**:\n"
             "[1] AbuDaud - Chapter 14: Fasting (Kitab Al-Siyam), Hadith 2179 (Grade: Hasan Sahih) (LK id 3_14_767_2179)\n"
             "    Arabic: عَنِ ابْنِ عَبَّاسٍ كُتِبَ عَلَيْكُمُ الصِّيَامُ\n    English: Narrated Abdullah ibn Abbas: fasting is prescribed\n")
    got = ansari_live.extract_locators(reply)
    assert [(p["collection"], p["number"], p["grade"]) for p in got] == [("Sunan Abi Dawud", "2179", "hasan")]  # the parser keeps the first grade word
    assert got[0]["rawLine"].startswith("Narrated Abdullah") and "الصِّيَامُ" in got[0]["claimArabic"]
