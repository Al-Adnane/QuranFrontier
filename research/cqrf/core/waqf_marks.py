"""علامات الوقف — the pause marks of the printed muṣḥaf, classified from printed sources.

The waqf layer has two sourced taxonomies, and they are kept apart. One is the tiers of a
monograph, al-Sarrāj's *Manāzil al-Qurʾān fī al-Wuqūf*, read in full: 6,315 pauses at
3,739 verses (`core/waqf_tiers.py`). The other
is in the text itself:
the six pause marks of the modern printed muṣḥaf (the Madinah muṣḥaf of the King Fahd
Complex and the Egyptian editions before it), carried in the Uthmānic text as Unicode
U+06D6–U+06DB. They are an editorial system of a recognised authority. They are not
al-Dānī's tiers, and they are reported under their own names.

**Meaning of each mark, from printed works (turath.io), not from memory or a model:**

    م   الوقف اللازم              — stop: continuing would suggest an unintended meaning
    لا  الوقف الممنوع             — do not stop
    ج   الوقف الجائز جوازاً مستوي الطرفين
    صلى الوقف الجائز مع كون الوصل أولى
    قلى الوقف الجائز مع كون الوقف أولى
    ∴   تعانق الوقف              — stop at one of the two marked places, not both

    sources: إبراهيم الجرمي، معجم علوم القرآن ١/١٩٤ (who attributes the system to
    Muḥammad b. ʿAlī b. Khalaf al-Ḥusaynī); ف. عبد الرحيم، معجم المصطلحات القرآنية ١/١٤;
    فهد الرومي، دراسات في علوم القرآن ١/٣٨٠.

ansari.chat was asked the same question twice (data/ansari_waqf_marks.json) and both times
glossed م as "continuation is preferable", which is the meaning of صلى and contradicts the
printed sources. The printed sources are followed.

U+06DC (small high sīn) is not a pause mark and is not counted here.
"""
from __future__ import annotations

import gzip
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

_ROOT = Path(__file__).resolve().parents[3]
VERSES = _ROOT / "data" / "corpus" / "verses_raw.json.gz"

MARKS: Dict[str, Dict[str, str]] = {
    "ۘ": {"id": "lazim", "sign": "م", "ar": "الوقف اللازم", "en": "obligatory stop"},
    "ۙ": {"id": "mamnu", "sign": "لا", "ar": "الوقف الممنوع", "en": "stopping not allowed"},
    "ۚ": {"id": "jaiz", "sign": "ج", "ar": "الوقف الجائز جوازاً مستوي الطرفين",
               "en": "stopping and continuing equally allowed"},
    "ۖ": {"id": "wasl_awla", "sign": "صلى", "ar": "الوقف الجائز مع كون الوصل أولى",
               "en": "allowed, continuing preferred"},
    "ۗ": {"id": "waqf_awla", "sign": "قلى", "ar": "الوقف الجائز مع كون الوقف أولى",
               "en": "allowed, stopping preferred"},
    "ۛ": {"id": "muanaqa", "sign": "∴", "ar": "تعانق الوقف",
               "en": "paired: stop at one of the two places, not both"},
}

SOURCES = [
    {"work": "معجم علوم القرآن", "author": "إبراهيم محمد الجرمي", "turathBook": 38068,
     "volume": 1, "page": 194},
    {"work": "معجم المصطلحات القرآنية", "author": "ف. عبد الرحيم", "turathBook": 2915,
     "volume": 1, "page": 14},
    {"work": "دراسات في علوم القرآن", "author": "فهد الرومي", "turathBook": 12011,
     "volume": 1, "page": 380},
]
SYSTEM = "علامات الوقف في المصحف المطبوع (مصحف المدينة النبوية)"


@lru_cache(maxsize=1)
def _texts() -> Dict[str, str]:
    with gzip.open(VERSES, "rt", encoding="utf-8") as f:
        return {v["verse_key"]: v["text_ar"] for v in json.load(f)}


def marks(surah: int, ayah: int) -> List[Dict[str, Any]]:
    """Every pause mark in a verse, with the word it follows."""
    text = _texts().get(f"{surah}:{ayah}", "")
    out: List[Dict[str, Any]] = []
    words_before = 0
    last_word = ""
    for t in text.split():
        letters = re.sub(r"[ۖ-ۭ]", "", t).strip()
        if letters:  # a word (a mark may stand alone as its own token, or sit on a word)
            words_before += 1
            last_word = letters
        for c in (ch for ch in t if ch in MARKS):
            out.append({"afterWord": last_word, "wordIndex": words_before,
                        **{k: MARKS[c][k] for k in ("id", "sign", "ar", "en")}})
    return out


def coverage() -> Dict[str, Any]:
    c: Counter = Counter()
    verses = 0
    for key in _texts():
        s, a = map(int, key.split(":"))
        ms = marks(s, a)
        verses += bool(ms)
        c.update(m["id"] for m in ms)
    return {"system": SYSTEM, "marks": sum(c.values()), "versesWithAMark": verses,
            "byCategory": dict(c), "sources": SOURCES,
            "note": ("the printed muṣḥaf's six-mark system; the monograph's tiers are a "
                     "separate taxonomy (core/waqf_tiers.py)")}
