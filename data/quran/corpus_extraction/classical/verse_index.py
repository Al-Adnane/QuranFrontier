"""An index of the Qur'anic text, for checking quoted verses.

The classical works quote the Qur'an constantly, and the OCR of the scans
mangles those quotations. A row that says ``[البقرة: 178]`` and quotes the
verse can be checked: the quoted words must match the verse the reference
names. If they do not, one of the two is wrong.

This index makes that check possible. It is built from the project's own
6236-verse corpus, so it is the same text the rest of QuranFrontier uses.

The check is a *support* for the citation, not a substitute for it:

* a matching quotation confirms that the reference and the text belong
  together, and the row's locator is corroborated;
* a non-matching quotation does not prove the reference is wrong — the OCR
  may simply have damaged the quotation — so it is reported, not used to
  reject the row.

Where the reference itself is ambiguous (the scan's digit order), the
quotation is what decides it. That is the whole reason the index exists:
the reference is not trusted on its own.
"""

from __future__ import annotations

import gzip
import json
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

#: The harakat and tatweel removed before comparing.
_MARKS = re.compile(r"[\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")

#: Arabic letters, which are what a word is made of.
_LETTER = re.compile(r"[\u0621-\u064A]")

#: The Uthmani orthography's distinguishing characters, which the scans
#: and the modern spelling both render differently. They are folded so that
#: the corpus's Uthmani text and a scan's less careful spelling compare
#: equal.
#:
#: ``\u0671`` alef wasla, written ``\u0627`` in the simpler spelling.
#: ``\u0649`` alef maqsura, written ``\u064A`` (ya) in the simple spelling.
#: ``\u06CC`` farsi yeh, which is a ya.
#: ``\u0622`` alef madda, which is an alef.
_FOLDED = {
    "\u0671": "\u0627",  # alef wasla -> alef
    "\u0649": "\u064A",  # alef maqsura -> ya
    "\u06CC": "\u064A",  # farsi yeh -> ya
    "\u0622": "\u0627",  # alef madda -> alef
    "\u0623": "\u0627",  # alef with hamza above -> alef
    "\u0625": "\u0627",  # alef with hamza below -> alef
    "\u0624": "\u0648",  # waw with hamza -> waw
    "\u0626": "\u064A",  # yeh with hamza -> ya
    "\u06D5": "\u0647",  # ae -> heh
    "\u06C0": "\u0647",  # heh with yeh above -> heh
    "\u06CD": "\u064A",  # yeh with tail -> ya
    "\u06CE": "\u064A",  # wavy yeh -> ya
    "\u06D2": "\u064A",  # yeh with small v -> ya
}

#: The project's verse corpus, relative to the repository root.
_DEFAULT_CORPUS = Path("data/corpus/verses_raw.json.gz")


def normalise_verse_text(text: str) -> str:
    """Reduce a verse to its letters, so two spellings can be compared.

    The Uthmani orthography and the simpler spelling of the scans differ in
    a handful of characters. Folding them here means a quotation from a
    scan compares equal to the same quotation in the corpus's Uthmani text.
    """
    without_marks = _MARKS.sub("", unicodedata.normalize("NFC", text))
    for source, target in _FOLDED.items():
        without_marks = without_marks.replace(source, target)
    return "".join(without_marks.split())


def verse_letters(text: str) -> str:
    """The letters of a verse, with everything else removed."""
    return "".join(
        c for c in normalise_verse_text(text) if _LETTER.match(c)
    )


def verse_words(text: str) -> List[str]:
    """The words of a verse, normalised for comparison."""
    without_marks = _MARKS.sub("", unicodedata.normalize("NFC", text))
    return [w for w in without_marks.split() if w]


