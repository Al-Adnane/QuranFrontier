"""
Study Quran OCR Parser
=======================
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED ⚠️

STATUS: Speculative mathematical research with Islamic interpretation
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
THEOLOGICAL REVIEW: NOT CONDUCTED by qualified Islamic scholars
USE CASE: Academic exploration only - NOT for Islamic practice or fatwa

This module proposes a novel mathematical framework applied to Islamic concepts.
The mathematical structures are real; the Islamic correspondence is speculative.
This has NOT been:
- Submitted to peer review
- Verified by Islamic scholars
- Proven mathematically as a valid Islamic framework

RECOMMENDATION: For actual Islamic guidance, consult qualified scholars (ulama).

---
TOOL MODULE: Data integration utility — no theological claims made

STATUS: Practical OCR parsing code, not speculative research
EPISTEMIC LEVEL: Engineering utility — parses structured text into data records
THEOLOGICAL REVIEW: Not applicable — data pipeline only
PEER REVIEW: None — internal utility module
USE CASE: Data integration and pipeline tooling only

---
Parses /quran/The Study Quran.txt into structured data:
  - Surah metadata (number, English name, Arabic name)
  - Verse translations (from the OCR'd translation blocks)
  - Commentary text (numbered footnote commentary)
  - Commentary footnotes linked to verses

Text structure observed in OCR:
  - Surah header: "N SurahName, arabic-name"  (table of contents style)
  - Translation block: single paragraph with verse separators (¡ * + J Z j z ...)
  - "Commentary" header line
  - Numbered commentary: "   N Text..." (indented integers = footnote numbers)

Verse delimiters (hex-verified):
  ¡ (0xc2a1) = first verse separator
  * = new verse
  + = new verse
  J = new verse (form feed + char sometimes)
  Z = new verse
  j = new verse
  z = new verse
  (and more single-char separators for longer surahs)
"""

import re
import os
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional

STUDY_QURAN_PATH = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "..", "quran", "The Study Quran.txt"
))

# Verse separator characters found in the OCR
VERSE_SEPARATORS = set("¡*+JZjzÁÉÍÓÚàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ")
# Simpler: any non-alphanumeric, non-space single char used as a separator
# Full separator character set found in OCR (all unicode chars used as verse delimiters)
SEPARATOR_CHARS = r'[¡\*\+JZjz\{\|!#\$%&\(\)@\`×ĊĚĪĺŊŚŪźƊƚȊÐÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿĀāĂăĄąĆćĈĉċČčĎďĐđĒēĔĕĖėĘęěĜĝĞğĠġĢģĤĥĦħĨĩīĬĭĮįİıĲĳĴĵĶķĸĹļĽľĿŀŁłŃńŅņŇňŉŋŌōŎŏŐőŒœŔŕŖŗŘřśŜŝŞşŠšŢţŤťŦŧŨũūŬŭŮůŰűŲųŴŵŶŷŸŹżŽž]'
SEPARATOR_PATTERN = re.compile(SEPARATOR_CHARS + r'\s+')

# Surah name line: "N SurahEnglishName, ArabicName" at TOC
SURAH_TOC_RE = re.compile(
    r'^(\d{1,3})\s+(.+?),\s+(.+?)\s*$'
)

# In-body surah header (appears before translation block)
SURAH_BODY_RE = re.compile(
    r'^(\d{1,3})\s+(.+?),\s*(al-|Āl\s|[A-ZÀ-Ö])(.+?)\s*$'
)

# Commentary footnote: leading spaces + number + space + text
FOOTNOTE_RE = re.compile(r'^\s{3,}(\d+)\s+(.+)')


@dataclass
class VerseRecord:
    surah: int
    ayah: int
    translation: str
    commentary: str = ""


@dataclass
class SurahRecord:
    number: int
    english_name: str
    arabic_name: str
    verses: List[VerseRecord] = field(default_factory=list)
    introduction: str = ""
    commentary_block: str = ""


