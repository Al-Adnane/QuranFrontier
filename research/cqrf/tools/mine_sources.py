"""Mine the retrieved sources: the tradition's cross-references, and a root concordance.

Both read what we already hold — the verbatim commentary spans and the morphology — and
derive structure from *them* rather than from our own judgement.

    python3 -m cqrf.tools.mine_sources     # -> cqrf/data/source_mining.json
"""
from __future__ import annotations

import collections
import glob
import json
from datetime import datetime, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_DATA = _ROOT / "cqrf" / "data"
_OUT = _ROOT / "output"

from research.cqrf.core import concordance_roots as cr   # noqa: E402
from research.cqrf.core import crossrefs as xr            # noqa: E402


def _degrees(graph: dict) -> dict:
    """Per-verse out/in citation counts, over ALL edges."""
    import collections as _c
    out: _c.Counter = _c.Counter()
    inn: _c.Counter = _c.Counter()
    for key in graph["edges"]:
        u, v = key.split("->")
        out[u] += 1
        inn[v] += 1
    return {vk: {"out": out.get(vk, 0), "in": inn.get(vk, 0)}
            for vk in set(out) | set(inn)}


def main() -> None:
    # --- cross-reference graph, from the commentary text --------------------
    spans: dict = collections.defaultdict(dict)
    for f in sorted(glob.glob(str(_OUT / "tafsir_spans_*.json"))):
        for ed, byv in (json.loads(Path(f).read_text(encoding="utf-8")).get("spans") or {}).items():
            spans[ed].update(byv)
    graph = xr.build_graph(spans, verse_key="")
    graph_summary = xr.summarise(graph)

    # --- root concordance, from the morphology -----------------------------
    morph = {}
    for f in sorted(glob.glob(str(_OUT / "qurancom_morphology_*.json"))):
        su = str(int(Path(f).stem.split("_")[-1]))
        morph[su] = json.loads(Path(f).read_text(encoding="utf-8"))["verses"]
    root_index = cr.build_root_index(morph)
    root_summary = cr.summarise(root_index)

    doc = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "crossReferences": {
            "method": ("sūrah-name-anchored extraction from the verbatim commentary: "
                       "`سورة <name>` resolved against cqrf/data/chapters.json, plus "
                       "bracketed (s:a). Bare `d:d` is rejected — in this corpus it is "
                       "almost always volume:page."),
            "editions": graph["works"],
            "versesWithCommentary": graph["versesWithCommentary"],
            "versesCitingAnotherVerse": graph["versesWithCitations"],
            "citationInstances": graph["totalCitationInstances"],
            "summary": graph_summary,
            "sampleEdges": dict(list(graph["edges"].items())[:50]),
            # FULL per-verse degrees — the sample above is for inspection only and must
            # not be used for measurement (an earlier version did, under-counting the
            # citation dimension by two orders of magnitude)
            "degrees": _degrees(graph),
            "caution": ("Absence of an edge means we did not retrieve that citation, not "
                        "that the tradition is silent."),
        },
        "rootConcordance": {
            "method": "inverted index root -> verses, from the retrieved morphology",
            "summary": root_summary,
            "sampleIndex": {r: v[:6] for r, v in
                            list(root_index["index"].items())[:40]},
        },
        "scope": ("Derived from sources we hold. Descriptive only: no claim about meaning, "
                  "and no claim that a root's distribution is significant without a null."),
    }
    dest = _DATA / "source_mining.json"
    dest.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"cross-refs: {graph_summary['edges']} edges from "
          f"{graph['totalCitationInstances']} citations, "
          f"{graph['versesWithCitations']} verses citing")
    print(f"roots     : {root_summary['distinctRoots']} distinct, "
          f"{root_summary['hapaxRoots']} hapax, "
          f"{root_summary['versesWithRoots']} verses indexed")
    print(f"-> {dest.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
