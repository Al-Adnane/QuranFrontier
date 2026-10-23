"""dev.surahapp.com — the Quran sciences at word and verse level, no key required.

Source: Surah app's public API (OpenAPI 3.0, embedded at /api/docs/swagger-ui-init.js).
Measured 2026-10-22, unauthenticated, JSON:

    GET /api/v1/projects                     20 projects
    GET /api/v1/sura/{slug}/{sura}           surah-level works
    GET /api/v1/aya/{slug}/{sura}/{aya}      ayah-level works
    GET /api/v1/word/{slug}/{sura}/{aya}/{w} word-level works

Why it matters to this model: it carries works the repo did not have as text —

    adad_ayat-sowar      al-Dānī, al-Bayān fī ʿAdd Āy al-Qurʾān   (the fawāṣil gap)
    adad_ayat-sowar_fn   al-Jaʿbarī, Ḥasan al-Madad fī ʿIlm al-ʿAdad
    ayat-nozool          Ṣaḥīḥ Asbāb al-Nuzūl (hadith-criticism study)
    tafsir-mokhtasar     al-Mukhtaṣar fī al-Tafsīr (7th ed.)
    eerab-word / eerab-aya   Nahj al-Qawīm iʿrāb, al-Ḥawshī word-level
    word-tasreef         taṣrīf of every word
    tajweed-aya          tajwīd stated per verse

**Locators.** surah- and ayah-level entries return text plus the surah/ayah number; they do
NOT carry printed volume/page. So they are cited as `{project slug} s.a` — e.g.
`adad_ayat-sowar 2` — never as a page. A missing entry is reported as absent: aya-level
project requests for a surah-level slug return HTTP 500 "Failed to fetch Aya data", which is
the API saying "wrong granularity", not "the source is missing".

al-Dānī's per-surah entry is the one that closes the longest-standing gap: it gives the
dispute itself ("وهي: مئتا آيةٍ وثمانون وخَمْسُ آياتٍ، في المَدَنِيَّيْنِ والمكي والشامي،
وسِتٌّ في الكوفي، وسبعٌ في البصري") and then enumerates every verse the schools count
differently, item by item.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

BASE = "https://dev.surahapp.com/api/v1"
ALLOWED_HOST = "dev.surahapp.com"

# project slug -> (title, granularity, what it contributes to CQRF)
PROJECTS: Dict[str, Dict[str, str]] = {
    "tafsir-katheer": {"title": "تفسير ابن كثير - ط دار ابن الجوزي", "level": "aya",
                       "contributes": "tafsir"},
    "tafsir-saadi": {"title": "تفسير السعدي", "level": "aya", "contributes": "tafsir"},
    "tafsir-mokhtasar": {"title": "المختصر في التفسير (ط7)", "level": "aya",
                         "contributes": "tafsir"},
    "adad_ayat-sowar": {"title": "البيان في عد آي القرآن - الداني", "level": "sura",
                        "contributes": "fawasil"},
    "adad_ayat-sowar_fn": {"title": "حسن المدد في معرفة فن العدد - الجعبري", "level": "sura",
                           "contributes": "fawasil"},
    "eerab-word": {"title": "إعراب القرآن (على مستوى الكلمة)", "level": "word",
                   "contributes": "irab"},
    "eerab-aya": {"title": "النهج القويم في إعراب القرآن (الآية)", "level": "aya",
                  "contributes": "irab"},
    "eerab-word-aya": {"title": "إعراب سورة على مستوى الآية", "level": "aya",
                       "contributes": "irab"},
    "word-tasreef": {"title": "تصريف كلمات القرآن", "level": "word", "contributes": "sarf"},
    "word-qeraat": {"title": "بيان القراءات (على مستوى الكلمة)", "level": "word",
                    "contributes": "qiraat"},
    "tajweed-aya": {"title": "أحكام التجويد - أحمد الطويل", "level": "aya",
                    "contributes": "tajwid"},
    "ayat-nozool": {"title": "صحيح أسباب النزول - دراسة حديثية", "level": "aya",
                    "contributes": "asbab"},
    "amaaken-words": {"title": "الأماكن في القرآن الكريم", "level": "word",
                      "contributes": "places"},
    "maqased-sowar": {"title": "مقاصد السور من المختصر", "level": "sura",
                      "contributes": "maqasid"},
    "makiyu_madaniu_Falih": {"title": "المكي والمدني - الفالح", "level": "sura",
                             "contributes": "makki_madani"},
    "nozool-sowar": {"title": "المكي والمدني - عبد الرزاق", "level": "sura",
                     "contributes": "makki_madani"},
    "asmaa-sowar": {"title": "أسماء سور القرآن وفضائلها", "level": "sura",
                    "contributes": "surah_names"},
    "fadael-sowar": {"title": "فضائل السور - دراسة ونقد", "level": "sura",
                     "contributes": "fadael"},
}


class SuraAppError(RuntimeError):
    pass


def _validate(url: str) -> None:
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise SuraAppError(f"refusing non-allowlisted URL: {url}")


def _get(path: str, timeout: float = 40.0) -> Dict[str, Any]:
    url = f"{BASE}/{path}"
    _validate(url)
    req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0",
                                               "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:200]
        raise SuraAppError(f"HTTP {exc.code}: {body}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise SuraAppError(f"transport: {exc}") from exc


def projects() -> List[Dict[str, Any]]:
    d = _get("projects")
    items = d if isinstance(d, list) else (d.get("data") or [])
    for x in items:
        slug = x.get("slug")
        if slug in PROJECTS:
            x["contributes"] = PROJECTS[slug]["contributes"]
    return items


def surah_entry(slug: str, surah: int) -> Dict[str, Any]:
    """A surah-level work's entry (e.g. al-Dānī's count for al-Baqarah)."""
    d = _get(f"sura/{urllib.parse.quote(slug)}/{int(surah)}")
    return {
        "project": slug, "level": "sura", "surah": surah,
        "title": (PROJECTS.get(slug) or {}).get("title"),
        "contributes": (PROJECTS.get(slug) or {}).get("contributes"),
        "locator": f"{slug} s.{surah}",
        "text": (d.get("content") or "").strip(),
        "status": "present" if d.get("content") else "absent",
    }


def ayah_entry(slug: str, surah: int, ayah: int) -> Dict[str, Any]:
    d = _get(f"aya/{urllib.parse.quote(slug)}/{int(surah)}/{int(ayah)}")
    return {
        "project": slug, "level": "aya", "surah": surah, "ayah": ayah,
        "title": (PROJECTS.get(slug) or {}).get("title"),
        "contributes": (PROJECTS.get(slug) or {}).get("contributes"),
        "locator": f"{slug} {surah}:{ayah}",
        "text": (d.get("content") or "").strip(),
        "status": "present" if d.get("content") else "absent",
    }


def word_entry(slug: str, surah: int, ayah: int, word: int) -> Dict[str, Any]:
    d = _get(f"word/{urllib.parse.quote(slug)}/{int(surah)}/{int(ayah)}/{int(word)}")
    return {
        "project": slug, "level": "word", "surah": surah, "ayah": ayah, "word": word,
        "title": (PROJECTS.get(slug) or {}).get("title"),
        "contributes": (PROJECTS.get(slug) or {}).get("contributes"),
        "locator": f"{slug} {surah}:{ayah}:{word}",
        "wordText": d.get("word"),
        "text": (d.get("content") or "").strip(),
        "status": "present" if d.get("content") else "absent",
    }


def for_verse(surah: int, ayah: int, *, words: int = 0) -> Dict[str, Any]:
    """Every project that speaks to this verse, at its own granularity."""
    out: Dict[str, Any] = {}
    for slug, spec in PROJECTS.items():
        try:
            if spec["level"] == "aya":
                out[slug] = ayah_entry(slug, surah, ayah)
            elif spec["level"] == "sura":
                out[slug] = surah_entry(slug, surah)
            elif spec["level"] == "word" and words:
                out[slug] = {"project": slug, "level": "word",
                             "entries": [word_entry(slug, surah, ayah, w)
                                         for w in range(1, words + 1)]}
        except SuraAppError as exc:
            out[slug] = {"project": slug, "status": "error", "error": str(exc)}
    return {
        "surah": surah, "ayah": ayah,
        "projects": out,
        "present": sorted(k for k, v in out.items()
                          if v.get("status") == "present"
                          or any(e.get("status") == "present" for e in (v.get("entries") or []))),
        "note": ("surah/ayah/word entries carry the reference, not a printed page. "
                 "An HTTP 500 on an aya request names the wrong granularity, not a gap."),
    }
