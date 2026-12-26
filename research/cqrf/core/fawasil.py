"""Fawāṣil and ʿadd al-āy: the counting schools, read from al-Dānī.

The layer was recorded absent because "no verified edition of *Fawāṣil al-Suwar*" was on
disk. One was, under another name: `surah_content.surahAyahCount0` in the Tafsir Center
store carries, for all 114 sūrahs, an edited text of al-Dānī's (d. 444) *al-Bayān fī ʿadd
āy al-Qurʾān*. The attribution is internal, not guessed: the text transmits through
"حدثني أبو الفتح شيخنا" (Fāris b. Aḥmad, al-Dānī's teacher), cites manuscript folios
("/ 86 ظ/"), and the parallel text in `surahAyahCount1` cites it as "البيان للداني".

For each sūrah this module reads, without correcting anything:

    statedTotals   the total per counting school, as the sentence states it
    disputed       each verse-end the schools disagree on, and which schools count it
    resembling     places that "resemble a fāṣila" but are agreed NOT to be counted

and then **checks the text against itself and against the corpus**:

    * the Kūfī total must equal the corpus's verse count (the corpus is Ḥafṣ, a Kūfī count);
    * each school's stated total must equal Kūfī + the disputes that school counts and the
      Kūfī does not, minus the reverse.

A sūrah whose stated totals and disputes do not reconcile is reported as such. Nothing is
reconciled away: when al-Dānī's sentence and his list disagree, that is a finding about the
edition or the parser, and it is returned with the record.

The per-verse fāṣila (final word and final letter) is computed from the Uthmānic text and
labelled `computed`; the counting data is labelled `al-Dānī, al-Bayān`.
"""
from __future__ import annotations

import hashlib
import re
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

#: The transmitted-sciences store. It may live outside the tree (a cached copy from
#: tafsircenter/tafsir-mcp-data on Hugging Face is one such copy), so the location is
#: overridable; the default is the path the repository expects.
from research.cqrf.core.store_paths import TAFSIR_DB as DB

SOURCE = {"author": "أبو عمرو الداني (ت 444هـ)", "work": "البيان في عد آي القرآن",
          "store": "quran_tafsircenter.db · surah_content.surahAyahCount0",
          "attribution": "internal: isnād through Abū al-Fatḥ Fāris b. Aḥmad; manuscript "
                         "folio marks; cited as 'البيان للداني' by the parallel text"}

#: The six classical counting schools. Ḥafṣ (the corpus) follows the Kūfī count.
SCHOOLS = ("madani1", "madani2", "makki", "kufi", "basri", "shami")
SCHOOL_AR = {"madani1": "المدني الأول", "madani2": "المدني الأخير", "makki": "المكي",
             "kufi": "الكوفي", "basri": "البصري", "shami": "الشامي"}

_DIAC = re.compile("[ً-ْٰـ]")
_NOTE = re.compile(r"¬[^¥]*¥")
_FOLIO = re.compile(r"/\s*\d+\s*[وظ]\s*/")


def _clean(t: str) -> str:
    t = _NOTE.sub("", t or "")
    t = _FOLIO.sub("", t)
    t = _DIAC.sub("", t)
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه")
    return re.sub(r"[ \t]+", " ", t)


# ── schools named in a phrase ──────────────────────────────────────────────────────────
def schools_in(phrase: str) -> List[str]:
    """Schools a phrase names, in canonical order. 'الباقون' is resolved by the caller."""
    p = phrase
    out = set()
    if re.search(r"مدني(ين|ان|يين|يان)", p):
        out |= {"madani1", "madani2"}
    if re.search(r"المدني ال(اول|اولى)", p):
        out.add("madani1")
    if re.search(r"المدني ال(اخير|اخر|ثاني)", p):
        out.add("madani2")
    if re.search(r"اب[يو] جعفر", p):  # Abū Jaʿfar transmits the first Madanī count
        out.add("madani1")
    if "حجازي" in p:
        out |= {"madani1", "madani2", "makki"}
    if "عراقي" in p:
        out |= {"kufi", "basri"}
    for k, w in (("makki", "مكي"), ("kufi", "كوفي"), ("basri", "بصري"),
                 ("shami", "شامي")):
        if w in p:
            out.add(k)
    return [s for s in SCHOOLS if s in out]


