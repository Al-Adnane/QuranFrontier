"""Fetch the tafsir.app works that are served as JSON, not as server-rendered pages.

`core/tafsir_app.py` recorded the aḥkām works and the lexicons as LISTED_NOT_SERVED: their
verse URL returns the catalogue shell. The site's own client reads them from two JSON
endpoints, which this tool uses directly:

    /get.php?src={slug}&s={surah}&a={ayah}&ver=1   → {"data": "<text>"}   (verse works)
    /get_word.php?src={slug}&w={headword}          → {"data": "<text>"}   (lexicons)

robots.txt allows both. Pacing, locking and resumability follow `fetch_tafsir_app.py`.

**What is stored.** The verbatim text and its locator. An empty ``data`` is recorded as
absent — al-Jaṣṣāṣ does not comment on every verse, and that is a fact about the work.

**Lexicon keys.** The corpus roots come from `word_statistics.root` (1,891 distinct). A
lexicon's headword is not always the corpus's root spelling for weak roots (corpus ``سمي``,
al-Rāghib ``سما``). The tool tries the root as given, then a short fixed list of
weak-letter spellings, and stores **which key matched** — it never stores an entry under a
root it was not retrieved for.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import random
import sqlite3
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT.parent))

DB = _ROOT / "data" / "external" / "quran_tafsircenter.db"
OUT = Path(__file__).resolve().parents[2] / "data" / "tafsir_app_json"
BASE = "https://tafsir.app"
UA = "CQRF-research-index/1.0 (non-commercial; polite crawl)"

VERSE_WORKS: Dict[str, Dict[str, str]] = {
    "aljasas": {"author": "الجصاص (ت 370هـ)", "work": "أحكام القرآن", "discipline": "ahkam"},
    "ahkam-ibn-alarabee": {"author": "ابن العربي (ت 543هـ)", "work": "أحكام القرآن",
                           "discipline": "ahkam"},
    "eedah-naskh-mansukh": {"author": "مكي بن أبي طالب (ت 437هـ)",
                            "work": "الإيضاح لناسخ القرآن ومنسوخه", "discipline": "naskh"},
    "mafateeh-alaghanee": {"author": "أبو العلاء الكرماني (بعد 563هـ)",
                           "work": "مفاتيح الأغاني في القراءات والمعاني",
                           "discipline": "tawjih al-qira'at"},
}
LEXICONS: Dict[str, Dict[str, str]] = {
    "lisan": {"author": "ابن منظور (ت 711هـ)", "work": "لسان العرب"},
    "maqayees": {"author": "ابن فارس (ت 395هـ)", "work": "مقاييس اللغة"},
    "mufradat-ragheb": {"author": "الراغب الأصفهاني (ت 502هـ)", "work": "مفردات ألفاظ القرآن"},
    "qamoos": {"author": "الفيروزآبادي (ت 817هـ)", "work": "القاموس المحيط"},
}


def _get(path: str, params: Dict[str, Any], timeout: float = 40.0) -> str:
    url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return str(json.loads(r.read().decode("utf-8")).get("data") or "")


def _retry(fn, retries: int = 2):
    for attempt in range(retries + 1):
        try:
            return fn()
        except Exception:  # network or JSON — retried, then reported
            if attempt == retries:
                raise
            time.sleep(0.6 * (attempt + 1))


def _write_atomic(p: Path, doc: Dict[str, Any]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def ayah_counts() -> Dict[int, int]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return {s: n for s, n in con.execute("SELECT surahNo, ayahCount FROM surah_stats")}
    finally:
        con.close()


def corpus_roots() -> List[str]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return sorted(r for (r,) in con.execute(
            "SELECT DISTINCT root FROM word_statistics WHERE length(coalesce(root,''))>0"))
    finally:
        con.close()


def headword_candidates(root: str) -> List[str]:
    """The root as given, then weak-letter spellings. Order is the order tried."""
    out = [root]
    if root.endswith("ي"):
        out += [root[:-1] + "و", root[:-1] + "ا", root[:-1] + "ى"]
    elif root.endswith("و"):
        out += [root[:-1] + "ي", root[:-1] + "ا"]
    if len(root) == 3 and root[1] in "وي":
        out.append(root[0] + ("ي" if root[1] == "و" else "و") + root[2])
    if root.startswith("أ"):
        out.append("ا" + root[1:])
    seen: List[str] = []
    for c in out:
        if c not in seen:
            seen.append(c)
    return seen


def fetch_verse_surah(slug: str, surah: int, n: int, stagger: float) -> Dict[str, Any]:
    dest = OUT / slug / f"{surah:03d}.json"
    spans: Dict[str, Any] = {}
    failed: List[Dict[str, str]] = []
    for a in range(1, n + 1):
        try:
            text = _retry(lambda: _get("/get.php", {"src": slug, "s": surah, "a": a, "ver": 1}))
            if text.strip():
                spans[f"{surah}:{a}"] = {
                    "text": text, "chars": len(text),
                    "locator": f"{BASE}/{slug}/{surah}/{a}",
                    "retrievedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        except Exception as exc:
            failed.append({"ayah": f"{surah}:{a}", "error": str(exc)[:200]})
        time.sleep(stagger * (0.6 + random.random() * 0.8))
    spec = VERSE_WORKS[slug]
    _write_atomic(dest, {"slug": slug, **spec, "surah": surah, "ayahCount": n,
                         "spans": spans, "spanCount": len(spans), "failed": failed,
                         "source": "tafsir.app /get.php",
                         "completedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    return {"slug": slug, "surah": surah, "spans": len(spans), "failed": len(failed)}


def fetch_lexicon_root(slug: str, root: str, stagger: float) -> Dict[str, Any]:
    for key in headword_candidates(root):
        text = _retry(lambda: _get("/get_word.php", {"src": slug, "w": key}))
        time.sleep(stagger * (0.6 + random.random() * 0.8))
        if text.strip():
            return {"root": root, "headword": key, "matchedAs": "root" if key == root else "variant",
                    "text": text, "chars": len(text),
                    "locator": f"{BASE}/{slug}/{urllib.parse.quote(key)}"}
    return {"root": root, "headword": None, "status": "absent",
            "tried": headword_candidates(root)}


def run_lexicon(slug: str, workers: int, stagger: float) -> Dict[str, Any]:
    dest = OUT / "lexicons" / f"{slug}.json"
    doc: Dict[str, Any] = json.loads(dest.read_text("utf-8")) if dest.exists() else {
        "slug": slug, **LEXICONS[slug], "source": "tafsir.app /get_word.php", "entries": {}}
    todo = [r for r in corpus_roots() if r not in doc["entries"]]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fetch_lexicon_root, slug, r, stagger): r for r in todo}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                doc["entries"][futs[f]] = f.result()
            except Exception as exc:  # left out, so a re-run retries it
                print(f"{slug} {futs[f]}: {exc}", file=sys.stderr)
            if i % 200 == 0:
                _write_atomic(dest, doc)
                print(f"{slug}: {i}/{len(todo)}", flush=True)
    _write_atomic(dest, doc)
    found = sum(1 for e in doc["entries"].values() if e.get("headword"))
    return {"slug": slug, "roots": len(doc["entries"]), "found": found}


def status() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for slug in VERSE_WORKS:
        files = sorted((OUT / slug).glob("*.json"))
        spans = sum(json.loads(p.read_text("utf-8"))["spanCount"] for p in files)
        out[slug] = {"surahs": len(files), "versesWithText": spans}
    for slug in LEXICONS:
        p = OUT / "lexicons" / f"{slug}.json"
        if p.exists():
            e = json.loads(p.read_text("utf-8"))["entries"]
            out[slug] = {"roots": len(e), "found": sum(1 for v in e.values() if v.get("headword"))}
    return out


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--works", nargs="*", default=list(VERSE_WORKS))
    ap.add_argument("--lexicons", nargs="*", default=list(LEXICONS))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--stagger", type=float, default=0.15)
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args(argv)
    if a.status:
        print(json.dumps(status(), ensure_ascii=False, indent=1))
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    lock = open(OUT / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another fetch is running", file=sys.stderr)
        return 1

    counts = ayah_counts()
    jobs = [(s, n, slug) for slug in a.works for s, n in sorted(counts.items())
            if not (OUT / slug / f"{s:03d}.json").exists()]
    print(f"verse jobs: {len(jobs)}", flush=True)
    consecutive = 0
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(fetch_verse_surah, slug, s, n, a.stagger) for s, n, slug in jobs]
        for f in as_completed(futs):
            r = f.result()
            consecutive = consecutive + 1 if r["failed"] and not r["spans"] else 0
            if consecutive >= 10:  # circuit breaker: the host is refusing
                print("aborting: 10 consecutive failed surahs", file=sys.stderr)
                ex.shutdown(cancel_futures=True)
                return 2
            print(json.dumps(r, ensure_ascii=False), flush=True)
    for slug in a.lexicons:
        print(json.dumps(run_lexicon(slug, a.workers, a.stagger), ensure_ascii=False), flush=True)
    print(json.dumps(status(), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
