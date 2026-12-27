"""What the shipped verse records take from the stores and the 2026-10-23 layers.

The surah files were built before the stores were read: every record said qirāʾāt,
iʿrāb, tajwīd and naskh were `silent`, and every riwāya was `unverified`, while
`discipline_map.measured_state()` counted full coverage for those layers. A dataset that
contradicts the model's own measurement is the defect this module removes. `build_corpus`
calls it per verse, so the shipped files and the hash test stay one build.

Three things are derived here.

**1. The twenty riwāyāt, from `qeraat_info`.** The store lists, per word, groups of
transmitters and their reading, separately for pausing and for continuing
("@قالون عن نافع/…@باقي الرواة/…"): a default section, then one headed "عند الوصل". It covers uṣūl (ṣila, imāla, idghām) as well as farsh.
At each word the group that contains Ḥafṣ reads as the baseline; transmitters in any
other group **differ**. A transmitter differs at the verse if it differs at any word,
and **agrees** only if every section of every word parsed and it never differs. If a
group cannot be parsed, those transmitters stay `unverified`. A transmitter with two
ways ("بخلف عنه") is recorded as differing, and the note says so.

**2. Discipline evidence per verse.** A discipline becomes `covered` only on verse-level
evidence that names its source. The naskh discipline follows the guidance obtained from
ansari.chat on 2026-10-23: a verse is recorded as *discussed in the naskh literature*,
**never as mansūkh**, since discussion is not abrogation. (Q 2:106 is the verse that
speaks about naskh, not an abrogated verse.) Mutashābih *lafẓī* is not the muḥkam/mutashābih
discipline (3:7), so `muhkam` is untouched.

**3. A compact layers block.** Fawāṣil, tawjīh, waqf positions, mutashābih pairs, uṣūlī
form signals, aḥkām and naskh presence, and lexicon headwords. These are locators and
classifications only; the commentary text stays in the stores (`core/layers`).
"""
from __future__ import annotations

import json
import re
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from research.cqrf.core import (fawasil, mutashabih, naskh_audit, tawjih, usul_signals,
                                waqf, waqf_marks, waqf_tiers)
from research.cqrf.core import content_evidence
from research.cqrf.core.discipline_map import TAXONOMY
from research.cqrf.core.classical_sources import QIRAAT_READERS
from research.cqrf.core.fetch_verse import evidence_from_fetch, fetch_verse

_ROOT = Path(__file__).resolve().parents[3]
from research.cqrf.core.store_paths import TAFSIR_DB as DB
JSON_STORE = Path(__file__).resolve().parents[2] / "data" / "tafsir_app_json"
CLASSICAL = _ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"
#: Makkī's al-Īḍāḥ parsed into rows (core/naskh_makki.py); the artifact of that parse.
NASKH_MAKKI = Path(__file__).resolve().parents[1] / "data" / "naskh_makki.json"
QIRAAT_SOURCE = "quran_tafsircenter.db · qeraat_info (per word, waqf and waṣl)"

Riwaya = Tuple[str, str]
ALL: List[Riwaya] = [(r, t) for r, ts in QIRAAT_READERS.items() for t in ts]
HAFS: Riwaya = ("ʿĀṣim", "Ḥafṣ")

_QARI = {"نافع": "Nāfiʿ", "ابن كثير": "Ibn Kathīr", "أبو عمرو": "Abū ʿAmr", "أبي عمرو": "Abū ʿAmr",
         "ابن عامر": "Ibn ʿĀmir", "عاصم": "ʿĀṣim", "حمزة": "Ḥamza", "الكسائي": "al-Kisāʾī",
         "أبو جعفر": "Abū Jaʿfar", "أبي جعفر": "Abū Jaʿfar", "يعقوب": "Yaʿqūb",
         "خلف العاشر": "Khalaf"}
_RAWI = {"ورش": "Warsh", "قالون": "Qālūn", "البزي": "al-Bazzī", "قنبل": "Qunbul",
         "الدوري": "al-Dūrī", "السوسي": "al-Sūsī", "هشام": "Hishām", "ابن ذكوان": "Ibn Dhakwān",
         "حفص": "Ḥafṣ", "شعبة": "Shuʿbah", "خلف": "Khalaf", "خلاد": "Khallād",
         "أبو الحارث": "Abū al-Ḥārith", "ابن وردان": "Ibn Wardān", "ابن جماز": "Ibn Jammāz",
         "رويس": "Ruways", "روح": "Rawḥ", "إسحاق": "Isḥāq", "إدريس": "Idrīs"}
_REST = "باقي الرواة"
_DIAC = re.compile("[ً-ْ]")