# ── Arabic number words, with the classical inheritance of the higher places ───────────
_UNITS = {"واحده": 1, "واحد": 1, "احدى": 1, "احد": 1, "اثنتان": 2, "اثنتا": 2, "اثنان": 2,
          "اثنا": 2, "اثنتين": 2, "ايتان": 2, "ايتين": 2, "ثلاث": 3, "ثلاثه": 3, "اربع": 4,
          "اربعه": 4, "خمس": 5, "خمسه": 5, "ست": 6, "سته": 6, "سبع": 7, "سبعه": 7,
          "ثمان": 8, "ثماني": 8, "ثمانيه": 8, "تسع": 9, "تسعه": 9}
_TENS = {"عشرون": 20, "عشرين": 20, "ثلاثون": 30, "ثلاثين": 30, "اربعون": 40, "اربعين": 40,
         "خمسون": 50, "خمسين": 50, "ستون": 60, "ستين": 60, "سبعون": 70, "سبعين": 70,
         "ثمانون": 80, "ثمانين": 80, "تسعون": 90, "تسعين": 90}
_HUNDREDS = {"مئه": 100, "مائه": 100, "مئتا": 200, "مئتان": 200, "مائتان": 200,
             "مائتا": 200, "مئتين": 200, "مائتين": 200}


def parse_number(words: str) -> Optional[Dict[str, int]]:
    """Places present in a number phrase: {'h':…, 't':…, 'u':…}. None if no number."""
    places: Dict[str, int] = {}
    for r in re.findall(r"[ء-ي]+", words):
        w = re.sub(r"^و", "", r)
        if w in _HUNDREDS:
            places["h"] = _HUNDREDS[w]
        elif w in _TENS:
            places["t"] = _TENS[w]
        elif w in ("عشر", "عشره"):
            # 11–19 occupy the units place: after 111, "وعشر" means 110, not 120
            places["u"] = places.get("u", 0) + 10
        elif w in _UNITS:
            places["u"] = _UNITS[w]
        elif w == "ايه" and "u" not in places and (r.startswith("و") or not places):
            places["u"] = 1  # "خمسون وآية" = 51, but "ستون آية" = 60
    return places or None


def _apply(base: Dict[str, int], new: Dict[str, int]) -> int:
    """al-Dānī's 'وست في الكوفي' after '285' means 286: lower places replace, higher inherit."""
    order = ["h", "t", "u"]
    lowest_given = max(order.index(k) for k in new)
    highest_given = min(order.index(k) for k in new)
    total = 0
    for i, k in enumerate(order):
        if k in new:
            total += new[k]
        elif i < highest_given:
            total += base.get(k, 0)
        # places below the lowest given are zero ("وثلاثون" after 129 → 130)
    return total


def parse_totals(head: str) -> Dict[str, Any]:
    """Per-school totals from the opening sentence."""
    first = head.strip().split("\n")[0]
    first = re.sub(r"^(وهي|هي)\s*:?\s*", "", first).rstrip(". ")
    first = first.split("ليس فيها")[0]
    first = first.replace("[", "").replace("]", "")
    clauses = [c.strip() for c in re.split(r"،|,", first) if c.strip()]
    totals: Dict[str, int] = {}
    base: Dict[str, int] = {}
    pending_number: Optional[Dict[str, int]] = None
    for c in clauses:
        m = re.match(r"(?P<num>.*?)(?:^|\s)(?:في|فى)\s+(?P<who>.+)$", c)
        if not m:  # "واربع بصري وشامي": no preposition, the schools follow the number
            m = re.match(r"(?P<num>.*?)\s+(?P<who>(?:ال)?(?:مدني|مكي|كوفي|بصري|شامي|حجازي|عراقي).*)$",
                         c)
        num_txt, who = (m.group("num"), m.group("who")) if m else (c, "")
        n = parse_number(num_txt) or pending_number
        if not n:
            continue
        value = _apply(base, n) if base else sum(n.values())
        if not base:
            base = {"h": n.get("h", 0), "t": n.get("t", 0), "u": n.get("u", 0)}
        if not who:
            pending_number = n
            totals.setdefault("_unassigned", value)
            continue
        if "جميع العدد" in who or "جميع" in who:
            for s in SCHOOLS:
                totals[s] = value
        elif re.search(r"الباقي|الباقو", who):
            for s in SCHOOLS:
                totals.setdefault(s, value)
        else:
            for s in schools_in(who):
                totals[s] = value
    totals.pop("_unassigned", None)
    if not totals and (n := parse_number(first)):
        for s in SCHOOLS:
            totals[s] = sum(n.values())
    return totals


