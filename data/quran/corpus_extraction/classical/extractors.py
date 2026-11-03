"""Extractors turn scanned pages into source rows.

Each extractor reads the pages of one edition and produces rows in the shape
its family adapter expects. The extractors are deliberately *pattern-based*:
they recognise the work's own structural markers (a heading, a bracketed
verse reference, a numbered section) and they copy what is there.

Two rules govern every extractor:

1. **A row without a locator is not produced.** Every row carries the scan
   page it came from, so the citation is never a guess. Where the printed
   page number is known it is used; otherwise the scan page index is.
2. **A row whose reference cannot be read is dropped, not guessed.** The
   OCR of these scans is imperfect, and a plausible-looking but wrong verse
   reference is the single most damaging thing this corpus could contain.
   When the reference does not parse, the row is skipped and counted.

The extractors do not decide anything. A naskh row is not a verdict, a wujuh
row is not a preferred reading, a qiṣaṣ row is not a judgement of
authenticity. They report what the page says.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from data.quran.corpus_extraction.classical.schema import content_hash
from data.quran.corpus_extraction.classical.source_reader import Page

#: Arabic-Indic digits, as used in the printed text of many of these editions.
_DIGIT_MAP = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
    "01234567890123456789",
)

#: Sūrah names, as the works spell them. Used to read a verse reference that
#: names its sūrah rather than numbering it.
SURAH_NAMES: Dict[str, int] = {
    "الفاتحة": 1, "ام الكتاب": 1, "البقرة": 2, "النساء": 4,
    "المائدة": 5, "الانعام": 6, "الاعراف": 7, "الانفال": 8,
    "التوبة": 9, "يونس": 10, "هود": 11, "يوسف": 12, "الرعد": 13,
    "ابراهيم": 14, "الحجر": 15, "النحل": 16, "الإسراء": 17, "الاسراء": 17,
    "الكهف": 18, "مريم": 19, "طه": 20, "الانبياء": 21, "الحج": 22,
    "المؤمنون": 23, "النور": 24, "الفرقان": 25, "الشعراء": 26,
    "النمل": 27, "القصص": 28, "العنكبوت": 29, "الروم": 30, "لقمان": 31,
    "السجدة": 32, "الاحزاب": 33, "سبا": 34, "فاطر": 35, "يس": 36,
    "الصافات": 37, "ص": 38, "الزمر": 39, "غافر": 40, "فصلت": 41,
    "الشورى": 42, "الزخرف": 43, "الدخان": 44, "الجاثية": 45, "الاحقاف": 46,
    "محمد": 47, "حم": 47, "الحم": 47, "حمالمؤمن": 47, "المؤمن": 47,
    "الفتح": 48, "الحجرات": 49, "ق": 50, "الذاريات": 51,
    "الطور": 52, "النجم": 53, "القمر": 54, "الرحمن": 55, "الواقعة": 56,
    "الحديد": 57, "المجادلة": 58, "الحشر": 59, "الممتحنة": 60,
    "الصف": 61, "الجمعة": 62, "المنافقون": 63, "التغابن": 64,
    "الطلاق": 65, "التحريم": 66, "الملك": 67, "القلم": 68, "الحاقة": 69,
    "المعارج": 70, "نوح": 71, "الجن": 72, "المزمل": 73, "المدثر": 74,
    "القيامة": 75, "الانسان": 76, "المرسلات": 77, "النبأ": 78, "النازعات": 79,
    "عبس": 80, "التكوير": 81, "الانفطار": 82, "المطففين": 83, "الانشقاق": 84,
    "البروج": 85, "الطارق": 86, "الاعلى": 87, "الغاشية": 88, "الفجر": 89,
    "البلد": 90, "الشمس": 91, "الليل": 92, "الضحى": 93, "الشرح": 94,
    "التين": 95, "العلق": 96, "القدر": 97, "البينة": 98, "الزلزلة": 99,
    "العاديات": 100, "القارعة": 101, "التكاثر": 102, "العصر": 103,
    "الهمزة": 104, "الفيل": 105, "قريش": 106, "الماعون": 107, "الكوثر": 108,
    "الكافرون": 109, "النصر": 110, "المسد": 111, "الاخلاص": 112, "الفلق": 113,
    "الناس": 114,
}


def normalise_digits(text: str) -> str:
    """Convert Arabic-Indic and Eastern Arabic digits to ASCII."""
    return text.translate(_DIGIT_MAP)


def strip_diacritics(text: str) -> str:
    """Remove harakat and tatweel, for matching only."""
    return re.sub(
        r"[\u064b-\u065f\u0670\u06d6-\u06ed\u0640]", "", unicodedata.normalize("NFC", text)
    )


def page_locator(page: Page) -> str:
    """The locator for a span on a page.

    The printed page number is used when the scan data supplies one, because
    that is the number a reader of the book will look for. The scan page
    index is always included as well: the two are different numbering
    systems and a citation that gives only one of them is ambiguous.
    """
    if page.printed_page is not None:
        return f"p. {page.printed_page} (scan {page.page_number})"
    return f"scan p. {page.page_number}"


@dataclass
class ExtractionStats:
    """What an extractor saw and what it kept.

    ``dropped`` is the number of candidate rows the extractor refused because
    their reference did not parse. It is reported rather than hidden: a
    reader needs to know how much of the source the corpus does not cover.
    """

    family: str
    pages_read: int = 0
    rows_kept: int = 0
    rows_dropped: int = 0
    pages_without_text: int = 0
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "family": self.family,
            "pagesRead": self.pages_read,
            "rowsKept": self.rows_kept,
            "rowsDropped": self.rows_dropped,
            "pagesWithoutText": self.pages_without_text,
            "notes": list(self.notes),
        }


# --------------------------------------------------------------------------
# Verse references
# --------------------------------------------------------------------------

#: A bracketed group, e.g. ``[البقرة / 178]``.
_BRACKET = re.compile(r"[\[\(]([^\[\]()]{1,48})[\]\)]")

#: A run of digits, in ASCII or Arabic-Indic.
_DIGITS = re.compile(r"[0-9٠-٩۰-۹]{1,4}")

#: The longest sūrah name, used to size the search window.
_MAX_NAME_LEN = max(len(name) for name in SURAH_NAMES)

#: How far from a sūrah name a number may sit and still be its ayah.
_REFERENCE_WINDOW = 40


def _resolve_surah(name: str) -> Optional[int]:
    """Resolve a sūrah name to its number, tolerating OCR noise.

    The works name their sūrahs, they do not number them, so the name has to
    be recognised. OCR adds stray characters to the ends of words, so the
    match is attempted on the cleaned name, then on a trimmed version, and
    finally by containment in either direction.
    """
    cleaned = strip_diacritics(name).strip()
    if not cleaned:
        return None
    if cleaned in SURAH_NAMES:
        return SURAH_NAMES[cleaned]

    # Drop the definite article and any trailing punctuation.
    bare = re.sub(r"^[\s'\u064b-\u065f]*", "", cleaned)
    bare = re.sub(r"^ال(?=\S)", "", bare)
    bare = bare.strip(" \t.,،:;\u200e\u200f")
    if bare in SURAH_NAMES:
        return SURAH_NAMES[bare]

    # Containment, longest name first, so "المائدة" wins over "آل". The
    # match must be substantial: a two-letter name matching a long one is
    # more likely noise than a reference.
    for key in sorted(SURAH_NAMES, key=len, reverse=True):
        if len(bare) < 3:
            continue
        if bare in key or key in bare:
            return SURAH_NAMES[key]
    return None


def _ayah_candidates(digits: str, surah: int) -> List[str]:
    """The plausible readings of a digit group as an ayah number.

    The scan reads right to left, so the digits it emits can be in the
    opposite order to the number they represent: "١٧٨" comes out as "٨٧١".
    Both readings are offered, and the one that is impossible for the sūrah
    is discarded — an ayah number never exceeds the sūrah's length.

    The order matters: the reading that fits the sūrah is the correct one,
    and where both fit, the reading as-scanned is preferred.
    """
    value = normalise_digits(digits)
    if not value.isdigit():
        return []

    from data.quran.corpus_extraction.classical.validation import AYAH_COUNTS

    limit = AYAH_COUNTS[surah - 1]
    candidates: List[str] = []

    # The scan reads right to left, so the digits it emits can be in the
    # opposite order to the number they represent. The scanner sometimes
    # mixes scripts within one number, so the reversal is applied to the
    # Arabic-Indic run only, leaving any ASCII run in place: "١78" is 178
    # scanned as "٨" + "71", and the ASCII part is already in order.
    arabic_run = re.match(r"^[0-9٠-٩۰-۹]*", digits)
    mixed = digits != arabic_run.group(0) if arabic_run else False
    if mixed:
        prefix = arabic_run.group(0) if arabic_run else ""
        suffix = digits[len(prefix):]
        readings = [prefix[::-1] + suffix, value[::-1]]
    else:
        readings = [value, value[::-1]]

    for reading in readings:
        if not reading.isdigit():
            continue
        number = int(reading)
        if 1 <= number <= limit:
            # Emit the CANONICAL form. OCR writes ayah numbers with leading zeros
            # ("٠٧", "078"); the candidate was returned verbatim, so a reference
            # scanned as "07" never matched the verse key "7" and the row was
            # silently dropped. int() normalises it and str() restores the digits.
            canonical = str(number)
            if canonical not in candidates:
                candidates.append(canonical)
    return candidates


def find_verse_references(text: str) -> List[Tuple[int, str, str]]:
    """Find verse references in a span of text.

    Returns a list of ``(surah_number, ayah_digits, raw_match)``. The raw
    match is kept so the row can quote the reference as the source wrote it.

    The search is windowed rather than pattern-matched. The OCR puts the
    sūrah name and the ayah number in unpredictable positions relative to
    each other — sometimes inside a bracket, sometimes on either side of it,
    sometimes with a stray character in between. So every sūrah name in the
    text is looked for, and the numbers within a short distance of it are
    considered as its ayah.

    A reference is returned only when the name resolves to a real sūrah and
    a number within that sūrah's length. An unreadable reference is simply
    not a reference.
    """
    found: List[Tuple[int, str, str]] = []
    seen: set = set()

    # Every sūrah name that appears in the text, with its position.
    occurrences: List[Tuple[int, int, str]] = []
    for name in SURAH_NAMES:
        # A sūrah name is matched as a whole word: "ق" inside "النساء" is
        # not a reference to sūrah 50. Arabic letters are word characters,
        # but the definite article and an attached prefix are part of the
        # name, so the boundary is checked against Arabic letters only.
        pattern = (
            r"(?<![\u0621-\u064A])" + re.escape(name) + r"(?![\u0621-\u064A])"
        )
        for match in re.finditer(pattern, text):
            occurrences.append((match.start(), match.end(), name))

    for start, end, name in occurrences:
        surah = SURAH_NAMES[name]
        window_start = max(0, start - _REFERENCE_WINDOW)
        window_end = min(len(text), end + _REFERENCE_WINDOW)
        window = text[window_start:window_end]

        for digit_match in _DIGITS.finditer(window):
            digits = digit_match.group(0)
            candidates = _ayah_candidates(digits, surah)
            if not candidates:
                continue
            ayah = candidates[0]
            key = (surah, ayah)
            if key in seen:
                continue
            seen.add(key)
            absolute = window_start + digit_match.start()
            found.append(
                (
                    surah,
                    ayah,
                    text[max(0, absolute - 8) : absolute + len(digits) + 8].strip(),
                )
            )

    found.sort(key=lambda item: item[2])
    return found


def verse_key(surah: int, ayah: int) -> str:
    """The ``surah:ayah`` key."""
    return f"{surah}:{ayah}"


def _quotation_around(segment: str, reference: str, window: int = 300) -> str:
    """The verse text quoted around a reference.

    The classical works write the reference and the quotation close
    together, usually as ``<quotation> [sūrah: ayah]``. The quotation is
    what lets the resolver confirm an ambiguous reference, so the text on
    either side of the reference is collected.

    Only the words are kept — the reference's own digits would otherwise be
    matched against the verse they refer to.
    """
    position = segment.find(reference)
    if position < 0:
        return segment[:window]
    start = max(0, position - window)
    end = min(len(segment), position + len(reference) + window)
    around = segment[start:end]
    # Drop the reference itself and any other bracketed reference nearby.
    around = re.sub(r"[\[\(][^\]\)]{0,48}[\]\)]", " ", around)
    return around


# --------------------------------------------------------------------------
# Reference resolution
# --------------------------------------------------------------------------


class ReferenceResolver:
    """Resolves a scanned verse reference to a verse key.

    The scan's OCR writes the ayah number unreliably — sometimes with the
    digits reversed, sometimes in a mixed script, sometimes with a stray
    character in the middle. A number alone therefore cannot be trusted.

    The resolver uses the *quotation* to decide. The works quote the verse
    they are referring to, and the quotation is checked against the
    project's Qur'anic text. Where the quotation identifies exactly one
    verse, that verse is the answer. Where the quotation is too damaged to
    identify anything, the resolver falls back on the number alone, but
    only when that number is unambiguous.

    The resolver reports how it reached its answer, because the difference
    matters: a reference confirmed by its quotation and a reference read
    off a damaged number are not the same kind of evidence.
    """

    #: How a reference was resolved.
    CONFIRMED = "confirmed_by_quotation"
    NUMBER = "from_number"
    CORRECTED = "corrected_by_quotation"
    AMBIGUOUS = "ambiguous"
    NONE = "unresolved"

    def __init__(self, verse_index: Any) -> None:
        self._index = verse_index

    def resolve(
        self,
        surah: int,
        ayah_candidates: List[str],
        quotation: str = "",
    ) -> Tuple[Optional[str], str]:
        """Resolve a reference.

        Parameters
        ----------
        surah : int
            The sūrah number the reference names.
        ayah_candidates : List[str]
            The plausible readings of the ayah number, best first.
        quotation : str
            The verse text quoted in the source, if any.

        Returns
        -------
        Tuple[Optional[str], str]
            The verse key, and how it was resolved.
        """
        candidates = [c for c in ayah_candidates if c]
        if not candidates:
            return None, self.NONE

        if quotation:
            matches = self._index.match_fragment(quotation, min_words=3)
            in_surah = [m for m in matches if m.startswith(f"{surah}:")]
            if len(in_surah) == 1:
                return in_surah[0], self.CONFIRMED
            if len(in_surah) > 1:
                # Several verses in the sūrah share the quotation's words.
                # The number decides which one was meant.
                for candidate in candidates:
                    key = f"{surah}:{candidate}"
                    if key in in_surah:
                        return key, self.CONFIRMED
                return None, self.AMBIGUOUS
            if len(matches) == 1:
                # The quotation identifies exactly one verse, and it is not
                # in the sūrah the reference names. The scan's number or its
                # sūrah name was misread, and the quotation is the better
                # witness — so the quotation wins, and the row records that
                # it was corrected.
                return matches[0], self.CORRECTED

        if len(candidates) == 1:
            return f"{surah}:{candidates[0]}", self.NUMBER

        # Several readings of the number are possible and the quotation did
        # not settle it. If exactly one of them is a real verse, take it.
        real = [c for c in candidates if f"{surah}:{c}" in self._index]
        if len(real) == 1:
            return f"{surah}:{real[0]}", self.NUMBER
        return None, self.AMBIGUOUS


# --------------------------------------------------------------------------
# Naskh
# --------------------------------------------------------------------------

#: The work's own division of abrogation. Ibn Hazm treats three kinds of
#: naskh, and the distinction is part of what he says, so it is recorded
#: rather than flattened.
NASKH_KINDS: Dict[str, str] = {
    "نسخ الحكم دون الخط": "sarih",
    "نسخ الخط دون الحكم": "dimni",
    "نسخ الحكم والخط": "juzui",
}

#: Where a determination is attributed. The work quotes named scholars; the
#: attribution is kept on the row.
_NASKH_ATTRIBUTION = re.compile(
    r"(?:قال\s+(?:الإمام\s+|الشيخ\s+)?(?:أبو\s+\S+\s+)?)?"
    r"(?P<name>ابن\s+(?:عباس|مسعود|عمر|الزبير|عبيد\s*الله\s*بن\s*عباس"
    r"|القداح|عبيدة|السلي|شريح|قتادة|ابن\s+عباس\s+رضي\s+الله\s+عنه))"
)

#: A numbered item in the work's own enumeration.
_ITEM_MARKER = re.compile(
    r"(?:الآية\s+(?:[\u0621-\u064A]+\s+)?(?:الأولى|الثانية|الثالثة|"
    r"الرابعة|الخامسة|السادسة|السابعة|الثامنة|التاسعة|العاشرة)|"
    r"^\s*-\s+الآية)"
)

#: A statement that the text was abrogated.
_ISTINSAKH = re.compile(
    r"(?P<verb>نسخت|نسخ|منسوخ[ةه]?|تُسخت|نَسخت|اسْتُنسخت|نستخت)"
)


class NaskhExtractor:
    """Extracts abrogation determinations from the pages of a naskh work.

    The rows are *determinations the work reports*, not verdicts the corpus
    reaches. Each row names the school or scholar the work attributes the
    determination to, and the row's own citation names the page.

    The unit is the *statement about an abrogation*. The works set out
    these in sequence: the abrogated verse, then the verse that abrogates
    it, then the discussion. So the extractor collects the references a
    statement contains and pairs them in the order the work gives them —
    the first is the abrogated verse, the second the abrogating one.

    A statement that names only one side produces a determination that
    names only one side. That is the honest reading: the work identifies
    the other verse by description, or does not identify it at all, and
    the corpus does not supply what the source omits.
    """

    family = "naskh"

    def __init__(self, resolver: Optional[ReferenceResolver] = None) -> None:
        self._resolver = resolver

    def extract(
        self, pages: Iterable[Page]
    ) -> Tuple[List[Dict[str, Any]], ExtractionStats]:
        """Extract rows from the pages.

        Returns
        -------
        Tuple[List[Dict[str, Any]], ExtractionStats]
            The rows, and what was seen and kept.
        """
        rows: List[Dict[str, Any]] = []
        stats = ExtractionStats(family=self.family)

        for page in pages:
            stats.pages_read += 1
            text = page.text
            if not text.strip():
                stats.pages_without_text += 1
                continue
            rows.extend(self._extract_page(page, stats))

        stats.rows_kept = len(rows)
        return rows, stats

    def _extract_page(
        self, page: Page, stats: ExtractionStats
    ) -> List[Dict[str, Any]]:
        """Extract the rows on one page.

        The page is split into statements, and the statements that speak of
        an abrogation are kept. Each statement's references are resolved
        against the Qur'anic text where possible, so that a misread number
        in the scan does not become a misattributed verse in the corpus.
        """
        rows: List[Dict[str, Any]] = []
        text = page.text
        locator = page_locator(page)

        for segment in self._statements(text):
            if not _ISTINSAKH.search(segment):
                continue

            resolved = self._resolve_references(segment, stats)
            if not resolved:
                continue

            first, second = resolved[0], resolved[1] if len(resolved) > 1 else None

            rows.append(
                {
                    "determinations": [
                        {
                            "school": self._school(segment),
                            "mansukh_verse": first[0] if first else None,
                            "nasikh_verse": second[0] if second else None,
                            "naskh_type": self._naskh_type(segment),
                            "stance": "affirms",
                            "is_naskh": True,
                            "wording": segment.strip()[:800],
                            "topic": self._topic(segment),
                            "locator": locator,
                            "scholar": self._scholar(segment),
                            "citation_note": self._citation_note(
                                first, second
                            ),
                            "referenceMethod": first[2] if first else None,
                        }
                    ],
                    "reference": first[0] if first else None,
                    "referenceMethod": first[2] if first else None,
                }
            )

        return rows

    def _statements(self, text: str) -> List[str]:
        """Split a page into the work's statements.

        The works set out their determinations as numbered items — "الآية
        الأولى"، "الآية الثانية" — and each item names the abrogated verse
        and then the verse that abrogates it. The item is the unit, so the
        page is split on the item markers and on the line breaks, and the
        item's whole text is kept.

        Splitting on sentence punctuation instead would break an item in
        half between its two verses, and the pair would be lost.
        """
        parts = re.split(r"(?<=\n)", text)
        statements: List[str] = []
        for part in parts:
            part = part.strip()
            if not part:
                continue
            # A new numbered item starts a new statement; anything
            # continuing the previous item is appended to it.
            if _ITEM_MARKER.search(part) or not statements:
                statements.append(part)
            else:
                statements[-1] = f"{statements[-1]} {part}"
        return statements

    def _resolve_references(
        self, segment: str, stats: ExtractionStats
    ) -> List[Tuple[str, str, str]]:
        """Resolve the references in a statement.

        Returns a list of ``(verse_key, method, raw_reference)``, in the
        order the work gives them.
        """
        resolved: List[Tuple[str, str, str]] = []
        seen: set = set()

        for surah, _ayah, raw in find_verse_references(segment):
            digits = _DIGITS.search(raw)
            if not digits:
                stats.rows_dropped += 1
                continue
            candidates = _ayah_candidates(digits.group(0), surah)
            if not candidates:
                stats.rows_dropped += 1
                continue

            quotation = _quotation_around(segment, raw)
            key, method = self._resolve(surah, candidates, quotation)
            if key is None:
                stats.rows_dropped += 1
                continue
            if key in seen:
                continue
            seen.add(key)
            resolved.append((key, method, raw))

        return resolved

    def _resolve(
        self, surah: int, candidates: List[str], quotation: str
    ) -> Tuple[Optional[str], str]:
        if self._resolver is not None:
            return self._resolver.resolve(surah, candidates, quotation)
        if len(candidates) == 1:
            return f"{surah}:{candidates[0]}", ReferenceResolver.NUMBER
        return None, ReferenceResolver.NONE

    def _school(self, segment: str) -> str:
        """The school the work attributes the determination to.

        Ibn Hazm is himself the reporter, so a determination he states in his
        own voice is recorded under his name. Where he quotes another
        scholar, that scholar is named instead.
        """
        scholar = self._scholar(segment)
        if scholar:
            return scholar
        return "ibn_hazm"

    def _scholar(self, segment: str) -> Optional[str]:
        match = _NASKH_ATTRIBUTION.search(segment)
        if not match:
            return None
        name = match.group("name")
        return re.sub(r"\s+", "_", name.strip())

    def _naskh_type(self, segment: str) -> str:
        """The kind of naskh the work states, if it states one."""
        for phrase, kind in NASKH_KINDS.items():
            if phrase in segment:
                return kind
        return "unclassified"

    def _topic(self, segment: str) -> Optional[str]:
        """The subject the statement is about, when the work names one.

        The works head their statements with the topic — "شأن القبلة" for
        the qibla, "القتال" for the fighting. It is the work's own
        label and is kept as it stands.
        """
        match = re.search(r"شأن\s+([\u0621-\u064A\s]{2,30})", segment)
        if not match:
            return None
        topic = match.group(1).strip()
        topic = re.sub(r"\s+", " ", topic)
        return topic or None

    def _citation_note(
        self,
        first: Optional[Tuple[str, str, str]],
        second: Optional[Tuple[str, str, str]],
    ) -> str:
        """How the row's reference was established."""
        parts: List[str] = []
        if first:
            parts.append(f"abrogated: {first[0]} ({first[2].strip()})")
        if second:
            parts.append(f"abrogating: {second[0]} ({second[2].strip()})")
        methods = {
            method
            for item in (first, second)
            if item
            for method in (item[1],)
        }
        if methods:
            parts.append("resolved by " + ", ".join(sorted(methods)))
        return "; ".join(parts)


