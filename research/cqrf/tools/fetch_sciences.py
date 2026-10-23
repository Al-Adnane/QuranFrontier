"""Fetch iʿrāb, gharīb, qirāʾāt and asbāb from mcp.tafsir.net for a surah.

    python3 -m cqrf.tools.fetch_sciences 2            # al-Baqarah
    python3 -m cqrf.tools.fetch_sciences 1 --all-surahs

Writes output/sciences_{surah:03d}.json — {verseKey: {irab, gharib, qiraat, asbab,
source, retrievedAt}}. Resumable: an existing entry is kept unless --refetch.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_OUT = _ROOT / "science" / "ops" / "artifacts" / "output"
from research.cqrf.core.tafsirnet import TafsirNetClient, readers_in, SCIENCE_SOURCES  # noqa: E402


def fetch_surah(su: int, *, delay: float = 0.12, refetch: bool = False,
                checkpoint: Path | None = None, qiraat: bool = True) -> dict:
    ch = json.loads((_ROOT / "cqrf" / "data" / "chapters.json").read_text(encoding="utf-8"))["chapters"]
    # _ROOT is research/; chapters.json lives at research/cqrf/data
    n = int(ch[str(su)]["versesCount"])
    out = _OUT / f"sciences_{su:03d}.json"
    existing = {}
    if out.exists() and not refetch:
        try:
            existing = json.loads(out.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            existing = {}
    c = TafsirNetClient()
    data = dict(existing)
    for j in range(1, n + 1):
        vk = f"{su}:{j}"
        if vk in data and not refetch:
            continue
        rec = {}
        try:
            d = c.ayah(su, j, ["irab", "gharib"])
            if d.get("irab"):
                rec["irab"] = d["irab"]
            if d.get("gharib"):
                rec["gharib"] = d["gharib"]
        except Exception as e:                      # noqa: BLE001
            rec["error_ayah"] = f"{type(e).__name__}"
        if qiraat:
            try:
                q = c.qiraat(su, j)
                if q.get("entries"):
                    rec["qiraat"] = q
                    rec["qiraatReaders"] = readers_in(q)
            except Exception as e:                  # noqa: BLE001
                rec["error_qiraat"] = f"{type(e).__name__}"
        if rec:
            data[vk] = rec
        if delay:
            time.sleep(delay)
        if checkpoint and (j % 25 == 0):
            out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"  {vk} ({j}/{n})", file=sys.stderr, flush=True)
    data["_source"] = {"endpoint": "mcp.tafsir.net", "retrievedAt":
                       datetime.now(timezone.utc).isoformat(),
                       "sciences": list(SCIENCE_SOURCES)}
    return data


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("surah", type=int)
    ap.add_argument("--all-surahs", action="store_true")
    ap.add_argument("--refetch", action="store_true")
    ap.add_argument("--delay", type=float, default=0.12)
    ns = ap.parse_args()
    _OUT.mkdir(parents=True, exist_ok=True)
    surahs = range(1, 115) if ns.all_surahs else [ns.surah]
    for su in surahs:
        out = _OUT / f"sciences_{su:03d}.json"
        d = fetch_surah(su, delay=ns.delay, refetch=ns.refetch, checkpoint=out)
        out.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        n = len([k for k in d if not k.startswith("_")])
        have_ir = sum(1 for k, v in d.items() if not k.startswith("_") and v.get("irab"))
        have_q = sum(1 for k, v in d.items() if not k.startswith("_") and v.get("qiraat"))
        print(f"  surah {su:3d}: {n} verses | irab {have_ir} | qiraat {have_q}", flush=True)


if __name__ == "__main__":
    main()
