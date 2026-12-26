"""One verse to read: its text, its meaning, why it was revealed, what the scholars say.

    python3 -m research.cqrf.tools.cqrf_cli read 2:255
    python3 -m research.cqrf.tools.cqrf_cli read 2:255 --scholar tabari     # one work, in full

Commentary comes from the two complete local stores, never from the record's
`classicalTafsir` list: for surahs 29-114 that list names Ibn Kathīr with no text behind it.
A scholar often explains several verses in one passage, and the stores repeat that passage
under each of them, so every entry says which verses it covers. Nothing is summarised: a
long passage is cut, marked as cut, and its full length given.
"""
from __future__ import annotations

import json
import re
import sqlite3
from functools import lru_cache
from typing import Any, Dict, List, Optional

from . import tafsir_app, tafsir_direct
from .links import hadith_block
from .verse_inputs import for_verse

# key -> (name, work, where the text is, key there); plain meaning first, then by date
WORKS = {
    "muyassar": ("King Fahd Complex", "al-Tafsīr al-Muyassar", "db", "muyassar"),
    "saadi": ("al-Saʿdī (d. 1376)", "Taysīr al-Karīm al-Raḥmān", "db", "saadi"),
    "tabari": ("al-Ṭabarī (d. 310)", "Jāmiʿ al-Bayān", "db", "tabari"),
    "baghawi": ("al-Baghawī (d. 516)", "Maʿālim al-Tanzīl", "db", "baghawi"),
    "zamakhshari": ("al-Zamakhsharī (d. 538)", "al-Kashshāf", "app", "kashaf"),
    "razi": ("al-Rāzī (d. 606)", "Mafātīḥ al-Ghayb", "app", "alrazi"),
    "qurtubi": ("al-Qurṭubī (d. 671)", "al-Jāmiʿ li-Aḥkām al-Qurʾān", "app", "qurtubi"),
    "baydawi": ("al-Bayḍāwī (d. 685)", "Anwār al-Tanzīl", "app", "albaydawee"),
    "ibn_kathir": ("Ibn Kathīr (d. 774)", "Tafsīr al-Qurʾān al-ʿAẓīm", "db", "ibn_kathir"),
    "biqai": ("al-Biqāʿī (d. 885)", "Naẓm al-Durar", "app", "nathm-aldurar"),
    "alusi": ("al-Ālūsī (d. 1270)", "Rūḥ al-Maʿānī", "app", "alaloosi"),
    "ibn_ashur": ("Ibn ʿĀshūr (d. 1393)", "al-Taḥrīr wa-l-Tanwīr", "app", "ibn-aashoor"),
}
IN_FULL = ("muyassar", "saadi")
CUT = 700


@lru_cache(maxsize=64)
def _texts(work: str, surah: int) -> Dict[int, str]:
    """ayah -> the work's text, for one surah. Empty when the store is not on this machine."""
    _, _, where, key = WORKS[work]
    if where == "app":
        p = tafsir_app.store_path(key, surah)
        if not p.is_file():
            return {}
        spans = json.loads(p.read_text(encoding="utf-8")).get("spans") or {}
        return {int(k.split(":")[1]): v["text"].strip() for k, v in spans.items() if v.get("text")}
    if not tafsir_direct.DB.is_file():
        return {}
    con = sqlite3.connect(f"file:{tafsir_direct.DB}?mode=ro", uri=True)
    try:
        rows = con.execute(f"SELECT aya, tafsir FROM {tafsir_direct.LOCAL_WORKS[key]['table']} "
                           "WHERE sura=?", (surah,)).fetchall()
    finally:
        con.close()
    return {int(a): t for a, raw in rows if (t := tafsir_direct._clean(raw))}


def _covers(texts: Dict[int, str], surah: int, ayah: int) -> str:
    lo = hi = ayah
    while texts.get(lo - 1) == texts[ayah]:
        lo -= 1
    while texts.get(hi + 1) == texts[ayah]:
        hi += 1
    return f"{surah}:{lo}" if lo == hi else f"{surah}:{lo}-{hi}"