# ── the disputed verse-ends ───────────────────────────────────────────────────────────
_ITEM = re.compile(r"^\s*\[?\s*(?P<nums>\d+(?:\s*[،,]\s*\d+)*)\s*\.\s*(?P<body>.+)$", re.M)
_REF = re.compile(r"\{(?P<q>[^}]+)\}[^\[{]{0,30}?\[(?P<a>\d+)")
_COUNT = re.compile(r"(?P<neg>لم )?يعد(?:ها|هما|هن)\s+(?P<who>[^،.]+?)\s*[،,]?\s*و\s*"
                    r"(?:لم )?(?:يعد|عد)(?:ها|هما|هن)\s+الباقو?ن")
_COUNT_POS = re.compile(r"(?P<neg>لم )?(?:يعد|عد)(?:ها|هما|هن)\s+(?P<who>[^،.\]\[]+?)"
                        r"\s*[،,]?\s*\[?\s*و\s*(?:لم\s+)?(?:يعد|عد)(?:ها|هما|هن)\s+الباقو?ن")


def parse_disputes(head: str) -> List[Dict[str, Any]]:
    section = head.split("مما يشبه")[0]
    # a single dispute is written inline: "اختلافها آية: {لم يلد} [3] عدها المكي …"
    # …and several can be: "اختلافها آيتان: {…} [36]، و {…} [43] لم يعدهما …"
    def _inline(m: "re.Match[str]") -> str:
        n = parse_number(m.group("n")) or {"u": 1}
        k = sum(n.values())
        return m.group(0).rstrip() + "\n" + "، ".join(str(i) for i in range(1, k + 1)) + ". "
    section = re.sub(r"اختلافها\s+(?P<n>[^:\n{]{1,30}):[ \t]*(?=\[?\{)", _inline, section)
    # a reference broken across a line: "{ثم اتبع سببا}\n[92]"
    section = re.sub(r"\}\s*\n\s*\[", "} [", section)
    out: List[Dict[str, Any]] = []
    for m in _ITEM.finditer(section):
        body = m.group("body")
        k = len(re.findall(r"\d+", m.group("nums")))
        cm = _COUNT_POS.search(body)
        if not cm:
            continue
        named = schools_in(cm.group("who"))
        if not named:
            continue
        counted = ([s for s in SCHOOLS if s not in named] if cm.group("neg")
                   else named)
        refs = [{"quote": r.group("q").strip(), "ayah": int(r.group("a"))}
                for r in _REF.finditer(body[:cm.start()] or body)]
        if not refs:  # {الم} with no bracketed number: the opening of the sūrah
            q = re.search(r"\{([^}]+)\}", body)
            refs = [{"quote": q.group(1).strip(), "ayah": None}] if q else []
        for r in refs[:k] if len(refs) >= k else refs:
            out.append({**r, "countedBy": counted,
                        "notCountedBy": [s for s in SCHOOLS if s not in counted]})
    return out


def parse_resembling(head: str) -> List[Dict[str, Any]]:
    if "مما يشبه" not in head:
        return []
    sec = head.split("مما يشبه", 1)[1]
    return [{"quote": r.group("q").strip(), "ayah": int(r.group("a"))}
            for r in _REF.finditer(sec)]


@lru_cache(maxsize=1)
def _rows(db: str = str(DB)) -> Dict[int, Tuple[str, int]]:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        counts = dict(con.execute("SELECT surahNo, ayahCount FROM surah_stats"))
        return {s: (t or "", counts[s]) for s, t in
                con.execute("SELECT surahNo, surahAyahCount0 FROM surah_content")}
    finally:
        con.close()


