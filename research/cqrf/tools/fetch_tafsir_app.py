"""Bulk-fetch the tafsir.app classical library, resumable and polite.

One request per (work, verse): the site serves no per-surah text endpoint — checked, the
surah URL returns the catalogue shell. Measured throughput at 6 workers is ~14 req/s with
no failures, so the full 16-work catalogue (≈100k requests) is a multi-hour background job.

**Politeness.** robots.txt allows the crawl; pacing is nevertheless deliberate (default 6
workers, 0.15 s stagger) because this is one host doing a favour for a research index. A
file lock stops a second run from doubling the load by accident, and a circuit breaker
aborts the run on a burst of consecutive failures rather than hammering a host that is
refusing.

**Resumability.** Results are written per (work, surah) to
``research/data/tafsir_app/<slug>/<surah:03d>.json`` atomically. Re-running skips surahs
already on disk, so an interrupted job is resumed by restarting it, with no bookkeeping
file to go stale.

**What is stored.** The verbatim OCR text plus its locator, printed page when detected,
chars, retrieval time and the OCR notice. Nothing is corrected or generated; a verse with
no text is recorded as absent, which is a fact about the edition, not a failure.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT.parent))

from research.cqrf.core import tafsir_app as TA  # noqa: E402
from research.cqrf.core import tafsir_direct as TD  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "data" / "tafsir_app"
DB = TD.DB


def ayah_counts() -> Dict[int, int]:
    import sqlite3
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return {s: n for s, n in con.execute("SELECT surahNo, ayahCount FROM surah_stats")}
    finally:
        con.close()


def _dest(slug: str, surah: int) -> Path:
    return OUT / slug / f"{surah:03d}.json"


def _write_atomic(p: Path, doc: Dict[str, Any]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def fetch_surah(slug: str, surah: int, n_ayahs: int, *, stagger: float = 0.15,
                retries: int = 2) -> Dict[str, Any]:
    """All verses of one surah for one work, written as one file."""
    dest = _dest(slug, surah)
    spans: Dict[str, Dict[str, Any]] = {}
    failed: List[Dict[str, Any]] = []
    for a in range(1, n_ayahs + 1):
        for attempt in range(retries + 1):
            try:
                r = TA.fetch(slug, surah, a)
                if r["status"] == "present":
                    spans[f"{surah}:{a}"] = {
                        "text": r["text"], "chars": r["chars"],
                        "locator": r["locator"], "printedPage": r["printedPage"],
                        "retrievedAt": r["retrievedAt"],
                        "verbatimNotice": r["verbatimNotice"],
                    }
                break
            except TA.TafsirAppError as exc:
                if attempt == retries:
                    failed.append({"ayah": f"{surah}:{a}", "error": str(exc)})
                else:
                    time.sleep(0.6 * (attempt + 1))
        time.sleep(stagger * (0.6 + random.random() * 0.8))
    spec = TA.CATALOGUE.get(slug, {})
    doc = {"slug": slug, "author": spec.get("author"), "work": spec.get("work"),
           "discipline": spec.get("discipline"), "surah": surah, "ayahCount": n_ayahs,
           "spans": spans, "spanCount": len(spans), "failed": failed,
           "source": "tafsir.app", "completedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    _write_atomic(dest, doc)
    return {"slug": slug, "surah": surah, "spans": len(spans), "failed": len(failed)}


def pending(counts: Dict[int, int], slugs: List[str],
            surahs: Optional[List[int]] = None) -> List[Tuple[str, int, int]]:
    jobs = []
    for slug in slugs:
        for s in (surahs or sorted(counts)):
            if not _dest(slug, s).exists():
                jobs.append((slug, s, counts[s]))
    return jobs


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--works", nargs="*", help="slugs (default: the five missing lenses + cross-checks)")
    ap.add_argument("--surahs", nargs="*", type=int)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--stagger", type=float, default=0.15)
    ap.add_argument("--max-requests", type=int, default=0, help="stop after N surah-work units")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args(argv)

    counts = ayah_counts()
    slugs = a.works or ["alrazi", "kashaf", "ibn-aashoor", "albaydawee", "nathm-aldurar"]

    if a.status:
        for slug in slugs:
            done = sum(1 for s in counts if _dest(slug, s).exists())
            spans = 0
            for s in counts:
                p = _dest(slug, s)
                if p.exists():
                    spans += json.loads(p.read_text(encoding="utf-8")).get("spanCount", 0)
            print(f"  {slug:18} surahs {done:3}/114  spans {spans:5}/6236")
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    lock = OUT / ".lock"
    fh = open(lock, "w")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another fetch is already running", file=sys.stderr)
        return 2

    jobs = pending(counts, slugs, a.surahs)
    if a.max_requests:
        jobs = jobs[:a.max_requests]
    print(f"jobs: {len(jobs)} (work x surah)", file=sys.stderr)
    consecutive_fail = 0
    done = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(fetch_surah, slug, s, n, stagger=a.stagger): (slug, s)
                for slug, s, n in jobs}
        for f in as_completed(futs):
            slug, s = futs[f]
            try:
                r = f.result()
            except Exception as exc:                    # noqa: BLE001
                consecutive_fail += 1
                print(f"  FAIL {slug} {s}: {exc}", file=sys.stderr)
                if consecutive_fail >= 12:
                    print("12 consecutive failures — stopping (host refusing?)", file=sys.stderr)
                    for x in futs:
                        x.cancel()
                    break
                continue
            consecutive_fail = 0
            done += 1
            if done % 20 == 0 or r["failed"]:
                el = time.time() - t0
                print(f"  [{done}/{len(jobs)}] {slug} s.{s}: {r['spans']} spans "
                      f"{'(' + str(r['failed']) + ' failed)' if r['failed'] else ''} "
                      f"{el:.0f}s elapsed", file=sys.stderr)
    print(json.dumps({"completed": done, "jobs": len(jobs)}), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