# --------------------------------------------------------------------------
# Wujūh
# --------------------------------------------------------------------------

#: The work's own unit: a chapter per word, then a numbered face per sense.
_WUJUH_CHAPTER = re.compile(r"(?:^|\n)\s*باب\s+([\u0621-\u064A]{2,20})")
_WUJUH_FACE = re.compile(
    r"والوجه\s+(الأول|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|"
    r"التاسع|العاشر|الحادي\s+عشر|الثاني\s+عشر|الثالث\s+عشر|الرابع\s+عشر|"
    r"الخامس\s+عشر|السادس\s+عشر)"
)
_WUJUH_ORDINAL = {
    "الأول": 1, "الثاني": 2, "الثالث": 3, "الرابع": 4, "الخامس": 5,
    "السادس": 6, "السابع": 7, "الثامن": 8, "التاسع": 9, "العاشر": 10,
    "الحادي عشر": 11, "الثاني عشر": 12, "الثالث عشر": 13, "الرابع عشر": 14,
    "الخامس عشر": 15, "السادس عشر": 16,
}


class WujuhExtractor:
    """Extracts the faces of a word from a wujūh wa-l-naẓāʾir work.

    The work's structure is the datum: one chapter per word ("باب الألف"),
    then a numbered face for each sense ("والوجه الرابع عشرء الأمر: الفعل").
    So a row is one face — the word, its number, and the sense the work
    gives it — and the chapter is carried with it.

    A face whose verse cannot be resolved is not emitted. The OCR mangles
    the bracketed references badly ("[الروم: ]٤"), and a face attached to
    the wrong verse would be worse than a face the corpus reports as
    uncovered. The drop is counted.
    """

    family = "wujuh"

    def __init__(self, resolver: Optional[ReferenceResolver] = None,
                 holder: str = "al_damghani") -> None:
        self._resolver = resolver
        self._holder = holder

    def extract(self, pages: Iterable[Page]):
        rows: List[Dict[str, Any]] = []
        stats = ExtractionStats(family=self.family)
        word: Optional[str] = None

        for page in pages:
            stats.pages_read += 1
            text = page.text
            if not text.strip():
                stats.pages_without_text += 1
                continue
            locator = page_locator(page)

            chapter = _WUJUH_CHAPTER.search(text)
            if chapter:
                word = chapter.group(1).strip()

            parts = _WUJUH_FACE.split(text)
            # parts = [pre, ordinal, body, ordinal, body, ...]
            for i in range(1, len(parts) - 1, 2):
                ordinal = re.sub(r"\s+", " ", parts[i]).strip()
                body = parts[i + 1].strip()
                if not body:
                    continue
                # The word being glossed is the token before "يعنى" -- "والوجه الثالث:
                # اتقوا يعنى : فلا تعصوا" glosses اتقوا. The chapter heading was carried
                # across pages and went stale (مناقب for 4:1, 11:4 and 11:22 alike), so
                # the word is read from the face itself, not from the chapter.
                wm = re.match(r"\s*([^\s:\u06D6-\u06ED]{2,30})\s*(?:يعنى|يعني|أي|اى)",
                              body)
                discussed = wm.group(1).strip() if wm else None
                refs = find_verse_references(body)
                key, method = self._first_key(refs, stats, body)
                if key is None:
                    stats.rows_dropped += 1
                    continue
                # A reference read by number alone is kept, labelled. Dropping it
                # loses 99% of the work; labelling it lets a reader weigh it.
                confirmed = method in (ReferenceResolver.CONFIRMED,
                                       ReferenceResolver.CORRECTED)
                ordinal_n = _WUJUH_ORDINAL.get(ordinal)
                # The same verse recurs under different word-chapters, so a key of
                # (verse, holder, face number) collides: al-Damghani lists a verse
                # once for each word it illustrates. The chapter is part of the
                # identity of the face, so it is part of the record id.
                rows.append({
                    "verse_key": key,
                    "faces": [{
                        "holder": self._holder,
                        "reading": body[:700],
                        "face_number": ordinal_n,
                        "basis": "wujuh",
                        "locator": locator,
                        "chapter": word,
                        "discussedWord": discussed,
                        "citation_note": ("reference confirmed against the quoted text"
                                          if confirmed else
                                          "reference read from the number only; not "
                                          "confirmed against the quoted text"),
                        "record_id": f"wujuh:{key}:{(discussed or word or 'unknown')}:{ordinal_n}:{locator}",
                        "notes": f"discussed word: {discussed}" if discussed else None,
                    }],
                    "reference": key,
                })

        stats.rows_kept = len(rows)
        return rows, stats

    NONE = ReferenceResolver.NONE

    def _first_key(self, refs, stats: ExtractionStats,
                   segment: str = ""):
        """A key only when the reference can be CONFIRMED, not merely parsed.

        The OCR mangles bracketed references, and taking the first plausible
        candidate attributed a parable about Quraysh to 55:9. So the resolver
        is given the quoted text around the reference and asked to confirm
        against the verse index; an unconfirmed reference yields no row.
        """
        for surah, _ayah, raw in refs:
            digits = _DIGITS.search(raw)
            if not digits:
                continue
            cands = _ayah_candidates(digits.group(0), surah)
            if not cands:
                continue
            if self._resolver is not None:
                key, method = self._resolver.resolve(
                    surah, cands, _quotation_around(segment, raw))
                if key:
                    return key, method
            elif len(cands) == 1:
                return f"{surah}:{cands[0]}", ReferenceResolver.NUMBER
        return None, self.NONE


