"""Fill the layers that are COMPUTABLE from data we already hold.

Two of the eleven disciplines leaving holes in every verse can be derived now, without
fetching anything:

  Aqsām al-Qurʾān — oath openings. A verse that opens with a wāw/tāʾ/bāʾ of oath followed
      by a divine name, or with the emphatic lā ("no, by…"), is an oath verse. Detecting it
      is a *syntactic fact about the verse's first words*, not an interpretation, and the
      particle inventory is classical.

  Tafsīr Mawḍūʿī — thematic grouping. We already hold a `theme` per verse. Thematic
      exegesis groups verses by theme ACROSS the mushaf; that grouping is computable
      exactly, and is reported as the theme class with its size and its surah spread.

Everything else in the hole list needs a source we do not hold (a wujūh lexicon, a naskh
work, a mathal index, a qiṣaṣ index). Those are *fetchable* but not derivable, and are
reported as unfetched.

**What is deliberately not filled.** Kayfiyyat al-Waḥy, L9 and L10 describe revelation
events or reader-states. They are not properties of a verse, and there is no computation
that produces them. `compute_available` returns them as `not_computable` with the reason.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

# A qasam opens with a letter of oath (و، ت، ب) attached to an OATH-OBJECT, or with the
# emphatic lā of "no, by…". The oath-objects are a CLOSED, classical list — this is the
# point. A `startswith("وال")` rule would match every `و + definite article` verse (most of
# the Qur'an); a first version did exactly that and flagged 2:4 (وَٱلَّذِينَ, "and those
# who") as an oath.
OATH_LETTERS = ("و", "ت", "ب")
# The oath-objects, written in their NORMALISED Σ₂₈ form, because the comparison is made
# after ν. `وَٱلَّيْلِ` normalises to `واليل` (the shadda-doubled lām collapses under ν), so
# listing the classical spelling "الليل" silently failed — that was a real miss on 92:1.
# Oath-objects, GENERATED from the classical spellings through this project's own ν:
#   nu("وَٱلصَّـٰٓفَّـٰتِ") = والصفت   (the dagger alif is stripped, so "الصافات" never matches)
# Listing the classical orthography silently failed on 37:1, 51:1, 77:1, 79:1 and 100:1;
# the list below is the ν-image, produced by _oath_objects() below and asserted by a test.
_CLASSICAL_OATH_OBJECTS = (
    "الله", "الرحمن", "رب", "ربك", "ربهم", "ربى",
    "الشمس", "الضحى", "الليل", "النهار", "الفجر", "العصر", "التين", "الطور",
    "الذاريات", "المرسلات", "النازعات", "الصافات", "النجم", "القمر",
    "الخنس", "الكنس", "الغرق", "الشرق", "الغروب", "الشفع", "الوتر",
    "العاديات", "القارعة", "التكاثر", "الهمزة", "الفلق", "الناس", "الفيل",
    "الكوثر", "الكافرون", "النصر", "المسد", "السماء", "البروج", "الطارق",
    "الغاشية", "الأعلى", "القلم", "الحاقة", "المعارج", "الواقعة", "الإنسان",
    "القيمة", "البلد", "البقرة", "الصافات",
)


def _oath_objects():
    """The ν-image of the classical oath-objects. Generated, never hand-written."""
    from .model import nu
    return tuple(nu(o) for o in _CLASSICAL_OATH_OBJECTS)


OATH_OBJECTS = _oath_objects()


def is_oath_verse(text: str) -> Dict[str, Any]:
    """Is this verse an oath (qasam) opening?

    Reads the FIRST token after normalisation. An oath verse begins with a letter of oath
    attached to a divine name, or with emphatic lā.
    """
    from .model import nu
    letters = nu(text)
    words = [w for w in text.split() if nu(w)]
    if not words:
        return {"isOath": False, "reason": "no words"}
    first = words[0]
    fn = nu(first)
    if not fn:
        return {"isOath": False, "reason": "no letters in first token"}
    # emphatic lā of oath: the verse begins لَا أُقْسِمُ / لا أقسم
    if fn.startswith("لاا") or (fn.startswith("لا") and any(
            nu(words[1]).startswith("اقسم") for w in words[1:2])):
        return {"isOath": True, "kind": "la_oath", "marker": first}
    if fn[0] in OATH_LETTERS and len(fn) > 1:
        rest = fn[1:]

        for obj in OATH_OBJECTS:
            if rest.startswith(nu(obj)):
                return {"isOath": True, "kind": "oath_object", "marker": first,
                        "swearsBy": obj}
    return {"isOath": False, "reason": "first token is not an oath marker"}


def theme_class(verse_key: str, theme: Optional[str],
                theme_index: Optional[Dict[str, Dict[str, Any]]] = None) -> Dict[str, Any]:
    """The verse's place in thematic exegesis (tafsīr mawḍūʿī).

    Grouping verses by theme ACROSS the mushaf is computable exactly. Reported with the
    class size and its surah spread, so a reader can see whether a "theme" is a real
    cross-corpus grouping or a single-verse label.
    """
    if not theme:
        return {"defined": False, "reason": "no theme recorded"}
    info = (theme_index or {}).get(theme) or {}
    return {
        "defined": True,
        "theme": theme,
        "versesInClass": info.get("verses"),
        "surahsInClass": info.get("surahs"),
        "crossCorpus": (info.get("surahs") or 0) > 1,
        "note": ("a theme spanning one surah is a local label; one spanning many is a "
                 "mawḍūʿī grouping"),
    }


NOT_COMPUTABLE = {
    "Kayfiyyat al-Waḥy": "a revelation event, evidenced by ḥadīth — not a verse property",
    "Khuṣūṣiyyat al-Khiṭāb": "a state of the reader",
    "Tathābbul al-Qalb": "a state of the reader",
    "Tafakkur fī al-Ālāʾ": "a state of the reader",
    "Tazkiyat al-Nafs": "a transformation of the reader",
    "Takhalluq bi-l-Qurʾān": "a lived ethics, not a data field",
    "Ḥifẓ wa Taʿlīm": "a human practice and its chains",
    "Iqāmat al-Qisṭ": "enacted justice, outside the text",
    "Sanad wa Ijāzah": "an authority relation between people",
    "Maqāṣid al-Qurʾān": "a juristic-teleological judgement",
    "Al-Samʿiyyāt / al-Ghayb": "creedal realities; only Ω categories",
    "Wujūh al-Iʿjāz": "blocked by design (miracle scoring)",
    "Al-Kawniyyāt wa al-Āfāq": "reading cosmic content out of the text is iʿjāz",
}


def compute_available(text: str, verse_key: str, *,
                      theme: Optional[str] = None,
                      theme_index: Optional[Dict[str, Dict[str, Any]]] = None,
                      words: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """The layers that CAN be computed for any verse, with a value or a stated reason."""
    from . import morph_parikh as mp

    out: Dict[str, Any] = {}
    out["Aqsām al-Qurʾān"] = is_oath_verse(text)
    out["Tafsīr Mawḍūʿī"] = theme_class(verse_key, theme, theme_index)
    out["Ishtiqāq wa Ṣarf"] = (mp.root_profile(words) if words
                               else {"defined": False, "reason": "no morphology"})
    for name, why in NOT_COMPUTABLE.items():
        out[name] = {"defined": False, "notComputable": True, "reason": why}
    return out


def theme_index_from(asbab_entries: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """theme -> {verses, surahs}, built from the asbab corpus's theme field."""
    idx: Dict[str, Dict[str, Any]] = {}
    for vk, e in (asbab_entries or {}).items():
        th = (e or {}).get("theme")
        if not th:
            continue
        slot = idx.setdefault(th, {"verses": 0, "surahs": set()})
        slot["verses"] += 1
        slot["surahs"].add(vk.split(":")[0])
    for th, slot in idx.items():
        slot["surahs"] = len(slot["surahs"])
    return idx
