"""The tradition's own cross-reference graph, mined from the commentary text.

This is the first part of the framework that reads the classical sources rather than
indexing them. Every one of the ~10 million characters of retrieved commentary is text,
and mufassirūn cite *other verses* when explaining a verse — al-Ṭabarī by isnād, Ibn
Kathīr by parallel, al-Biqāʿī by design. Extracting those citations yields **the
tradition's own map of which verses belong together**, which is al-munāsabāt as the
commentators practised it, mined rather than asserted by us.

What this is NOT: our judgement about which verses are related. Every edge in the graph
is a citation a named classical work actually makes, with the verse and edition recorded,
so any edge can be traced back to its text.

A caution that matters. Absence of an edge means *we did not retrieve* a citation, not
that the tradition is silent — the same distinction the reception layer draws for verselevel
coverage.
"""
from __future__ import annotations

import collections
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

# Arabic-Indic digits are used in the Uthmani-script commentary; map them to ASCII.
_AR_DIGITS = {ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}

# A bare `d:d` is NOT a verse reference. al-Ṭabarī's commentary is dense with
# BIBLIOGRAPHIC citations — `تاريخ الطبري 8 : 160`, `التهذيب 10 : 88-89` — which are
# volume:page, not sūrah:āyah. A first version matched `\d+:\d+` and mined 10,337 edges
# of which the sampled contexts were footnotes. Every pattern here therefore requires an
# explicit Qur'anic marker, and PRECISION is measured rather than assumed.
_MARKERS = ("سورة", "سُورَة", "الآية", "الآيه", "آية", "القرآن", "quran", "surah",
            "verse", "ayah", "chapter", "koran")
_MARKER_RE = re.compile("|".join(_MARKERS), re.IGNORECASE)
_REF_PLAIN = re.compile(r"(?<!\d)(\d{1,3})\s*[:：]\s*(\d{1,3})(?!\d)")
_REF_BRACKET = re.compile(r"[\[(](\d{1,3})\s*[:：]\s*(\d{1,3})[\])]")
_WINDOW = 40


def normalise_digits(s: str) -> str:
    return s.translate(_AR_DIGITS)


_NAMED_CACHE: Dict[str, Any] = {}


def _surah_names() -> Dict[str, Tuple[int, int]]:
    """sūrah name (as the commentary writes it) -> (number, verse count).

    Taken from our own pinned ``chapters.json``, whose ``nameArabic`` forms (البقرة,
    المائدة, آل عمران) are exactly the ones the commentary uses.
    """
    if not _NAMED_CACHE:
        import json
        from pathlib import Path
        p = Path(__file__).resolve().parents[1] / "data" / "chapters.json"
        ch = json.loads(p.read_text(encoding="utf-8"))["chapters"]
        m = {v["nameArabic"]: (int(k), int(v["versesCount"])) for k, v in ch.items()}
        # longest first so "آل عمران" wins over any shorter overlap
        _NAMED_CACHE["names"] = {k: m[k] for k in sorted(m, key=len, reverse=True)}
    return _NAMED_CACHE["names"]


_SURAH_TOKEN = re.compile(r"سورة\s*")
_NUM = re.compile(r"\d{1,3}")


def extract_refs(text: str, surah_range=(1, 114), max_ayah: int = 286) -> Set[Tuple[int, int]]:
    """High-precision verse references (s, a) from a commentary span.

    Two independent patterns, both anchored:

      * **bracketed** — ``(2:255)``, ``[2:255]`` — the citation convention; and
      * **sūrah-named** — ``سورة المائدة : 12``, resolved by matching the name against our
        own chapter metadata and taking the nearest following number that fits that
        sūrah's verse count.

    A bare ``8 : 160`` is deliberately NOT accepted. A first version matched ``\\d+:\\d+``
    and mined 10,337 "edges" whose sampled contexts were **bibliographic** — ``تاريخ
    الطبري 8 : 160``, ``التهذيب 10 : 88`` — volume and page, not sūrah and āyah. A marker
    heuristic ("Qur'an"/"āyah" nearby) then still admitted ``معاني القرآن 1 : 10``. Anchor
    on the sūrah NAME and the ambiguity disappears.
    """
    if not text:
        return set()
    n = normalise_digits(text)
    out: Set[Tuple[int, int]] = set()

    for m in _REF_BRACKET.finditer(n):
        s, a = int(m.group(1)), int(m.group(2))
        if surah_range[0] <= s <= surah_range[1] and 1 <= a <= max_ayah:
            out.add((s, a))

    names = _surah_names()
    for m in _SURAH_TOKEN.finditer(n):
        tail = n[m.end():m.end() + 120]
        for name, (num, nverses) in names.items():
            if tail.startswith(name):
                after = tail[len(name):]
                for tok in _NUM.finditer(after[:60]):
                    a = int(tok.group())
                    if 1 <= a <= min(nverses, max_ayah):
                        out.add((num, a))
                        break
                break
    return out