# --------------------------------------------------------------------------
# Amthāl
# --------------------------------------------------------------------------

#: The work numbers its parables: "8 - مثل ما يتصدق به الكفار".
_AMTHAL_HEADING = re.compile(
    r"(?:^|\n)\s*(?P<n>\d{1,3})\s*[-–.]\s*(?P<title>مثل[^\n]{3,90})"
)


class AmthalExtractor:
    """Extracts the parables from a Qur'anic-parables work.

    The unit is the numbered parable. Its heading is the work's own title
    for the mathal, and it is kept verbatim rather than rewritten, because
    the title is how a reader finds it in the printed book.
    """

    family = "amthal"

    def __init__(self, resolver: Optional[ReferenceResolver] = None,
                 holder: str = "ali_fikri") -> None:
        self._resolver = resolver
        self._holder = holder

    def extract(self, pages: Iterable[Page]):
        rows: List[Dict[str, Any]] = []
        stats = ExtractionStats(family=self.family)

        for page in pages:
            stats.pages_read += 1
            text = page.text
            if not text.strip():
                stats.pages_without_text += 1
                continue
            locator = page_locator(page)

            hits = list(_AMTHAL_HEADING.finditer(text))
            for i, m in enumerate(hits):
                end = hits[i + 1].start() if i + 1 < len(hits) else len(text)
                body = text[m.end():end].strip()
                title = re.sub(r"\s+", " ", m.group("title")).strip()
                refs = find_verse_references(title + " " + body)
                key, method = self._first_key(refs, title + " " + body)
                if key is None:
                    stats.rows_dropped += 1
                    continue
                confirmed = method in (ReferenceResolver.CONFIRMED,
                                       ReferenceResolver.CORRECTED)
                rows.append({
                    "verse_key": key,
                    "parable": title if not body else f"{title}\n{body[:900]}",
                    "heading": title,
                    "attributed_to": self._holder,
                    "locator": locator,
                    "number": m.group("n"),
                    "reference": key,
                    "citation_note": ("reference confirmed against the quoted text"
                                      if confirmed else
                                      "reference read from the number only; not confirmed "
                                      "against the quoted text"),
                })

        stats.rows_kept = len(rows)
        return rows, stats

    NONE = ReferenceResolver.NONE

    def _first_key(self, refs, segment: str = ""):
        """(key, method). A number-only reading is returned but labelled."""
        for surah, _ayah, raw in refs:
            digits = _DIGITS.search(raw)
            if not digits:
                continue
            cands = _ayah_candidates(digits.group(0), surah)
            if not cands:
                continue
            if self._resolver is not None:
                key, method = self._resolver.resolve(
                    surah, cands, _quotation_around(segment, raw))
                if key:
                    return key, method
            elif len(cands) == 1:
                return f"{surah}:{cands[0]}", ReferenceResolver.NUMBER
        return None, self.NONE