class VerseIndex:
    """The Qur'anic text, indexed by verse key."""

    def __init__(self, verses: Optional[Dict[str, str]] = None) -> None:
        self._verses: Dict[str, str] = verses or {}
        self._letters: Dict[str, str] = {
            key: verse_letters(text) for key, text in self._verses.items()
        }
        #: The first few letters of each verse, for a cheap look-up by a
        #: quoted fragment.
        self._prefixes: Dict[str, List[str]] = {}
        for key, letters in self._letters.items():
            prefix = letters[:12]
            self._prefixes.setdefault(prefix, []).append(key)

    @classmethod
    def from_corpus(cls, path: Optional[Path] = None) -> "VerseIndex":
        """Build the index from the project's verse corpus."""
        path = path or _DEFAULT_CORPUS
        if not path.exists():
            return cls({})
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as handle:
            data = json.load(handle)
        verses: Dict[str, str] = {}
        for entry in data:
            key = entry.get("verse_key")
            text = entry.get("text_ar")
            if key and text:
                verses[key] = text
        return cls(verses)

    def __len__(self) -> int:
        return len(self._verses)

    def __contains__(self, key: str) -> bool:
        return key in self._verses

    def verse(self, key: str) -> Optional[str]:
        """The text of a verse."""
        return self._verses.get(key)

    def letters(self, key: str) -> Optional[str]:
        """The letters of a verse."""
        return self._letters.get(key)

    def words(self, key: str) -> List[str]:
        """The words of a verse."""
        text = self._verses.get(key)
        return verse_words(text) if text else []

    def match_fragment(self, fragment: str, min_words: int = 4) -> List[str]:
        """The verse keys whose text contains the quoted fragment.

        The fragment is compared letter-wise, so the scan's OCR damage in
        the diacritics and the spelling of the hamza does not defeat it.
        Words that the OCR destroyed entirely are simply not required to
        match — the fragment's *longest* run of surviving words is what is
        tested.

        Parameters
        ----------
        fragment : str
            The quoted text.
        min_words : int
            The shortest run of consecutive words that counts as a match.

        Returns
        -------
        List[str]
            The verse keys that match, in corpus order.
        """
        words = verse_words(fragment)
        if len(words) < min_words:
            return []

        letters = "".join(_LETTER.findall(fragment))
        if not letters:
            return []

        # The candidate verses are those sharing the fragment's first long
        # word, which keeps the search from being a scan of the whole
        # Qur'an for every fragment.
        candidates: List[str] = []
        for word in words:
            word_letters = "".join(_LETTER.findall(word))
            if len(word_letters) < 5:
                continue
            candidates = [
                key
                for key in self._letters
                if word_letters in self._letters[key]
            ]
            if candidates:
                break
        if not candidates:
            candidates = list(self._letters)

        matches: List[str] = []
        for key in candidates:
            if self._fragment_in_verse(words, key):
                matches.append(key)
        return matches

    def _fragment_in_verse(self, words: List[str], key: str) -> bool:
        """Whether a quoted fragment appears in a verse.

        The quoted words are matched as a consecutive run *within the
        fragment*. The fragment may be the whole sentence — the source's own
        prose about the verse, with the verse's words in the middle of it —
        so the run is sought anywhere in the fragment rather than from its
        first word.

        A run of three surviving words in order is accepted as a match. Two
        is not enough, because Arabic words recur constantly; three
        consecutive words in order, inside a verse of a few dozen words,
        is a strong signal.
        """
        verse_words_list = self.words(key)
        if not verse_words_list:
            return False

        # A word the OCR destroyed has no letters at all. It is kept as an
        # empty entry so that its *position* in the quotation is preserved,
        # but it is stepped over rather than matched.
        verse_letters_list = ["".join(_LETTER.findall(w)) for w in verse_words_list]
        fragment_letters = ["".join(_LETTER.findall(w)) for w in words]

        # For each starting point in the fragment, try to walk the verse's
        # words in order. The longest run found is the score.
        best = 0
        for start in range(len(fragment_letters)):
            if not fragment_letters[start]:
                continue
            index = start
            run = 0
            skipped = 0
            for verse_word in verse_letters_list:
                if not verse_word:
                    continue
                if index < len(fragment_letters):
                    if not fragment_letters[index]:
                        # The fragment's word here was destroyed by the OCR.
                        index += 1
                        skipped += 1
                        continue
                    if fragment_letters[index] == verse_word:
                        index += 1
                        run += 1
                        skipped = 0
                        best = max(best, run)
                        if best >= 3:
                            return True
                        continue
                    if skipped < 2 and len(fragment_letters[index]) >= 4:
                        # The fragment's word here is unreadable, so it is
                        # stepped over rather than treated as a mismatch.
                        skipped += 1
                        index += 1
                        continue
                run = 0
        return best >= 3
