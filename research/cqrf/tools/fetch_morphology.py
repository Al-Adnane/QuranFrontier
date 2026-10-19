"""Fetch word-level morphology (roots, lemmas) for a surah over the quran.ai MCP.

The REST v4 API exposes neither root nor lemma; the MCP server does, via
`fetch_word_morphology`. This is the verified morphology source for the corpus.

    python3 -m cqrf.tools.fetch_morphology 2 1 10
    python3 -m cqrf.tools.fetch_morphology 2            # al-Baqarah, full

Writes  research/science/ops/artifacts/output/qurancom_morphology_{NNN}.json
        { "verses": {"2:2": {"roots": ["كتب", "ريب", "هدي", "وقي"],
                             "words": [ {"position":1,"root":null,"lemma":"ذَٰلِك",
                                         "pos":"noun","stem":"ذَٰلِكَ"}, ... ]}},
          "source": { ...endpoint + retrieval date + note... } }
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

_ROOT = Path(__file__).resolve().parents[2]
from research.cqrf.core.qurancom import MCP_URL, MCPQuranClient   # noqa: E402


def fetch(surah: int, a: int, b: int, *, delay: float = 0.1,
          checkpoint: "Path | None" = None, retries: int = 2) -> Dict:
    """Fetch morphology verse by verse. Resilient: a per-verse failure is recorded
    and the run continues; ``checkpoint`` writes incremental progress so a timeout
    never loses the whole fetch (each verse is also cached by the client)."""
    client = MCPQuranClient()
    verses: Dict[str, Dict] = {}
    failed: List[str] = []
    for i, j in enumerate(range(a, b + 1)):
        key = f"{surah}:{j}"
        morph = None
        for attempt in range(retries + 1):
            try:
                morph = client.morphology(key)
                break
            except Exception as exc:                      # noqa: BLE001
                if attempt == retries:
                    failed.append(key)
                    print(f"  ! {key}: {type(exc).__name__}", file=sys.stderr)
                else:
                    time.sleep(1.0 + attempt)
        if morph is None:
            continue
        words = []
        for w in morph.get("words", []):
            simple = str(w.get("text_simple", "")).strip()
            if simple.isdigit():
                continue
            words.append({
                "position": w.get("position"),
                "root": w.get("root"),
                "lemma": w.get("lemma"),
                "stem": w.get("stem"),
                "pos": (w.get("grammatical_features") or {}).get("part_of_speech"),
            })
        verses[key] = {"roots": MCPQuranClient.roots_from_morphology(morph), "words": words}
        if delay and i < (b - a):
            time.sleep(delay)
        if checkpoint is not None and (i + 1) % 25 == 0:
            _write(checkpoint, verses, failed)
            print(f"  morph {i + 1}/{b - a + 1} (checkpointed)", file=sys.stderr)

    return {"verses": verses, "failed": failed, "source": _source()}


def _source() -> Dict:
    return {
        "endpoint": MCP_URL,
        "tool": "fetch_word_morphology",
        "retrievedAt": datetime.now(timezone.utc).isoformat(),
        "note": ("Fetched over the quran.ai MCP streamable-HTTP server via "
                 "cqrf.core.qurancom.MCPQuranClient (https-only, host allow-list, "
                 "session handshake). Root/lemma are retrieved, never generated."),
    }


def _write(out: Path, verses: Dict, failed: List[str]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"verses": verses, "failed": failed, "source": _source()},
                              ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("surah", type=int, nargs="?", default=None)
    ap.add_argument("start", nargs="?", type=int, default=1)
    ap.add_argument("end", nargs="?", type=int, default=None)
    ap.add_argument("--all", action="store_true", help="every surah, 1..114")
    ap.add_argument("--delay", type=float, default=0.1)
    ns = ap.parse_args()

    if ns.all:
        ch = json.loads((_ROOT / "cqrf" / "data" / "chapters.json").read_text(encoding="utf-8"))["chapters"]
        total = 0
        for su in range(1, 115):
            n = int(ch[str(su)]["versesCount"])
            out = _ROOT / "output" / f"qurancom_morphology_{su:03d}.json"
            doc = fetch(su, 1, n, delay=ns.delay, checkpoint=out)
            _write(out, doc["verses"], doc["failed"])
            total += len(doc["verses"])
            print(f"  surah {su:3d}: {len(doc['verses']):4d} verses", flush=True)
        print(f"total verses fetched: {total}")
        return

    b = ns.end if ns.end is not None else (2 if ns.surah == 2 else ns.start)
    out = _ROOT / "output" / f"qurancom_morphology_{ns.surah:03d}.json"
    doc = fetch(ns.surah, ns.start, b, delay=ns.delay, checkpoint=out)

    _write(out, doc["verses"], doc["failed"])
    with_roots = sum(1 for v in doc["verses"].values() if v["roots"])
    print(f"verses={len(doc['verses'])} with_root={with_roots} "
          f"failed={len(doc['failed'])} -> {out.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