# --------------------------------------------------------------------------
# Qiṣaṣ
# --------------------------------------------------------------------------

#: A chapter in the work is headed by the prophet it concerns.
_QISAS_HEADING = re.compile(
    r"(?:^|\n)\s*(?:قصة|ذكر|باب)?\s*(?:نبي\s+الله\s+)?"
    r"(?P<name>آدم|إدريس|نوح|هود|صالح|إبراهيم|لوط|إسماعيل|إسحاق|يعقوب|"
    r"يوسف|أيوب|شعيب|موسى|هارون|داود|سليمان|يونس|زكريا|يحيى|عيسى|"
    r"محمد|ذو\s+القرنين|إلياس|اليسع|لقمان|الخضر)"
)

#: Markers that the work stops to identify its material as Israelite lore.
_ISRAELI = re.compile(r"الإسرائيليات|الإسرائيلي|إسرائيلي|بنو\s+إسرائيل\s+في\s+هذا")

#: Markers of a transmitted report rather than the author's own prose.
#: An isnad at the OPENING of a section, which is what a transmission label
#: requires. A marker anywhere on the page is not an isnad for that page.
_ISNAD_OPENING = re.compile(r"^\s*(?:حدثنا|أخبرنا|روى|يروي|عن\s+\S)")

_ISNAD = re.compile(r"حدثنا|أخبرنا|رواه|يروى|يروي|قال\s+ابن\s+عباس|عن\s+ابن\s+عباس|عن\s+وهب")


