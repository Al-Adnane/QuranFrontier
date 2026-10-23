"""Verify a hadith POINTER against the collection itself.

Ansari (and any model) will happily print "Tirmidhi 3009 (Sahih)" next to a story. Whether
Tirmidhi 3009 says that is a different question, and it is checkable. Measured 2026-10-21:

    Ansari's Bukhari pointers for 2:187 resolve to the right narrations
    (1915 al-Bara, 1916 Adi b. Ḥātim, 4509 the black/white thread)
    Ansari's Tirmidhi 3119, Abu Dawud 2215 and Bukhari 1917 pointers resolve to *other*
    hadiths (Nasa'i numbering differs too). Those are wrong pointers, not mis-grades.

So a pointer is `verified` only when the retrieved text shares enough content words with
the pointer's own claim. Nothing here writes text back into the record: the collection's
text is the source, and the pointer that led to it is noted as unverified model output.

Editions: fawazahmed0/hadith-api on jsDelivr (public, unauthenticated, per-collection
numbering as printed). Cached under `data/hadith_cache/` keyed by edition + sha256.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

CDN = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions"
ALLOWED_HOST = "cdn.jsdelivr.net"
CACHE = Path(__file__).resolve().parents[2] / "data" / "hadith_cache"

# canonical name -> (edition slug, numbering note)
EDITIONS: Dict[str, Dict[str, str]] = {
    "Sahih al-Bukhari": {"slug": "eng-bukhari", "arabic": "ara-bukhari"},
    "Sahih Muslim": {"slug": "eng-muslim", "arabic": "ara-muslim"},
    "Sunan Abi Dawud": {"slug": "eng-abudawud", "arabic": "ara-abudawud"},
    "Jamiʿ al-Tirmidhi": {"slug": "eng-tirmidhi", "arabic": "ara-tirmidhi"},
    "Sunan al-Nasa'i": {"slug": "eng-nasai", "arabic": "ara-nasai"},
    "Sunan Ibn Majah": {"slug": "eng-ibnmajah", "arabic": "ara-ibnmajah"},
    "Musnad Ahmad": {},   # not in this edition set — see UNCOVERED
}
UNCOVERED = {"Musnad Ahmad": "the CDN edition set has no Musnad; Ahmad pointers stay unverified"}

STOP = set("""a an the and or of to in on for with by is was were be been being that this these
those it its he she they them his her their at as from into which who whom not no so if then
than but there here then when what said say says narrated reported allah messenger prophet
may peace upon him blessings reported related told """.split())

# Latin words plus Arabic words. The first version matched only [a-z'] — so every Arabic
# matn scored 0.0 against every claim, which read as "the hadith is wrong" when the real
# fault was that the comparison could not see Arabic at all.
_WORD = re.compile(r"[a-z']{3,}|[\u0600-\u06FF]{2,}")

# Arabic words that carry no comparative weight on their own. Diacritics are stripped
# before lookup, so each entry is written bare.
_STOP_AR = set("""قال قالت قالوا عن أن في من على إلى لا ما هو هي هم أنا نحن كان كانت
الذي التي الذين هذا هذه ذلك تلك ثم قد لقد بل أو أن إن إذا لكن حتى بين عند عنا فيه فيها
به بها له لها منه منها عليه عليها سمع سمعت حدثنا أخبرنا رسول الله صلى عليه وسلم نحن
""".split())

# words too common in hadith to identify a narration. A recovery candidate must share at
# least two content words OUTSIDE this set, or it is just another hadith about the same
# everyday subject.
FILLER = STOP | set("""white black thread threads rope ropes pillow night day people man
said night took hold stayed tied fast slept eating eat drink drank dawn fast fasting
companion companions prayer prayers verse verses revealed recite recitation recite
similar narration report chain authority two one three first last great thing things
went came come know knew seen said saying time times""".split())


class HadithRefError(RuntimeError):
    pass


def _validate(url: str) -> None:
    from urllib.parse import urlparse
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise HadithRefError(f"refusing non-allowlisted URL: {url}")


def _cache_path(slug: str, version: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    return CACHE / f"{slug}.{version}.json"


def load_edition(collection: str, version: str = "1", *, download: bool = True) -> Dict[int, Dict[str, Any]]:
    """Return {hadith_number: record} for one collection, cached on disk."""
    meta = EDITIONS.get(collection)
    if not meta:
        raise HadithRefError(f"no edition for {collection!r}: {UNCOVERED.get(collection, 'unknown')}")
    slug = meta["slug"]
    p = _cache_path(slug, version)
    if not p.exists():
        if not download:
            raise HadithRefError(f"edition {slug} not cached at {p}")
        url = f"{CDN}/{slug}.min.json"
        _validate(url)
        req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as exc:
            raise HadithRefError(f"HTTP {exc.code} for {url}") from exc
        p.write_bytes(raw)
    d = json.loads(p.read_text(encoding="utf-8"))
    idx: Dict[int, Dict[str, Any]] = {}
    for h in d.get("hadiths") or []:
        try:
            idx[int(h["hadithnumber"])] = h
        except (KeyError, TypeError, ValueError):
            continue
    return idx


def _content(s: str) -> set:
    """Content words in either script, diacritics and tatweel removed."""
    s = s.lower()
    s = re.sub(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]", "", s)   # harakat + dagger
    out = set()
    for w in _WORD.findall(s):
        if re.match(r"[\u0600-\u06FF]", w):
            w = (w.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
                  .replace("ة", "ه").replace("ى", "ي"))
            if w not in _STOP_AR and len(w) >= 2:
                out.add(w)
        elif w not in STOP:
            out.add(w)
    return out


def _collection_words(name: str) -> set:
    """'Sunan Abi Dawud' -> {'sunan','abu','dawud'} — a claim that names its own
    collection has no distinctive content in that name."""
    return set(_WORD.findall(name.lower()))


def match_score(claim: str, retrieved: str) -> float:
    """Containment: shared content words / the SMALLER of the two vocabularies.

    Two earlier scorers were tried and both misjudged the obvious cases:

      Jaccard   — a 60-word claim against a 400-word narration tops out near 0.16, so the
                  right hadith was scored as a mismatch.
      coverage  — a claim that recites the hadith's own distinctive nouns ("Adi", "threads",
                  "black") reaches 0.6+, but a claim that paraphrases the *meaning*
                  ("Qais fainted while fasting") shares almost no words with the Arabic-to-
                  English translation and scored 0.3, wrong.

    Containment fixes the second failure without reopening the first, and what it measures is
    the question a reader actually asks: are these two texts about the same thing? It cannot
    certify identity — a claim with a single word in common with a short narration scores 1.0
    — so the threshold is calibrated, the score is reported with every verdict, and the text
    it was computed against is stored beside it.
    """
    a, b = _content(claim), _content(retrieved)
    if not a or not b:
        return 0.0
    return round(len(a & b) / min(len(a), len(b)), 3)


VERIFY_THRESHOLD = 0.35

# Two numbering systems are in circulation, and they disagree for the same narration:
#
#   fawazahmed0/hadith-api  (cached here)   Muslim 2533  = Adi b. Hatim, 2:187
#   Kalimat / sunnah.com    (Ansari's)      Muslim 2474  = the same narration
#                                           Tirmidhi 3009 = "Allah created nothing greater
#                                                           than Ayat al-Kursi"
#
# So "Tirmidhi 3009" is not a wrong citation — it is a citation in the other numbering.
# A model pointer must therefore be checked against BOTH before it is called wrong:
# verified in either numbering means verified; found in neither means mismatch.
NUMBERING_SYSTEMS = {
    "fawazahmed0": "hadith-api (cached locally)",
    "kalimat": "sunnah.com-style numbering, via api.kalimat.dev",
}


def verify(pointer: Dict[str, Any], *, version: str = "1") -> Dict[str, Any]:
    """Check one pointer from `ansari_live.extract_locators` against its collection."""
    coll = pointer.get("collection")
    num = pointer.get("number")
    out = dict(pointer)
    if coll in UNCOVERED:
        return {**out, "status": "unverifiable", "reason": UNCOVERED[coll]}
    if coll not in EDITIONS:
        return {**out, "status": "unverifiable", "reason": f"no edition for {coll}"}
    idx = load_edition(coll, version)
    try:
        rec = idx.get(int(num))
    except (TypeError, ValueError):
        rec = None
    if rec is None:
        return {**out, "status": "not_found",
                "reason": f"{coll} has no hadith numbered {num}"}
    text = (rec.get("text") or "").strip()
    score = match_score(pointer.get("rawLine", ""), text)
    ok = score >= VERIFY_THRESHOLD
    return {
        **out,
        "status": "verified" if ok else "mismatch",
        "matchScore": round(score, 3),
        "threshold": VERIFY_THRESHOLD,
        "collectionText": text,
        "collectionGrade": (rec.get("grades") or [{}])[0].get("grade") if rec.get("grades") else None,
        "gradeClaimed": pointer.get("grade"),
        "note": (f"text from {coll} #{num}; the pointer is model output, the text is the "
                 f"source. matchScore {score:.2f} {'≥' if ok else '<'} {VERIFY_THRESHOLD}."),
    }


def verify_by_reference(collection: str, number: str, claim: str,
                        claim_ar: str = "") -> Optional[Dict[str, Any]]:
    """Ask Kalimat for hadith matching this claim inside this collection, graded.

    Measured 2026-10-22: Kalimat is a SEMANTIC index with filters, not a reference resolver.
    "Tirmizi 3009" as a query returns the same 100 ranked hits as "3009" and never surfaces
    the numbered hadith; "3009" pinned by ``hadithSourceBook=tirmizi`` does. What works is to
    search the CLAIM inside the collection and then look for the pointer's number among the
    hits. So this is a content lookup that answers "does number N in this collection say
    this?" — which is the question `verify` asks.

    Returns None when Kalimat is unavailable (no key), so the cached edition is still used.
    """
    try:
        from . import kalimat as K
    except Exception:                                   # noqa: BLE001
        return None
    if not K.available():
        return None
    book = KALIMAT_BOOKS.get(collection)
    if not book:
        return None
    try:
        # Arabic first: the matn is Arabic, so a claim that is already Arabic is compared
        # directly. Only an English claim needs the one-way alignment.
        aligned = claim_ar if claim_ar else K.arabic_claim(claim)
        r = K.hadith(aligned, num_results=50, books=[book.lower()])
    except K.KalimatError:
        return None
    for hit in r["results"]:
        if str(hit.get("hadithNumber")) != str(number):
            continue
        body = hit.get("matn") or hit.get("text") or ""
        s = match_score(aligned, body)
        return {
            "collection": collection, "number": str(number),
            "status": "verified" if s >= VERIFY_THRESHOLD else "mismatch",
            "matchScore": round(s, 3), "threshold": VERIFY_THRESHOLD,
            "collectionText": body[:1200],
            "collectionGrade": hit.get("grade"),
            "numbering": "kalimat", "sourceBook": hit.get("sourceBook"),
            "alignedClaim": aligned[:400],
            "comparedIn": "arabic",
            "alignmentSource": "pointer" if claim_ar else "generated_by_model",
            "note": (f"found by content inside {collection} as indexed by Kalimat "
                     f"({NUMBERING_SYSTEMS['kalimat']}); matchScore {s:.2f}, compared in "
                     f"Arabic. The claim used for comparison is stored so the score can be "
                     f"re-run."),
        }
    return {"collection": collection, "number": str(number), "status": "not_found",
            "numbering": "kalimat",
            "reason": f"{collection} #{number} was not among the hits for this claim"}


# Kalimat's book filter values, as it spells them
KALIMAT_BOOKS = {
    "Sahih al-Bukhari": "bukhari", "Sahih Muslim": "muslim",
    "Sunan Abi Dawud": "AbuDaud", "Jamiʿ al-Tirmidhi": "Tirmizi",
    "Sunan al-Nasa'i": "Nesai", "Sunan Ibn Majah": "IbnMaja",
}


def verify_both_numberings(pointer: Dict[str, Any]) -> Dict[str, Any]:
    """Verify a pointer against the cached edition AND against Kalimat's numbering."""
    local = verify(pointer)
    if local["status"] == "verified":
        return {**local, "numbering": "fawazahmed0"}
    alt = verify_by_reference(pointer.get("collection", ""),
                              str(pointer.get("number")), pointer.get("rawLine", ""),
                              pointer.get("claimArabic") or "")
    if alt and alt["status"] == "verified":
        return {**alt, "firstCheck": local["status"],
                "note": (f"'{pointer.get('number')}' did not match in the cached edition "
                         f"({local.get('matchScore')}) but does in Kalimat's numbering; "
                         f"both systems are reported, neither is assumed wrong.")}
    return {**local, "altNumbering": alt}
    counts: Dict[str, int] = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"results": rows, "counts": counts,
            "verified": [r for r in rows if r["status"] == "verified"]}


