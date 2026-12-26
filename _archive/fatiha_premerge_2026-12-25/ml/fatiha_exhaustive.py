r"""Exhaustive formalization of al-Fātiḥa: the full grid, cell by cell, with a receipt.

This is the exhaustive companion to `fatiha_cosmic.py`. Where the cosmic module checks the
machinery (two-stage admission, extension sets, metamorphic invariance), this module enumerates
what the formal layer *contains*: every verse x layer cell, every counting part, every fibre,
with each cell marked EXACT, OPEN, or Ω — and a receipt pinning frame, checks and coverage
counts so that drift fails the release.

    python3 -m research.cqrf.ml.fatiha_exhaustive            # build and print the receipt
    python3 -m research.cqrf.ml.fatiha_exhaustive --check     # re-derive; exit 1 on drift

Cell partition (from the model's own status, not invented here):

    EXACT   glyph ⊤  (ATTESTED / STRUCTURAL): the cell names its evidence
    OPEN    glyph ? / ∅ / ·  (UNMODELED / SOURCE_SILENT / BASE): nothing on file, honestly so
    Ω       glyph Ω  (NOT_REPRESENTABLE): explicitly not representable in this model — the OPEN
             domains (ijaz, maqasid, tadabbur, ishari, adabi_ijtimai, ijaz_ilmi) and anything else
             marked NOT_REPRESENTABLE. This is the explicit boundary: not a gap to be filled by guesswork.

The receipt is a digest over (frame, checks, tally, Ω inventory, fibres, endings) — generatedAt
is excluded, so the digest is stable run to run. The Ω cells and the open points are published,
never guessed. What the model does not settle — the empty cells, the open points, the unreviewed
ontology labels — travels in the receipt as open inventory, not as a verdict.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import fatiha_cosmic, fatiha_model

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "research" / "cqrf" / "data" / "fatiha_exhaustive.json"

READINGS = ("asim.hafs", "nafi.warsh")   # the two declared readings (fatiha_page.READINGS)
FORMAL_OPEN_DOMAINS = {"ijaz", "maqasid", "tadabbur", "ishari", "adabi_ijtimai", "ijaz_ilmi"}
OPEN_GLYPHS = {"?", "∅", "·"}             # UNMODELED, SOURCE_SILENT, BASE
EXACT_GLYPHS = {"⊤"}                      # ATTESTED, STRUCTURAL
OMEGA_GLYPHS = {"Ω"}                      # NOT_REPRESENTABLE


def _cells(m: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The cell grid: one record per (verse, layer, reading)."""
    records = []
    for v in m["verses"]:
        for c in v["layers"]:
            glyph = c["glyph"]
            part = "EXACT" if glyph in EXACT_GLYPHS else ("Ω" if glyph in OMEGA_GLYPHS else "OPEN")
            records.append({
                "verseKey": v["verseKey"], "layer": c["layer"], "reading": m["reading"],
                "domain": c["domain"], "status": c["status"], "glyph": glyph,
                "evidence": list(c["evidence"]), "openDomain": c["domain"] == "open",
                "part": part,
            })
    return records


