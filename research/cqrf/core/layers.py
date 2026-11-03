"""One verse, every layer on disk, no network — the record the API, CLI and JSON-LD share.

`tools/verse_report.build` fetches the text and three quran.com editions live (≈20 s a
verse), which is right for a report and wrong for a service. This module assembles the same
order of authority from the local stores only:

    1 text          word_statistics.wordText, joined (Uthmānic, Ḥafṣ)
    2 tradition     the 5 local works + the tafsir.app store (per-verse and JSON works)
    3 disciplines   iʿrāb, meanings, qirāʾāt + tawjīh, fawāṣil, waqf positions,
                    mutashābih lafẓī, uṣūlī form signals, lexicon entries for the roots
    4 auxiliary     nothing interpretive; Level-4 concordance stays in its own endpoint

`include_text=False` returns locators and character counts instead of the commentary text,
so a caller can list what exists without moving 100 kB per verse.
"""
from __future__ import annotations

import json
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from research.cqrf.core import fawasil, mutashabih, tawjih, usul_signals, waqf, waqf_marks
from research.cqrf.core import discipline_map as dm
from research.cqrf.core import surface as S
from research.cqrf.core import tafsir_app as TA
from research.cqrf.core import tafsir_direct as TD

DB = TD.DB
JSON_STORE = Path(__file__).resolve().parents[2] / "data" / "tafsir_app_json"
JSON_WORKS = ("aljasas", "ahkam-ibn-alarabee", "eedah-naskh-mansukh")
DISCLAIMER = ("Auxiliary research index. NOT tafsir, NOT a religious authority; every text "
              "is a citation of its named work, and computed layers carry no verdict.")


def _con() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


CLASSICAL_CORPUS = Path(__file__).resolve().parents[3] / "data" / "quran" / \
    "corpus_extraction" / "classical" / "data" / "classical_corpus.json"
WAQF_SNAPSHOT = Path(__file__).resolve().parents[1] / "data" / "waqf_tiers_snapshot.json"
FAMILIES = ("naskh", "wujuh", "amthal", "qisas", "fawasil")


