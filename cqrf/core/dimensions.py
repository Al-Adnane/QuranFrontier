"""The multi-dimensional rendering: every dimension the corpus holds, as mathematics.

The framework rendered the countable layers and treated tafsīr, asbāb and qirāʾāt as mere
text. That was wrong: **each of those is a relation on verses, and every relation has a
matrix representation.** The corpus is a *multiplex* — one incidence structure per
dimension — and the mathematics of a multiplex is the mathematics of its matrices.

    verse × dimension  →  an incidence / measure matrix
    per dimension      →  measured coverage, and a named absence where we hold nothing

Nothing here asserts that the dimensions co-vary. Cross-dimension structure is reported
only with its coverage, and a dimension with no data is named rather than zero-filled —
a zero would read as "measured, and absent", which is a different claim.

**Correction recorded.** An earlier pass reported qirāʾāt as 11 verses, having checked
only Sūrah 2. It is **247 verses across all 114 surahs**, each naming the differing
readers and the type of divergence. The under-count was mine.
"""
from __future__ import annotations

import collections
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

_ROOT = Path(__file__).resolve().parents[2]

# Every dimension, and whether we hold data for it. `absent` is recorded, not zero-filled.
DIMENSIONS: Dict[str, Dict[str, str]] = {
    "letters":            {"kind": "measure", "source": "L1 text → π(ν(a))"},
    "roots":              {"kind": "measure", "source": "morphology → π_R"},
    "revelation_place":   {"kind": "categorical", "source": "chapters.json"},
    "revelation_order":   {"kind": "ordinal", "source": "corpus revelation_context"},
    "asbab_specific":     {"kind": "boolean", "source": "corpus asbab_corpus.json"},
    "theme":              {"kind": "categorical", "source": "corpus asbab_corpus.json"},
    "qiraat_divergence":  {"kind": "measure", "source": "corpus qiraat_variants_selected.json"},
    "qiraat_types":       {"kind": "set", "source": "corpus qiraat_variants_selected.json"},
    "tafsir_works":       {"kind": "measure", "source": "L2 reception"},
    "citations_out":      {"kind": "measure", "source": "mined cross-references"},
    "citations_in":       {"kind": "measure", "source": "mined cross-references"},
    "balagha_covered":    {"kind": "boolean", "source": "L2 reception: is a balāgha work present?"},
    # named absences — no data, so no rendering
    "naskh":              {"kind": "absent", "source": "no abrogation study retrieved"},
    "hadith":             {"kind": "absent", "source": "hadith_references empty in 6,236/6,236"},
    "tajwid":             {"kind": "absent", "source": "no recitation data"},
    "wujuh_nazair":       {"kind": "absent", "source": "not modelled"},
    "ijaz":               {"kind": "absent", "source": "blocked: miracle scoring is a forbidden key"},
    "qisas_amthal_aqsam": {"kind": "absent", "source": "not modelled"},
}


def _load(p: Path, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default if default is not None else {}


def build(records: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Assemble the verse × dimension matrix from every source we hold."""
    verses = _load(_ROOT / "corpus" / "verses_raw.json", [])
    meta = {v["verse_key"]: v for v in verses}
    morph = {}
    import glob
    for f in sorted(glob.glob(str(_ROOT / "output" / "qurancom_morphology_*.json"))):
        for vk, rec in (_load(Path(f)) or {}).get("verses", {}).items():
            morph[vk] = rec
    qiraat = (_load(_ROOT / "corpus" / "qiraat_variants_selected.json") or {}).get("variants", {})
    asbab = (_load(_ROOT / "corpus" / "asbab_corpus.json") or {}).get("entries", {})

    out: Dict[str, Dict[str, Any]] = {}
    for r in records:
        vk = r["verseKey"]
        m = r["level4_auxiliaryMetrics"]
        rc = (meta.get(vk) or {}).get("revelation_context") or {}
        ab = asbab.get(vk) or {}
        qv = (qiraat.get(vk) or {}).get("variants") or {}
        rec = (r["level2_classicalScholarship"].get("reception") or {})

        row: Dict[str, Any] = {
            "letters": m.get("letterCount_sigma28"),
            "roots": (m.get("rootProfile") or {}).get("rootTokens"),
            "revelation_place": rc.get("revelation_place"),
            "revelation_order": rc.get("revelation_order"),
            "asbab_specific": ab.get("has_specific_sabab"),
            "theme": ab.get("theme"),
            "qiraat_divergence": len(qv) or None,
            "qiraat_types": sorted({d.get("type") for d in qv.values() if d.get("type")}) or None,
            "tafsir_works": len(rec.get("worksPresent") or []) or None,
            # sourced: is a balāgha work present for this verse? (not an invented device list)
            "balagha_covered": ((rec.get("perDiscipline") or {}).get("balagha") == "covered") or None,
        }
        out[vk] = row

    # citation degrees from the mined graph
    mined = _load(_ROOT / "cqrf" / "data" / "source_mining.json") or {}
    deg = (mined.get("crossReferences") or {}).get("degrees") or {}
    for vk, row in out.items():
        d = deg.get(vk) or {}
        row["citations_out"] = d.get("out") or None
        row["citations_in"] = d.get("in") or None

    return out


def coverage(matrix: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Per-dimension coverage — measured, with absences named rather than zero-filled."""
    n = len(matrix) or 1
    per: Dict[str, Any] = {}
    for dim, spec in DIMENSIONS.items():
        if spec["kind"] == "absent":
            per[dim] = {"kind": "absent", "covered": 0, "share": 0.0,
                        "reason": spec["source"]}
            continue
        if dim in ("citations_out", "citations_in"):
            covered = sum(1 for row in matrix.values() if row.get(dim))
        else:
            covered = sum(1 for row in matrix.values()
                          if row.get(dim) is not None and row.get(dim) is not False)
        per[dim] = {"kind": spec["kind"], "covered": covered, "share": round(covered / n, 4),
                    "source": spec["source"]}
    live = [d for d, v in per.items() if v["kind"] != "absent"]
    return {
        "verses": len(matrix),
        "dimensionsDeclared": len(DIMENSIONS),
        "dimensionsWithData": len(live),
        "dimensionsAbsent": len(DIMENSIONS) - len(live),
        "perDimension": per,
        "note": ("Coverage is measured. An absent dimension is named, never zero-filled: a "
                 "zero would read as 'measured, and nothing there', which is a different "
                 "and unsupported claim."),
    }


def structure(matrix: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """The multiplex as mathematics: per-verse dimensional richness, and its spread."""
    live = [d for d, s in DIMENSIONS.items() if s["kind"] != "absent"]
    rich: Dict[str, int] = {}
    for vk, row in matrix.items():
        rich[vk] = sum(1 for d in live if row.get(d) not in (None, False))
    vals = sorted(rich.values())
    n = len(vals) or 1
    top = sorted(rich.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    return {
        "dimensionsCounted": len(live),
        "richnessMin": vals[0] if vals else None,
        "richnessMedian": vals[n // 2] if vals else None,
        "richnessMax": vals[-1] if vals else None,
        "distinctRichnessValues": len(set(vals)),
        "richestVerses": [{"verse": v, "dimensions": k} for v, k in top],
        "discriminates": len(set(vals)) > 1,
        "note": ("Dimensional richness is a count of dimensions carrying a value — a "
                 "coverage measure, not a measure of importance. It is not a null-tested "
                 "statistic and no significance is claimed for it."),
    }
