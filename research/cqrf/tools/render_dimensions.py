"""Render EVERY dimension the corpus holds, as mathematics.

    python3 -m cqrf.tools.render_dimensions    # -> cqrf/data/dimension_matrix.json
"""
from __future__ import annotations

import glob
import json
from datetime import datetime, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_DATA = _ROOT / "cqrf" / "data"

from research.cqrf.core import dimensions as dm   # noqa: E402


def main() -> None:
    records = []
    for f in sorted(glob.glob(str(_DATA / "surah_*_cqrf.json"))):
        records += json.loads(Path(f).read_text(encoding="utf-8"))["records"]
    matrix = dm.build(records)
    cov = dm.coverage(matrix)
    struct = dm.structure(matrix)
    doc = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "definition": ("Each dimension is a relation on verses and therefore has an "
                       "incidence representation. The corpus is a multiplex: one "
                       "structure per dimension, with measured coverage."),
        "coverage": cov,
        "structure": struct,
        "matrix": matrix,
        "correction": ("qirāʾāt was earlier reported as 11 verses after checking only "
                       "Sūrah 2; it is 247 verses across all 114 surahs."),
        "scope": ("Coverage and structure only. No cross-dimension claim is made, and an "
                  "absent dimension is named rather than zero-filled."),
    }
    dest = _DATA / "dimension_matrix.json"
    dest.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"verses={cov['verses']} dimensions: {cov['dimensionsWithData']} with data, "
          f"{cov['dimensionsAbsent']} absent")
    for d, v in cov["perDimension"].items():
        if v["kind"] != "absent":
            print(f"  {d:20} {v['covered']:>6} ({v['share']*100:5.1f}%)")
    print(f"richness min/med/max {struct['richnessMin']}/{struct['richnessMedian']}/"
          f"{struct['richnessMax']} discriminates={struct['discriminates']}")
    print(f"-> {dest.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