def surah(n: int) -> Dict[str, Any]:
    """The counting record for one sūrah, with its self-consistency checks."""
    raw, corpus_count = _rows()[n]
    head = _clean(raw).split("رؤوس الاي")[0]
    totals = parse_totals(head)
    disputes = parse_disputes(head)
    kufi = totals.get("kufi")
    derived: Dict[str, int] = {}
    if kufi is not None:
        for s in SCHOOLS:
            derived[s] = kufi + sum((s in d["countedBy"]) - ("kufi" in d["countedBy"])
                                    for d in disputes)
    mismatched = sorted(s for s in SCHOOLS
                        if s in totals and s in derived and totals[s] != derived[s])
    # al-Dānī reports a split *inside* a school ("بخلاف عنه", Abū Jaʿfar against Shayba,
    # "من روايتنا"): a six-way table cannot hold it, so it is flagged, not reconciled
    khilaf = bool(re.search(r"بخلاف|خلاف عنه|ويقال|وحده|شيبه|من روايتنا|الا في عدد",
                            head.split("مما يشبه")[0]))
    # Each row carries ITS OWN citation. al-Dānī's six schools disagree on the total for
    # most sūrahs, so a single module-level SOURCE is not enough: a reader checking the
    # Kūfī total against the Makkī total must be able to see that both come from this
    # sūrah's cell in this store, and to hash that cell. The locator names the store
    # column and the sūrah row; the content hash fixes the exact text read.
    cell_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest() if raw else None
    citation = {**SOURCE, "locator": f"{SOURCE['store']} · surahNo={n}",
                "contentSha256": cell_hash, "contentChars": len(raw or ""),
                "status": "located"}
    disputes = [dict(d, citation={**citation,
                                  "locator": f"{citation['locator']} · ayah={d['ayah']}"
                                  if d.get("ayah") else citation["locator"]})
                for d in disputes]
    return {
        "surah": n, "source": SOURCE["work"], "citation": citation,
        "corpusCount": corpus_count,
        "statedTotals": totals,
        "disputed": disputes,
        "resemblingNotCounted": parse_resembling(head),
        "checks": {
            "kufiEqualsCorpus": kufi == corpus_count if kufi is not None else None,
            "allSchoolsStated": all(s in totals for s in SCHOOLS),
            "derivedTotals": derived,
            "totalsReconcile": (not mismatched) if derived and len(totals) == 6 else None,
            "mismatchedSchools": mismatched,
            "intraSchoolKhilafReported": khilaf,
        },
    }


# ── per-verse fāṣila, computed from the text ──────────────────────────────────────────
def _verse_texts(db: Path = DB) -> Dict[Tuple[int, int], str]:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        return {(s, a): t for s, a, t in
                con.execute("SELECT surahNo, ayahNo, text_original FROM ayah_fts")}
    finally:
        con.close()


def fasila(text: str) -> Dict[str, Optional[str]]:
    """Final word and final consonant (the rhyme letter as written). Computed."""
    words = re.findall(r"[ء-يٱً-ْٰۡ۟-ۭ]+", text)
    if not words:
        return {"word": None, "letter": None}
    w = words[-1]
    letters = [c for c in w if "ء" <= c <= "ي" or c == "ٱ"]
    return {"word": w, "letter": letters[-1] if letters else None}


@lru_cache(maxsize=1)
def _texts_cached() -> Dict[Tuple[int, int], str]:
    return _verse_texts()


def build_verse(s: int, a: int) -> Dict[str, Any]:
    """The computed fāṣila of one verse, and whether al-Dānī lists a dispute in it."""
    disputed = any(d["ayah"] == a for d in surah(s)["disputed"])
    return {**fasila(_texts_cached().get((s, a), "")), "basis": "computed from the Uthmānic text",
            "containsDisputedPosition": disputed}


def build() -> Dict[str, Any]:
    """All 114 sūrahs, with a summary of what reconciled and what did not."""
    recs = [surah(n) for n in range(1, 115)]
    texts = _verse_texts()
    disputed_at = {(r["surah"], d["ayah"]) for r in recs for d in r["disputed"] if d["ayah"]}
    verses = {}
    for (s, a), t in sorted(texts.items()):
        f = fasila(t)
        verses[f"{s}:{a}"] = {**f, "basis": "computed from the Uthmānic text",
                              "containsDisputedPosition": (s, a) in disputed_at}
    summary = {
        "surahs": len(recs),
        "disputedVerseEnds": sum(len(r["disputed"]) for r in recs),
        "resemblingNotCounted": sum(len(r["resemblingNotCounted"]) for r in recs),
        "kufiEqualsCorpus": sum(1 for r in recs if r["checks"]["kufiEqualsCorpus"]),
        "allSchoolsStated": sum(1 for r in recs if r["checks"]["allSchoolsStated"]),
        "totalsReconcile": sum(1 for r in recs if r["checks"]["totalsReconcile"]),
        "unreconciled": [r["surah"] for r in recs if r["checks"]["totalsReconcile"] is False],
        "unreconciledWithKhilafReported": [
            r["surah"] for r in recs if r["checks"]["totalsReconcile"] is False
            and r["checks"]["intraSchoolKhilafReported"]],
        "unparsedTotals": [r["surah"] for r in recs if not r["checks"]["allSchoolsStated"]],
        "schoolGrandTotals": {s: sum(r["statedTotals"].get(s, 0) for r in recs)
                              for s in SCHOOLS},
    }
    return {"source": SOURCE, "summary": summary, "surahs": recs, "verses": verses}


def coverage() -> Dict[str, Any]:
    return build()["summary"]