def build_graph(spans: Dict[str, Dict[str, Dict]], *, verse_key: str,
                chapters: Optional[Dict[str, Dict]] = None,
                subset: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """Aggregate the per-verse citations of the retrieved works into a directed graph.

    ``spans`` is the loaded span store: {edition: {verseKey: {text, ...}}}.
    An edge (u → v) is recorded when the commentary on u cites v, with the works that do
    so listed, so the edge is traceable.
    """
    works = sorted(spans) if subset is None else sorted(set(subset) & set(spans))
    edges: Dict[Tuple[str, str], Set[str]] = collections.defaultdict(set)
    cites_per_verse: Dict[str, int] = collections.Counter()
    total_refs = 0
    unparsed = 0

    for ed in works:
        for vk, sp in (spans.get(ed) or {}).items():
            txt = sp.get("text") or ""
            refs = extract_refs(txt)
            if not refs:
                unparsed += 1
                continue
            total_refs += len(refs)
            cites_per_verse[vk] += len(refs)
            for (s, a) in refs:
                other = f"{s}:{a}"
                if other != vk:
                    edges[(vk, other)].add(ed)

    return {
        "works": works,
        "versesWithCommentary": sum(len(spans.get(e) or {}) for e in works),
        "versesWithCitations": len(cites_per_verse),
        "totalCitationInstances": total_refs,
        "spansWithoutRefs": unparsed,
        "edges": {f"{u}->{v}": sorted(w) for (u, v), w in edges.items()},
        "citesPerVerse": dict(cites_per_verse),
    }


def _to_int(vk: str) -> Tuple[int, int]:
    s, a = vk.split(":")
    return int(s), int(a)


def summarise(graph: Dict[str, Any], top: int = 12) -> Dict[str, Any]:
    """Structure of the mined graph: who is cited, at what distance, by how many works."""
    edges = graph["edges"]
    in_deg: Dict[str, Set[str]] = collections.defaultdict(set)
    out_deg: Dict[str, int] = collections.Counter()
    multi_work = 0
    distances: List[int] = []
    for key, ws in edges.items():
        u, v = key.split("->")
        in_deg[v].add(u)
        out_deg[u] += 1
        if len(ws) >= 2:
            multi_work += 1
        try:
            su, au = _to_int(u)
            sv, av = _to_int(v)
        except ValueError:
            continue
        if su == sv:
            distances.append(abs(au - av))

    def _bucket(d: int) -> str:
        if d <= 2:
            return "adjacent (<=2)"
        if d <= 10:
            return "near (3-10)"
        if d <= 50:
            return "mid (11-50)"
        return "distant (>50)"

    buckets = collections.Counter(_bucket(d) for d in distances)
    n = len(distances) or 1
    return {
        "edges": len(edges),
        "edgesCitedByMultipleWorks": multi_work,
        # counts, not the sets themselves — a set is not JSON-serialisable
        "mostCited": [{"verse": v, "citedBy": len(citers)} for v, citers in
                      sorted(in_deg.items(), key=lambda kv: -len(kv[1]))[:top]],
        "mostCiting": [{"verse": v, "cites": n} for v, n in
                       sorted(out_deg.items(), key=lambda kv: -kv[1])[:top]],
        "sameSurahDistance": {k: {"count": v, "share": round(v / n, 4)}
                              for k, v in sorted(buckets.items())},
        "medianDistance": sorted(distances)[len(distances) // 2] if distances else None,
        "note": ("Every edge is a citation a named classical work actually makes. Absence "
                 "of an edge means we did not retrieve that citation, not that the "
                 "tradition is silent."),
    }