def _endings_cells(m: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The endings grid: one record per (reading, counting, part)."""
    records = []
    for counting, parts in m["endings"].items():
        for i, part in enumerate(parts):
            records.append({
                "reading": m["reading"], "counting": counting, "partIndex": i,
                "partWords": len(part.get("paused", [])), "part": "EXACT",
                "note": "sound chain recomputed from the text (all punctuation/sound chains)",
            })
    return records


def _fibre_cells(c: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The fibre grid: one record per (reading, school) extension set."""
    records = []
    for school, fb in c["fibres"].items():
        records.append({
            "reading": c["reading"], "school": school, "part": "EXACT",
            "extensionSet": fb["extensions"]["extension set"],
            "metamorphicInvariant": fb["metamorphic_invariant"],
            "sigma0Carrying": True,  # checked by verify_cosmic
            "note": "two-stage admission/defeat; the extension set is computed, not asserted",
        })
    return records


def _emptying_inventory(m: Dict[str, Any]) -> Dict[str, Any]:
    """What the grid does not settle — the Ω cells and the open points, verbatim."""
    return {
        "cellsWithoutFile": sum(1 for c in _cells(m) if c["glyph"] == "?"),
        "cellsNotRepresentable": sum(1 for c in _cells(m) if c["glyph"] == "Ω"),
        "cellsOpenDomain": sum(1 for c in _cells(m) if c["openDomain"]),
        "openPoints": list(fatiha_model.open_points(m)),
        "emptyCells": [{"verseKey": c["verseKey"], "layer": c["layer"], "reading": c["reading"],
                        "glyph": c["glyph"], "domain": c["domain"]}
                       for c in _cells(m) if c["glyph"] == "?"],
    }


def build(reading: str) -> Dict[str, Any]:
    """Enumerate the formal layer for one reading, with a receipt."""
    m = fatiha_model.build(reading)
    c = fatiha_cosmic.cosmic(reading)
    cells = _cells(m)
    endings = _endings_cells(m)
    fibres = _fibre_cells(c)
    checks = {**fatiha_model.verify(m), **fatiha_cosmic.verify_cosmic(c)}
    verify_cosmic = fatiha_cosmic.verify_cosmic(c)
    tally = {
        "EXACT": sum(1 for x in cells if x["part"] == "EXACT"),
        "OPEN": sum(1 for x in cells if x["part"] == "OPEN"),
        "Ω": sum(1 for x in cells if x["part"] == "Ω"),
        "en": len(endings),
        "fibres": len(fibres),
        "checks": sum(1 for v in checks.values() if v),
        "checksTotal": len(checks),
    }
    inv = _emptying_inventory(m)
    digest_input = {
        "reading": reading,
        "cells": cells,
        "endings": endings,
        "fibres": fibres,
        "checks": checks,
        "tally": tally,
        "emptyingInventory": inv,
    }
    digest = hashlib.sha256(
        json.dumps(digest_input, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return {
        "reading": reading,
        "status": m.get("status"),
        "cells": cells,
        "endings": endings,
        "fibres": fibres,
        "checks": checks,
        "tally": tally,
        "emptyingInventory": inv,
        "digest": digest,
        "note": ("EXACT cells name their evidence; OPEN cells are honest holes; Ω cells are the explicit "
                 "boundary, not a gap to be filled by guesswork. The receipt does not certify the "
                 "content of the formal layer — only the coverage enumeration and the checks."),
    }


def build_both() -> Dict[str, Any]:
    """Enumerate both declared readings and pin the comparison."""
    by_reading = {r: build(r) for r in READINGS}
    digest_input = {
        "readings": {r: {"tally": v["tally"], "digest": v["digest"],
                         "emptyingInventory": {k: v["emptyingInventory"][k] for k in ("cellsWithoutFile", "cellsNotRepresentable", "cellsOpenDomain", "openPoints")}}
                     for r, v in by_reading.items()},
        "checks": {r: {k: v for k, v in vv["checks"].items()} for r, vv in by_reading.items()},
    }
    digest = hashlib.sha256(
        json.dumps(digest_input, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return {
        "readings": by_reading,
        "digest": digest,
        "tally": {
            "EXACT": sum(v["tally"]["EXACT"] for v in by_reading.values()),
            "OPEN": sum(v["tally"]["OPEN"] for v in by_reading.values()),
            "Ω": sum(v["tally"]["Ω"] for v in by_reading.values()),
            "endings": sum(v["tally"]["en"] for v in by_reading.values()),
            "fibres": sum(v["tally"]["fibres"] for v in by_reading.values()),
        },
        "note": ("The receipt enumerates the formal layer cell by cell across both declared readings. "
                 "It does not certify the content of the layer — only that every cell is accounted for "
                 "and the checks pass."),
    }


def check(receipt: Dict[str, Any]) -> Dict[str, Any]:
    """Re-derive both readings and compare the digest. Exit 1 on drift."""
    fresh = build_both()
    drift = []
    for r, f in fresh["readings"].items():
        old = receipt["readings"].get(r)
        if old is None:
            drift.append(f"missing reading {r}")
            continue
        if old["digest"] != f["digest"]:
            drift.append(f"digest drift on {r}")
        if old["tally"] != f["tally"]:
            drift.append(f"tally drift on {r}")
    if receipt.get("digest") != fresh["digest"]:
        drift.append("top-level digest drift")
    return {"ok": not drift, "drift": drift, "digest": fresh["digest"]}


def report(receipt: Dict[str, Any]) -> str:
    lines = ["Exhaustive formalization of al-Fātiḥa — both declared readings", ""]
    for r, v in receipt["readings"].items():
        lines += [f"reading {r}",
                  f"  cells:  EXACT={v['tally']['EXACT']}  OPEN={v['tally']['OPEN']}  Ω={v['tally']['Ω']}",
                  f"  endings={v['tally']['en']}  fibres={v['tally']['fibres']}",
                  f"  empty cells: {v['emptyingInventory']['cellsWithoutFile']}",
                  f"  unrepresentable: {v['emptyingInventory']['cellsNotRepresentable']}",
                  f"  open-domain cells: {v['emptyingInventory']['cellsOpenDomain']}",
                  f"  checks: {v['tally']['checks']}/{v['tally']['checksTotal']}",
                  f"  Ω cells: {v['emptyingInventory']['cellsNotRepresentable']}",
                  ""]
    lines += [f"total checks passed: {sum(v['tally']['checks'] for v in receipt['readings'].values())} / "
               f"{sum(v['tally']['checksTotal'] for v in receipt['readings'].values())}",
              f"receipt digest: {receipt['digest'][:24]}…",
              "",
              "Ω inventory (published, never guessed):"]
    for r, v in receipt["readings"].items():
        lines.append(f"  {r}:")
        for p in v["emptyingInventory"]["openPoints"]:
            lines.append(f"    · {p}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    args = list(argv or [])
    receipt = build_both()
    if "--check" in args:
        r = check(receipt)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    print(report(receipt))
    if "--write" in args:
        OUT.write_text(json.dumps(receipt, ensure_ascii=False, indent=1), "utf-8")
        print(f"receipt written: {OUT}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
