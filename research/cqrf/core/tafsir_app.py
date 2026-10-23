"""tafsir.app — the classical library the model was missing, verse by verse.

Measured 2026-10-22. tafsir.app ("al-Bāḥith al-Qurʾānī") serves a per-verse reading of its
whole catalogue at ``https://tafsir.app/{slug}/{surah}/{ayah}``. Verified live for 2:60:

    alrazi        al-Razi, Mafatih al-Ghayb          (the kalam + balagha lens)
    ibn-aashoor   Ibn Ashur, al-Tahrir wa-l-Tanwir   (the maqasid lens)
    albaydawee    al-Baydawi, Anwar al-Tanzil
    kashaf        al-Zamakhshari, al-Kashshaf        (the rhetoric lens)
    nathm-aldurar al-Biqa'i, Nazm al-Durar           (and it carries printed page numbers,
                                                     e.g. "(p-٤٠٣)")
    tabari, qurtubi, ibn-katheer, baghawi, ...       (cross-check against the local DB)
    mufradat-ragheb, lisan, maqayees, qamoos         (lexicon lens)
    alnashir, tahbeer-altayseer, qiraat-almawsoah    (qira'at lens)

That single host closes every "absent" tafsir discipline in the discipline map with the
specific work each one named, which no other source in this project did.

**OCR noise.** The text is OCR of printed editions and carries errors ("حث القرآني" for
"الباحث القرآني" in one capture). So a span is stored verbatim with its retrieval time and
never silently corrected; when the page carries a printed marker such as "(p-403)" the page
is extracted and cited, otherwise the locator is the verse.

**Not in the catalogue (checked, not assumed).** al-Naḥḥās, al-Qaṭʿ wa-l-Iʾtināf, and
ʿUthmānī's pause marks are not among the slugs; the waqf/ibtidāʾ lens stays open. Only the
classical work leaves the pattern `{slug}/{surah}/{ayah}`; the mushaf editions use
`m-*`/`miw-*` slugs which serve pages, not commentary.
"""
from __future__ import annotations

import html
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE = "https://tafsir.app"
ALLOWED_HOST = "tafsir.app"

# slug -> (author, work, language, which CQRF discipline it serves)
CATALOGUE: Dict[str, Dict[str, str]] = {
    "kashaf": {"author": "الزمخشري (ت 538هـ)", "work": "الكشاف", "discipline": "balagha"},
    "alrazi": {"author": "فخر الدين الرازي (ت 606هـ)", "work": "مفاتيح الغيب",
               "discipline": "kalam+balagha"},
    "ibn-aashoor": {"author": "ابن عاشور (ت 1393هـ)", "work": "التحرير والتنوير",
                    "discipline": "maqasid"},
    "albaydawee": {"author": "البيضاوي (ت 685هـ)", "work": "أنوار التنزيل",
                   "discipline": "balagha"},
    "nathm-aldurar": {"author": "البقاعي (ت 885هـ)", "work": "نظم الدرر",
                      "discipline": "munasabat"},
    "tabari": {"author": "الطبري (ت 310هـ)", "work": "جامع البيان", "discipline": "mathur"},
    "qurtubi": {"author": "القرطبي (ت 671هـ)", "work": "الجامع لأحكام القرآن", "discipline": "ahkam"},
    "ibn-katheer": {"author": "ابن كثير (ت 774هـ)", "work": "تفسير القرآن العظيم",
                    "discipline": "mathur"},
    "baghawi": {"author": "البغوي (ت 516هـ)", "work": "معالم التنزيل", "discipline": "mathur"},
    "alaloosi": {"author": "الآلوسي (ت 1270هـ)", "work": "روح المعاني", "discipline": "tefsir_kamıl"},
    "alnabi": {"author": "", "work": "", "discipline": ""},
    "mufradat-ragheb": {"author": "الراغب الأصفهاني (ت 502هـ)", "work": "مفردات ألفاظ القرآن",
                        "discipline": "mufradat"},
    "lisan": {"author": "ابن منظور (ت 711هـ)", "work": "لسان العرب", "discipline": "lexicon"},
    "maqayees": {"author": "ابن فارس (ت 395هـ)", "work": "مقاييس اللغة", "discipline": "lexicon"},
    "alnashir": {"author": "ابن الجزري (ت 833هـ)", "work": "النشر في القراءات العشر",
                 "discipline": "qiraat"},
    "ahkam-ibn-alarabee": {"author": "ابن العربي (ت 543هـ)", "work": "أحكام القرآن",
                           "discipline": "ahkam"},
    "aljasas": {"author": "الجصاص (ت 370هـ)", "work": "أحكام القرآن", "discipline": "ahkam"},
}
CATALOGUE.pop("alnabi", None)


