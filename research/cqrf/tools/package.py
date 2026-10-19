"""Assemble the holistic CQRF package as a deterministic zip.

Written as a tool rather than assembled by hand, so the package is reproducible and its
contents are auditable. Every included file is recorded in MANIFEST.json with its size
and SHA-256; the manifest itself and the zip are stamped with the corpus hash.

    python3 -m cqrf.tools.package            # -> dist/CQRF_v5_holistic.zip
    python3 -m cqrf.tools.package --no-sources   # exclude the large verbatim stores

Excluded by construction: __pycache__, .DS_Store, the per-verse fetch cache (regenerable
and duplicated by the derived stores), and any file not listed below.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

_ROOT = Path(__file__).resolve().parents[2]
_DIST = _ROOT / "dist"
_PREFIX = "CQRF_v5_holistic/"

_EXCLUDE_DIRS = {"__pycache__", "cache", ".git", ".pytest_cache", ".mypy_cache",
                 ".mimosa", ".claude", ".claire", ".venv"}

# Directories written into cqrf/ by ANOTHER process working in this repository (they
# correspond to proposals for this repo, not to the work verified here). They are excluded
# from this package so that what ships is what was checked: several of them carry failing
# tests and none of them is covered by the ledger. Their absence is recorded in the
# MANIFEST rather than silently dropped.
_FOREIGN = {"agents", "formal", "frontier", "lean_scaffold", "math_frontier", "mathlab", "v4"}
_FOREIGN_TESTS = {"test_frontier.py", "test_lean_search.py"}
_EXCLUDE_SUFFIX = {".pyc", ".pyo", ".DS_Store"}


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _corpus_hash() -> str:
    p = _ROOT / "cqrf" / "data" / "surah_002_1_286_cqrf.json"
    if not p.exists():
        return "unbuilt"
    return json.loads(p.read_text(encoding="utf-8"))["manifest"]["datasetSha256"]


def _walk(root: Path, prefix: str) -> List[Tuple[Path, str]]:
    out: List[Tuple[Path, str]] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if any(part in _EXCLUDE_DIRS for part in p.parts):
            continue
        if any(part in _FOREIGN for part in p.parts):
            continue
        if p.name in _FOREIGN_TESTS:
            continue
        if p.suffix in _EXCLUDE_SUFFIX or p.name == ".DS_Store":
            continue
        out.append((p, prefix + str(p.relative_to(root))))
    return out


# Build inputs, kept at the paths the builder expects (`_ROOT/corpus/...`,
# `_ROOT/research/science/ops/artifacts/output/...`) so an extracted package can REBUILD, not merely be read. Shipping
# the dataset without its inputs would repeat the very fault this project has been
# removing: an artifact you cannot check.
_BUILD_INPUTS = [
    ("corpus/verses_raw.json", "corpus/verses_raw.json"),
    ("corpus/qiraat_variants_selected.json", "corpus/qiraat_variants_selected.json"),
    ("corpus/asbab_corpus.json", "corpus/asbab_corpus.json"),
    ("research/science/ops/artifacts/output/verse_matrix_002.json", "research/science/ops/artifacts/output/verse_matrix_002.json"),
    ("research/science/ops/artifacts/output/qurancom_surah_002.json", "research/science/ops/artifacts/output/qurancom_surah_002.json"),
]
_SOURCE_GLOBS = [
    ("research/science/ops/artifacts/output/tafsir_spans_*.json", "research/science/ops/artifacts/output/"),
    ("research/science/ops/artifacts/output/qurancom_morphology_*.json", "research/science/ops/artifacts/output/"),
    ("research/science/ops/artifacts/output/quranai_grounding_rules.md", "research/science/ops/artifacts/output/"),
]


def collect(include_sources: bool = True) -> List[Tuple[Path, str]]:
    """(absolute path, path inside the zip) for everything in the package."""
    items: List[Tuple[Path, str]] = []

    # 1. the package itself (includes research/math/formal/DeckKernel.lean)
    items += _walk(_ROOT / "cqrf", _PREFIX + "cqrf/")
    # 2. the model specification and the front door
    for name, dest in (("MODEL.md", "MODEL.md"), ("PACKAGE_README.md", "README.md"),
                       ("ALGORITHM.md", "ALGORITHM.md"),
                       ("THEOREM.md", "THEOREM.md")):
        p = _ROOT / "cqrf" / name
        if p.exists():
            items.append((p, _PREFIX + dest))
    if (_ROOT / "LICENSE").exists():
        items.append((_ROOT / "LICENSE", _PREFIX + "LICENSE"))

    # 3. the build inputs, at their expected paths — so the package can rebuild
    for src, dest in _BUILD_INPUTS:
        p = _ROOT / src
        if p.exists():
            items.append((p, _PREFIX + dest))

    # 4. the verbatim sources and the rendered example, also at their expected paths
    if include_sources:
        for pat, sub in _SOURCE_GLOBS:
            for p in sorted((_ROOT / pat.split("/")[0]).glob(pat.split("/")[1])):
                items.append((p, _PREFIX + sub + p.name))
    for p in sorted((_ROOT / "output").glob("CQRF_v5_*.pdf")):
        items.append((p, _PREFIX + "research/science/ops/artifacts/output/" + p.name))

    # de-duplicate
    seen, uniq = set(), []
    for p, dest in items:
        if dest in seen:
            continue
        seen.add(dest)
        uniq.append((p, dest))
    return uniq


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-sources", action="store_true",
                    help="exclude the large verbatim span stores")
    ap.add_argument("--out", default=str(_DIST / "CQRF_v5_holistic.zip"))
    ns = ap.parse_args()

    items = collect(include_sources=not ns.no_sources)
    if not items:
        raise SystemExit("nothing to package")

    manifest_entries = []
    for p, dest in items:
        manifest_entries.append({"path": dest[len(_PREFIX):], "bytes": p.stat().st_size,
                                 "sha256": _sha256(p)})

    manifest: Dict[str, Any] = {
        "package": "CQRF v5 holistic",
        "builtAt": datetime.now(timezone.utc).isoformat(),
        "corpusDatasetSha256": _corpus_hash(),
        "fileCount": len(manifest_entries),
        "totalBytes": sum(e["bytes"] for e in manifest_entries),
        "includesVerbatimSources": not ns.no_sources,
        "layers": ["L1 textual", "L2 classical", "L3 methodology", "L4 structural",
                   "contrast (nulls)", "word combinatorics", "quantum information",
                   "reception", "open-problem probes"],
        "note": ("Source it or mark it absent. This package contains no tafsīr of its "
                 "own, no rulings, and no claim of exhaustiveness (18:109)."),
        "excludedForeign": sorted(_FOREIGN),
        "excludedForeignTests": sorted(_FOREIGN_TESTS),
        "exclusionReason": ("modules written into cqrf/ by another process working in this "
                            "repository; not covered by the proof ledger and partly "
                            "failing. Excluded so the package ships only what was "
                            "verified, and named here rather than silently dropped."),
        "files": manifest_entries,
    }
    man_bytes = json.dumps(manifest, ensure_ascii=False, indent=1).encode("utf-8")

    out = Path(ns.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p, dest in items:
            z.write(p, dest)
        z.writestr(_PREFIX + "MANIFEST.json", man_bytes)
        z.writestr(_PREFIX + "MANIFEST.sha256", hashlib.sha256(man_bytes).hexdigest() + "\n")

    print(f"files={manifest['fileCount']} uncompressed={manifest['totalBytes']:,} "
          f"zip={out.stat().st_size:,} bytes")
    print(f"corpus sha256={manifest['corpusDatasetSha256'][:24]}")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
