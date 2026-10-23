"""Readers for digitised Arabic editions.

The corpus is built from Internet Archive scans, which ship a DjVu XML sidecar
alongside the plain text. The sidecar is what makes *real* locators possible:

* the plain ``_djvu.txt`` is one long string with no page boundaries, so a
  page number in a citation would be a guess;
* the ``_djvu.xml`` has one ``<OBJECT>`` per scanned page, so a span's page
  can be stated exactly.

This module reads the XML and returns pages with their numbers, so that
every extracted row can say "vol. 1, p. 30" and mean it.

The scan page index and the printed page number are different things. The
scan index is what the file gives us and is always available; the printed
page number needs the ``_scandata`` sidecar and is often absent. The reader
therefore reports the scan index, and records the printed page number when
the sidecar supplies it. It never guesses one from the other.
"""

from __future__ import annotations

import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

#: The DjVu XML sidecar is namespaced by the word "DjVu", not by a URL.
_DJVU_NS = "http://djvu.sourceforge.net/"

#: Matches an Internet Archive identifier in a download URL.
_IA_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-]*$")


class SourceError(RuntimeError):
    """Raised when a source file cannot be read."""


@dataclass
class Page:
    """One scanned page of an edition.

    Attributes
    ----------
    page_number : int
        The scan page index, 1-based. This is the locator the corpus cites.
    printed_page : Optional[int]
        The page number printed on the page, when the scan data supplies it.
    text : str
        The page's text, with the lines joined.
    lines : List[str]
        The page's lines, in reading order, as the scan produced them.
    """

    page_number: int
    printed_page: Optional[int] = None
    text: str = ""
    lines: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        return {
            "pageNumber": self.page_number,
            "printedPage": self.printed_page,
            "text": self.text,
            "lineCount": len(self.lines),
        }


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def parse_djvu_xml(
    data: bytes, min_confidence: int = 0
) -> List[Page]:
    """Parse DjVu XML into a list of pages.

    Parameters
    ----------
    data : bytes
        The raw ``_djvu.xml`` file.
    min_confidence : int
        Drop words whose OCR confidence is below this value. The archive's
        scans carry an ``x-confidence`` attribute per word; words with
        confidence 0 are the ones the scanner could not read at all — page
        furniture, bleed-through from the facing page, marginalia and
        decorative rules. Keeping them corrupts the running text of the
        page, so they are dropped by default.

        A confidence of 0 is *not* the same as low confidence in the body
        text: a page can be read at 92% overall and still carry a block of
        zero-confidence noise at its head. Filtering at the word level, with
        the threshold named, is more honest than discarding whole pages.

    Returns
    -------
    List[Page]
        One :class:`Page` per scanned page, in order.
    """
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise SourceError(f"could not parse DjVu XML: {exc}") from exc

    pages: List[Page] = []
    index = 0
    for obj in root.iter():
        if _local(obj.tag) != "OBJECT":
            continue
        index += 1

        lines: List[str] = []
        for line in obj.iter():
            if _local(line.tag) != "LINE":
                continue
            words: List[str] = []
            for word in line.iter():
                if _local(word.tag) != "WORD":
                    continue
                if min_confidence:
                    raw = word.get("x-confidence")
                    if raw is not None:
                        try:
                            if int(raw) < min_confidence:
                                continue
                        except ValueError:
                            pass
                text = (word.text or "").strip()
                if text:
                    words.append(text)
            joined = " ".join(words)
            if joined.strip():
                lines.append(joined)

        pages.append(
            Page(
                page_number=index,
                text="\n".join(lines),
                lines=lines,
            )
        )
    return pages


def parse_scandata(data: bytes) -> Dict[int, int]:
    """Parse a ``_scandata`` sidecar into ``{scan_page: printed_page}``.

    The sidecar is XML with one ``<page leafNum="N">`` per leaf, each
    optionally holding a ``<pageNumber>`` — the number printed on the page.
    Leaves without a printed number are simply absent from the map.

    The keys are 1-based scan page numbers, matching :class:`Page`, so the
    two can be joined directly.
    """
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return {}

    mapping: Dict[int, int] = {}
    for elem in root.iter():
        if _local(elem.tag) != "page":
            continue
        raw_leaf = elem.get("leafNum")
        try:
            leaf = int(raw_leaf) if raw_leaf is not None else None
        except ValueError:
            leaf = None
        if leaf is None:
            continue
        printed: Optional[int] = None
        for child in elem.iter():
            if _local(child.tag) == "pageNumber":
                try:
                    printed = int((child.text or "").strip())
                except ValueError:
                    printed = None
                break
        if printed is not None:
            mapping[leaf + 1] = printed
    return mapping


def apply_printed_pages(
    pages: List[Page], scandata: Dict[int, int]
) -> List[Page]:
    """Attach printed page numbers to pages, where the sidecar has them."""
    for page in pages:
        if page.page_number in scandata:
            page.printed_page = scandata[page.page_number]
    return pages


def download(url: str, timeout: int = 180) -> bytes:
    """Fetch a URL's bytes, with a descriptive user agent."""
    request = urllib.request.Request(
        url, headers={"User-Agent": "QuranFrontier-research/1.0"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def archive_download_url(identifier: str, filename: str) -> str:
    """Build the download URL for a file in an Internet Archive item."""
    if not _IA_ID_RE.match(identifier):
        raise SourceError(f"{identifier!r} is not a valid archive identifier")
    return (
        f"https://archive.org/download/{identifier}/"
        + urllib.parse.quote(filename)
    )


def find_sidecar(
    identifier: str, suffix: str, candidates: List[str]
) -> Optional[str]:
    """Pick the first candidate filename that exists in the item.

    The archive's filenames for Arabic titles are inconsistent — trailing
    spaces, mixed Arabic and Persian characters, and varying extensions —
    so the item's file list is consulted rather than a name being guessed.
    """
    import json

    request = urllib.request.Request(
        f"https://archive.org/metadata/{identifier}",
        headers={"User-Agent": "QuranFrontier-research/1.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        metadata = json.load(response)

    names = [f.get("name", "") for f in metadata.get("files", [])]
    for candidate in candidates:
        for name in names:
            if name.endswith(suffix):
                return name
    return None
