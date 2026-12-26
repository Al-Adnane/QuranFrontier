"""Syllables and weight of vocalised Qurʾānic text, joined and at pause, computed from the marks.

Weight: short vowel 1, long vowel 2, each closing consonant 1.
Recited madd lengths of 2, 4 or 6 counts are not represented: a long vowel always weighs 2.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Tuple

FATHA, DAMMA, KASRA, SUKUN, SHADDA = "\u064e", "\u064f", "\u0650", "\u0652", "\u0651"
DAGGER, MADDA, WASL = "\u0670", "\u0653", "ٱ"
SMALL_WAW = "\u06e5"                                  # a ḍamma lengthened only when reading on
SHORT = {FATHA: "a", DAMMA: "u", KASRA: "i"}
TANWIN = {"\u064b": "a", "\u064c": "u", "\u064d": "i", "\u08f0": "a", "\u08f1": "u", "\u08f2": "i",
          "\u0657": "a", "\u065e": "u", "\u0656": "i"}
CONS = dict(zip("ءأإؤئبتثجحخدذرزسشصضطظعغفقكلمنهويةى",
                "ʔ ʔ ʔ ʔ ʔ b t θ j ḥ x d ð r z s š ṣ ḍ ṭ ẓ ʕ ġ f q k l m n h w y t y".split()))
#: The filled dot marks a shaded consonant: ṣād blended with zāy, or a softened hamza.
DOT = "\u06ec"
SHADED = {"ص": "ẕ", "إ": "ʾ"}
LONG = {"a": "ā", "i": "ī", "u": "ū"}
VOWELS = set("aiuāīū")


@dataclass(frozen=True)
class Syllable:
    text: str

    @property
    def weight(self) -> int:
        return sum(2 if c in "āīū" else 1 if c in "aiu" else 0 for c in self.text) + len(self.coda)

    @property
    def coda(self) -> str:
        return re.search("[^aiuāīū]*$", self.text).group()


def _letters(word: str) -> List[Tuple[str, str]]:
    word = word.replace("آ", "ا" + MADDA).replace("\u0640", "")
    word = re.sub("[\u06d6-\u06db\u06de\u06e9\u06dd\u0660-\u0669]", "", word)
    return re.findall("([ء-يٱ])([^ء-يٱ]*)", word)


def _phones(word: str, start: bool) -> Tuple[List[str], bool]:
    """Phones of one word, and whether its opening hamza was dropped in joined speech."""
    ls, out, dropped = _letters(word), [], False
    divine = re.sub("[^ء-يٱ]", "", word) in ("ٱلله", "لله")
    for i, (l, marks) in enumerate(ls):
        vowel = next((SHORT[m] for m in marks if m in SHORT), None)
        tanwin = next((TANWIN[m] for m in marks if m in TANWIN), None)
        if l == WASL:
            if start:
                out += ["ʔ", "a" if len(ls) > 1 and ls[1][0] == "ل" else "i"]
            else:
                dropped = True
            continue
        silent_carrier = l in "اىوي" and vowel is None and tanwin is None and \
            SUKUN not in marks and SHADDA not in marks
        if silent_carrier:
            if out and out[-1] in {"ا": "a", "ى": "a", "و": "u", "ي": "i"}[l]:
                out[-1] = LONG[out[-1]]
            continue
        if l == "ل" and vowel is None and SUKUN not in marks and SHADDA not in marks:
            continue                                    # the article's lām, assimilated
        if l not in CONS:
            raise ValueError(f"cannot read {l!r} in {word!r}")
        out += [SHADED.get(l, CONS[l]) if DOT in marks else CONS[l]] * (2 if SHADDA in marks else 1)
        if vowel:
            out.append(LONG[vowel] if DAGGER in marks or SMALL_WAW in marks or (divine and SHADDA in marks) else vowel)
        elif tanwin:
            out += [tanwin, "n"]
    return out, dropped


def _pause(word: str, ph: List[str]) -> List[str]:
    last = [x for x in _letters(word) if x[0] not in "اى" or any(m in SHORT for m in x[1])][-1]
    tanwin = next((TANWIN[m] for m in last[1] if m in TANWIN), None)
    if last[0] == "ة":
        return ph[:-3 if tanwin else -2] + ["h"]
    if tanwin:
        return ph[:-2] + ["ā"] if tanwin == "a" else ph[:-2]
    return ph[:-1] if ph[-1] in "aiu" or SMALL_WAW in last[1] else ph


def syllables(words: List[str], pause: bool) -> Tuple[Syllable, ...]:
    """Recite ``words`` as one breath. ``pause`` stops on the last word; otherwise it runs on."""
    ph: List[str] = []
    for i, w in enumerate(words):
        p, dropped = _phones(w, start=i == 0)
        if dropped and ph and ph[-1] in "āīū":          # long vowel shortens before the join
            ph[-1] = {v: k for k, v in LONG.items()}[ph[-1]]
        ph += _pause(w, p) if pause and i == len(words) - 1 else p
    out: List[str] = []
    for i, c in enumerate(ph):
        opens = c not in VOWELS and i + 1 < len(ph) and ph[i + 1] in VOWELS
        if opens:
            out.append(c)
        elif not out:
            raise ValueError("speech cannot open on a closed consonant")
        else:
            out[-1] += c
    return tuple(Syllable(s) for s in out)


def weight(s: Tuple[Syllable, ...]) -> int:
    return sum(x.weight for x in s)