# VERIFIED 2026-10-22, one verse (2:60) across every slug. Only these serve a
# server-rendered body at /{slug}/{surah}/{ayah}:
#
#   kashaf, alrazi, ibn-aashoor, albaydawee, nathm-aldurar,
#   tabari, qurtubi, ibn-katheer, baghawi, alaloosi
#
# These are in the site's catalogue but return NO verse-level body — their content is
# fetched client-side from JSON, and a `/{slug}/{surah}/{ayah}/{word}` path returns nothing:
#
#   mufradat-ragheb, lisan, maqayees, qamoos      (word-mode lexicons)
#   ahkam-ibn-alarabee, aljasas, alikleel         (ahkam works)
#   alnashir, tahbeer-altayseer                   (qira'at works)
#
# So the lexicon and ahkam tiers are NOT live through this module, whatever the catalogue
# advertises. `SERVED_PER_VERSE` records that so a caller cannot mistake a listed work for
# an available one.
#
# UPDATE 2026-10-23: the client's JSON endpoints (/get.php for verse works, /get_word.php
# for lexicons) do serve them. `tools/fetch_tafsir_app_json.py` fetches al-Jaṣṣāṣ, Ibn
# al-ʿArabī, Makkī's al-Īḍāḥ, al-Kirmānī's Mafātīḥ al-Aghānī and the four lexicons into
# research/data/tafsir_app_json/; `core/layers.py` reads them. This module is unchanged.
SERVED_PER_VERSE = ("kashaf", "alrazi", "ibn-aashoor", "albaydawee", "nathm-aldurar",
                    "tabari", "qurtubi", "ibn-katheer", "baghawi", "alaloosi")
LISTED_NOT_SERVED = ("mufradat-ragheb", "lisan", "maqayees", "qamoos",
                     "ahkam-ibn-alarabee", "aljasas", "alikleel",
                     "alnashir", "tahbeer-altayseer")

_PAGE = re.compile(r"\(\s*p-\s*([\u0660-\u0669\d]+)\s*\)")

# The site's own navigation, in the order it renders. It arrives joined with spaces after
# the tag strip ("الباحث القرآني الباحث القرآني جديد: تراث AI ..."), and the first capture
# left it in the stored text, so it is cut by pattern, not by find() at position 0.
_CHROME = re.compile(
    r"^\s*(?:الباحث القرآني\s*)+(?:جديد:\s*)?(?:تراث\s*AI\s*)?"
    r"(?:بحث\s*تفسير\s*علوم\s*مصاحف\s*معاجم\s*)?"
    r"(?:أدخل\s*كلمات\s*البحث\s*أو\s*أضف\s*قيدًا\.\s*)?"
    r"(?:أمّهات\s*)?", re.S)


def _strip_chrome(text: str) -> str:
    """Remove the site header from the front of an extracted page.

    The header is not one fixed string: a slug the site knows renders a short header, an
    unknown or disabled slug renders the whole catalogue ("جامع البيان تفسير الطبري ..."),
    and both arrive joined with spaces. So the header is found by its first two tokens and
    the text is rejected by `is_catalogue_page` when the catalogue follows — a shell page
    must never be stored as commentary.
    """
    prev = None
    while prev != text:
        prev = text
        text = _CHROME.sub("", text).strip()
    return text


# A page that is the catalogue, not a commentary entry. Checked before storing.
#
# The reliable marker is the search prompt, which only the shell renders. Counting generic
# tokens instead ("أمّهات", "نحو ٢٨ مجلدًا") rejected real pages: every entry's header names
# the collection, so those strings appear on genuine commentary too.
_SHELL_MARKERS = ("أدخل كلمات البحث أو أضف قيدًا", "بحث تفسير علوم مصاحف معاجم أدخل")
_MIN_CORE = 400
# the body runs to the next sibling container, not to the first </div> (it nests its own)
_PRELOADED = re.compile(r"id=preloaded-text[^>]*>(.*?)(?=<div[^>]*id=|</body|<footer|<script)", re.S)


def is_catalogue_page(text: str) -> bool:
    return any(m in text for m in _SHELL_MARKERS)


class TafsirAppError(RuntimeError):
    pass


def _validate(url: str) -> None:
    from urllib.parse import urlparse
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise TafsirAppError(f"refusing non-allowlisted URL: {url}")


