#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the full mathematical framework artifacts for all 114 surahs.

Outputs
-------
research/science/ops/artifacts/output/
  surah_001.json ... surah_114.json   per-surah framework JSON (model_dump)
  index.json                          corpus aggregate + metadata
  MATHEMATICAL_FRAMEWORK_BY_SURAH.md  formal whitepaper (rendered Markdown)

The script is idempotent: re-running overwrites the files with the same
deterministic content (timestamp in index.json changes).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

from .alphabet import HAMZA_AS_ALEF
from .claims import seal_frameworks
from .framework import CorpusTotals, build_all_frameworks, aggregate_report
from .l8 import populate_l8
from .loader import load_chapters, load_surah_metadata
from .render import render_markdown

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIR = ROOT / "output"
CORPUS_JSON = ROOT / "corpus" / "normalized_quran_searchable.json"
CHAPTERS_JSON = ROOT / "corpus" / "chapters.json"


def _ensure_output() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _load_declared_totals() -> Dict[str, int]:
    """Read the canonical totals from quran_core metadata for comparison."""
    import importlib.util
    path = ROOT / "islamic" / "quran_core" / "src" / "data" / "quran_metadata.py"
    spec = importlib.util.spec_from_file_location("quran_metadata", str(path))
    assert spec and spec.loader, "cannot load quran_metadata"
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore
    return {
        "verses": int(getattr(mod, "TOTAL_VERSES")),
        "words": int(getattr(mod, "TOTAL_WORDS")),
        "letters": int(getattr(mod, "TOTAL_LETTERS")),
    }


def main() -> None:
    _ensure_output()

    # ----------------------------------------------------------------------
    # Load corpus and build frameworks
    # ----------------------------------------------------------------------
    print("Loading chapters and surah metadata...")
    chapters = load_chapters()
    metadata = load_surah_metadata()
    print("Building 114 frameworks...")
    frameworks = build_all_frameworks()
    assert len(frameworks) == 114, f"expected 114 frameworks, got {len(frameworks)}"

    # L8 is corpus-derived, so it is filled in here — not by a separate
    # post-process step that a plain regenerate would silently skip.
    print("Populating L8 (qiraat / tafsir / asbab)...")
    populate_l8(frameworks)

    # ----------------------------------------------------------------------
    # Corpus totals and aggregate report
    # ----------------------------------------------------------------------
    # The totals from `build_all_frameworks` are already consistent; we also
    # compute them via CorpusTotals for the JSON index.
    agg = aggregate_report(frameworks)
    totals = CorpusTotals(
        ayahs=agg["ayahs"],
        words=agg["words"],
        letters=agg["letters"],
    )
    declared = _load_declared_totals()

    # ----------------------------------------------------------------------
    # Write per-surah JSON files
    # ----------------------------------------------------------------------
    print(f"Writing {len(frameworks)} JSON files to {OUTPUT_DIR}...")
    for s in range(1, 115):
        fw = frameworks[s]
        # dataclass -> dict for JSON serialisation
        data = fw.to_dict()
        out_path = OUTPUT_DIR / f"surah_{s:03d}.json"
        out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    # ----------------------------------------------------------------------
    # Write index.json
    # ----------------------------------------------------------------------
    index = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "hamza_as_alef": bool(HAMZA_AS_ALEF),
        "corpus_totals_computed": {
            "ayahs": totals.ayahs,
            "words": totals.words,
            "letters": totals.letters,
        },
        "corpus_totals_declared": declared,
        "frameworks": len(frameworks),
        "invariants": {
            "passed": agg["invariants_passed"],
            "total": agg["invariants_total"],
        },
        "share_sums": agg["share_sums"],
        "zipf": agg["zipf"],
        "spectral_radius": agg["spectral_radius"],
        "entropy": agg["entropy"],
        "surah_order": [
            {
                "s": s,
                "name_en": fw.name_en,
                "name_ar": fw.name_ar,
                "ayahs": fw.ayah_count,
                "words": fw.measure.word_total,
                "letters": fw.measure.letter_total,
                "types": fw.vocabulary.type_count,
                "zipf": fw.vocabulary.zipf_exponent,
                "h_word": fw.measure.word_entropy_normalized,
                "h_letter": fw.letters.entropy_normalized,
                "rho": fw.graph.spectral_radius,
                "abjad_text": fw.abjad.text_abjad,
            }
            for s, fw in sorted(frameworks.items())
        ],
    }
    (OUTPUT_DIR / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2)
    )

    # ----------------------------------------------------------------------
    # Guardrail: seal every claim through the Muḥākam arbiter
    # ----------------------------------------------------------------------
    print("Sealing claims through Muḥākam guardrail...")
    arbiter, guard = seal_frameworks(frameworks)
    (OUTPUT_DIR / "guardrail_report.json").write_text(
        json.dumps(guard, ensure_ascii=False, indent=2)
    )
    assert guard["rejected"] == 0, f"guardrail rejections: {guard['rejections'][:3]}"

    # ----------------------------------------------------------------------
    # Render Markdown whitepaper
    # ----------------------------------------------------------------------
    print("Rendering MATHEMATICAL_FRAMEWORK_BY_SURAH.md ...")
    md = render_markdown(frameworks, agg, totals, declared)
    (OUTPUT_DIR / "MATHEMATICAL_FRAMEWORK_BY_SURAH.md").write_text(
        md, encoding="utf-8"
    )

    # ----------------------------------------------------------------------
    # Summary
    # ----------------------------------------------------------------------
    print("Done.")
    print(f"  JSON files: {OUTPUT_DIR}/surah_*.json")
    print(f"  Index:      {OUTPUT_DIR}/index.json")
    print(f"  Markdown:   {OUTPUT_DIR}/MATHEMATICAL_FRAMEWORK_BY_SURAH.md")
    print(f"  Guardrail:  {OUTPUT_DIR}/guardrail_report.json")
    print(f"  Claims:     {guard['admitted']}/{guard['total_claims']} admitted, "
          f"{guard['rejected']} quarantined")
    print(f"  Invariants: {agg['invariants_passed']}/{agg['invariants_total']} passed")
    print(f"  Shares: ayah={agg['share_sums']['ayah']:.12f}, "
          f"word={agg['share_sums']['word']:.12f}, "
          f"letter={agg['share_sums']['letter']:.12f}")


if __name__ == "__main__":
    main()
