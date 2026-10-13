#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Study Quran (Nasr et al., 2015) text extraction.

Reads the OCR/ebook text at ``quran/The Study Quran.txt`` (extracted from
``quran/reference/The Study Quran.pdf``) and returns, for a surah:

  * per-verse translation (split on the book's verse-separator glyphs), and
  * the numbered commentary entries for that surah.

Attribution: The Study Quran, ed. S. H. Nasr et al. (HarperOne, 2015).
Editorial framework: Perennialist/Traditionalist -- a MODERN compilation, treated
here as secondary (not equivalent to the classical mufassirun).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict

_ROOT = Path(__file__).resolve().parents[3]
TXT = _ROOT / "data" / "quran" / "The Study Quran.txt"

# The ebook renders Arabic verse-end marks as stray glyphs; these are the
# separators observed between verses (isolated single characters).
_SEP = re.compile(r"\s+[\u00a1*+JZjz{|ĊĚĪĺŊŚŪźƊƚȊ!\"#$%&()@`×→]\s+")
_NOTE = re.compile(r"^\s*(\d{1,4})\s+(\S.*)$")


def available() -> bool:
    return TXT.exists()


def _lines():
    return TXT.read_text(encoding="utf-8", errors="replace").splitlines()


# Anchor: the '¡' translation opener followed by the surah's known first verse.
_ANCHORS = {
    2: "\u00a1 Alif. L\u0101m. M\u012bm.",
    1: "\u00a1 In the Name of God",
}


def _surah_block(lines, surah: int):
    """Return (translation_block, commentary_lines) for a surah.

    Anchors on the surah's opening translation line (a '¡' opener plus the known
    first verse) and stops at the following 'Commentary' header.
    """
    anchor = _ANCHORS.get(surah)
    start = None
    if anchor:
        start = next((i for i, l in enumerate(lines) if l.strip().startswith(anchor)), None)
    if start is None:  # fallback: the surah-th '¡' opener
        openers = [i for i, l in enumerate(lines) if l.strip().startswith("\u00a1")]
        start = openers[surah - 1] if surah - 1 < len(openers) else None
    if start is None:
        return "", []
    cstart = next((i for i, l in enumerate(lines) if i > start and l.strip() == "Commentary"), None)
    if cstart is None:
        return "", []
    block = " ".join(l.strip() for l in lines[start:cstart] if l.strip())
    return block, lines[cstart + 1:]


def translations(surah: int, upto: int) -> Dict[str, str]:
    """Per-verse translation for ``surah`` up to ayah ``upto``."""
    if not available():
        return {}
    block, _ = _surah_block(_lines(), surah)
    if not block:
        return {}
    parts = [p.strip() for p in _SEP.split(block) if p.strip()]
    # strip a leading basmalah + '¡' from the first part
    if parts:
        parts[0] = re.sub(r"^.*?The Merciful\s*[\u00a1 ]*", "", parts[0]).strip()
    out = {}
    for i, p in enumerate(parts, 1):
        if i > upto:
            break
        out[f"{surah}:{i}"] = p
    return out


def commentary(surah: int, upto: int) -> Dict[str, str]:
    """Numbered commentary entries for ``surah`` (note number -> text)."""
    if not available():
        return {}
    _, clines = _surah_block(_lines(), surah)
    ents: Dict[int, str] = {}
    cur, buf = None, []
    for l in clines:
        m = _NOTE.match(l)
        if m and int(m.group(1)) <= upto:
            if cur is not None:
                ents[cur] = " ".join(buf).strip()
            cur = int(m.group(1)); buf = [m.group(2)]
        elif cur is not None and l.strip():
            buf.append(l.strip())
        elif cur is not None and int(cur) >= upto:
            break
    if cur is not None:
        ents[cur] = " ".join(buf).strip()
    return {str(k): v for k, v in ents.items()}


if __name__ == "__main__":
    print("available:", available())
    t = translations(2, 10)
    c = commentary(2, 10)
    for k in sorted(t, key=lambda x: int(x.split(":")[1])):
        print(k, "|", t[k][:70])
    print("notes:", sorted(c, key=int))
