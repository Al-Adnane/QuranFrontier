"""Fetch classical tafsīr spans from the quran.ai MCP into a citable Level-2 store.

Level 2 is the level that carries the tradition, so it must carry *transmitted
text*, not a summary. This tool retrieves the actual commentary of chosen
classical works, per verse, and stores each span with:

  * the edition id and the work's author (from list_editions)
  * a locator (``passage_ayah_range`` / ``citation_url``)
  * a SHA-256 of the retrieved text, so the citation is verifiable
  * the full text, verbatim

Output: ``research/science/ops/artifacts/output/tafsir_spans_{surah:03d}.json``
    { "editions": {id: {name, author, lang}},
      "spans": {"ar-tabari": {"2:1": {text, chars, sha256, locator, citationUrl}}, ...},
      "grounding": {...} }

Resumable: every (edition, verse) span is cached under ``data/cache/``, so an
interrupted run continues where it stopped. Nothing is generated — text is
retrieved or absent.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[2]
from research.cqrf.core.qurancom import MCPQuranClient   # noqa: E402

DEFAULT_EDITIONS = ["ar-tabari", "ar-qurtubi", "ar-kashaf", "ar-wahidi-asbab", "en-ibn-kathir"]


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def editions_meta(client: MCPQuranClient) -> Dict[str, Dict]:
    sc = client._tool_json("list_editions", {"edition_type": "tafsir"})
    return {e["edition_id"]: {"name": e.get("name"), "author": e.get("author"),
                              "lang": e.get("lang"), "type": e.get("edition_type")}
            for e in (sc.get("editions") or [])}


def fetch(surah: int, a: int, b: int, editions: List[str], *, delay: float = 0.05,
          retries: int = 2, checkpoint: Optional[Path] = None) -> Dict:
    client = MCPQuranClient()
    client.initialize()
    meta = editions_meta(client)
    spans: Dict[str, Dict[str, Dict]] = {e: {} for e in editions}
    failed: List[str] = []

    for ed in editions:
        cache = _ROOT / "cqrf" / "data" / "cache"
        cache.mkdir(parents=True, exist_ok=True)
        for j in range(a, b + 1):
            key = f"{surah}:{j}"
            cf = cache / f"tafsirspan_{ed}_{surah}_{j}.json"
            if cf.exists():
                spans[ed][key] = json.loads(cf.read_text(encoding="utf-8"))
                continue
            span = None
            for attempt in range(retries + 1):
                try:
                    sc = client._tool_json("fetch_tafsir", {"ayahs": key, "editions": ed})
                    items = (sc.get("results") or {}).get(ed) or []
                    if items:
                        it = items[0]
                        text = it.get("text") or ""
                        span = {
                            "text": text,
                            "chars": len(text),
                            "sha256": _sha(text) if text else None,
                            "locator": it.get("passage_ayah_range") or it.get("range"),
                            "citationUrl": it.get("citation_url"),
                            "edition": ed,
                        }
                    break
                except Exception as exc:                       # noqa: BLE001
                    if attempt == retries:
                        failed.append(f"{ed}:{key}")
                        print(f"  ! {ed} {key}: {type(exc).__name__}", file=sys.stderr)
                    else:
                        time.sleep(1.0 + attempt)
            if span is not None:
                spans[ed][key] = span
                cf.write_text(json.dumps(span, ensure_ascii=False), encoding="utf-8")
            if delay:
                time.sleep(delay)
            done = sum(len(v) for v in spans.values())
            if checkpoint is not None and done and done % 50 == 0:
                _write(checkpoint, surah, spans, meta, failed)
                print(f"  spans {done} (checkpointed)", file=sys.stderr)
        print(f"  edition {ed}: {len(spans[ed])} spans", file=sys.stderr)

    return {"spans": spans, "editions": meta, "failed": failed}


def _write(out: Path, surah: int, spans: Dict, meta: Dict, failed: List[str]) -> None:
    """Write the store, MERGING with whatever is already there.

    Each run fetches a subset of editions; replacing the file would silently drop
    the works fetched by earlier runs. The store accumulates.
    """
    out.parent.mkdir(parents=True, exist_ok=True)
    existing: Dict = {}
    if out.exists():
        try:
            existing = json.loads(out.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            existing = {}

    merged_spans: Dict[str, Dict] = {ed: dict(byv)
                                     for ed, byv in (existing.get("spans") or {}).items()}
    for ed, by_verse in spans.items():
        merged_spans.setdefault(ed, {}).update(by_verse)

    merged_meta = dict(existing.get("editions") or {})
    merged_meta.update({k: v for k, v in meta.items() if k in merged_spans})

    # a verse is only 'failed' if it is missing from every edition
    have = set().union(*[set(v) for v in merged_spans.values()]) if merged_spans else set()
    merged_failed = sorted({f.split(":", 1)[1] for f in (list(existing.get("failed") or [])
                                                         + failed)}
                           - {v.split(":")[1] for v in have if ":" in v})

    doc = {
        "surah": surah,
        "editions": merged_meta,
        "spans": merged_spans,
        "failed": merged_failed,
        "grounding": {
            "source": "mcp.quran.ai fetch_tafsir",
            "groundingRules": "research/science/ops/artifacts/output/quranai_grounding_rules.md",
            "note": ("Verbatim retrieved commentary. CQRF stores and cites the text; it "
                     "never generates or paraphrases tafsīr. Each span carries a sha256 "
                     "and a locator so the citation is verifiable."),
            "retrievedAt": datetime.now(timezone.utc).isoformat(),
        },
    }
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("surah", type=int, nargs="?", default=None)
    ap.add_argument("start", nargs="?", type=int, default=1)
    ap.add_argument("end", nargs="?", type=int, default=None)
    ap.add_argument("--editions", nargs="*", default=DEFAULT_EDITIONS)
    ap.add_argument("--all", action="store_true", help="every surah, 1..114")
    ap.add_argument("--delay", type=float, default=0.05)
    ns = ap.parse_args()

    if ns.all:
        ch = json.loads((_ROOT / "cqrf" / "data" / "chapters.json").read_text(encoding="utf-8"))["chapters"]
        for su in range(1, 115):
            out = _ROOT / "output" / f"tafsir_spans_{su:03d}.json"
            if out.exists():
                print(f"  surah {su:3d}: already present, skipping", flush=True)
                continue
            n = int(ch[str(su)]["versesCount"])
            doc = fetch(su, 1, n, ns.editions, delay=ns.delay, checkpoint=out)
            _write(out, su, doc["spans"], doc["editions"], doc["failed"])
            print(f"  surah {su:3d}: {sum(len(v) for v in doc['spans'].values()):5d} spans"
                  f" failed={len(doc['failed'])}", flush=True)
        return

    b = ns.end if ns.end is not None else (286 if ns.surah == 2 else ns.start)
    out = _ROOT / "output" / f"tafsir_spans_{ns.surah:03d}.json"
    doc = fetch(ns.surah, ns.start, b, ns.editions, delay=ns.delay, checkpoint=out)
    _write(out, ns.surah, doc["spans"], doc["editions"], doc["failed"])
    total = sum(len(v) for v in doc["spans"].values())
    print(f"spans={total} editions={len(doc['spans'])} failed={len(doc['failed'])} "
          f"-> {out.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