def verify_all(pointers: List[Dict[str, Any]], *, version: str = "1") -> Dict[str, Any]:
    rows = [verify_both_numberings(p) for p in pointers]
    counts: Dict[str, int] = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"results": rows, "counts": counts,
            "verified": [r for r in rows if r["status"] == "verified"]}


def find_in_collection(collection: str, claim: str, *, top_k: int = 2,
                       min_distinctive: int = 3, version: str = "1") -> List[Dict[str, Any]]:
    """Where does this narration ACTUALLY sit in the collection?

    A failed pointer is not a dead end. Ansari cited "Muslim 1091" for 2:187; the
    narration is at Muslim 2533 in the numbering this edition uses. Searching the
    collection by content recovers it, and the recovered number is what enters the record —
    the model's number is kept only as the reason the search happened.

    Containment alone is not enough: a short claim shares filler words ("night", "day",
    "narrated") with hundreds of hadiths, and the first run of this function "recovered" a
    Bukhari hadith about teaching the Qur'an. A candidate must also share at least two
    DISTINCTIVE words with the claim — rare nouns, not the vocabulary every narration owns.

    O(n) over the collection's hadiths (≈7.5k) — cheap enough to run per rejected pointer.
    """
    if collection in UNCOVERED or collection not in EDITIONS:
        return []
    idx = load_edition(collection, version=version)
    claim_words = _content(claim)
    junk = FILLER | {w for name in EDITIONS for w in _collection_words(name)}
    distinctive = {w for w in claim_words if len(w) >= 4 and w not in junk}
    if len(distinctive) < 2:
        return []
    scored = []
    for num, rec in idx.items():
        text = rec.get("text") or ""
        words = _content(text)
        shared = distinctive & words
        if len(shared) < min_distinctive:
            continue
        s = match_score(claim, text)
        if s >= VERIFY_THRESHOLD:
            scored.append((s, num, text, sorted(shared)))
    # by score, not by count of shared words: a short hadith sharing five common words
    # ("kept", "under", "your") outscored the actual narration under the old ordering.
    scored.sort(key=lambda t: -t[0])
    return [{"collection": collection, "number": str(n), "matchScore": round(s, 3),
             "sharedDistinctive": shared, "text": t[:600], "status": "recovered_by_content",
             "confidence": ("high" if len(shared) >= 4 and s >= 0.5 else "low"),
             "note": ("located by content search, not by the pointer. `low` means the link "
                      "is a few words and a reader should check it before relying on it.")}
            for s, n, t, shared in scored[:top_k]]
