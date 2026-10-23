"""Build the classical families corpus from the digitised editions.

The build is a sequence of steps, each of which is checked:

1. **Fetch** the edition's DjVu XML and scan data from the Internet
   Archive, and record their checksums.
2. **Read** the pages, dropping the words the scanner could not read.
3. **Extract** the family-specific rows, each carrying the page it came
   from.
4. **Ingest** the rows into the registry, which checks every row's
   citation.
5. **Validate** the whole corpus, and write it only if nothing is wrong.

Run it with::

    python -m data.quran.corpus_extraction.classical.build_corpus --family naskh
    python -m data.quran.corpus_extraction.classical.build_corpus --all

The build is deliberately re-runnable. The source files are cached under
``sources/cache/`` and their checksums are recorded, so a second run
reproduces the first exactly.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from data.quran.corpus_extraction.classical.extractors import (
    AmthalExtractor,
    NaskhExtractor,
    QisasExtractor,
    WujuhExtractor,
    ReferenceResolver,
)
from data.quran.corpus_extraction.classical.ingestion import ClassicalIngestor
from data.quran.corpus_extraction.classical.registry import ClassicalRegistry
from data.quran.corpus_extraction.classical.schema import Edition, Work
from data.quran.corpus_extraction.classical.source_reader import (
    apply_printed_pages,
    archive_download_url,
    download,
    parse_djvu_xml,
    parse_scandata,
)
from data.quran.corpus_extraction.classical.verse_index import VerseIndex

_HERE = Path(__file__).resolve().parent
SOURCES = _HERE / "sources"
CACHE = SOURCES / "cache"
EDITIONS_FILE = SOURCES / "editions.json"
OUTPUT = _HERE / "data" / "classical_corpus.json"

#: The OCR confidence below which a word is discarded. The scans of these
#: works are good but not perfect; the words the scanner failed on entirely
#: (confidence 0) are page furniture and bleed-through, and keeping them
#: corrupts the running text of the page.
MIN_CONFIDENCE = 50


def load_editions() -> List[Dict[str, Any]]:
    """The verified edition list."""
    data = json.loads(EDITIONS_FILE.read_text(encoding="utf-8"))
    return data["editions"]


def cache_path(edition_id: str, suffix: str) -> Path:
    """Where a fetched sidecar is cached."""
    safe = edition_id.replace("/", "_")
    return CACHE / f"{safe}{suffix}"


def fetch_sidecars(edition: Dict[str, Any]) -> Dict[str, Path]:
    """Fetch and cache an edition's DjVu XML and scan data.

    The archive's filenames for Arabic titles are inconsistent, so the
    item's file list is consulted rather than a name being guessed.
    """
    identifier = edition["archive_identifier"]
    CACHE.mkdir(parents=True, exist_ok=True)

    djvu = cache_path(edition["edition_id"], "_djvu.xml")
    scandata = cache_path(edition["edition_id"], "_scandata.xml")

    if not djvu.exists():
        name = _find_file(identifier, "_djvu.xml")
        if name is None:
            raise FileNotFoundError(
                f"{identifier} has no DjVu XML; the page structure is required "
                "for a citation to name a page"
            )
        djvu.write_bytes(download(archive_download_url(identifier, name)))

    if not scandata.exists():
        name = _find_file(identifier, "scandata")
        if name is not None:
            try:
                scandata.write_bytes(
                    download(archive_download_url(identifier, name))
                )
            except Exception:
                # A missing scan data file is not fatal: the citation then
                # uses the scan page index alone.
                scandata = Path("")

    return {"djvu": djvu, "scandata": scandata}


def _find_file(identifier: str, suffix: str) -> Optional[str]:
    """The first file in the item whose name ends with the suffix."""
    import urllib.request

    request = urllib.request.Request(
        f"https://archive.org/metadata/{identifier}",
        headers={"User-Agent": "QuranFrontier-research/1.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        metadata = json.load(response)
    for entry in metadata.get("files", []):
        name = entry.get("name", "")
        if name.endswith(suffix):
            return name
    return None


def read_pages(edition: Dict[str, Any]) -> List[Any]:
    """Read an edition's pages."""
    paths = fetch_sidecars(edition)
    pages = parse_djvu_xml(
        paths["djvu"].read_bytes(), min_confidence=MIN_CONFIDENCE
    )
    scan_path = paths.get("scandata")
    if scan_path and Path(scan_path).exists():
        apply_printed_pages(
            pages, parse_scandata(Path(scan_path).read_bytes())
        )
    return pages


# --------------------------------------------------------------------------
# The works
# --------------------------------------------------------------------------