def _token(tok: str) -> Optional[Set[Riwaya]]:
    """One name in a group → the riwāyāt it denotes, or None if unrecognised."""
    tok = _DIAC.sub("", tok).strip(" ،.")
    if tok in _QARI:
        q = _QARI[tok]
        return {(q, t) for t in QIRAAT_READERS[q]}
    m = re.fullmatch(r"(.+?) عن (.+)", tok)
    if m and m[1] in _RAWI and m[2] in _QARI:
        q, r = _QARI[m[2]], _RAWI[m[1]]
        return {(q, r)} if r in QIRAAT_READERS[q] else None
    if tok in _RAWI:  # a bare transmitter name, only where it is unambiguous
        hits = {(q, r) for q, ts in QIRAAT_READERS.items() for r in ts if r == _RAWI[tok]}
        return hits if len(hits) == 1 else None
    return None


def _section(text: str) -> Optional[List[Tuple[Set[Riwaya], str]]]:
    """Groups of one waqf/waṣl section, or [] for 'no difference', None if unparsable."""
    text = text.strip()
    if not text or text.startswith("لا خلاف"):
        return []
    groups: List[Tuple[Optional[Set[Riwaya]], str]] = []
    named: Set[Riwaya] = set()
    for part in text.split("@")[1:]:
        who, _, reading = part.partition("/")
        who = _DIAC.sub("", who).strip()
        if who == _REST:
            groups.append((None, reading.strip()))
            continue
        members: Set[Riwaya] = set()
        for tok in re.split(r"\s+و(?=\S)", who):
            got = _token(tok)
            if got is None:
                return None
            members |= got
        named |= members
        groups.append((members, reading.strip()))
    rest = set(ALL) - named
    out = [((g if g is not None else rest), r) for g, r in groups]
    return out if any(HAFS in g for g, _ in out) else None


@lru_cache(maxsize=1)
def _qiraat_rows() -> Dict[str, List[Tuple[int, str]]]:
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    except Exception:
        return {}
    try:
        rows = con.execute("SELECT surahNo, ayahNo, wordNo, content FROM qeraat_info "
                           "ORDER BY surahNo, ayahNo, wordNo").fetchall()
    except Exception:
        return {}
    finally:
        con.close()
    out: Dict[str, List[Tuple[int, str]]] = {}
    for s, a, w, c in rows:
        out.setdefault(f"{s}:{a}", []).append((w, c or ""))
    return out


def riwayat(surah: int, ayah: int) -> Dict[Riwaya, Dict[str, Any]]:
    """Status of each of the twenty riwāyāt at this verse, against Ḥafṣ."""
    rows = _qiraat_rows().get(f"{surah}:{ayah}")
    if not rows:
        return {r: {"status": "unverified"} for r in ALL}
    differs: Dict[Riwaya, List[str]] = {}
    unparsed = False
    for w, content in rows:
        for label, sec in zip(("default", "wasl"), re.split(r"\n?---\{عند الوصل\}---\n?", content)):
            groups = _section(sec)
            if groups is None:
                unparsed = True
                continue
            hafs_group = next(g for g, _ in groups if HAFS in g) if groups else set(ALL)
            for g, reading in groups:
                if HAFS in g:
                    continue
                for r in g - hafs_group:
                    note = f"word {w} ({label}): {reading}"
                    differs.setdefault(r, []).append(note[:160])
    out: Dict[Riwaya, Dict[str, Any]] = {}
    for r in ALL:
        if r in differs:
            notes = differs[r]
            out[r] = {"status": "differs", "note": " | ".join(notes[:3]) +
                      (f" (+{len(notes) - 3} more)" if len(notes) > 3 else ""),
                      "khulf": any("بخلف" in n for n in notes)}
        elif r == HAFS or not unparsed:
            out[r] = {"status": "agrees"}
        else:
            out[r] = {"status": "unverified"}
    return out


_FEATURES = {
    "imala": re.compile(r"(?:إمال|امال|ممال|تقليل)"),
    "tashil": re.compile(r"(?:تسهيل|سهيل)"),
    "naql": re.compile(r"(?<!\S)[وفبل]{0,2}(?:ال)?نقل(?!\w)|(?<!\S)و?بنقل(?!\w)"),
}
_NEGATED = re.compile(r"(?:ترك|عدم|بلا|دون|بغير|من غير)\s+(?:ال|ب)?$")


def _features_in(reading: str) -> List[str]:
    """Features a reading affirms; a mention right after ترك / عدم / دون is not one."""
    text = _DIAC.sub("", reading)
    return [name for name, rx in _FEATURES.items()
            if any(not _NEGATED.search(text[:m.start()]) for m in rx.finditer(text))]


def qiraat_features(surah: int, ayah: int) -> Dict[str, List[Dict[str, Any]]]:
    """Imāla (incl. taqlīl), tashīl and naql at this verse, with word and readers as stored."""
    out: Dict[str, List[Dict[str, Any]]] = {}
    for word, content in _qiraat_rows().get(f"{surah}:{ayah}", []):
        for label, sec in zip(("waqf-or-both", "wasl"), re.split(r"\n?---\{عند الوصل\}---\n?", content)):
            for part in sec.split("@")[1:]:
                who, _, reading = part.partition("/")
                for name in _features_in(reading):
                    out.setdefault(name, []).append(
                        {"word": word, "readers": who.strip(), "section": label})
    return out


