#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the corpus annotation-framework artifacts.

Outputs (under ``research/math_framework/corpus/research/science/artifacts/output/``)
-------------------------------------------------
  surah_001.json .. surah_114.json   per-surah framework JSON
  index.json                          corpus aggregate + metadata
  MATHEMATICAL_FRAMEWORK_CORPUS.md    formal whitepaper (rendered Markdown)

Reproduce with::

    python3 -m math_framework.corpus.generate
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

from .framework import (
    CorpusFramework,
    aggregate_report,
    build_all_frameworks,
    corpus_totals,
)
from .loader import load_layers

_OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def render_markdown(
    frameworks: Dict[int, CorpusFramework],
    agg: Dict[str, object],
    totals: Dict[str, float],
) -> str:
    fws = [frameworks[s] for s in sorted(frameworks)]
    L = ["# Mathematical Framework of the Multi-Layer Corpus\n"]
    L.append(
        "Generated from the corpus annotation layers by `research/math_framework/corpus`. "
        "Layers work from the morphological word list, the root inventory, the "
        "semantic-field tags, the 20 verse clusters and the qiraat variants — "
        "complementary to the text-based `research/math_framework/quran`. Every number is "
        "computed; nothing is hand-entered.\n"
    )
    L.append("## 0. Scope\n")
    L.append(
        "Descriptive only. These are measured properties of the corpus "
        "annotations, not claims about meaning. All layers are tiered `ENGINE`.\n"
    )
    L.append("## 1. Corpus totals (computed)\n")
    L.append(f"- Words: **{int(totals['words']):,}**")
    L.append(f"- Letters (28-letter alphabet): **{int(agg['letters']):,}**")
    L.append(f"- Rooted tokens: **{int(totals['root_tokens']):,}**")
    L.append(f"- Frameworks: **{agg['surahs']}** surahs\n")
    L.append("## 2. Invariants\n")
    L.append(
        f"**{agg['invariants_passed']}/{agg['invariants_total']}** frameworks pass "
        "every structural invariant (measure decomposition, entropy bounds, "
        "Gershgorin bound on the root-graph spectral radius).\n"
    )
    z = agg["zipf"]
    L.append("## 3. Aggregate statistics\n")
    if z["fitted"]:
        L.append(
            f"- Root Zipf exponent γ: fitted for {z['fitted']} surahs, mean "
            f"**{z['mean']:.3f}** (range {z['min']:.3f} … {z['max']:.3f})"
        )
    L.append(
        f"- Root co-occurrence graph spectral radius ρ: range "
        f"{agg['spectral_radius']['min']:.2f} … "
        f"{agg['spectral_radius']['max']:.2f}; "
        f"{agg['spectral_radius']['total_root_edges']:,} root edges in total"
    )
    sf = agg["semantic_fields"]
    L.append(
        f"- Semantic fields: **{sf['distinct_across_corpus']}** distinct across the "
        "corpus; most frequent: "
        + ", ".join(f"{k} ({v:,})" for k, v in sf["top"][:5])
    )
    L.append(
        f"- Qiraat: **{agg['qiraat']['variant_verses']}** verses carry a "
        "documented variant (Hafs baseline)\n"
    )
    L.append("## 4. Per-surah frameworks\n")
    L.append("| surah | name | words | roots | hapax | γ | ρ (roots) | fields | "
             "cluster | variants |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for f in fws:
        gam = f"{f.roots.zipf_exponent:.2f}" if f.roots.zipf_exponent else "—"
        L.append(
            f"| {f.surah} | {f.name_en} | {f.measure.word_count} "
            f"| {f.roots.root_type_count} | {f.roots.hapax_roots} | {gam} "
            f"| {f.roots.graph_spectral_radius:.2f} "
            f"| {f.semantic_fields.distinct_fields} "
            f"| {f.clusters.dominant_cluster} "
            f"| {f.qiraat.variant_verse_count} |"
        )
    L.append("")
    L.append("## 5. Caveats\n")
    L.append(
        "- **Roots.** The `root` field is the corpus's own morphological "
        "annotation; particles and some function words carry no root and are "
        "counted as `rootless_token_count`, not as roots."
    )
    L.append(
        "- **Semantic fields.** Tags come from the corpus's own "
        "`semantic_fields` list (WordNet + classical-lexicography derived); a "
        "word may carry several or none. Entropy is over tagged occurrences."
    )
    L.append(
        "- **Clusters.** Cluster ids come from `verse_clusters.json` (20 "
        "clusters over the 6,236 verses). A cluster id of `-1` (unassigned) is "
        "excluded from the distribution."
    )
    L.append(
        "- **Qiraat.** Only the Hafs-baseline *differences* are stored in the "
        "corpus, so the count is a lower bound on transmission variation.\n"
    )
    L.append("## 6. What This Does NOT Establish\n")
    L.append(
        "Root counts, field entropies and cluster distributions describe the "
        "*annotation files*, not the Quran. A high root-graph spectral radius "
        "means the corpus's own root annotations co-occur densely in that "
        "surah; it is not a theological or semantic claim.\n"
    )
    return "\n".join(L) + "\n"


def main() -> None:
    _OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading corpus annotation layers...")
    layers = load_layers()
    print(f"  {len(layers.words):,} words, {len(layers.by_surah)} surahs, "
          f"{layers.cluster_count} clusters")

    print("Building 114 annotation frameworks...")
    frameworks = build_all_frameworks(layers)
    totals = corpus_totals(layers)
    agg = aggregate_report(frameworks)

    for s in range(1, 115):
        (_OUTPUT_DIR / f"surah_{s:03d}.json").write_text(
            json.dumps(frameworks[s].to_dict(), ensure_ascii=False, indent=2)
        )

    index = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "schema": frameworks[1].schema,
        "corpus_totals_computed": {k: int(v) for k, v in totals.items()},
        "frameworks": len(frameworks),
        "invariants": {
            "passed": agg["invariants_passed"],
            "total": agg["invariants_total"],
        },
        "share_sums": agg["share_sums"],
        "zipf": agg["zipf"],
        "spectral_radius": agg["spectral_radius"],
        "semantic_fields": agg["semantic_fields"],
        "qiraat": agg["qiraat"],
        "surah_order": [
            {
                "s": fw.surah,
                "name_en": fw.name_en,
                "words": fw.measure.word_count,
                "roots": fw.roots.root_type_count,
                "zipf": fw.roots.zipf_exponent,
                "rho_roots": fw.roots.graph_spectral_radius,
                "fields": fw.semantic_fields.distinct_fields,
                "dominant_cluster": fw.clusters.dominant_cluster,
            }
            for fw in (frameworks[s] for s in range(1, 115))
        ],
    }
    (_OUTPUT_DIR / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2)
    )

    md = render_markdown(frameworks, agg, totals)
    (_OUTPUT_DIR / "MATHEMATICAL_FRAMEWORK_CORPUS.md").write_text(md, encoding="utf-8")

    print("Done.")
    print(f"  Frameworks: {len(frameworks)} -> {_OUTPUT_DIR}")
    print(f"  Invariants: {agg['invariants_passed']}/{agg['invariants_total']} passed")
    print("  Share sums: " + ", ".join(
        f"{k}={v:.6f}" for k, v in agg["share_sums"].items()))


if __name__ == "__main__":
    main()