def commentaries(verse_key: str, *, full: bool = False,
                 only: Optional[str] = None) -> List[Dict[str, Any]]:
    """Every work that has a passage for this verse, with the verses that passage covers."""
    surah, ayah = map(int, verse_key.split(":"))
    out = []
    for work, (scholar, title, where, key) in WORKS.items():
        if only and work != only:
            continue
        texts = _texts(work, surah)
        if ayah not in texts:
            continue
        t = texts[ayah]
        cut = not (full or only or work in IN_FULL) and len(t) > CUT
        out.append({"key": work, "scholar": scholar, "work": title,
                    "covers": _covers(texts, surah, ayah), "chars": len(t), "cut": cut,
                    "text": t[:CUT].rsplit(None, 1)[0] + " …" if cut else t,
                    "source": f"https://tafsir.app/{key}/{surah}/{ayah}" if where == "app"
                              else "Tafsir Center database (CC BY 4.0)"})
    return out


@lru_cache(maxsize=1)
def _translations() -> Dict[str, str]:
    from research.math.quran._morphology import DATA_CORPUS, load_json
    return {v["verse_key"]: v["text_en"] for v in load_json(DATA_CORPUS / "verses_raw.json")}


def translation(verse_key: str) -> str:
    """Sahih International without its footnote marks (they are tags in the source)."""
    t = re.sub(r"<sup[^>]*>.*?</sup>", "", _translations()[verse_key])
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip()


def quran_block(verse_key: str, *, full: bool = False,
                only: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """The verse itself, for reading. None when there is no such verse."""
    v = for_verse(verse_key)
    if v is None:
        return None
    l1, l2 = v["record"]["level1_textualFoundation"], v["record"]["level2_classicalScholarship"]
    return {
        "text": l1["textUthmani"],
        "translation": translation(verse_key),
        "revealed": l1.get("revelationType"),
        "occasion": [{"work": c["sourceWork"], "text": c.get("text"), "url": c.get("citationUrl")}
                     for c in l2.get("asbabCitations") or []],
        "commentaries": commentaries(verse_key, full=full, only=only),
    }


def render(verse_key: str, *, full: bool = False, only: Optional[str] = None) -> Optional[str]:
    q = quran_block(verse_key, full=full, only=only)
    if q is None:
        return None
    o = [verse_key, "", q["text"], "", q["translation"], f"({q['revealed']}; Sahih International)"]
    if not only:
        o += ["", "WHY IT WAS REVEALED"]
        if q["occasion"]:
            for c in q["occasion"]:
                o += [f"{c['work']}", c["text"] or c["url"] or ""]
        elif int(verse_key.split(":")[0]) > 28:
            o.append("Not checked: the stored source covers surahs 1-28 only.")
        else:
            o.append("Nothing in the stored source, al-Wāḥidī.")
    o += ["", "WHAT THE SCHOLARS SAY"]
    for c in q["commentaries"]:
        o += ["", f"{c['scholar']}, {c['work']} — on {c['covers']}",
              c["text"].replace("¬", "[حاشية: ").replace("¥", "]")]  # the edition's footnotes
        if c["cut"]:
            o.append(f"[cut: {c['chars']:,} characters in all; read them with --scholar {c['key']}]")
        o.append(f"[{c['source']}]")
    if not q["commentaries"]:
        o.append("No passage found in the local stores.")
    if not only:
        h = hadith_block(verse_key)
        o += ["", "HADITHS THAT QUOTE IT (al-Bukhārī and Muslim)"]
        for x in h.get("hadiths") or []:
            o.append(f"{x['collection']} {x['number']}: {x['passage'].strip()}")
        for x in h.get("sharedPassages") or []:
            o.append(f"{x['collection']} {x['number']}: {x['passage'].strip()} "
                     f"[words also found in {len(x['sharedBy']) - 1} other verses]")
        if not (h.get("hadiths") or h.get("sharedPassages")):
            o.append("None found. This does not mean that no hadith speaks of it.")
    return "\n".join(o)