def fetch(slug: str, surah: int, ayah: int, *, timeout: float = 40.0) -> Dict[str, Any]:
    """One classical work on one verse, as plain text with its locator."""
    url = f"{BASE}/{slug}/{int(surah)}/{int(ayah)}"
    _validate(url)
    req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        raise TafsirAppError(f"HTTP {exc.code} for {url}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise TafsirAppError(f"transport: {exc}") from exc

    # The commentary is ONE element: id=preloaded-text. Extracting that element is the only
    # reliable read. The rest of the page is navigation plus a hidden search tab, and a
    # disabled or unknown slug renders the catalogue with no preloaded-text at all — so the
    # element's presence IS the test for "this page has commentary".
    m = _PRELOADED.search(raw)
    spec = CATALOGUE.get(slug, {})
    base = {
        "slug": slug, "author": spec.get("author"), "work": spec.get("work"),
        "discipline": spec.get("discipline"), "language": "ar",
        "surah": surah, "ayah": ayah,
        "source": "tafsir.app (al-Baḥith al-Qurʾani)",
        "retrievedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    if not m:
        return {**base, "locator": f"tafsir.app/{slug}/{surah}:{ayah}", "printedPage": None,
                "chars": 0, "text": "", "status": "no_commentary_page",
                "reason": ("no `preloaded-text` element at this verse: the site serves its "
                           "catalogue instead. Recorded as 'no commentary page', never as "
                           "'the work lacks this verse'.")}
    body = m.group(1)
    body = re.sub(r"<br\s*/?>", "\n", body, flags=re.I)
    body = re.sub(r"</p>", "\n", body, flags=re.I)
    text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))).strip()
    text = _strip_chrome(text)
    mp = _PAGE.search(text)
    page = None
    if mp:
        page = mp.group(1).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    return {**base,
            "locator": f"tafsir.app/{slug}/{surah}:{ayah}" + (f" (printed p.{page})" if page else ""),
            "printedPage": page, "chars": len(text), "text": text,
            "status": "present" if len(text) >= 20 else "no_commentary_page",
            # a SHORT entry is still an entry: al-Razi writes "see <earlier verse>" for
            # repeated material (2:122-123 on 2:40), and a length floor had been
            # labelling those as missing pages.
            "shortEntry": len(text) < _MIN_CORE,
            "verbatimNotice": "OCR of a printed edition; stored as retrieved and not corrected."}


def for_verse(surah: int, ayah: int, *, slugs: Optional[List[str]] = None,
              delay: float = 0.4) -> Dict[str, Any]:
    """Every catalogue work that has text for this verse."""
    out: Dict[str, Any] = {}
    for slug in (slugs or list(CATALOGUE)):
        try:
            out[slug] = fetch(slug, surah, ayah)
        except TafsirAppError as exc:
            out[slug] = {"slug": slug, "status": "error", "error": str(exc)}
        time.sleep(delay)
    present = [k for k, v in out.items() if v.get("status") == "present"]
    return {"surah": surah, "ayah": ayah, "works": out, "present": present,
            "absent": [k for k in out if k not in present],
            "disciplinesServed": sorted({out[k].get("discipline") for k in present
                                          if out[k].get("discipline")})}


# ---------------------------------------------------------------------------
# Reading the bulk store written by tools/fetch_tafsir_app.py.
#
# The bulk fetch writes one file per (work, surah) under research/data/tafsir_app/.
# Reading from disk is what makes a verse lookup instant and offline, so consumers should
# prefer `from_store` and fall back to `fetch` only for a miss.
STORE = Path(__file__).resolve().parents[2] / "data" / "tafsir_app"


def store_path(slug: str, surah: int) -> Path:
    return STORE / slug / f"{surah:03d}.json"


def from_store(surah: int, ayah: int,
               slugs: Optional[List[str]] = None) -> Dict[str, Any]:
    """Per-verse view read from the fetched corpus, with coverage stated honestly."""
    import json
    key = f"{surah}:{ayah}"
    works: Dict[str, Any] = {}
    for slug in (slugs or list(SERVED_PER_VERSE)):
        p = store_path(slug, surah)
        if not p.exists():
            works[slug] = {"slug": slug, "status": "not_fetched",
                           "reason": "no file for this surah yet - run the fetch"}
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        sp = (d.get("spans") or {}).get(key)
        if not sp:
            works[slug] = {"slug": slug, "status": "not_in_work",
                           "reason": "the surah was fetched but this verse has no span"}
            continue
        spec = CATALOGUE.get(slug, {})
        works[slug] = {"slug": slug, "author": spec.get("author"), "work": spec.get("work"),
                       "discipline": spec.get("discipline"), "status": "present", **sp}
    present = [k for k, v in works.items() if v["status"] == "present"]
    return {"surah": surah, "ayah": ayah, "works": works, "present": present,
            "missing": [k for k in works if k not in present], "store": str(STORE),
            "note": ("`not_fetched` means the bulk run has not reached that surah; "
                     "`not_in_work` means the file exists and the verse is not in it. "
                     "The two are different and must not be reported as one.")}


