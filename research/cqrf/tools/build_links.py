"""Build the two tables that connect verses to hadiths and to science models.

    python3 -m research.cqrf.tools.build_links            # write both tables
    python3 -m research.cqrf.tools.build_links --check    # fail if they are out of date

Hadith: a hadith is linked to a verse only when it QUOTES it (see RULE). The corpus's own
`related_verse_reference` field is topical guesswork (8,566 links to 19 verses) and
`verse_to_hadith_index.json.gz` is almost entirely synthetic, so neither is read here.

Science: a model is linked to a verse only when its class declares the verse in `islamic_source`.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

from research.cqrf.core.links import HADITH_TABLE, SCIENCE_TABLE
from research.cqrf.core.lk_hadith import normalize_arabic

ROOT = Path(__file__).resolve().parents[3]
QURAN = ROOT / "data/quran/corpus_extraction/output/complete_corpus.json"
HADITH = ROOT / "core/hadith/corpus/normalized_hadith.json"
EDITIONS = {  # source -> (stored edition, our text field that must equal the edition's text)
    "sahih_bukhari": (ROOT / "research/data/hadith_cache/ara-bukhari.1.json", "hadith_text"),
    "sahih_muslim": (ROOT / "research/data/hadith_cache/eng-muslim.1.json", "hadith_text_english"),
}
SCIENCE = ROOT / "research/science"

N = 4
RULE = (f"A hadith is linked to a verse when a passage inside Quran brackets in its Arabic text shares at "
        f"least {N} consecutive words with that verse and with no other verse. Words are compared without "
        f"vowel marks, alef or hamza.")

_BRACKETED = re.compile(r"[﴿{]([^﴾}]*)[﴾}]")
_VERSE_REF = re.compile(r"\b(\d{1,3}):(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?")


def words(text: str) -> List[str]:
    """Words reduced to a spelling the hadith files and the Uthmani text share."""
    text = re.sub(r"[ۖ-ۭ\u0670]", "", text).replace("ٱ", "ا")
    return re.sub(r"[اءؤئ]", "", normalize_arabic(text)).split()


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _source(path: Path) -> Dict[str, str]:
    return {"file": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def verse_words() -> Dict[str, List[str]]:
    corpus = _load(QURAN)
    rows = corpus if isinstance(corpus, list) else corpus.get("verses", corpus)
    rows = list(rows.values()) if isinstance(rows, dict) else rows
    out = {r["verse_key"]: words(r["arabic_text"]) for r in rows}
    if len(out) != 6236:
        raise ValueError(f"expected 6236 verses, found {len(out)}")
    # The corpus prints the basmala in front of verse 1 of other surahs; it is not part of that verse.
    basmala = out["1:1"][:4]
    return {k: w[4:] if k.endswith(":1") and k != "1:1" and w[:4] == basmala else w for k, w in out.items()}


def cited_hadiths() -> List[Dict[str, Any]]:
    """Every hadith with an unambiguous number, taken from the stored edition.

    The corpus's own number restarts in each book. Both files list the same hadiths in the same
    order; that is checked text by text, so a shifted file stops the build.
    """
    rows = _load(HADITH)["hadiths"]
    out = []
    for source, (path, field) in EDITIONS.items():
        ours = [h for h in rows if h["source"] == source]
        theirs = _load(path)["hadiths"]
        if len(ours) != len(theirs):
            raise ValueError(f"{source}: {len(ours)} hadiths here, {len(theirs)} in the edition")
        for h, e in zip(ours, theirs):
            if _plain(h[field]) != _plain(e["text"]):
                raise ValueError(f"{h['id']}: text differs from edition number {e['hadithnumber']}")
            standard = e.get("arabicnumber")
            out.append({"id": h["id"], "collection": h["collection_name"], "book": h["book_number"],
                        "number": str(standard if standard is not None else e["hadithnumber"]),
                        "numbering": "standard" if standard is not None else "edition running number",
                        "arabic": h["hadith_text"]})
    return out


def _plain(s: str) -> str:
    return re.sub(r"\W+", "", s or "").lower()


def hadith_table() -> Dict[str, Any]:
    verses = verse_words()
    index: Dict[Tuple[str, ...], Set[str]] = defaultdict(set)
    for key, w in verses.items():
        for i in range(len(w) - N + 1):
            index[tuple(w[i:i + N])].add(key)

    quotes: Dict[str, Dict[str, Dict[str, Any]]] = defaultdict(dict)
    shared: Dict[str, Dict[str, Dict[str, Any]]] = defaultdict(dict)
    counts = {"passages": 0, "linked": 0, "shared": 0, "tooShort": 0, "noMatch": 0}
    for h in cited_hadiths():
        cite = {k: v for k, v in h.items() if k != "arabic"}
        for raw in _BRACKETED.findall(h["arabic"]):
            w = words(raw)
            counts["passages"] += 1
            found = [(i, index.get(tuple(w[i:i + N]), set())) for i in range(len(w) - N + 1)]
            passage = re.sub(r"\s+", " ", raw).strip()
            unique = {next(iter(s)) for _, s in found if len(s) == 1}
            several = set().union(*(s for _, s in found)) if found else set()
            if unique:
                counts["linked"] += 1
                for key in unique:
                    at = next(i for i, s in found if s == {key})
                    quotes[key].setdefault(h["id"], {**cite, "passage": passage, "matched": " ".join(w[at:at + N])})
            elif several:
                counts["shared"] += 1
                for key in several:
                    shared[key].setdefault(h["id"], {**cite, "passage": passage, "sharedBy": _sorted(several)})
            else:
                counts["tooShort" if len(w) < N else "noMatch"] += 1
    return {
        "rule": RULE,
        "establishes": "The hadith quotes words found in this verse and no other.",
        "doesNotEstablish": "That the hadith explains the verse, or that it is authentic. An unlisted verse "
                            "means no quotation was found, not that no hadith exists.",
        "sources": [_source(p) for p in (QURAN, HADITH, *(p for p, _ in EDITIONS.values()))],
        "counts": {"links": sum(map(len, quotes.values())), "verses": len(quotes),
                   "hadiths": len({i for v in quotes.values() for i in v}), **counts},
        "quotations": {k: list(quotes[k].values()) for k in _sorted(quotes)},
        "sharedPassages": {k: list(shared[k].values()) for k in _sorted(shared)},
    }


def _sorted(keys) -> List[str]:
    return sorted(keys, key=lambda k: tuple(map(int, k.split(":"))))


def science_table() -> Dict[str, Any]:
    known = set(verse_words())
    links: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    files, names = [], set()
    for path in sorted(SCIENCE.rglob("*.py")):
        if "test" in path.name or "/tests/" in str(path):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "islamic_source" not in text:
            continue
        for cls in [c for c in ast.parse(text).body if isinstance(c, ast.ClassDef)]:
            declared = next((ast.literal_eval(n.value) for n in cls.body if isinstance(n, ast.Assign)
                             and any(getattr(t, "id", "") == "islamic_source" for t in n.targets)), "")
            refs = _VERSE_REF.findall(declared if isinstance(declared, str) else "")
            if not refs:
                continue
            rel = path.relative_to(ROOT)
            model = getattr(importlib.import_module(".".join(rel.with_suffix("").parts)), cls.name)()
            entry = {"model": cls.name, "title": getattr(model, "name", cls.name), "file": str(rel),
                     "declaredSource": declared,
                     "equations": model.get_key_equations() if hasattr(model, "get_key_equations") else []}
            files.append(path)
            names.add(cls.name)
            for s, a, b in refs:
                for v in range(int(a), int(b or a) + 1):
                    if f"{s}:{v}" not in known:
                        raise ValueError(f"{rel}: declares {s}:{v}, which is not a verse")
                    if entry not in links[f"{s}:{v}"]:
                        links[f"{s}:{v}"].append(entry)
    return {
        "rule": "A model is linked to a verse when its class names that verse in islamic_source.",
        "establishes": "The model's author names this verse as its source.",
        "doesNotEstablish": "That the verse teaches the equations. No computed figures are shown: without "
                            "input the models return built-in defaults that say nothing about the verse.",
        "sources": [_source(p) for p in files],
        "counts": {"models": len(names), "verses": len(links), "links": sum(map(len, links.values()))},
        "models": {k: links[k] for k in _sorted(links)},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="compare with the stored tables; write nothing")
    check = ap.parse_args(argv).check
    stale = 0
    for path, build in ((HADITH_TABLE, hadith_table), (SCIENCE_TABLE, science_table)):
        table = build()
        text = json.dumps(table, ensure_ascii=False, indent=1) + "\n"
        if check:
            same = path.is_file() and path.read_text(encoding="utf-8") == text
            stale += not same
            print(path.name, "up to date" if same else "OUT OF DATE")
        else:
            path.write_text(text, encoding="utf-8")
            print(path.name, table["counts"])
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
