"""Fetch Qur'anic text and Ibn Kathīr tafsīr from data.quran.com into a pinned source file.

This is the *only* networked tool in CQRF. Everything downstream (build_corpus,
the dataset hash) reads the file this writes, so a build stays offline and
reproducible once the source file exists.

    python3 -m cqrf.tools.fetch_qurancom 2                # al-Baqarah, full
    python3 -m cqrf.tools.fetch_qurancom 2 1 20           # a slice
    python3 -m cqrf.tools.fetch_qurancom 2 --no-tafsir    # text only

Writes  research/science/ops/artifacts/output/qurancom_surah_{NNN}.json
        { "verses": {"2:1": "<uthmani text>"},
          "tafsir": {"2:1": {"chars": N, "present": true}},
          "source": { ...endpoints + retrieval date... } }

No tafsīr is generated: `chars` is the length of the retrieved text after
stripping HTML markup, recorded as a coverage indicator only.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

_ROOT = Path(__file__).resolve().parents[2]
from research.cqrf.core.qurancom import API, QuranComClient   # noqa: E402

_TAG = re.compile(r"<[^>]+>")


def _strip_html(s: str) -> str:
    return " ".join(_TAG.sub(" ", s or "").split())


def _tafsir_text(body: Dict) -> str:
    """Extract the retrieved commentary text across the v4 response shapes."""
    node = body.get("tafsir") if isinstance(body, dict) else None
    if isinstance(node, dict):
        for k in ("text", "body"):
            if node.get(k):
                return str(node[k])
    for k in ("tafsirs", "tafsir"):
        node = body.get(k) if isinstance(body, dict) else None
        if isinstance(node, list) and node and isinstance(node[0], dict):
            for kk in ("text", "body"):
                if node[0].get(kk):
                    return str(node[0][kk])
    return ""


def fetch(surah: int, a: int, b: int, *, tafsir_id: int = 169, tafsir: bool = True,
          delay: float = 0.15) -> Dict:
    client = QuranComClient()

    raw = client.verses_uthmani(surah).get("verses", [])
    verses: Dict[str, str] = {}
    for v in raw:
        key = v.get("verse_key") or f"{v.get('chapter_number')}:{v.get('verse_number')}"
        if key and int(key.split(":")[1]) in range(a, b + 1):
            verses[key] = v.get("text_uthmani", "")

    tafsir_map: Dict[str, Dict] = {}
    if tafsir:
        for i, key in enumerate(sorted(verses, key=lambda k: int(k.split(":")[1]))):
            body = client.tafsir_ayah(key, tafsir_id)
            text = _tafsir_text(body)
            tafsir_map[key] = {"chars": len(_strip_html(text)), "present": bool(text)}
            if delay and i < len(verses) - 1:
                time.sleep(delay)
            if (i + 1) % 25 == 0:
                print(f"  tafsir {i + 1}/{len(verses)}", file=sys.stderr)

    return {
        "verses": verses,
        "tafsir": tafsir_map,
        "source": {
            "verses": f"{API}/quran/verses/uthmani?chapter_number={surah}",
            "tafsir_id": tafsir_id if tafsir else None,
            "tafsir_name": "Ibn Kathir (Abridged)" if tafsir else None,
            "tafsir_endpoint": f"{API}/tafsirs/{tafsir_id}/by_ayah/{{verse_key}}" if tafsir else None,
            "retrievedAt": datetime.now(timezone.utc).isoformat(),
            "note": ("Fetched from api.quran.com v4 via cqrf.core.qurancom "
                     "(https-only, host allow-list validated). Tafsir entries are "
                     "citation-coverage markers, not generated content."),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("surah", type=int)
    ap.add_argument("start", nargs="?", type=int, default=1)
    ap.add_argument("end", nargs="?", type=int, default=None)
    ap.add_argument("--tafsir-id", type=int, default=169)
    ap.add_argument("--no-tafsir", action="store_true")
    ap.add_argument("--delay", type=float, default=0.15)
    ns = ap.parse_args()

    b = ns.end if ns.end is not None else (2 if ns.surah == 2 else 9999)
    doc = fetch(ns.surah, ns.start, b, tafsir_id=ns.tafsir_id,
                tafsir=not ns.no_tafsir, delay=ns.delay)

    import json
    out = _ROOT / "output" / f"qurancom_surah_{ns.surah:03d}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"verses={len(doc['verses'])} tafsir={len(doc['tafsir'])} "
          f"-> {out.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
