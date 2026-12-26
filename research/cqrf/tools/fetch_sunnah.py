#!/usr/bin/env python3
"""Keep a local copy of sunnah.com hadith collections, fetched through the API.

    python3 -m research.cqrf.tools.fetch_sunnah                 # the five below
    python3 -m research.cqrf.tools.fetch_sunnah nasai --refresh # fetch again

One request at a time, under the key's limits (5 a second, 5,000 a day). sunnah.com asks
that a copy be refreshed at least once a month. The copy stays in data/cache/sunnah,
which git ignores and the packager leaves out: the texts are not ours to redistribute.
A collection is written only when every book has the number of hadiths the API states.
"""
from __future__ import annotations

import argparse
import gzip
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from typing import Any, Dict, List

from research.cqrf.core import sunnah

COLLECTIONS = ("abudawud", "tirmidhi", "nasai", "ibnmajah", "malik")
_PAUSE = 0.25


def _get(path: str) -> Dict[str, Any]:
    req = urllib.request.Request(f"{sunnah._API_BASE}/{path}", headers={
        "User-Agent": "cqrf-research/1.0", "X-API-Key": sunnah._key()})
    for attempt in range(4):
        time.sleep(_PAUSE * (1 + 8 * attempt))
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code != 429 and exc.code < 500:
                raise RuntimeError(f"{path}: HTTP {exc.code}") from None
        except (urllib.error.URLError, TimeoutError):
            pass
    raise RuntimeError(f"{path}: no answer after 4 tries")


def _pages(path: str) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    page = 1
    while page:
        d = _get(f"{path}?limit=100&page={page}")
        out += d["data"]
        page = d.get("next")
    if len(out) != d["total"]:
        raise RuntimeError(f"{path}: got {len(out)} of {d['total']}")
    return out


def path_for(collection: str):
    return sunnah._CACHE / f"collection_{collection}.json.gz"


def fetch(collection: str) -> Dict[str, Any]:
    if not collection.isalnum():
        raise ValueError(f"invalid collection name: {collection!r}")
    books = _pages(f"collections/{collection}/books")
    hadiths: List[Dict[str, Any]] = []
    for b in books:
        n = urllib.parse.quote(str(b["bookNumber"]), safe="")
        hadiths += _pages(f"collections/{collection}/books/{n}/hadiths")
    doc = {"collection": collection, "source": "https://api.sunnah.com/v1",
           "fetched": date.today().isoformat(), "books": books, "hadiths": hadiths}
    out = path_for(collection)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False)
    tmp.replace(out)
    return doc


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("collections", nargs="*", default=list(COLLECTIONS))
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    for c in a.collections or COLLECTIONS:
        if path_for(c).exists() and not a.refresh:
            print(f"{c}: already here", flush=True)
            continue
        d = fetch(c)
        print(f"{c}: {len(d['books'])} books, {len(d['hadiths'])} hadiths", flush=True)


if __name__ == "__main__":
    main()
