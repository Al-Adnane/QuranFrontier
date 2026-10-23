"""Kalimat (api.kalimat.dev) — the retrieval index behind Ansari's hadith search, keyed.

Ansari's `search_hadith` tool routes to Kalimat and returns its `grade_en`. Until now this
model could only reach it indirectly, through a model's prose, which is why pointers had to
be verified against the collections. With a key the index is queried directly, and a hadith
record arrives with its own metadata (matn, isnād, grade, source book) rather than as prose.

Endpoints (OpenAPI 3.0, /api/v2/openapi.json):

    GET /api/v2/search         full search: quran | sunnah | azkar, semantic or by reference
    GET /api/v2/quick-search   autocomplete
    GET /api/v2/filters/sunnah filter values (books, grades)

Auth: header ``X-Api-Key``. The key is read from the environment (``KALIMAT_API_KEY``); it is
never written to a file in this repo and never logged.

What a hit means for the model: a Kalimat result is an INDEX record, not a manuscript. It is
citable only when it names the collection, the hadith number and the grade — the same bar
`hadith_ref` applies. What it improves is the lookup: "Muslim 1091" can now be questioned
directly instead of inferred by content search after a model guessed wrong.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE = "https://api.kalimat.dev/api/v2"
ALLOWED_HOST = "api.kalimat.dev"
ENV_KEY = "KALIMAT_API_KEY"
ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class KalimatError(RuntimeError):
    pass


_ENV_LOADED = False


def _load_dotenv() -> None:
    """Read the repository's .env once, without importing a third-party loader.

    The key lives in a gitignored .env at mode 0600. Without this, every caller had to
    export the variable by hand and `available()` reported False while the key was sitting
    on disk — a false negative that reads as "no access" when the access exists.
    """
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True
    for candidate in (ROOT_ENV, ROOT_ENV.parent / ".env"):
        if not candidate.is_file():
            continue
        for line in candidate.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


def _key() -> str:
    _load_dotenv()
    k = os.environ.get(ENV_KEY, "").strip()
    if not k:
        raise KalimatError(f"{ENV_KEY} is not set")
    return k


def _validate(url: str) -> None:
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise KalimatError(f"refusing non-allowlisted URL: {url}")


def search(query: str, *, content_type: Optional[str] = None, num_results: int = 20,
           start: int = 0, get_text: bool = True, get_metadata: bool = True,
           user_lang: str = "ar", hadith_books: Optional[List[str]] = None,
           hadith_grades: Optional[List[str]] = None) -> Dict[str, Any]:
    """One search call. `content_type` is 'quran', 'sunnah' or 'azkar' (None = all)."""
    params: Dict[str, Any] = {"query": query, "numResults": str(num_results),
                              "start": str(start), "getText": str(get_text).lower(),
                              "getMetadata": str(get_metadata).lower()}
    if user_lang:                       # Arabic first: Kalimat indexes Arabic,
        params["userLang"] = user_lang    # so asking for English only adds a translation round trip
    if content_type:
        params["contentType"] = content_type
    if hadith_books:
        params["hadithSourceBook"] = ",".join(hadith_books)
    if hadith_grades:
        params["hadithGrade"] = ",".join(hadith_grades)
    url = f"{BASE}/search?" + urllib.parse.urlencode(params)
    _validate(url)
    req = urllib.request.Request(url, headers={
        "X-Api-Key": _key(), "Accept": "application/json",
        "User-Agent": "cqrf-probe/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        raise KalimatError(f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:200]}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise KalimatError(f"transport: {exc}") from exc
    data = d.get("data") or {}
    results = data.get("results") or []
    return {
        "query": query, "contentType": content_type,
        "total": data.get("total_results_num"),
        "results": [normalise(r) for r in results],
        "raw_count": len(results),
        "source": "api.kalimat.dev/api/v2/search",
    }


def normalise(r: Dict[str, Any]) -> Dict[str, Any]:
    """Flatten one hit to what the model needs, keeping the raw fields under `raw`."""
    return {
        "id": r.get("id"),
        "type": r.get("type") or "quran_verse",
        "text": (r.get("text") or "").strip(),
        "translation": (r.get("translatedText") or "").strip(),
        "matn": r.get("matnAr"),
        "isnad": r.get("isnadAr"),
        "grade": r.get("gradeAr") or r.get("gradeEn") or r.get("grade"),
        "sourceBook": r.get("sourceBook") or r.get("bookName"),
        "chapter": r.get("chapter") or r.get("chapterName"),
        "hadithNumber": r.get("hadithNumber") or r.get("hadith_number"),
        "raw": r,
    }


def verse(surah: int, ayah: int, **kw: Any) -> Dict[str, Any]:
    """A verse by direct reference — the index resolves '2:60' to the verse id."""
    return search(f"{surah}:{ayah}", content_type="quran", **kw)


def hadith(query: str, *, books: Optional[List[str]] = None,
           grades: Optional[List[str]] = None, num_results: int = 20) -> Dict[str, Any]:
    """Hadith search with the filter surface Kalimat exposes."""
    return search(query, content_type="sunnah", num_results=num_results,
                  hadith_books=books, hadith_grades=grades)


def hadith_filters() -> Dict[str, Any]:
    url = f"{BASE}/filters/sunnah"
    _validate(url)
    req = urllib.request.Request(url, headers={"X-Api-Key": _key(),
                                               "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        raise KalimatError(f"HTTP {exc.code}") from exc


def available() -> bool:
    _load_dotenv()
    return bool(os.environ.get(ENV_KEY, "").strip())


# ---------------------------------------------------------------------------
# Cross-language matching.
#
# Kalimat indexes Arabic only. A claim written in English ("Allah has not created anything
# more magnificent than Ayat al-Kursi") scores 0.00 against the Arabic matn even when the
# hadith is exactly right — measured, not assumed: Tirmidhi 3009 came back first for the
# query and still scored zero. So a claim is aligned to Arabic before it is compared.
#
# Arabic first, always.
#
# The pipeline default is Arabic end to end, because every source in this model is Arabic:
# the matn is Arabic, the tafsīr is Arabic, the qirāʾāt and iʿrāb are Arabic. Translating a
# claim INTO a source language, scoring it, and translating the answer back costs two model
# round trips and adds a failure mode (measured: a perfect alignment scored 0.00 until the
# scorer learned to see Arabic at all).
#
# So the comparison is claim-in, claim-out in ONE language, and the only reason a conversion
# exists is a caller who brought an English paraphrase. Even then it is a single step — to
# Arabic, the indexed language — never a round trip.
def arabic_alignment(english_claim: str) -> Optional[str]:
    try:
        from ..tools import ansari_probe as probe
    except Exception:                                   # noqa: BLE001
        return None
    q = ("This is a paraphrase of a hadith. Find the hadith it describes and reply with ONLY "
         "the Arabic wording of the part that corresponds to the paraphrase, using the "
         "hadith's own words (for example أعظم من آية الكرسي) as they appear in the "
         "collections. No translation commentary, no explanation, no quotation marks.\n"
         "Paraphrase: " + english_claim)
    try:
        r = probe.ask(q, timeout=90)
    except Exception:                                   # noqa: BLE001
        return None
    t = (r.get("answer") or "").strip()
    # Ansari streams its reasoning into the same reply ("I found the hadith. Now let me
    # search ..."), so take the last line that is actually Arabic rather than the whole text.
    candidates = [ln.strip() for ln in t.splitlines() if ln.strip()]
    arabic = [ln for ln in candidates
              if sum(1 for c in ln if "\u0600" <= c <= "\u06ff") >= 6]
    if not arabic:
        return None
    line = arabic[-1].strip(" .:،\"'")
    return line or None


def arabic_claim(claim: str) -> str:
    """Return the claim in Arabic so it can be compared with an Arabic matn."""
    if not claim:
        return claim
    arabic_chars = sum(1 for c in claim if "\u0600" <= c <= "\u06ff")
    if arabic_chars >= max(4, len(claim) // 4):
        return claim
    return arabic_alignment(claim) or claim