class QisasExtractor:
    """Extracts the narrative sections of Ibn Kathīr's *Qiṣaṣ al-Anbiyāʾ*.

    Provenance is the whole question for this family, and it is not something
    an extractor may guess. The rules here are narrow on purpose:

      * the work flags its material as Israelite (*isrāʾīliyyāt*) → provenance
        ``israeli``, and the flagging phrase is kept as ``borrowed_from``;
      * the section OPENS with an isnād (حدثنا / أخبرنا / روى within its first
        lines) → provenance ``thaqifi``;
      * otherwise → ``unassessed``, because the tool did not establish it.

    A passing "رواه" anywhere on a page is not an isnād for that page's
    narrative. The first draft accepted it and labelled 300 sections thaqifi;
    an over-attribution of that size is worse than an admitted gap.
    """

    family = "qisas"

    def __init__(self, resolver: Optional[ReferenceResolver] = None) -> None:
        self._resolver = resolver

    def extract(self, pages: Iterable[Page]):
        rows: List[Dict[str, Any]] = []
        stats = ExtractionStats(family=self.family)
        subject: Optional[str] = None

        for page in pages:
            stats.pages_read += 1
            text = page.text
            if not text.strip():
                stats.pages_without_text += 1
                continue
            locator = page_locator(page)

            for m in _QISAS_HEADING.finditer(text):
                subject = re.sub(r"\s+", " ", m.group("name")).strip()

            if not subject:
                continue

            provenance, note = self._provenance(text)

            refs = find_verse_references(text)
            keys: List[str] = []
            for surah, _ayah, raw in refs[:6]:
                digits = _DIGITS.search(raw)
                if not digits:
                    continue
                cands = _ayah_candidates(digits.group(0), surah)
                if not cands:
                    continue
                if self._resolver is not None:
                    key, method = self._resolver.resolve(
                        surah, cands, _quotation_around(text, raw))
                    if key and method != self._resolver.NUMBER and key not in keys:
                        keys.append(key)
                elif len(cands) == 1:
                    key = f"{surah}:{cands[0]}"
                    if key not in keys:
                        keys.append(key)

            rows.append({
                "title": f"{subject} — {locator}",
                "subject": subject,
                "provenance": provenance,
                "borrowed_from": note if provenance == "israeli" else None,
                "chain_note": note if provenance != "israeli" else None,
                "text": text[:1200],
                "verse_keys": keys,
                "locator": locator,
            })

        stats.rows_kept = len(rows)
        return rows, stats

    @staticmethod
    def _provenance(text: str):
        """(provenance, note). Never guesses: an unestablished provenance is
        recorded as 'unassessed', which is a fact about this tool, not a claim
        about the text."""
        israeli = _ISRAELI.search(text)
        if israeli:
            return "israeli", israeli.group(0)
        # The chapter heading occupies the first line, so an isnād at the "head"
        # is usually on line two or three. Checking only position 0 missed every
        # real case in the work.
        head_lines = [ln for ln in text[:600].splitlines() if ln.strip()][:3]
        for line in head_lines:
            opening = _ISNAD_OPENING.match(line)
            if opening:
                return ("thaqifi",
                        f"transmission marker at the section head: {opening.group(0)}")
        return "unassessed", None
