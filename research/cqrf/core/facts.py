"""Every headline figure, with a producer, an artefact, and the documents that quote it.

The problem this solves. Numbers such as "49,870 verse-spans" appeared in four documents and
in no executable claim: nothing recomputed them, so a change to the store or the parser could
leave the prose asserting a figure no code produced. This module makes each figure a *fact*:

    id         a stable name
    value      recomputed from an artefact on every run
    artefact   the file it is derived from
    producer   the function here that derives it
    render     the string the documents write (e.g. "235.3M")
    docs       the documents that must contain that string

`numbers.json` records the result; `--check` recomputes and reports drift; the test suite
asserts both that the file is current and that every quoting document still contains the
string. A figure in prose is now a claim with a producer, or the suite fails.

Two independent paths for the corpus totals
-------------------------------------------
`spans` is counted twice: by parsing each JSON (`json.load` → len(spans)) and by scanning the
raw bytes for verse-key patterns. They must agree — the analogue of `leanchecker --fresh`,
which is why a mismatch is an error rather than a footnote. `characters` is likewise computed
from `len(text)` and compared with the store's own `chars` field.

    python3 -m research.cqrf.core.facts            # recompute and print
    python3 -m research.cqrf.core.facts --write    # record numbers.json
    python3 -m research.cqrf.core.facts --check    # exit 1 if numbers.json is stale
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "research" / "cqrf" / "data"
TAFSIR_APP = ROOT / "research" / "data" / "tafsir_app"
CLASSICAL = (ROOT / "data" / "quran" / "corpus_extraction" / "classical"
             / "data" / "classical_corpus.json")
OUT = DATA / "numbers.json"

_VERSE_KEY = re.compile(rb'"(\d{1,3}):(\d{1,3})":\s*\{')


@dataclass(frozen=True)
class Fact:
    id: str
    value: Optional[int]
    unit: str
    artefact: str                 # repo-relative
    producer: str
    render: str                   # exactly how the documents write the value
    docs: tuple = ()              # documents (research/cqrf/) that must quote `render`
    state: str = "present"


# ---------------------------------------------------------------------------
# Producers. One pass over the store feeds four facts.
def _tafsir_app_files() -> list[Path]:
    return sorted(TAFSIR_APP.rglob("*.json"))


def survey() -> Dict[str, Any]:
    """Parse the tafsīr store once: spans, characters, printed pages, works, verse union."""
    files = _tafsir_app_files()
    if not files:
        return {"state": "absent"}
    spans = chars = declared = pages = 0
    works: set[str] = set()
    verse_keys: set[str] = set()
    for p in files:
        d = json.loads(p.read_text("utf-8"))
        works.add(d.get("slug") or p.parent.name)
        for key, v in (d.get("spans") or {}).items():
            spans += 1
            chars += len(v.get("text", ""))
            declared += v.get("chars", 0)
            if v.get("printedPage"):
                pages += 1
            verse_keys.add(key)
    return {"state": "present", "files": len(files), "spans": spans, "characters": chars,
            "declaredCharacters": declared, "printedPages": pages, "works": len(works),
            "verseKeys": len(verse_keys)}


def spans_by_scan() -> int:
    """Independent path: count verse-key patterns in raw bytes, never parsing JSON."""
    return sum(len(_VERSE_KEY.findall(p.read_bytes())) for p in _tafsir_app_files())


def _json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text("utf-8")) if path.exists() else {}


def waqf() -> Dict[str, Any]:
    return _json(DATA / "waqf_tiers_snapshot.json")


def naskh() -> Dict[str, Any]:
    return _json(DATA / "naskh_makki.json")


def wujuh() -> Dict[str, Any]:
    return _json(DATA / "wujuh_tasreef.json")


def classical() -> Dict[str, Any]:
    return _json(CLASSICAL)


# ---------------------------------------------------------------------------
def collect() -> Dict[str, Any]:
    """Every fact, recomputed. Facts whose artefact is absent are recorded as such."""
    s = survey()
    w = waqf()
    n = naskh()
    wj = wujuh()
    cc = classical()

    def present(d: Dict[str, Any], key: str) -> Optional[int]:
        v = d.get(key)
        return v if isinstance(v, int) else None

    known = s.get("state") == "present"
    facts = [
        Fact("tafsir.spans", s.get("spans") if known else None, "verse-span",
             "research/data/tafsir_app", "survey", f"{s.get('spans', 0):,}",
             ("ACHIEVED.md", "CLASSICAL_CORPUS.md", "STATE_OF_THE_ART.md", "AGENTIC_LAYER.md"),
             "present" if known else "absent"),
        Fact("tafsir.spans.requested", (s["works"] * s["verseKeys"]) if known else None,
             "verse-span", "research/data/tafsir_app", "survey × verse keys",
             f"{(s.get('works', 0) * s.get('verseKeys', 0)):,}",
             ("ACHIEVED.md", "CLASSICAL_CORPUS.md"), "present" if known else "absent"),
        Fact("tafsir.printedPages", s.get("printedPages") if known else None, "span",
             "research/data/tafsir_app", "survey", f"{s.get('printedPages', 0):,}",
             ("ACHIEVED.md",), "present" if known else "absent"),
        Fact("tafsir.characters", s.get("characters") if known else None, "character",
             "research/data/tafsir_app", "survey",
             f"{s.get('characters', 0) / 1e6:.1f}M",
             ("STATE_OF_THE_ART.md",), "present" if known else "absent"),
        Fact("tafsir.works", s.get("works") if known else None, "work",
             "research/data/tafsir_app", "survey", "eight",
             ("ACHIEVED.md", "CLASSICAL_CORPUS.md", "STATE_OF_THE_ART.md"),
             "present" if known else "absent"),
        Fact("waqf.resolved", present(w, "resolved"), "entry",
             "research/cqrf/data/waqf_tiers_snapshot.json", "waqf",
             f"{w.get('resolved', 0):,}",
             ("STATE_OF_THE_ART.md", "MODEL.md", "FRAMEWORKS.md")),
        Fact("waqf.verses", present(w, "versesWithTier"), "verse",
             "research/cqrf/data/waqf_tiers_snapshot.json", "waqf",
             f"{w.get('versesWithTier', 0):,}",
             ("STATE_OF_THE_ART.md", "MODEL.md", "FRAMEWORKS.md")),
        Fact("classical.records", len(cc.get("records") or []), "record",
             "data/quran/corpus_extraction/classical/data/classical_corpus.json", "classical",
             f"{len(cc.get('records') or []):,}", ("EIGHT_ITEMS.md", "V11_RECONCILIATION.md")),
        Fact("naskh.rows", present(n, "rows"), "row",
             "research/cqrf/data/naskh_makki.json", "naskh",
             f"{n.get('rows', 0):,}", ("EIGHT_ITEMS.md", "STATE_OF_THE_ART.md")),
        Fact("wujuh.faces", present(wj, "faces"), "face",
             "research/cqrf/data/wujuh_tasreef.json", "wujuh",
             f"{wj.get('faces', 0):,}", ()),
    ]
    return {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "producer": "research.cqrf.core.facts",
        "facts": {f.id: asdict(f) for f in facts},
        "independent": {
            "spans.parse": s.get("spans") if known else None,
            "spans.scan": spans_by_scan() if known else None,
            "characters.len": s.get("characters") if known else None,
            "characters.declared": s.get("declaredCharacters") if known else None,
            "agree": (s.get("spans") == spans_by_scan()
                      and s.get("characters") == s.get("declaredCharacters")) if known else None,
        },
    }


def digest(doc: Dict[str, Any]) -> str:
    body = {k: v for k, v in doc.items() if k != "generatedAt"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False)
                          .encode()).hexdigest()


def check() -> Dict[str, Any]:
    """Is `numbers.json` current, and do the quoting documents still contain the figures?"""
    if not OUT.exists():
        return {"ok": False, "reason": "numbers.json missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = collect()
    stale = []
    for fid, fact in live["facts"].items():
        old = (stored.get("facts") or {}).get(fid, {})
        if old.get("value") != fact["value"] or old.get("state") != fact["state"]:
            stale.append({"id": fid, "stored": old.get("value"), "live": fact["value"]})
    missing_in_docs = []
    for fid, fact in live["facts"].items():
        if fact["state"] != "present":
            continue
        for doc in fact["docs"]:
            text = (DATA.parent / doc).read_text("utf-8")
            if fact["render"] not in text:
                missing_in_docs.append({"id": fid, "doc": doc, "render": fact["render"]})
    indep = live["independent"]
    return {"ok": not stale and not missing_in_docs and indep["agree"] is not False,
            "stale": stale, "missingInDocs": missing_in_docs,
            "independentPathsAgree": indep["agree"], "independent": indep}


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    if "--check" in args:
        r = check()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    doc = collect()
    if "--write" in args:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    for fid, f in doc["facts"].items():
        state = "absent" if f["state"] != "present" else (f"{f['value']:,} {f['unit']}"
                                                          if f["value"] is not None else "-")
        print(f"{fid:26} {state:>18}  render={f['render']!r:12} docs={len(f['docs'])}")
    i = doc["independent"]
    print(f"independent: parse={i['spans.parse']} scan={i['spans.scan']} "
          f"chars={i['characters.len']} declared={i['characters.declared']} agree={i['agree']}")
    print(f"digest {digest(doc)[:16]}")
    return 0 if i["agree"] is not False else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