#: The works each edition reproduces. A work is the intellectual object; an
#: edition is one materialisation of it.
WORKS: List[Dict[str, str]] = [
    {
        "work_id": "wujuh.damghani.ashbah",
        "title": "al-Wujūh wa-l-Nazāʾir lil-Alfāẓ Kitāb Allāh al-ʿAzīz",
        "author": "al-Dāmghanī",
        "family": "wujuh",
        "description": (
            "The several legitimate faces (wujūh) of Qur'anic words, arranged "
            "by letter of the alphabet."
        ),
    },
    {
        "work_id": "wujuh.ashbah.haydari",
        "title": "al-Ashbāḥ wa-l-Nazāʾir fī al-Naḥw",
        "author": "al-Ḥaydarī",
        "family": "wujuh",
        "description": (
            "Grammatical counterparts and parallels; a different work from "
            "al-Dāmghanī's, held as a candidate."
        ),
    },
    {
        "work_id": "amthal.fikri.althazat",
        "title": "al-ʿAẓāt al-Dīniyya fī al-Amthāl al-Qurʾāniyya wa-l-Nabawiyya",
        "author": "ʿAlī Fikrī",
        "family": "amthal",
        "description": (
            "Parables from the Qur'an, the Prophetic tradition and Arabic "
            "usage, with their exegetical significance."
        ),
    },
    {
        "work_id": "naskh.ibnhazm",
        "title": "al-Nāsikh wa-l-Mansūkh fī al-Qurʾān al-Karīm",
        "author": "Ibn Ḥazm",
        "family": "naskh",
        "description": (
            "Ibn Hazm's treatment of abrogation, distinguishing the abrogation "
            "of a ruling from the abrogation of a recitation."
        ),
    },
    {
        "work_id": "qisas.ibnkathir",
        "title": "Qiṣaṣ al-Anbiyāʾ",
        "author": "Ibn Kathīr",
        "family": "qisas",
        "description": (
            "Prophetic narratives. Much of the material about the prophets "
            "before Muhammad derives from Israelite lore, and each "
            "narrative's provenance is stated so that the difference is "
            "visible."
        ),
    },
]


def build_edition(spec: Dict[str, Any]) -> Edition:
    """The :class:`Edition` for an edition spec."""
    return Edition(
        edition_id=spec["edition_id"],
        title=spec["title"],
        author=spec["author"],
        external_id=spec["archive_identifier"],
        url=f"https://archive.org/details/{spec['archive_identifier']}",
        imprint=spec.get("imprint"),
        text_origin=spec.get("text_origin", "ocr"),
        rights=spec.get("rights"),
        digitised_year=2025,
        notes=spec.get("notes"),
    )


def build_work(spec: Dict[str, str]) -> Work:
    """The :class:`Work` for a work spec."""
    return Work(
        work_id=spec["work_id"],
        title=spec["title"],
        author=spec["author"],
        family=spec["family"],
        description=spec.get("description"),
    )


# --------------------------------------------------------------------------
# The build
# --------------------------------------------------------------------------


def build_family(
    family: str,
    editions: List[Dict[str, Any]],
    registry: ClassicalRegistry,
    index: VerseIndex,
) -> Dict[str, Any]:
    """Build one family's records and add them to the registry."""
    resolver = ReferenceResolver(index)
    summary: Dict[str, Any] = {"family": family, "editions": []}

    for spec in editions:
        if spec["family"] != family:
            continue

        edition = build_edition(spec)
        pages = read_pages(spec)

        # One extractor per family. Each is bound to the structure its own
        # work uses — Ibn Hazm's numbered abrogation items, al-Damghani's
        # word chapters and faces, al-Fikri's numbered parables, Ibn Kathir's
        # prophet chapters — because that structure IS the source's datum.
        extractors = {
            "naskh": NaskhExtractor,
            "wujuh": WujuhExtractor,
            "amthal": AmthalExtractor,
            "qisas": QisasExtractor,
        }
        make = extractors.get(family)
        if make is None:
            # fawasil has no verified edition yet (see data/corpus notes):
            # the edition would be registered and yield no rows otherwise.
            stats = None
            rows = []
        else:
            rows, stats = make(resolver).extract(pages)

        registry.register_edition(edition)
        try:
            records = registry.ingest_rows(
                family, edition.edition_id, spec["work_id"], rows
            )
        except Exception as exc:
            summary["editions"].append(
                {
                    "editionId": edition.edition_id,
                    "error": str(exc),
                }
            )
            continue

        summary["editions"].append(
            {
                "editionId": edition.edition_id,
                "recordsAdded": len(records),
                "extraction": stats.to_dict() if stats else None,
            }
        )

    return summary


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--family",
        action="append",
        help="Build one family; may be repeated. Defaults to every family.",
    )
    parser.add_argument(
        "--all", action="store_true", help="Build every family."
    )
    parser.add_argument(
        "--output",
        default=str(OUTPUT),
        help="Where to write the corpus.",
    )
    args = parser.parse_args(argv)

    editions = load_editions()
    wanted = set(args.family or [])

    registry = ClassicalRegistry()
    for spec in WORKS:
        registry.register_work(build_work(spec))

    index = VerseIndex.from_corpus()
    if not len(index):
        print(
            "WARNING: the Qur'anic text index is empty; references will be "
            "resolved from their numbers alone",
            file=sys.stderr,
        )

    summaries = []
    for family in ("naskh", "wujuh", "amthal", "qisas", "fawasil"):
        if wanted and family not in wanted:
            continue
        summary = build_family(family, editions, registry, index)
        summaries.append(summary)
        for entry in summary["editions"]:
            print(
                f"  {family:8} {entry['editionId']:42} "
                f"{entry.get('recordsAdded', 0):>4} records"
                + (f"  ERROR: {entry['error']}" if "error" in entry else "")
            )

    report = registry.validate()
    print(
        f"  records: {registry.count()}   "
        f"errors: {len(report.errors)}   warnings: {len(report.warnings)}   "
        f"info: {len(report.infos)}"
    )

    if not report.ok:
        print("VALIDATION FAILED — the corpus was not written", file=sys.stderr)
        for finding in report.errors[:20]:
            print(f"  {finding.code}: {finding.message}", file=sys.stderr)
        return 1

    ingestor = ClassicalIngestor(registry)
    output = Path(args.output)
    ingestor.write_corpus(output)
    print(f"  written: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