class StudyQuranParser:
    """Parses The Study Quran OCR text into structured SurahRecord objects."""

    def __init__(self, path: str = STUDY_QURAN_PATH):
        self.path = path
        self._lines: List[str] = []
        self._surah_toc: Dict[int, Tuple[str, str]] = {}  # num → (english, arabic)

    def load(self) -> bool:
        try:
            with open(self.path, "r", encoding="utf-8", errors="replace") as f:
                self._lines = f.readlines()
            return True
        except FileNotFoundError:
            return False

    # ------------------------------------------------------------------
    # Pass 1: build TOC map from the table-of-contents block
    # ------------------------------------------------------------------
    def _parse_toc(self) -> Dict[int, Tuple[str, str]]:
        toc = {}
        for line in self._lines[:300]:
            m = SURAH_TOC_RE.match(line.strip())
            if m:
                num = int(m.group(1))
                english = m.group(2).strip()
                arabic = m.group(3).strip()
                if 1 <= num <= 114:
                    toc[num] = (english, arabic)
        return toc

    # ------------------------------------------------------------------
    # Pass 2: find line numbers where each surah body begins
    # ------------------------------------------------------------------
    def _find_surah_starts(self) -> Dict[int, int]:
        """
        Find line number where each surah's actual text begins.
        Body surah headers appear as a centered number on its own line,
        e.g. '                               1'
        (distinct from TOC lines which are '1 The Opening, al-Fātiḥah')
        These only appear after the main 'Translation and Commentary' header (~line 1920+).
        """
        starts = {}
        BODY_START_LINE = 1900  # skip TOC and intro sections
        centered_num_re = re.compile(r'^\s{10,}(\d{1,3})\s*$')

        for lineno, line in enumerate(self._lines):
            if lineno < BODY_START_LINE:
                continue
            m = centered_num_re.match(line)
            if m:
                num = int(m.group(1))
                if 1 <= num <= 114 and num not in starts:
                    starts[num] = lineno

        return starts

    # ------------------------------------------------------------------
    # Pass 3: extract translation block between surah start and "Commentary"
    # ------------------------------------------------------------------
    def _extract_translation_block(self, start_line: int, end_line: int) -> str:
        """
        Extract the raw translation text.
        The translation block starts with the ¡ character (U+00A1) and
        ends at the 'Commentary' header line.
        """
        lines = self._lines[start_line:end_line]

        # Find the line with ¡ (start of translation block)
        trans_start = None
        for i, line in enumerate(lines):
            if '¡' in line:
                trans_start = i
                break

        if trans_start is None:
            return ""

        # Extract from ¡ line to "Commentary" line
        translation_lines = []
        for line in lines[trans_start:]:
            stripped = line.strip()
            if stripped == "Commentary":
                break
            translation_lines.append(line.rstrip())

        return " ".join(l.strip() for l in translation_lines if l.strip())

    # ------------------------------------------------------------------
    # Pass 4: split translation block into individual verses
    # ------------------------------------------------------------------
    # Verse start keywords — these words begin most verses after a separator
    _VERSE_START = (
        r'[A-Z]|And |But |He |She |They |We |In |The |God |O |Truly|When|'
        r'Those|This|That|Unto|So |Lo|Say|Among|As |By |For |From |If |'
        r'Indeed|Know|Now|Of |Or |Our|See|Thus|To |Who|Woe|Yet'
    )

    def _split_into_verses(self, block: str, surah_num: int) -> List[VerseRecord]:
        """
        Split translation block into verses.
        Verses are separated by a single isolated character (the verse marker)
        surrounded by spaces, followed by a capital letter or verse-start keyword.
        Pattern: <whitespace> <any-single-char> <whitespace> <verse-start>
        """
        # Clean up
        block = block.replace('\x0c', ' ')

        # Strip leading ¡ from block
        block = block.lstrip('¡ ')

        # Split on isolated single-character verse markers
        # The marker is any single char (letter or symbol) appearing between spaces
        # followed by a capital letter or known verse-start word
        parts = re.split(
            r'\s+.\s+(?=' + self._VERSE_START + r')',
            block
        )
        parts = [p.strip() for p in parts if p.strip() and len(p.strip()) >= 3]

        verses = []
        for i, text in enumerate(parts):
            # Skip pure header/metadata lines (no spaces = likely a single word header)
            if len(text.split()) < 2 and len(text) < 15:
                continue
            verses.append(VerseRecord(
                surah=surah_num,
                ayah=len(verses) + 1,
                translation=text,
            ))

        return verses

    # ------------------------------------------------------------------
    # Pass 5: extract commentary block
    # ------------------------------------------------------------------
    def _extract_commentary(self, start_line: int, end_line: int) -> Dict[int, str]:
        """
        Extract numbered commentary entries.
        Returns dict: footnote_number → commentary_text
        """
        lines = self._lines[start_line:end_line]
        # Find Commentary header
        commentary_start = None
        for i, line in enumerate(lines):
            if line.strip() == "Commentary":
                commentary_start = i + 1
                break

        if commentary_start is None:
            return {}

        commentary_lines = lines[commentary_start:]
        footnotes: Dict[int, str] = {}
        current_num = None
        current_text = []

        for line in commentary_lines:
            m = FOOTNOTE_RE.match(line)
            if m:
                if current_num is not None:
                    footnotes[current_num] = " ".join(current_text).strip()
                current_num = int(m.group(1))
                current_text = [m.group(2)]
            elif current_num is not None and line.strip():
                current_text.append(line.strip())

        if current_num is not None:
            footnotes[current_num] = " ".join(current_text).strip()

        return footnotes

    # ------------------------------------------------------------------
    # Main parse method
    # ------------------------------------------------------------------
    def parse_surah(self, surah_num: int) -> Optional[SurahRecord]:
        """Parse a single surah by number."""
        if not self._lines:
            self.load()

        toc = self._parse_toc()
        if surah_num not in toc:
            return None

        english, arabic = toc[surah_num]
        starts = self._find_surah_starts()

        if surah_num not in starts:
            return None

        start = starts[surah_num]
        # End = start of next surah (or EOF)
        next_surahs = sorted(s for s in starts if s > surah_num)
        end = starts[next_surahs[0]] if next_surahs else len(self._lines)

        trans_block = self._extract_translation_block(start, end)
        verses = self._split_into_verses(trans_block, surah_num)
        footnotes = self._extract_commentary(start, end)

        # Attach commentary to verses by footnote number match
        for verse in verses:
            fn_key = verse.ayah
            if fn_key in footnotes:
                verse.commentary = footnotes[fn_key]

        record = SurahRecord(
            number=surah_num,
            english_name=english,
            arabic_name=arabic,
            verses=verses,
            commentary_block=" ".join(footnotes.values())[:2000],
        )
        return record

    def parse_all(self, max_surahs: int = 114) -> List[SurahRecord]:
        """Parse all surahs (or up to max_surahs)."""
        if not self._lines:
            self.load()

        toc = self._parse_toc()
        records = []
        for num in sorted(toc.keys())[:max_surahs]:
            record = self.parse_surah(num)
            if record:
                records.append(record)
        return records

    def get_verse(self, surah: int, ayah: int) -> Optional[VerseRecord]:
        """Get a single verse."""
        record = self.parse_surah(surah)
        if record is None:
            return None
        for v in record.verses:
            if v.ayah == ayah:
                return v
        return None

    def search_commentary(self, keyword: str, max_results: int = 10) -> List[Dict]:
        """Full-text search across all commentary."""
        if not self._lines:
            self.load()

        results = []
        keyword_lower = keyword.lower()
        for i, line in enumerate(self._lines):
            if keyword_lower in line.lower():
                results.append({
                    "line": i + 1,
                    "text": line.strip(),
                    "context": " ".join(
                        l.strip() for l in self._lines[max(0,i-1):i+2]
                    ),
                })
                if len(results) >= max_results:
                    break
        return results

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    parser = StudyQuranParser()
    if not parser.load():
        print(f"ERROR: File not found at {parser.path}")
        exit(1)

    print(f"Loaded {len(parser._lines):,} lines from The Study Quran OCR")

    # Parse TOC
    toc = parser._parse_toc()
    print(f"TOC entries found: {len(toc)}")
    for num in sorted(toc.keys())[:5]:
        print(f"  Surah {num}: {toc[num][0]} ({toc[num][1]})")

    # Parse surah 1
    print("\nParsing Surah 1 (Al-Fatiha)...")
    s1 = parser.parse_surah(1)
    if s1:
        print(f"  Verses extracted: {len(s1.verses)}")
        for v in s1.verses[:7]:
            print(f"  {s1.number}:{v.ayah} | {v.translation[:80]}...")
    else:
        print("  Could not parse Surah 1")

    # Parse surah 112
    print("\nParsing Surah 112 (Al-Ikhlas)...")
    s112 = parser.parse_surah(112)
    if s112:
        print(f"  Verses extracted: {len(s112.verses)}")
        for v in s112.verses:
            print(f"  {s112.number}:{v.ayah} | {v.translation[:80]}")

    # Search
    print("\nSearching commentary for 'fana':")
    results = parser.search_commentary("fana", max_results=3)
    for r in results:
        print(f"  Line {r['line']}: {r['text'][:100]}")