# ── discipline evidence ──────────────────────────────────────────────────────────────
@lru_cache(maxsize=1)
def _ayah_tables() -> Dict[str, Set[str]]:
    _empty: Dict[str, Set[str]] = {"irab": set(), "tajwid": set(), "gharib": set()}
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    except Exception:
        return _empty
    try:
        q = lambda sql: {f"{s}:{a}" for s, a in con.execute(sql)}
        return {
            "irab": q("SELECT surahNo, ayahNo FROM ayah_content_irab "
                      "WHERE length(coalesce(irabAyah1,''))>0"),
            "tajwid": q("SELECT surahNo, ayahNo FROM ayah_content_tajweed "
                        "WHERE length(coalesce(tajweed,''))>0"),
            "gharib": q("SELECT DISTINCT surahNo, ayahNo FROM word_content_meaning "
                        "WHERE length(coalesce(meaning,''))>0"),
        }
    except Exception:
        return _empty
    finally:
        con.close()


@lru_cache(maxsize=8)
def _json_verses(slug: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for p in sorted((JSON_STORE / slug).glob("*.json")):
        for v, span in (json.loads(p.read_text("utf-8")).get("spans") or {}).items():
            out[v] = span.get("locator")
    return out


# ── deterministic local sources (committed files and the local store, no network) ──
@lru_cache(maxsize=1)
def _nozool_verses() -> Set[str]:
    """Verses carrying an asbāb al-nuzūl entry in the store (`ayah_content_nozool`)."""
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    except Exception:
        return set()
    try:
        return {f"{s}:{a}" for s, a in con.execute(
            "SELECT surahNo, ayahNo FROM ayah_content_nozool "
            "WHERE length(coalesce(nozoolInfo,''))>0")}
    except Exception:
        return set()
    finally:
        con.close()


@lru_cache(maxsize=1)
def _rasm_verses() -> Set[str]:
    """Verses with at least one rasm remark in `word_content_rasm` (not the bare word)."""
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    except Exception:
        return set()
    try:
        return {f"{s}:{a}" for s, a in con.execute(
            "SELECT DISTINCT surahNo, ayahNo FROM word_content_rasm "
            "WHERE trim(coalesce(rasm,'')) NOT IN ('', '-')")}
    except Exception:
        return set()
    finally:
        con.close()


@lru_cache(maxsize=1)
def _tanzil_sura() -> Dict[int, Dict[str, str]]:
    """Surah-level facts from the local tanzil file: type (Meccan/Medinan) and names."""
    try:
        from research.cqrf.core import static_loaders as SL
        if not SL.tanzil_available():
            return {}
        rows = SL.load_tanzil_metadata().get("Sura") or []
        out: Dict[int, Dict[str, str]] = {}
        for i, r in enumerate(rows):
            if i == 0 or not isinstance(r, list) or len(r) < 8 or i > 114:
                continue
            out[i] = {"type": r[7], "nameAr": r[4], "nameEn": r[6]}
        return out
    except Exception:
        return {}


@lru_cache(maxsize=1)
def _sajda_verses() -> Set[str]:
    """The fifteen sajda verses listed in the local tanzil file."""
    try:
        from research.cqrf.core import static_loaders as SL
        if not SL.tanzil_available():
            return set()
        out: Set[str] = set()
        for r in SL.load_tanzil_metadata().get("Sajda") or []:
            if isinstance(r, list) and len(r) >= 2:
                out.add(f"{r[0]}:{r[1]}")
        return out
    except Exception:
        return set()


WUJUH_TASREEF = Path(__file__).resolve().parents[1] / "data" / "wujuh_tasreef.json"


@lru_cache(maxsize=1)
def _sura_fadael() -> Dict[int, str]:
    """Surahs whose `surah_content.surahFadael` carries a passage on the sūra's virtues."""
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    except Exception:
        return {}
    try:
        return {s: f"{s}:{int(n)}" for s, n in con.execute(
            "SELECT surahNo, length(surahFadael) FROM surah_content "
            "WHERE length(coalesce(surahFadael,''))>0")}
    except Exception:
        return {}
    finally:
        con.close()


@lru_cache(maxsize=1)
def _wujuh_tasreef_verses() -> Set[str]:
    """Verses Yaḥyā b. Sallām's al-Taṣārīf resolves to a quoted verse."""
    if not WUJUH_TASREEF.is_file():
        return set()
    try:
        d = json.loads(WUJUH_TASREEF.read_text(encoding="utf-8"))
        return {f["verseKey"] for v in (d.get("lemmas") or {}).values()
                for f in (v.get("faces") or []) if f.get("verseKey")}
    except Exception:
        return set()


_TANZIL_TABLES = {"Juz": "juz", "HizbQaurter": "hizbQuarter", "Ruku": "ruku",
                  "Page": "page", "Manzil": "manzil"}


@lru_cache(maxsize=1)
def _division_tables() -> Dict[str, List[Tuple[int, int]]]:
    """Section-start rows from the local tanzil file: division → [(surah, ayah), …]."""
    try:
        from research.cqrf.core import static_loaders as SL
        if not SL.tanzil_available():
            return {}
        tm = SL.load_tanzil_metadata()
        return {name: [(int(r[0]), int(r[1])) for r in (tm.get(k) or [])
                       if isinstance(r, list) and len(r) >= 2]
                for k, name in _TANZIL_TABLES.items()}
    except Exception:
        return {}


def _division_of(rows: List[Tuple[int, int]], surah: int, ayah: int) -> int:
    """The ordinal (1-based) of the last section that starts at or before this verse."""
    n = 0
    for rs, ra in rows:
        if (rs, ra) <= (surah, ayah):
            n += 1
        else:
            break
    return n


@lru_cache(maxsize=1)
def _asbab_static() -> Dict[str, Any]:
    """Occasions from the local asbab-al-nuzul dataset, keyed 'surah:ayah'."""
    try:
        from research.cqrf.core import static_loaders as SL
        if not SL.asbab_available():
            return {}
        return {k: v for k, v in SL.load_asbab().items() if not k.endswith(":?")}
    except Exception:
        return {}


@lru_cache(maxsize=1)
def _confirmed_classical() -> Dict[str, Dict[str, List[str]]]:
    """family → verse → record ids, for quotation-confirmed wujūh/amthāl records only."""
    out: Dict[str, Dict[str, List[str]]] = {}
    if not CLASSICAL.is_file():
        return out
    for r in json.loads(CLASSICAL.read_text("utf-8"))["records"]:
        if r["family"] not in ("wujuh", "amthal", "qisas"):
            continue
        note = (r["citations"][0].get("note") or "") if r.get("citations") else ""
        if "confirmed against the quoted text" in note and "not confirmed" not in note:
            out.setdefault(r["family"], {}).setdefault(r["verseKey"], []).append(r["recordId"])
    return out


@lru_cache(maxsize=1)
def _naskh_by_verse() -> Dict[str, List[Dict[str, Any]]]:
    out: Dict[str, List[Dict[str, Any]]] = {}
    for g in naskh_audit.audit()["graded"]:
        out.setdefault(g["mansukh"], []).append(g)
    return out


@lru_cache(maxsize=1)
def _makki_rows_by_verse() -> Dict[str, List[Dict[str, Any]]]:
    """Makkī's parsed determinations (core/naskh_makki.py), by the verse they discuss."""
    out: Dict[str, List[Dict[str, Any]]] = {}
    if not NASKH_MAKKI.is_file():
        return out
    try:
        doc = json.loads(NASKH_MAKKI.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return out
    for r in doc.get("data") or []:
        out.setdefault(r.get("verseKey") or "", []).append(r)
    return out


def naskh_literature(surah: int, ayah: int) -> Dict[str, Any]:
    """Naskh discussion at this verse, as **parallel determinations, one per school**.

    The schema's rule is carried through to the serving layer: there is no
    school-less naskh determination, so there is no school-less naskh block
    here either. Each school's determination keeps its own grade (core/
    naskh_audit) and its own attribution, and Makkī's parsed statements keep
    the scholar each statement is attributed to. Ibn Ḥazm's book transmits
    determinations from Ibn ʿAbbās and Ibn ʿUmar; those appear under *their*
    attribution, not under his.
    """
    v = f"{surah}:{ayah}"
    hazm = [{"recordId": g["recordId"], "school": g["school"], "grade": g["grade"],
             "nasikhAsRead": g["nasikh"] or None}
            for g in _naskh_by_verse().get(v, [])]
    makki_rows = _makki_rows_by_verse().get(v, [])
    makki_locator = _json_verses("eedah-naskh-mansukh").get(v)
    discussed = bool(makki_rows or makki_locator) or any(
        h["grade"] == "confirmed" for h in hazm)
    # attribution → determinations, preserving first-seen order. A single scalar
    # here would be the "field" the schema forbids; the count of attributions is
    # the disagreement itself and is reported, never resolved.
    by_school: Dict[str, List[Dict[str, Any]]] = {}
    for h in hazm:
        by_school.setdefault(h["school"], []).append(h)
    makki = [{"stance": r["stance"], "attributedTo": r["attributedTo"],
              "abrogatingVerse": r["abrogatingVerse"], "locator": r["locator"],
              "wording": r["wording"]} for r in makki_rows]
    return {
        "status": "discussed_in_naskh_literature" if discussed else "not_discussed_in_sources_held",
        "determination": None,
        "note": ("discussion is not abrogation: works on naskh also discuss verses to reject a "
                 "claim of abrogation. No verse is recorded as mansūkh by this index "
                 "(guidance obtained from ansari.chat, 2026-10-23). Each determination below "
                 "belongs to the school or scholar named on it; they are parallel records, "
                 "never averaged into one verdict."),
        "makkiIdah": {"locator": makki_locator} if makki_locator else None,
        "bySchool": by_school,
        "makkiIdahStatements": makki,
    }


APP_STORE = Path(__file__).resolve().parents[2] / "data" / "tafsir_app"
#: the per-verse tafsir.app works, by the discipline each is read for (core/tafsir_app)
#: works whose whole subject is the discipline: holding the passage is the evidence
_APP_DISCIPLINE = {
    "nathm-aldurar": ("munasabat", "al-Biqāʿī, Naẓm al-Durar"),
    "alrazi": ("tafsir_ray", "al-Rāzī, Mafātīḥ al-Ghayb"),
}


@lru_cache(maxsize=256)
def _app_verses(slug: str, surah: int) -> Set[str]:
    p = APP_STORE / slug / f"{surah:03d}.json"
    return set(json.loads(p.read_text("utf-8")).get("spans") or {}) if p.is_file() else set()


# ── further works on disk, read with the same terms (content_evidence.TERMS) ─────────
_JSON_AHKAM = (("aljasas", "al-Jaṣṣāṣ, Aḥkām al-Qurʾān"),
               ("ahkam-ibn-alarabee", "Ibn al-ʿArabī, Aḥkām al-Qurʾān"))
_APP_BALAGHA = (("ibn-aashoor", "Ibn ʿĀshūr, al-Taḥrīr wa-l-Tanwīr"),
                ("alaloosi", "al-Ālūsī, Rūḥ al-Maʿānī"))
#: discipline → works read only when content_evidence.SOURCES gave nothing
_FURTHER = {"maani": _APP_BALAGHA, "bayan": _APP_BALAGHA,
            # al-Ālūsī is not read for badīʿ: his «مشاكلة» is often grammatical agreement
            "badi": _APP_BALAGHA[:1],
            "amm_khass": _JSON_AHKAM, "mantuk_mafhum": _JSON_AHKAM,
            "tafsir_mathur": (("kathir", "Ibn Kathīr, Tafsīr al-Qurʾān al-ʿAẓīm"),)}
#: the aḥkām works argue from many verses at once: the term must stand beside this one
_TIED = {"amm_khass", "mantuk_mafhum"}
#: «لا للحصر» denies the device
_DENIED = re.compile(r"(?<!\S)و?(?:لا|ليس|غير)\s+$")
_EDITOR_NOTE = re.compile(r"¬.*?¥|<[^>]+>", re.S)


@lru_cache(maxsize=4)          # three works
def _further_texts(slug: str) -> Tuple[Dict[str, str], Dict[str, int]]:
    """For the works content_evidence._spans does not read: verse → passage without vowel
    marks, and verse → how many verses share it. A missing store gives nothing."""
    raw: Dict[str, str] = {}
    if slug == "kathir":
        try:
            con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        except Exception:
            return {}, {}
        try:
            raw = {f"{s}:{a}": _EDITOR_NOTE.sub(" ", t or "") for s, a, t in
                   con.execute("SELECT sura, aya, tafsir FROM tafsir_katheer")}
        except Exception:
            return {}, {}
        finally:
            con.close()
    else:
        for p in sorted((JSON_STORE / slug).glob("*.json")):
            for v, span in (json.loads(p.read_text("utf-8")).get("spans") or {}).items():
                raw[v] = span.get("text") or ""
    texts = {v: content_evidence._DIAC.sub("", t) for v, t in raw.items()}
    n: Dict[str, int] = {}
    for t in texts.values():
        n[t] = n.get(t, 0) + 1
    return texts, {v: n[t] for v, t in texts.items()}


def _beside_verse(verse: str, window: str) -> bool:
    """Two neighbouring words of the verse stand in the window (consonantal skeleton)."""
    from research.cqrf.tools.build_layer_sources import skel
    words = skel(" ".join(w for w, _ in _verse_words().get(verse, [])))
    around = " " + " ".join(skel(window)) + " "
    return any(f" {a} {b} " in around for a, b in zip(words, words[1:]))


@lru_cache(maxsize=1)
def _verse_words() -> Dict[str, List[Tuple[str, int]]]:
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    except Exception:
        return {}
    try:
        out: Dict[str, List[Tuple[str, int]]] = {}
        for s, a, w, n in con.execute("SELECT surahNo, ayahNo, wordText, wordNo FROM "
                                      "word_statistics ORDER BY surahNo, ayahNo, wordNo"):
            out.setdefault(f"{s}:{a}", []).append((w or "", n))
        return out
    except Exception:
        return {}
    finally:
        con.close()


def _term_evidence(disc: str, surah: int, ayah: int) -> Optional[str]:
    """content_evidence first; then the further works, under the same terms and format,
    skipping a denied term and, in the aḥkām works, one that is not beside this verse."""
    hit = content_evidence.evidence(disc, surah, ayah)
    if hit:
        return hit
    v = f"{surah}:{ayah}"
    for slug, who in _FURTHER.get(disc, ()):
        texts, shared = (content_evidence._spans(slug, surah) if (slug, who) in _APP_BALAGHA
                         else _further_texts(slug))
        text = texts.get(v, "")
        for m in content_evidence.TERMS[disc].finditer(text):
            if _DENIED.search(text[max(0, m.start() - 8):m.start()]):
                continue
            if disc in _TIED and not _beside_verse(v, text[max(0, m.start() - 150):m.end() + 150]):
                continue
            around = " ".join(text[max(0, m.start() - 40):m.end() + 40].split())
            reach = (f"passage shared by {shared[v]} verses" if shared[v] > 1
                     else "this verse's passage")
            return f"{who} · term «{m.group(0)}» · {reach} · …{around}…"
    return None


#: al-Kirmānī's passage must speak of a reading; «قرأ رسول الله» reports a recitation
_READING = content_evidence._rx(
    "قرئ", "وقرئت", "قرئت", "يقرأ", "قرأ(?! رسول)", "قراءة", "القراءة")


def _kirmani_tawjih(verse: str) -> Optional[str]:
    """al-Kirmānī on the readings (tawjih._kirmani), where the passage names a reading."""
    hit = _safe_call(tawjih._kirmani, default={}).get(verse)
    m = hit and _READING.search(content_evidence._DIAC.sub("", hit["text"]))
    if not m:
        return None
    return f"al-Kirmānī, Mafātīḥ al-Aghānī · {hit['locator']} · term «{m.group(0)}»"


def evidence(surah: int, ayah: int, *, fetch_ext: bool = False) -> Dict[str, str]:
    """discipline id → the source that gives verse-level evidence for it here."""
    v = f"{surah}:{ayah}"
    t = _ayah_tables()
    ev: Dict[str, str] = {}
    if v in _qiraat_rows():
        ev["qiraat"] = QIRAAT_SOURCE
    if v in t["irab"]:
        ev["irab"] = "quran_tafsircenter.db · ayah_content_irab"
    if v in t["tajwid"]:
        ev["tajwid"] = "quran_tafsircenter.db · ayah_content_tajweed"
    if v in t["gharib"]:
        ev["gharib"] = "quran_tafsircenter.db · word_content_meaning"
    if naskh_literature(surah, ayah)["status"] == "discussed_in_naskh_literature":
        ev["nasikh"] = "Makkī, al-Īḍāḥ / Ibn Ḥazm (quotation-confirmed) — discussed, not determined"
    for slug, who in (("aljasas", "al-Jaṣṣāṣ"), ("ahkam-ibn-alarabee", "Ibn al-ʿArabī")):
        if v in _json_verses(slug):
            ev.setdefault("ahkam", f"{who}, Aḥkām al-Qurʾān")
    for slug, (disc, who) in _APP_DISCIPLINE.items():
        if v in _app_verses(slug, surah):
            ev.setdefault(disc, f"{who} (tafsir.app store)")
    for fam in ("wujuh", "amthal"):
        if v in _confirmed_classical().get(fam, {}):
            ev[fam] = f"classical corpus · {fam} (quotation-confirmed)"

    # Deterministic local sources: committed files and the local store. They are part of
    # every offline build, so the coverage does not depend on the network being up.
    if v in _nozool_verses():
        ev.setdefault("asbab", "quran_tafsircenter.db · ayah_content_nozool (asbāb al-nuzūl)")
    if v in _asbab_static():
        ev.setdefault("asbab", "mostafaahmed97/asbab-al-nuzul-dataset")
    if _safe_call(lambda: bool((fawasil.build_verse(surah, ayah) or {}).get("letter")),
                  default=False):
        ev.setdefault("fawasil", "ʿIlm al-Fawāṣil · al-Bayān fī ʿadd āy al-Qurʾān (computed fāṣila)")
    if v in _rasm_verses():
        ev.setdefault("rasm", "quran_tafsircenter.db · word_content_rasm")
    if v in _wujuh_tasreef_verses():
        ev.setdefault("wujuh", "Yaḥyā b. Sallām, al-Taṣārīf (Turath 11783)")
    if _safe_call(lambda: bool(mutashabih.for_verse(surah, ayah).get("pairs")), default=False):
        ev.setdefault("mutashabih_lafz", "core/mutashabih · mutashābih lafẓī pairs")
    if (_safe_call(lambda: bool(waqf.pauses(surah, ayah)), default=False)
            or _safe_call(lambda: bool(waqf_marks.marks(surah, ayah)), default=False)):
        ev.setdefault("waqf", "quran_tafsircenter.db · ayah_content_tajweed (waqf statements; marks)")
    if v in _safe_call(waqf_tiers.by_verse, default={}):
        ev.setdefault("waqf", "al-Sarrāj, Manāzil al-Qurʾān fī l-Wuqūf (Turath 30187)")
    if _tanzil_sura().get(surah):
        ev.setdefault("makki_madani", "tanzil/quran_data.js — surah type (Meccan/Medinan)")
        ev.setdefault("asmaa_suwar", "tanzil/quran_data.js — surah name")
    if v in _sajda_verses():
        ev.setdefault("adab_tilawah", "tanzil/quran_data.js — Sajda rows")
    if surah in _sura_fadael():
        ev.setdefault("fadail", "quran_tafsircenter.db · surah_content.surahFadael (surah-level)")
    # General works: the passage must use the subject's own terms (content_evidence).
    for disc in content_evidence.SOURCES:
        hit = _term_evidence(disc, surah, ayah)
        if hit:
            ev.setdefault(disc, hit)
    for field in ("maani", "bayan", "badi"):
        if field in ev:
            ev.setdefault("balagha", ev[field])
        ev.pop(field, None)  # carried per field in the layers block
    qisas = _confirmed_classical().get("qisas", {})
    if v in qisas:
        ev["qisas"] = "classical corpus · qisas (quotation-confirmed)"

    # New-source evidence (alqurancloud, spa5k, tanzil, asbab, heq) is network data:
    # opt-in only, so an offline build stays deterministic. The agentic runner passes
    # fetch_ext=True.
    if fetch_ext:
        for disc, source in evidence_from_fetch(surah, ayah).items():
            if disc not in content_evidence.GATED:
                ev.setdefault(disc, source)

    return ev


def extend_reception(rec: Dict[str, Any], ev: Dict[str, str]) -> Dict[str, Any]:
    """Add store evidence to a reception block built from citations; never remove."""
    covered = sorted(set(rec.get("disciplinesCovered") or []) | set(ev))
    per = dict(rec.get("perDiscipline") or {})
    for d in ev:
        per[d] = "covered"
    rec["disciplinesCovered"] = covered
    rec["disciplinesSilent"] = [d for d in per if per[d] != "covered"]
    rec["perDiscipline"] = per
    rec["evidenceFromStores"] = dict(sorted(ev.items()))
    return rec


# ── the compact layers block ─────────────────────────────────────────────────────────
@lru_cache(maxsize=4)
def _lexicon(slug: str) -> Dict[str, Any]:
    p = JSON_STORE / "lexicons" / f"{slug}.json"
    return json.loads(p.read_text("utf-8"))["entries"] if p.is_file() else {}


@lru_cache(maxsize=1)
def _verse_roots() -> Dict[str, List[str]]:
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    except Exception:
        return {}
    try:
        out: Dict[str, List[str]] = {}
        for s, a, r in con.execute("SELECT surahNo, ayahNo, coalesce(root,'') FROM "
                                   "word_statistics ORDER BY surahNo, ayahNo, wordNo"):
            if r:
                out.setdefault(f"{s}:{a}", []).append(r)
        return out
    except Exception:
        return {}
    finally:
        con.close()


def _safe_call(fn, *args, default=None, **kwargs):
    """Call fn gracefully; return default on any exception (DB absent, file missing, etc.)."""
    try:
        return fn(*args, **kwargs)
    except Exception:
        return default


#: layers whose subject the general commentaries name in their own words (content_evidence)
_BY_DISCIPLINE = {"Tafsīr ʿAqadī / Kalāmī": "aqadi", "Jadal wa Barāhīn": "jadal",
                  "ʿĀmm / Khāṣṣ": "amm_khass", "Manṭūq / Mafhūm": "mantuk_mafhum"}


@lru_cache(maxsize=1)
def _layer_sources() -> Dict[str, Dict[str, str]]:
    """Built by tools/build_layer_sources.py; a missing file leaves those layers unmodelled."""
    f = Path(__file__).resolve().parents[1] / "data" / "layer_sources.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


@lru_cache(maxsize=1)
def _book_evidence() -> Dict[str, Dict[str, str]]:
    """layer name -> verse -> the named book, its page, and that it quotes the verse.

    Built by tools/build_book_evidence.py. A verse no book quotes, or one whose quotation
    fits several verses, gets nothing: the cell stays unmodelled, never "silent"."""
    f = Path(__file__).resolve().parents[1] / "data" / "book_evidence_snapshot.json"
    if not f.is_file():
        return {}
    snap = json.loads(f.read_text(encoding="utf-8"))
    out: Dict[str, Dict[str, str]] = {}
    for verse, entries in snap["verses"].items():
        for e in entries:
            name = TAXONOMY[e["layer"] - 1]["name"]
            where = "/".join(str(x) for x in (e["vol"], e["page"]) if x is not None)
            took = "quotes the verse" if e["quote"] else "heads a section with the verse"
            out.setdefault(name, {})[verse] = f"{snap['books'][str(e['book'])]['name']} · {where} {took}"
    return out


def sourced(surah: int, ayah: int) -> Dict[str, str]:
    """layer name -> the source that addresses that subject at this verse."""
    v = f"{surah}:{ayah}"
    out = {name: hits[v] for name, hits in _layer_sources().items() if v in hits}
    for name, hits in _book_evidence().items():
        if v in hits:
            out.setdefault(name, hits[v])
    for name, disc in _BY_DISCIPLINE.items():
        if e := _term_evidence(disc, surah, ayah):
            out[name] = e
    if "Tawjīh al-Qirāʾāt" not in out and (e := _kirmani_tawjih(v)):
        out["Tawjīh al-Qirāʾāt"] = e
    return out


def layers_block(surah: int, ayah: int, *, fetch_ext: bool = False) -> Dict[str, Any]:
    v = f"{surah}:{ayah}"

    fs = _safe_call(fawasil.surah, surah, default={
        "disputed": [], "source": None, "surah": surah})
    taw = _safe_call(tawjih.for_verse, surah, ayah, default={
        "status": "unavailable", "notes": [], "kirmani": None})

    lex: Dict[str, Dict[str, Optional[str]]] = {}
    for slug in ("mufradat-ragheb", "maqayees", "lisan", "qamoos"):
        ents = _lexicon(slug)
        if ents:
            lex[slug] = {r: (ents.get(r) or {}).get("headword")
                         for r in dict.fromkeys(_verse_roots().get(v, []))}

    fawasil_block = _safe_call(
        lambda: {**fawasil.build_verse(surah, ayah),
                 "disputedHere": [d for d in fs["disputed"] if d["ayah"] == ayah],
                 "source": fawasil.SOURCE.get("work") if hasattr(fawasil, "SOURCE") else None},
        default={"unavailable": True})

    waqf_positions = _safe_call(
        lambda: [{k: p[k] for k in ("position", "polarity", "tier")}
                 for p in waqf.pauses(surah, ayah)],
        default=[])

    waqf_marks_data = _safe_call(
        lambda: [{k: m[k] for k in ("afterWord", "wordIndex", "id", "sign")}
                 for m in waqf_marks.marks(surah, ayah)],
        default=[])

    mutashabih_data = _safe_call(mutashabih.for_verse, surah, ayah,
                                 default={"pairs": [], "repeatedIn": []})
    usul_data = _safe_call(usul_signals.for_verse, surah, ayah,
                           default={"signals": []})

    waqf_tier_rows = _safe_call(
        lambda: [{"phrase": t["phrase"], "tier": t["tier"],
                  "byReference": t["byReference"], "locator": t["locator"]}
                 for t in (_safe_call(waqf_tiers.by_verse, default={}) or {}).get(v, [])],
        default=[])

    _div = _safe_call(_division_tables, default={}) or {}
    divisions = ({name: _division_of(rows, surah, ayah) for name, rows in _div.items()}
                 if _div else {})

    return {
        "note": "classifications and locators only; texts are in the stores (core/layers)",
        "fawasil": fawasil_block,
        "tawjih": {"status": taw["status"],
                   "notes": [{"word": n["word"], "tawjih": n["tawjih"]} for n in taw.get("notes", [])],
                   "kirmaniLocator": (taw.get("kirmani") or {}).get("locator")},
        "waqfPositions": waqf_positions,
        "waqfMarks": waqf_marks_data,
        "waqfTiers": waqf_tier_rows,
        "divisions": divisions,
        "qiraatFeatures": _safe_call(qiraat_features, surah, ayah, default={}),
        "balaghaTerms": {f: e for f in ("maani", "bayan", "badi")
                         if (e := _term_evidence(f, surah, ayah))},
        "sourced": sourced(surah, ayah),
        "mutashabihLafzi": {
            "pairs": [{"with": p["b"] if p["a"] == v else p["a"], "ratio": p["ratio"],
                       "types": sorted({d["type"] for d in p["differences"]})}
                      for p in mutashabih_data.get("pairs", [])],
            "repeatedIn": mutashabih_data.get("repeatedIn", []),
            "explanation": None},
        "usulFormSignals": [{k: x.get(k) for k in ("signal", "category", "word", "formula")}
                            for x in usul_data.get("signals", [])],
        "naskhLiterature": _safe_call(naskh_literature, surah, ayah,
                                      default={"status": "unavailable"}),
        "ahkamWorks": {slug: _json_verses(slug).get(v)
                       for slug in ("aljasas", "ahkam-ibn-alarabee")},
        "lexiconHeadwords": lex,
        # New-source data: alqurancloud rasm, spa5k tafsīr texts, tanzil metadata,
        # asbāb al-nuzūl, mutashābih, HEQ tajweed.  Keys are DISCIPLINES ids.
        # Present only when at least one source returned data for the verse.
        "ext": (fetch_verse(surah, ayah) or None) if fetch_ext else None,
    }