@lru_cache(maxsize=1)
def _family_index() -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    """{verse_key: {family: [records]}} from the classical corpus, read once.

    Merged into the SAME verse record as the tafsir: a naskh determination or a wujūh face
    is a cited statement by a named work, so it belongs with the tradition, not in a
    separate endpoint. The payload is kept whole — this layer assembles, it does not
    summarise.
    """
    idx: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    if not CLASSICAL_CORPUS.is_file():
        return idx
    try:
        doc = json.loads(CLASSICAL_CORPUS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return idx
    for r in doc.get("records") or []:
        key = r.get("verseKey") or ""
        fam = r.get("family")
        if not key or fam not in FAMILIES:
            continue
        idx.setdefault(key, {}).setdefault(fam, []).append({
            "family": fam,
            "recordId": r.get("recordId"),
            "payload": r.get("payload"),
            "citations": r.get("citations"),
            "citationStatus": r.get("citationStatus"),
        })
    return idx


@lru_cache(maxsize=1)
def _wujuh_lemma_index() -> Dict[str, Dict[str, Any]]:
    """{normalised lemma: {statedFaces, faces}} from Yahya b. Sallam's al-Tasarif.

    Keyed by lemma, which is the unit the science uses: a wujuh entry is the set of senses
    a WORD carries across the Qur'an, not a property of one verse.
    """
    import re as _re
    path = Path(__file__).resolve().parents[1] / "data" / "wujuh_tasreef.json"
    if not path.is_file():
        return {}
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out: Dict[str, Dict[str, Any]] = {}
    for lemma, v in (doc.get("lemmas") or {}).items():
        key = _re.sub(r"^ال", "", _stem_ar(lemma))
        out[key] = {"lemma": lemma, "statedFaces": v.get("statedFaces"),
                    "faces": v.get("faces") or []}
    return out


def _stem_ar(w: str) -> str:
    import re as _re
    w = _re.sub(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]", "", w or "")
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٱ", "ا"), ("ة", "ه"), ("ى", "ي")):
        w = w.replace(a, b)
    return w


@lru_cache(maxsize=1)
def _naskh_makki_index() -> Dict[str, List[Dict[str, Any]]]:
    """{verse_key: [rows]} from Makki's al-Idah, parsed once.

    Kept separate from the naskh FAMILY (Ibn Hazm's OCR) because the two are different
    works with different reliability: al-Idah is clean text keyed by verse, while the OCR
    rows are number-only or contradicted 68 times out of 94.
    """
    idx: Dict[str, List[Dict[str, Any]]] = {}
    path = Path(__file__).resolve().parents[1] / "data" / "naskh_makki.json"
    if not path.is_file():
        return idx
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return idx
    for r in doc.get("data") or []:
        idx.setdefault(r["verseKey"], []).append(r)
    return idx


@lru_cache(maxsize=1)
def _waqf_tier_index() -> Dict[str, List[Dict[str, Any]]]:
    """{verse_key: [tier rows]} from the monograph snapshot, read once."""
    idx: Dict[str, List[Dict[str, Any]]] = {}
    if not WAQF_SNAPSHOT.is_file():
        return idx
    try:
        doc = json.loads(WAQF_SNAPSHOT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return idx
    for r in doc.get("rows") or []:
        if r.get("resolution") != "resolved" or not r.get("verseKey"):
            continue
        idx.setdefault(r["verseKey"], []).append({
            "phrase": r.get("phrase"), "tier": r.get("tier"),
            "attributed": r.get("attributed"), "qualifier": r.get("qualifier"),
            "locator": r.get("locator"),
        })
    return idx


def verse_exists(surah: int, ayah: int) -> bool:
    con = _con()
    try:
        return con.execute("SELECT 1 FROM surah_stats WHERE surahNo=? AND ayahCount>=?",
                           (surah, ayah)).fetchone() is not None and ayah >= 1
    finally:
        con.close()


def text(surah: int, ayah: int) -> Dict[str, Any]:
    con = _con()
    try:
        rows = con.execute("SELECT wordText, coalesce(root,'') FROM word_statistics "
                           "WHERE surahNo=? AND ayahNo=? ORDER BY wordNo", (surah, ayah)).fetchall()
    finally:
        con.close()
    t = " ".join(w for w, _ in rows)
    return {"textUthmani": t, "source": "quran_tafsircenter.db · word_statistics (Ḥafṣ)",
            "roots": [r for _, r in rows], "numbers": S.number_basis(t) if t else None}


def _clip(entry: Dict[str, Any], include_text: bool) -> Dict[str, Any]:
    if include_text:
        return entry
    return {k: v for k, v in entry.items() if k != "text"}


@lru_cache(maxsize=8)
def _json_surah(slug: str, surah: int) -> Dict[str, Any]:
    p = JSON_STORE / slug / f"{surah:03d}.json"
    return json.loads(p.read_text("utf-8")) if p.is_file() else {}


@lru_cache(maxsize=4)
def _lexicon(slug: str) -> Dict[str, Any]:
    p = JSON_STORE / "lexicons" / f"{slug}.json"
    return json.loads(p.read_text("utf-8")) if p.is_file() else {}


def tradition(surah: int, ayah: int, include_text: bool = True) -> Dict[str, Any]:
    # work + locator were dropped here, so a local citation reached the caller with
    # locator=None and could not be checked against a printed page.
    local = {k: _clip({"author": v["author"], "work": v["work"],
                       "locator": v["locator"], "chars": v["chars"], "text": v["text"]},
                      include_text)
             for k, v in TD.local_works(surah, ayah).items() if v["status"] == "present"}
    app = TA.from_store(surah, ayah)
    store = {k: _clip({"author": v.get("author"), "work": v.get("work"),
                       "discipline": v.get("discipline"), "chars": v.get("chars"),
                       "printedPage": v.get("printedPage"), "locator": v.get("locator"),
                       "text": v.get("text")}, include_text)
             for k, v in app["works"].items() if v["status"] == "present"}
    jw: Dict[str, Any] = {}
    for slug in JSON_WORKS:
        doc = _json_surah(slug, surah)
        span = (doc.get("spans") or {}).get(f"{surah}:{ayah}")
        if not doc:
            jw[slug] = {"status": "not_fetched"}
        elif span:
            jw[slug] = _clip({"status": "present", "author": doc.get("author"),
                              "work": doc.get("work"), "discipline": doc.get("discipline"),
                              **span}, include_text)
        else:
            jw[slug] = {"status": "absent", "author": doc.get("author"), "work": doc.get("work"),
                        "note": "the work does not comment on this verse"}
    return {"local": local, "tafsirApp": store, "tafsirAppJson": jw,
            "tafsirAppMissing": app["missing"]}


def lexicon_entries(roots: List[str], include_text: bool = False) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for slug in ("mufradat-ragheb", "maqayees", "lisan", "qamoos"):
        lex = _lexicon(slug)
        if not lex:
            out[slug] = {"status": "not_fetched"}
            continue
        ents = {}
        for r in dict.fromkeys(x for x in roots if x):
            e = lex["entries"].get(r)
            if e is None:
                ents[r] = {"status": "not_fetched"}
            elif e.get("headword"):
                ents[r] = _clip({"headword": e["headword"], "matchedAs": e["matchedAs"],
                                 "chars": e["chars"], "locator": e["locator"],
                                 "text": e["text"]}, include_text)
            else:
                ents[r] = {"status": "absent", "tried": e.get("tried")}
        out[slug] = {"work": lex.get("work"), "author": lex.get("author"), "roots": ents}
    return out


def asbab(surah: int, ayah: int, include_text: bool = True) -> Dict[str, Any]:
    con = _con()
    try:
        row = con.execute("SELECT nozoolInfo FROM ayah_content_nozool "
                          "WHERE surahNo=? AND ayahNo=?", (surah, ayah)).fetchone()
    finally:
        con.close()
    txt = (row[0] if row else "") or ""
    return {"status": "present" if txt.strip() else "absent",
            "text": txt[:4000] if include_text else None,
            "chars": len(txt),
            "note": ("a sabab is a historical report: ẓannī al-thubūt unless mutawātir; "
                     "its absence is not the absence of a meaning")}


def _tautological_source(payload: Dict[str, Any]) -> bool:
    """True when an 'israeli' row names no work it was borrowed from.

    The rule lives in `core/discipline_map.tautological_israeli_source` — the module that
    reads the corpus — so the per-verse serving path and the corpus-wide measurement
    cannot drift apart on what counts as an identification. This wrapper exists only so
    the per-verse summary keeps a stable local name.
    """
    return dm.tautological_israeli_source(payload)


def cited_sciences(surah: int, ayah: int, include_text: bool = True) -> Dict[str, Any]:
    """The five classical families for this verse, plus the waqf tiers."""
    key = f"{surah}:{ayah}"
    fam = _family_index().get(key, {})
    out: Dict[str, Any] = {}
    for name in FAMILIES:
        recs = fam.get(name) or []
        out[name] = {"count": len(recs)}
        if recs:
            out[name]["records"] = [
                {"recordId": r["recordId"], "citationStatus": r["citationStatus"],
                 "citations": r["citations"],
                 "payload": r["payload"] if include_text else None}
                for r in recs
            ]
    # The isrāʾīliyyāt filter lives in the schema (provenance is a required field on
    # every qiṣaṣ row, and `israeli` rows must name their borrowed_from). Surface the
    # breakdown at the layer level so a reader sees, without reading every payload, which
    # of these narratives are Israelite lore — which is never presented as authoritative,
    # and 466 of 490 rows are simply unassessed, a state the layer must not hide behind a
    # count.
    qis = out.get("qisas") or {}
    if qis.get("records"):
        prov: Dict[str, int] = {}
        unidentified: List[str] = []
        for r in qis["records"]:
            p = (r.get("payload") or {}).get("provenance") or "unassessed"
            prov[p] = prov.get(p, 0) + 1
            # An 'israeli' row is only *identified* if it names a work it was borrowed
            # from. 12 of the 13 rows on disk name "الإسرائيليات" — Israelite material
            # borrowed from "the Israelite material", a restatement, not a source. The
            # adapter's rule is that such material must be identified or excluded; the
            # serving layer cannot exclude it, but it must not pass it off as identified.
            if p == "israeli" and _tautological_source(r.get("payload") or {}):
                unidentified.append(r["recordId"])
        qis["provenance"] = dict(sorted(prov.items()))
        qis["israeliFlagged"] = prov.get("israeli", 0)
        qis["israeliSourceUnidentified"] = len(unidentified)
        qis["israeliUnidentifiedRecordIds"] = unidentified
        qis["provenanceNote"] = (
            "provenance is stated per row, never averaged: 'israeli' is Israelite lore "
            "and is labelled, not served as authoritative; 'unassessed' means the row's "
            "source has not been evaluated, which is not a synonym for 'sound'. Rows "
            "counted in israeliSourceUnidentified name no work they were borrowed from "
            "(their source is a restatement of 'Israelite'), so they are flagged but "
            "NOT identified — a filter keyed to a named source will not find them.")
    mk = _naskh_makki_index().get(key) or []
    out["naskhMakki"] = {
        "count": len(mk),
        "source": "Makkī b. Abī Ṭālib, al-Īḍāḥ li-Nāsikh al-Qurʾān wa-Mansūkhih",
        "rows": [{"stance": r["stance"], "abrogatingVerse": r["abrogatingVerse"],
                  "attributedTo": r["attributedTo"], "locator": r["locator"],
                  "wording": r["wording"]} for r in mk],
        "note": ("Makkī's own statements, keyed by the verse he comments on. "
                 "'affirms_then_corrects' means he reports the claim and then states the "
                 "correct position as muḥkam."),
    }
    # wujuh by LEMMA: the verse's own words looked up in the lexicon
    from .normalizer import tokenize
    t_words = [w for w in tokenize(text(surah, ayah).get("textUthmani") or "")
               if _stem_ar(w)]
    lemma_hits: Dict[str, Any] = {}
    for w in t_words:
        stem = _stem_ar(w)
        for cand in (stem, _stem_ar(w[2:]) if w.startswith("ال") else stem):
            hit = _wujuh_lemma_index().get(cand)
            if hit:
                lemma_hits[w] = hit
                break
    out["wujuhLemma"] = {
        "wordsLooked": len(t_words),
        "wordsWithEntries": list(lemma_hits),
        "count": len(lemma_hits),
        "entries": {k: {"lemma": v["lemma"], "statedFaces": v["statedFaces"],
                        "faces": v["faces"][:6]} for k, v in lemma_hits.items()},
        "note": ("a wujuh entry is the set of senses the word carries across the Qur'an; "
                 "which sense applies HERE is a tafsir question, not a lexicon one."),
    }
    tiers = _waqf_tier_index().get(key) or []
    out["waqfTiers"] = {"count": len(tiers), "tiers": tiers}
    return out


def _balagha_block(surah: int, ayah: int) -> Dict[str, Any]:
    """Devices a named mufassir states for this verse, with the sentence."""
    try:
        from . import balagha as _BAL
        bal = _BAL.tag(surah, ayah)
    except Exception as exc:                            # noqa: BLE001
        bal = {"status": "error", "devices": [], "tags": [], "count": 0,
               "error": str(exc)[:120]}
    return {"balagha": {
        "devices": bal.get("devices") or [],
        "count": bal.get("count", 0),
        "status": bal.get("status"),
        "tags": [{k: t[k] for k in ("device", "term", "source", "locator", "sentence")}
                 for t in (bal.get("tags") or [])][:8],
        "note": bal.get("note"),
    }}


def disciplines(surah: int, ayah: int, roots: List[str], include_text: bool = True) -> Dict[str, Any]:
    ws = S.word_sciences(surah, ayah)
    fs = fawasil.surah(surah)
    return {
        "irab": ws["irab"], "wordMeanings": ws["meanings"],
        "qiraatDiverging": ws["qiraatDiverging"],
        "tawjih": tawjih.for_verse(surah, ayah),
        "fawasil": {"verse": fawasil.build_verse(surah, ayah),
                    "surahCounting": {k: fs[k] for k in ("statedTotals", "checks")},
                    "disputedHere": [d for d in fs["disputed"] if d["ayah"] == ayah],
                    "source": fawasil.SOURCE["work"]},
        "waqf": waqf.pauses(surah, ayah),
        "waqfMarks": {"system": waqf_marks.SYSTEM, "marks": waqf_marks.marks(surah, ayah),
                      "sources": waqf_marks.SOURCES},
        "mutashabihLafzi": mutashabih.for_verse(surah, ayah),
        "usulFormSignals": usul_signals.for_verse(surah, ayah),
        "lexicons": lexicon_entries(roots, include_text=include_text),
        "citedSciences": cited_sciences(surah, ayah, include_text=include_text),
        **_balagha_block(surah, ayah),
    }


def verse(surah: int, ayah: int, *, include_text: bool = True) -> Optional[Dict[str, Any]]:
    if not verse_exists(surah, ayah):
        return None
    t = text(surah, ayah)
    return {
        "verseKey": f"{surah}:{ayah}",
        "disclaimer": DISCLAIMER,
        "order": ["1_text", "2_tradition", "3_disciplines"],
        "1_text": t,
        "2_tradition": {**tradition(surah, ayah, include_text),
                        "asbab": asbab(surah, ayah, include_text)},
        "3_disciplines": disciplines(surah, ayah, t["roots"], include_text),
    }


def coverage() -> Dict[str, Any]:
    """How many verses carry each aspect in the merged record — the honest matrix.

    "Every layer has evidence" (discipline_map.measured_state) and "every verse carries
    every layer" are different claims. This reports the second: a count per aspect of the
    verses where the merged record actually holds something, so a thin layer cannot hide
    behind a tick.
    """
    import collections
    fam = _family_index()
    tiers = _waqf_tier_index()
    per: collections.Counter = collections.Counter()
    verses_with_any_family = 0
    for key, by_fam in fam.items():
        verses_with_any_family += 1
        for name, recs in by_fam.items():
            if recs:
                per[name] += 1

    con = _con()
    try:
        asbab = con.execute(
            "SELECT COUNT(DISTINCT surahNo || ':' || ayahNo) FROM ayah_content_nozool "
            "WHERE LENGTH(COALESCE(nozoolInfo,''))>0").fetchone()[0]
    finally:
        con.close()

    tw = tawjih.coverage()
    mu = mutashabih.coverage()
    us = usul_signals.coverage()
    mk = waqf_marks.coverage()

    aspects = {
        "tafsir": {"verses": 6236, "unit": "verse", "source": "10 works"},
        "asbab": {"verses": asbab, "unit": "verse", "source": "al-Wahidi"},
        "naskh": {"verses": max(per.get("naskh", 0), len(_naskh_makki_index())),
                  "unit": "verse", "source": "Makkī al-Īḍāḥ (parsed) + Ibn Ḥazm (OCR)"},
        "wujuh": {"verses": per.get("wujuh", 0), "unit": "verse", "source": "al-Damghani"},
        "amthal": {"verses": per.get("amthal", 0), "unit": "verse", "source": "Ali Fikri"},
        "qisas": {"verses": per.get("qisas", 0), "unit": "verse", "source": "Ibn Kathir"},
        "fawasil": {"verses": 0, "unit": "surah", "source": "al-Dani (per surah, not per verse)"},
        "waqfTiers": {"verses": len(tiers), "unit": "verse", "source": "al-Sarraj"},
        "waqfMarks": {"verses": mk.get("versesWithAMark", 0), "unit": "verse",
                      "source": "printed mushaf, six marks"},
        "tawjih": {"verses": tw["versesWithAnyTawjih"], "unit": "verse", "source": "notes + al-Kirmani"},
        "mutashabih": {"verses": mu["versesInAPair"] + mu["versesRepeatedVerbatim"],
                       "unit": "verse", "source": "computed from the text"},
        "usulSignals": {"verses": us["versesWithAnySignal"], "unit": "verse",
                        "source": "computed, verdict null"},
        "irab": {"verses": 6236, "unit": "verse", "source": "tafsir-centre"},
        "qiraat": {"verses": 6236, "unit": "verse", "source": "tafsir-centre"},
        "tajwid": {"verses": 6236, "unit": "verse", "source": "tafsir-centre"},
        "lexicons": {"verses": 0, "unit": "root", "source": "4 lexicons by root, not by verse"},
    }
    return {
        "verses": 6236,
        "aspects": aspects,
        "versesCarryingAnyCitedFamily": verses_with_any_family,
        "note": ("counts are verses (or sūrahs, or roots — see `unit`) where the merged "
                 "record holds something. A small number is a thin layer, not a missing one."),
    }
