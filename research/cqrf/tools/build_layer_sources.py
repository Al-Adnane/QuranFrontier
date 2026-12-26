"""Build data/layer_sources.json: per verse, which named source addresses a layer's subject.

A cell filled from here says that the source speaks of that subject at that verse. It is not a
classification of the verse and not a translation of it. No source text is stored, only locators.

    python3.14 -m research.cqrf.tools.build_layer_sources --cache DIR
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import sqlite3
import time
import urllib.request
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "layer_sources.json"
APP = ROOT.parent / "data" / "tafsir_app"
DB = Path.home() / ".cache/tafsir-mcp/quran.db"
ITQAN = "https://files.turath.io/books-v3/11728.json"
SPA = ["https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main/tafsir/{}/{}.json",
       "https://raw.githubusercontent.com/spa5k/tafsir_api/main/tafsir/{}/{}.json"]
ISHARI = {"en-tafsir-al-tustari": "Tafsīr al-Tustarī (English)",
          "en-al-qushairi-tafsir": "al-Qushayrī, Laṭāʾif al-Ishārāt (English)"}
ADABI = {"tafsir-fe-zalul-quran-syed-qatab": "Sayyid Quṭb, Fī Ẓilāl al-Qurʾān (Urdu translation)"}

_MARKS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_NOTES = re.compile(r"¬.*?¥|\[\[.*?\]\]", re.S)


def skel(s: str) -> List[str]:
    """Consonantal skeleton, so standard and Uthmānic spellings meet."""
    s = _MARKS.sub("", s).replace("ٱ", "ا")
    s = re.sub("[أإآ]", "ا", s).replace("ة", "ه")
    return [w for w in (re.sub("[اويىءئؤ]", "", w) for w in re.findall("[\u0621-\u064a]+", s)) if w]


def plain(s: str) -> str:
    return " ".join(_NOTES.sub(" ", _MARKS.sub("", s)).split())


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "cqrf research index"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def verses() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for f in (ROOT / "data").glob("surah_*_cqrf.json"):
        for r in json.loads(f.read_text(encoding="utf-8"))["records"]:
            out[r["verseKey"]] = r["level1_textualFoundation"]["textUthmani"]
    if len(out) != 6236:
        raise SystemExit(f"expected 6236 verses, found {len(out)}")
    return out


# ---- al-Suyūṭī, al-Itqān: a verse counts when the chapter quotes it and the quotation
# ---- is at least three words long and occurs in exactly one verse.

#: layer -> words identifying the chapter headings
CHAPTERS = {
    "Kayfiyyat al-Waḥy": ["كيفية إنزاله"],
    "Awāʾil wa Awākhir al-Nuzūl": ["أول ما نزل", "آخر ما نزل"],
    "Ḥaḍarī wa Safarī / Laylī wa Nahārī": ["الحضري والسفري", "النهاري والليلي"],
    "Tārīkh al-Jamʿ wa al-Tadwīn": ["جمعه وترتيبه"],
    "Muʿarrab / Dakhīl": ["بغير لغة العرب"],
    "Aqsām al-Qurʾān": ["أقسام القرآن"],
    "Dafʿ Īhām al-Ikhtilāf": ["موهم الاختلاف"],
    "Muḥkam / Mutashābih": ["المحكم والمتشابه"],
    "Muṭlaq / Muqayyad": ["مطلقه ومقيده"],
}
#: a chapter section about another subject, where reading stops
STOP = {"كيفية إنزاله": "الثالثه: في الأحرف السبعه"}
#: an oath the verse itself carries, on the bare text
_OATH = re.compile(r"(?<!\S)[وف]?ل?(?:اقسم|أقسم|يقسم|تقسموا|أقسموا|أقسمتم|تالله|عمرك|وربك|وربي|فوربك|فورب)")


def itqan(cache: Path, V: Dict[str, str]) -> Dict[str, Dict[str, str]]:
    f = cache / "itqan.json"
    if not f.is_file():
        f.write_bytes(get(ITQAN))
    book = json.loads(f.read_text(encoding="utf-8"))
    heads = next(v for v in book["٘"].values()
                 if isinstance(v, list) and v and isinstance(v[0], dict))
    pages = book["pages"]
    tops = [h for h in heads if h["title"].startswith("النوع")]
    SK = {k: " " + " ".join(skel(t)) + " " for k, t in V.items()}

    def place(q: str):
        w = skel(q)
        if len(w) < 3 or sum(map(len, w)) < 8:
            return None
        n = " " + " ".join(w) + " "
        hit = [k for k, t in SK.items() if n in t]
        return hit[0] if len(hit) == 1 else None

    out: Dict[str, Dict[str, str]] = {}
    for layer, words in CHAPTERS.items():
        for word in words:
            i = next(i for i, h in enumerate(tops) if word in h["title"])
            end = tops[i + 1]["page"] if i + 1 < len(tops) else len(pages)
            nawʿ = tops[i]["title"].split(":")[0]
            for p in pages[tops[i]["page"] - 1:end - 1]:
                text = re.split(r"\n_{5,}", p["text"])[0]          # drop the editor's notes
                cut = _MARKS.sub("", text).replace("ة", "ه").find(STOP.get(word, "\0"))
                if cut >= 0:
                    text = _MARKS.sub("", text).replace("ة", "ه")[:cut]
                for m in re.finditer("﴿([^﴾]+)﴾", text):
                    k = place(m.group(1))
                    if k:
                        out.setdefault(layer, {}).setdefault(
                            k, f"al-Suyūṭī, al-Itqān · {nawʿ} «{word}» · {p['vol']}/{p['page']} quotes the verse")
                if cut >= 0:
                    break
    return out


# ---- commentaries: a verse counts when the passage says it in the subject's own words

def _app(slug: str) -> Dict[str, tuple]:
    out = {}
    for f in (APP / slug).glob("*.json"):
        for v, s in json.loads(f.read_text(encoding="utf-8"))["spans"].items():
            out[v] = (plain(s.get("text") or ""), s.get("locator") or f"{slug} {v}")
    return out


def _db(table: str, V: Dict[str, str]) -> Dict[str, tuple]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    return {f"{s}:{a}": (plain(re.sub(r"<[^>]+>", " ", t or "")), f"{s}:{a}")
            for s, a, t in con.execute(f"select sura, aya, tafsir from {table}")}


def near(verse: str, window: str) -> bool:
    """Two neighbouring words of the verse, or one long word, stand beside the term."""
    w, around = skel(verse), " " + " ".join(skel(window)) + " "
    return (any(f" {a} {b} " in around for a, b in zip(w, w[1:]))
            or any(len(x) >= 4 and f" {x} " in around for x in w))


def terms(V: Dict[str, str]) -> Dict[str, Dict[str, str]]:
    kathir = _db("tafsir_katheer", V)
    kashaf, qurtubi, razi = _app("kashaf"), _app("qurtubi"), _app("alrazi")
    bare = {k: _MARKS.sub("", t).replace("ٱ", "ا") for k, t in V.items()}
    rules = {
        "Isrāʾīliyyāt Analysis": (
            [("Ibn Kathīr", kathir)],
            r"من الإسرائيليات|الأخبار الإسرائيلية|من أخبار بني إسرائيل|من أخبار أهل الكتاب|الإسرائيليات التي", None),
        "Shawādhdh al-Qirāʾāt": (
            [("al-Kashshāf", kashaf), ("al-Qurṭubī", qurtubi)],
            r"قراءة شاذة|في الشواذ|مصحف ابن مسعود|مصحف عبد الله",
            lambda k, t, m: near(V[k], t[max(0, m.start() - 160):m.end() + 160])),
        "Aqsām al-Qurʾān": (
            [("al-Kashshāf", kashaf)], r"واو القسم|للقسم|أقسم (?:الله|سبحانه|تعالى)",
            lambda k, t, m: bool(_OATH.search(bare[k]) or
                                 (bare[k].startswith("و") and int(k.split(":")[1]) <= 7))),
        "Dafʿ Īhām al-Ikhtilāf": (
            [("al-Rāzī", razi), ("al-Qurṭubī", qurtubi)],
            r"(?:كيف الجمع بين|لا منافاة بين|لا تعارض بين|لا تناقض بين)(?=.{0,40}?(?:الآيتين|الآيات|هذه الآية|قوله تعالى|قوله ?:? ?[﴿{]))", None),
        "Muḥkam / Mutashābih": (
            [("al-Rāzī", razi)], r"(?<!لا )من المتشابهات|(?<!لا )من جملة المتشابهات",
            lambda k, t, m: near(V[k], t[max(0, m.start() - 220):m.end() + 60])),
        "Muṭlaq / Muqayyad": (
            [("al-Qurṭubī", qurtubi)], r"المطلق على المقيد|حمل المطلق", None),
    }
    out: Dict[str, Dict[str, str]] = {}
    for layer, (works, pattern, keep) in rules.items():
        rx = re.compile(pattern)
        for who, texts in works:
            reach: Dict[str, int] = {}
            for t, loc in texts.values():
                reach[t] = reach.get(t, 0) + 1
            for k, (t, loc) in texts.items():
                if k not in V or k in out.get(layer, {}):
                    continue
                for m in rx.finditer(t):
                    if keep is None or keep(k, t, m):
                        n = reach[t]
                        out.setdefault(layer, {})[k] = (
                            f"{who} {loc} · «{m.group(0)}»" + (f" · passage over {n} verses" if n > 1 else ""))
                        break
    return out


# ---- whole works that belong to a discipline: text at the verse is the evidence

def whole(cache: Path, V: Dict[str, str]) -> Dict[str, Dict[str, str]]:
    out: Dict[str, Dict[str, str]] = {}
    for layer, works in (("Tafsīr Ishārī", ISHARI), ("Tafsīr Adabī Ijtimāʿī", ADABI)):
        for slug, title in works.items():
            f = cache / f"{slug}.json"
            if not f.is_file():
                def one(s):
                    for base in SPA:
                        for wait in (0, 2):
                            time.sleep(wait)
                            try:
                                return s, json.loads(get(base.format(slug, s)))
                            except Exception as exc:          # noqa: BLE001 - reported below
                                last = exc
                    raise SystemExit(f"{slug} {s}: {last}")
                got = {}
                for s, d in cf.ThreadPoolExecutor(4).map(one, range(1, 115)):
                    for r in (d.get("ayahs") if isinstance(d, dict) else d):
                        if (r.get("text") or "").strip():
                            got[f"{r.get('surah', s)}:{r['ayah']}"] = len(r["text"].strip())
                f.write_text(json.dumps(got), encoding="utf-8")
            for k in json.loads(f.read_text(encoding="utf-8")):
                if k in V:
                    out.setdefault(layer, {}).setdefault(k, f"{title} · spa5k {slug} {k}")
    return out


def build(cache: Path) -> Dict[str, Dict[str, str]]:
    cache.mkdir(parents=True, exist_ok=True)
    V = verses()
    out: Dict[str, Dict[str, str]] = {}
    for part in (itqan(cache, V), terms(V), whole(cache, V)):
        for layer, hits in part.items():
            for k, why in hits.items():
                out.setdefault(layer, {}).setdefault(k, why)
    return {layer: dict(sorted(h.items(), key=lambda kv: tuple(map(int, kv[0].split(":")))))
            for layer, h in sorted(out.items())}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cache", type=Path, default=Path.home() / ".cache/cqrf-layers")
    out = build(ap.parse_args().cache)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    for layer, h in out.items():
        print(f"{len(h):5d}  {layer}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