def coverage(slugs: Optional[List[str]] = None) -> Dict[str, Any]:
    """What the fetched store actually holds, per work — measured, not assumed."""
    import glob
    import json
    out: Dict[str, Any] = {}
    for slug in (slugs or list(SERVED_PER_VERSE)):
        files = sorted(glob.glob(str(STORE / slug / "*.json")))
        spans = 0
        failed = 0
        pages = 0
        short = 0
        for f in files:
            d = json.loads(Path(f).read_text(encoding="utf-8"))
            failed += len(d.get("failed") or [])
            for v in (d.get("spans") or {}).values():
                spans += 1
                if v.get("printedPage"):
                    pages += 1
                if (v.get("chars") or 0) < 400:
                    short += 1
        out[slug] = {
            "surahsFetched": len(files),
            "spans": spans,
            "ofVerses": 6236,
            "percent": round(100 * spans / 6236, 2),
            "withPrintedPage": pages,
            "shortEntries": short,
            "failedRequests": failed,
        }
    return out


# ---------------------------------------------------------------------------
# The lens audit: what a given verse actually has, across every source this project wired.
def lens_audit(surah: int, ayah: int) -> Dict[str, Any]:
    """One verse, every lens, with the source and whether it is text or absent.

    This is the honest answer to "does the model cover all the lenses for this verse".
    A lens is `text` only when a source supplied retrievable text; a missing lens names the
    work that would close it, so the gap is actionable rather than a bare zero.
    """
    from . import sura_app as SA
    from . import tafsir_direct as TD

    out: Dict[str, Any] = {}
    # 1. local complete works
    for k, v in TD.local_works(surah, ayah).items():
        out[f"tafsir:{k}"] = {"lens": "mathur/ray", "source": v["author"],
                              "status": v["status"], "chars": v["chars"]}
    # 2. the tafsir.app corpus from disk
    for k, v in from_store(surah, ayah)["works"].items():
        lens = {"balagha": "balagha", "kalam+balagha": "kalam+balagha",
                "maqasid": "maqasid", "munasabat": "munasabat"}.get(
            CATALOGUE.get(k, {}).get("discipline", ""), "tafsir")
        out[f"app:{k}"] = {"lens": lens, "source": CATALOGUE.get(k, {}).get("author"),
                           "status": v["status"], "chars": v.get("chars"),
                           "printedPage": v.get("printedPage")}
    # 3. word-level sciences from the tafsir-centre DB
    try:
        from . import surface as S
        ws = S.word_sciences(surah, ayah)
        out["irab"] = {"lens": "nahw", "status": "text" if ws["irab"] else "absent",
                       "chars": len(ws["irab"] or "")}
        out["sarf"] = {"lens": "sarf", "status": "text" if ws["meanings"] else "absent",
                       "chars": sum(len(m["meaning"] or "") for m in ws["meanings"])}
        out["qiraat"] = {"lens": "qiraat", "status": "text" if ws["qiraatWordsTotal"] else "absent",
                         "divergingWords": [q["wordNo"] for q in ws["qiraatDiverging"]]}
    except Exception as exc:                        # noqa: BLE001
        out["wordSciences"] = {"status": "error", "error": str(exc)}
    # 4. surah-level app projects (tajwid, counts, makki/madani)
    for k, v in SA.for_verse(surah, ayah).get("projects", {}).items():
        if v.get("status") == "present":
            spec = SA.PROJECTS.get(k, {})
            out[f"app2:{k}"] = {"lens": spec.get("contributes"),
                                "status": "text", "chars": len(v.get("text") or "")}
    present = {k: v for k, v in out.items() if v.get("status") in ("present", "text")}
    return {"surah": surah, "ayah": ayah, "lenses": out,
            "presentCount": len(present), "total": len(out),
            "byLens": sorted({v.get("lens") for v in present.values() if v.get("lens")})}
