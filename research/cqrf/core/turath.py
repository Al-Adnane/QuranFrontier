"""Turath.io — the classical corpus as a full-text API, which closes the last five gaps.

Found by exhausting the search space rather than declaring it closed. `api.turath.io` is an
**unauthenticated** full-text search over the shamela-derived classical corpus. It returns,
per hit:

    book_id, author_id, cat_id,
    meta: {book_name, author_name, page, vol, page_id, headings[]},
    text: the passage

That covers the five disciplines we had recorded as unreachable:

    al-Wujūh wa-l-Naẓāʾir   hits include Yaḥyā b. Sallām's al-Taṣārīf, al-Dāmghānī, Ibn al-Jawzī
    al-Nāsikh wa-l-Mansūkh  Abū ʿUbayd, al-Naḥḥās, Ibn al-Jawzī
    Amthāl al-Qurʾān        al-Ḥakīm al-Tirmidhī, Ibn al-Qayyim, al-Māwardī
    Qiṣaṣ al-Qurʾān         Ibn Kathīr, al-Thaʿlabī
    ʿIlm al-Fawāṣil         al-Dānī's al-Bayān, al-Shāṭibī's Nāẓimat al-Zuhr

**What this is, and is not.** It is a *search index over published editions*. Every hit
carries `book_name`, `author_name`, `vol` and `page`, so a passage is citable. It is NOT a
per-verse structured dataset: there is no "naskh label for 2:237" field. So these
disciplines enter the model as **cited passages retrieved by query**, at Level 2, with
locator — never as a computed per-verse flag.

That distinction is the whole point: a naskh determination is school-dependent (Ibn Ḥazm
counts 5–6 cases, expansive lists hundreds), so a per-verse boolean would be a category
error. A cited passage with volume and page is not.

Licence: Turath.io serves publicly without a key; requests are rate-limited politely and
every record carries its provenance. Do not bulk-mirror; query what is needed.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

API = "https://api.turath.io"
SEARCH = f"{API}/search"
BOOK = f"{API}/book"
UA = "Mozilla/5.0 (cqrf research index; polite)"

# the five disciplines, with the query that retrieves each and the works to expect
DISCIPLINE_QUERIES = {
    "wujuh": {"query": "الوجوه والنظائر", "expect": [
        "التصاريف لتفسير القرآن", "الوجوه والنظائر", "نزهة الأعين النواظر"]},
    "naskh": {"query": "الناسخ والمنسوخ", "expect": [
        "الناسخ والمنسوخ", "نواسخ القرآن"]},
    "amthal": {"query": "أمثال القرآن", "expect": [
        "أمثال القرآن", "الفوائد المشوقة"]},
    "qisas": {"query": "قصص القرآن", "expect": [
        "قصص الأنبياء", "البداية والنهاية"]},
    "fawasil": {"query": "عد آي القرآن", "expect": [
        "البيان في عد آي القرآن", "عقد الدرر"]},
}


class TurathError(RuntimeError):
    pass


def _validate(url: str) -> None:
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.hostname not in ("api.turath.io", "api-dev.turath.io"):
        raise TurathError(f"refusing non-allowlisted URL: {url}")


def _get(url: str, *, retries: int = 2) -> Any:
    _validate(url)
    last: Optional[Exception] = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                       "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            last = exc
            if attempt < retries:
                time.sleep(1.0 + attempt)
    raise TurathError(f"request failed: {type(last).__name__}: {last}")


def _parse_meta(hit: Dict[str, Any]) -> Dict[str, Any]:
    meta = hit.get("meta")
    if isinstance(meta, str):
        try:
            meta = json.loads(meta)
        except ValueError:
            meta = {}
    meta = meta or {}
    return {
        "bookId": hit.get("book_id"),
        "authorId": hit.get("author_id"),
        "bookName": meta.get("book_name"),
        "authorName": meta.get("author_name"),
        "volume": meta.get("vol"),
        "page": meta.get("page"),
        "pageId": meta.get("page_id"),
        "headings": meta.get("headings") or [],
    }


def search(query: str, *, page: int = 1, limit: int = 20,
           book_id: Optional[int] = None) -> Dict[str, Any]:
    """Full-text search over the classical corpus, optionally within one book.

    ``book_id`` is what made the five flagship works retrievable at all: a generic query
    ("الناسخ والمنسوخ") returns mostly other authors talking *about* the topic, while
    ``q=نسخ, book_id=37834`` returns 160 hits inside Abū ʿUbayd's own text. Without the
    filter the works looked unreachable.
    """
    params: Dict[str, Any] = {"q": query}
    if book_id is not None:
        params["book_id"] = book_id
    if page and page > 1:
        params["page"] = page
    url = f"{SEARCH}?" + urllib.parse.urlencode(params)
    d = _get(url)
    hits = []
    for h in (d.get("data") or [])[:limit]:
        hits.append({**_parse_meta(h),
                     "text": (h.get("text") or "")[:4000],
                     "snippet": (h.get("snip") or "")[:600]})
    return {"query": query, "bookId": book_id, "total": d.get("count"), "hits": hits,
            "source": "api.turath.io/search"}


def disciple_hits(discipline: str, *, limit: int = 20) -> Dict[str, Any]:
    """Retrieve the passages for one of the five disciplines."""
    spec = DISCIPLINE_QUERIES.get(discipline)
    if spec is None:
        raise TurathError(f"unknown discipline {discipline!r}; "
                          f"expected one of {sorted(DISCIPLINE_QUERIES)}")
    res = search(spec["query"], limit=limit)
    names = {h["bookName"] for h in res["hits"] if h.get("bookName")}
    res["discipline"] = discipline
    res["expectedWorksSeen"] = [w for w in spec["expect"]
                                if any(w.replace(" ", "") in (n or "").replace(" ", "")
                                       for n in names)]
    return res


def book(book_id: int) -> Dict[str, Any]:
    """Metadata for one book."""
    d = _get(f"{BOOK}?" + urllib.parse.urlencode({"id": book_id}))
    meta = d.get("meta") or {}
    return {"bookId": book_id, "name": meta.get("name"), "author": meta.get("author"),
            "raw": d if not meta else None}


def coverage_report() -> Dict[str, Any]:
    """Does the corpus actually contain each of the five disciplines?"""
    out = {}
    for disc in DISCIPLINE_QUERIES:
        try:
            r = disciple_hits(disc, limit=8)
            out[disc] = {"hits": r["total"], "worksSeen": sorted(
                {h["bookName"] for h in r["hits"] if h.get("bookName")}),
                "expectedSeen": r["expectedWorksSeen"]}
        except TurathError as exc:
            out[disc] = {"error": str(exc)}
        time.sleep(0.3)
    return out
