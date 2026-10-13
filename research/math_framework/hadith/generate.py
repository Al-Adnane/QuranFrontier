#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the hadith mathematical-framework artifacts.

Outputs (under ``research/math_framework/hadith/research/science/artifacts/output/``)
-------------------------------------------------
  <book_key>.json          one framework per (collection, book)
  index.json               corpus aggregate + metadata
  MATHEMATICAL_FRAMEWORK_HADITH.md   formal whitepaper (rendered Markdown)

Idempotent: re-running overwrites with the same deterministic content (only the
timestamp in index.json changes).

Reproduce with::

    python3 -m math_framework.hadith.generate
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

from .framework import (
    HadithBookFramework,
    aggregate_report,
    build_all_frameworks,
    corpus_totals,
)
from .loader import corpus_metadata, load_corpus

_OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def render_markdown(
    frameworks: Dict[str, HadithBookFramework],
    agg: Dict[str, object],
    totals: Dict[str, float],
    meta: Dict,
) -> str:
    """Render the framework collection as a formal Markdown whitepaper."""
    fws = [frameworks[k] for k in sorted(frameworks)]
    L = []
    L.append("# Mathematical Framework of the Hadith Corpus\n")
    L.append(
        "This document is **generated** from the hadith corpus by "
        "`research/math_framework/hadith`. Every number below is computed from the "
        "stored text and isnad chains; nothing is hand-entered. The corpus is "
        f"the {meta.get('total_hadiths', len(totals))}-hadith set from "
        + ", ".join(meta.get("sources", []))
        + ".\n"
    )
    L.append("## 0. What this is, and what it is not\n")
    L.append(
        "This is a *descriptive* framework: it measures the text. It does not "
        "claim to establish authenticity, meaning, or any theological "
        "proposition. Layers are tiered `ENGINE` when they are a fixed rule "
        "applied to the stored text.\n"
    )
    L.append("## 1. Corpus totals (computed)\n")
    L.append(f"- Hadiths: **{int(totals['hadiths']):,}**")
    L.append(f"- Words: **{int(totals['words']):,}**")
    L.append(f"- Letters (28-letter alphabet): **{int(totals['letters']):,}**")
    L.append(f"- Books (frameworks): **{agg['books']}**\n")
    L.append("## 2. Invariants\n")
    L.append(
        f"**{agg['invariants_passed']}/{agg['invariants_total']}** frameworks "
        "pass every structural invariant (measure decomposition, entropy "
        "bounds, Gershgorin bound on the narrator-graph spectral radius, "
        "probabilities summing to one).\n"
    )
    L.append("## 3. Aggregate statistics\n")
    z = agg["zipf"]
    L.append(
        f"- Zipf exponent γ over vocabulary: fitted for {z['fitted']} books, "
        f"mean **{z['mean']:.3f}** (range {z['min']:.3f} … {z['max']:.3f})"
        if z["fitted"] else "- Zipf exponent: not fitted"
    )
    L.append(
        f"- Narrator-graph spectral radius ρ: range "
        f"{agg['spectral_radius']['min']:.3f} … "
        f"{agg['spectral_radius']['max']:.3f}; "
        f"{agg['spectral_radius']['total_narrator_edges']:,} narrator edges "
        "in total"
    )
    isnad = agg["isnad"]
    L.append(
        f"- Isnad: mean chain length **{isnad['mean_chain_length']:.2f}**, "
        f"{isnad['truncated_chains']:,} zero-length chains, name-parse quality "
        f"**{isnad['parse_quality_mean'] * 100:.1f}%** (see caveat §5)\n"
    )
    L.append("## 4. Per-book frameworks\n")
    L.append(
        "| book | hadiths | words | types | γ | mean isnad | ρ (narrators) | "
        "verse links |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for f in fws:
        gam = f"{f.vocabulary.zipf_exponent:.2f}" if f.vocabulary.zipf_exponent else "—"
        L.append(
            f"| {f.provenance.collection} #{f.book} "
            f"| {f.measure.hadith_count} "
            f"| {f.measure.word_total:,} "
            f"| {f.vocabulary.type_count:,} "
            f"| {gam} "
            f"| {f.isnad.mean_chain_length:.2f} "
            f"| {f.isnad.narrator_spectral_radius:.2f} "
            f"| {f.verse_link.distinct_verse_count} |"
        )
    L.append("")
    L.append("## 5. Caveats\n")
    L.append(
        "- **Isnad layer.** Chain entries are stored as raw strings and carry "
        "the transmitted-form prefix (`: حَدَّثَنَا …`). Names are normalised by "
        "stripping diacritics only, so the same narrator may appear under more "
        "than one node. The narrator graph is therefore a *lower bound* on the "
        "true transmission network, not a canonical one. This is why H4 is "
        "reported with a parse-quality figure."
    )
    L.append(
        "- **Vocabulary layer.** Tokenisation is whitespace-splitting of the "
        "diacritised Arabic with combining marks removed; it is not a "
        "morphological segmentation. Type counts are consequently larger than "
        "a stemmed count would give."
    )
    L.append(
        "- **Verse linkage.** Uses the corpus's `all_related_verses` field "
        "verbatim; where the corpus records no link, none is inferred."
    )
    L.append(
        "- **Zero-length chains** are counted, not dropped: they are a "
        "property of the corpus (the text itself does not always carry an "
        "explicit isnad), and dropping them would bias the measure.\n"
    )
    L.append("## 6. What This Does NOT Establish\n")
    L.append(
        "A high narrator-graph spectral radius or a low Zipf exponent is a "
        "fact about the *digitised text and its metadata*, not about the "
        "religion, the authenticity of any narration, or the meaning of any "
        "passage. Nothing in this framework grades, ranks, or authenticates "
        "hadith; the `grade` field is carried through verbatim from the source "
        "and is not computed here.\n"
    )
    return "\n".join(L) + "\n"


def main() -> None:
    _OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading hadith corpus...")
    corpus = load_corpus()
    meta = corpus_metadata()
    print(f"  {len(corpus.hadiths):,} hadiths, {len(corpus.by_book)} books")

    print("Building frameworks per (collection, book)...")
    frameworks = build_all_frameworks(corpus)
    totals = corpus_totals(corpus)
    agg = aggregate_report(frameworks)

    for key, fw in sorted(frameworks.items()):
        (_OUTPUT_DIR / f"{key}.json").write_text(
            json.dumps(fw.to_dict(), ensure_ascii=False, indent=2)
        )

    index = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "schema": frameworks[next(iter(frameworks))].schema if frameworks else None,
        "corpus_totals_computed": {
            "hadiths": int(totals["hadiths"]),
            "words": int(totals["words"]),
            "letters": int(totals["letters"]),
        },
        "corpus_metadata": meta,
        "frameworks": len(frameworks),
        "invariants": {
            "passed": agg["invariants_passed"],
            "total": agg["invariants_total"],
        },
        "share_sums": agg["share_sums"],
        "zipf": agg["zipf"],
        "spectral_radius": agg["spectral_radius"],
        "isnad": agg["isnad"],
        "book_order": [
            {
                "book_key": fw.book_key,
                "collection": fw.provenance.collection,
                "book": fw.book,
                "hadiths": fw.measure.hadith_count,
                "words": fw.measure.word_total,
                "types": fw.vocabulary.type_count,
                "zipf": fw.vocabulary.zipf_exponent,
                "mean_chain_length": fw.isnad.mean_chain_length,
                "rho_narrators": fw.isnad.narrator_spectral_radius,
                "verse_links": fw.verse_link.distinct_verse_count,
            }
            for fw in sorted(frameworks.values(), key=lambda f: f.book_key)
        ],
    }
    (_OUTPUT_DIR / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2)
    )

    md = render_markdown(frameworks, agg, totals, meta)
    (_OUTPUT_DIR / "MATHEMATICAL_FRAMEWORK_HADITH.md").write_text(md, encoding="utf-8")

    print("Done.")
    print(f"  Frameworks: {len(frameworks)} -> {_OUTPUT_DIR}")
    print(f"  Invariants: {agg['invariants_passed']}/{agg['invariants_total']} passed")
    print(f"  Share sums: " + ", ".join(
        f"{k}={v:.6f}" for k, v in agg["share_sums"].items()))


if __name__ == "__main__":
    main()
