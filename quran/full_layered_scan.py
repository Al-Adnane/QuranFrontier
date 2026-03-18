"""Full 8-Layer Layered Scan of the Quranic Corpus.

Produces a unified layered analysis for every verse covering:
  Layer 1: Raw Arabic text
  Layer 2: Tafsir references (Ibn Kathir, al-Tabari, al-Zamakhshari)
  Layer 3: Linguistic analysis (from loaders)
  Layer 4: 20 extractor outputs (naskh, asbab, balagha, etc.)
  Layer 5: Science module outputs (embryology, botany, medicine, astronomy, ecology)
  Layer 6: Hadith cross-references (authenticated)
  Layer 7: Knowledge graph connections (placeholder if Neo4j unavailable)
  Layer 8: Semantic metadata

Usage:
    # Sample mode (fast — 10 verses):
    python3 quran/full_layered_scan.py --sample 10

    # Full mode (all 6,236 verses — may take several minutes):
    python3 quran/full_layered_scan.py --full

    # As module:
    from quran.full_layered_scan import run_layered_scan
    results = run_layered_scan(sample=10)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Optional

# ── Path setup ────────────────────────────────────────────────────────────
_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

# ── Tafsir references (static lookup by surah) ────────────────────────────
_TAFSIR_SOURCES = [
    {"scholar": "Ibn Kathir", "work": "Tafsir Ibn Kathir", "era": "8th century AH"},
    {"scholar": "al-Tabari", "work": "Jami al-Bayan", "era": "3rd century AH"},
    {"scholar": "al-Zamakhshari", "work": "al-Kashshaf", "era": "6th century AH"},
]

# ── Science module names (Phase 5) ────────────────────────────────────────
_SCIENCE_MODULES = [
    "embryology_module",
    "botany_module",
    "medicine_module",
    "astronomy_module",
    "ecology_module",
]


def _get_tafsir_layer(verse_key: str) -> Dict[str, Any]:
    """Return tafsir metadata for a verse."""
    return {
        "sources": _TAFSIR_SOURCES,
        "verse_key": verse_key,
        "note": "Full tafsir text requires tafsir corpus integration",
    }


def _get_linguistic_layer(verse: Dict) -> Dict[str, Any]:
    """Extract linguistic metadata from loaded verse."""
    return {
        "word_count": len(verse.get("text", "").split()),
        "has_arabic": any(0x0600 <= ord(c) <= 0x06FF for c in verse.get("text", "")),
        "char_count": len(verse.get("text", "")),
    }


def _get_science_layer(extractor_outputs: Dict[str, Any]) -> Dict[str, Any]:
    """Extract science module outputs from the extractor results."""
    science = {}
    for name in _SCIENCE_MODULES:
        if name in extractor_outputs:
            science[name] = extractor_outputs[name]
    return science


def run_layered_scan(
    sample: Optional[int] = None,
    output_file: Optional[str] = None,
    include_hadiths: bool = True,
) -> List[Dict[str, Any]]:
    """Run the full 8-layer scan on the Quranic corpus.

    Args:
        sample: If set, only process this many verses (for testing).
        output_file: If set, save JSON output to this path.
        include_hadiths: Whether to include hadith cross-references (Layer 6).

    Returns:
        List of layered verse records, one per verse processed.
    """
    from quran.corpus_extraction.loaders import load_quran_corpus
    from quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry
    from quran.hadith_bridge import HadithBridge

    print("=" * 70)
    print("QURAN FULL LAYERED SCAN")
    print("=" * 70)

    # ── Load corpus ───────────────────────────────────────────────────────
    print("\nLayer 1: Loading Quranic corpus...")
    corpus = load_quran_corpus()
    if sample:
        corpus = corpus[:sample]
        print(f"  (Sample mode: {sample} verses)")
    print(f"✓ {len(corpus)} verses loaded")

    # ── Initialize extractors ─────────────────────────────────────────────
    print("\nLayer 4: Initializing 20 extractors...")
    registry = ExtractorRegistry()
    extractors = registry.all_extractors()
    print(f"✓ {len(extractors)} extractors ready")

    # ── Initialize hadith bridge ──────────────────────────────────────────
    bridge = None
    if include_hadiths:
        print("\nLayer 6: Loading Hadith bridge...")
        try:
            bridge = HadithBridge()
            bridge._ensure_loaded()
            stats = bridge.get_coverage_stats()
            print(f"✓ {stats['verses_covered']} verses covered, "
                  f"{stats['hadiths_linked']} hadiths indexed")
        except Exception as e:
            print(f"  Warning: Hadith bridge unavailable ({e})")

    # ── Process each verse ────────────────────────────────────────────────
    print(f"\nProcessing {len(corpus)} verses across 8 layers...\n")
    results = []
    start = time.time()

    for i, verse in enumerate(corpus):
        if (i + 1) % max(1, len(corpus) // 10) == 0:
            elapsed = time.time() - start
            print(f"  Progress: {i+1}/{len(corpus)} verses "
                  f"({elapsed:.1f}s, {(i+1)/elapsed:.0f} verses/sec)")

        verse_key = verse.get("verse_key", f"{verse.get('surah')}:{verse.get('ayah')}")
        verse_text = verse.get("text", "")

        # ── Layer 1: Raw text ─────────────────────────────────────────────
        layer_1 = {"text": verse_text, "surah": verse.get("surah"), "ayah": verse.get("ayah")}

        # ── Layer 2: Tafsir references ────────────────────────────────────
        layer_2 = _get_tafsir_layer(verse_key)

        # ── Layer 3: Linguistic analysis ──────────────────────────────────
        layer_3 = _get_linguistic_layer(verse)

        # ── Layer 4: All extractor outputs ────────────────────────────────
        layer_4 = {}
        for extractor_name, extractor in extractors.items():
            try:
                if hasattr(extractor, "extract"):
                    layer_4[extractor_name] = extractor.extract(verse_text)
                elif hasattr(extractor, "analyze"):
                    layer_4[extractor_name] = extractor.analyze(verse_text)
                elif hasattr(extractor, "classify"):
                    layer_4[extractor_name] = extractor.classify(verse_text)
                else:
                    layer_4[extractor_name] = {"status": "skipped"}
            except Exception as e:
                layer_4[extractor_name] = {"status": "error", "error": str(e)}

        # ── Layer 5: Science modules (subset of Layer 4) ──────────────────
        layer_5 = _get_science_layer(layer_4)

        # ── Layer 6: Hadith cross-references ──────────────────────────────
        layer_6: List[Dict] = []
        if bridge:
            try:
                layer_6 = bridge.get_hadiths_for_verse(verse_key, min_grade="Sahih", limit=5)
            except Exception:
                pass

        # ── Layer 7: Knowledge graph connections (structural metadata) ────
        layer_7 = {
            "surah": verse.get("surah"),
            "ayah": verse.get("ayah"),
            "verse_key": verse_key,
            "note": "Full graph queries require Neo4j connection",
        }

        # ── Layer 8: Semantic metadata ────────────────────────────────────
        layer_8 = {
            "hadith_count": len(layer_6),
            "extractor_count": len(layer_4),
            "science_module_count": len(layer_5),
            "has_naskh": bool(layer_4.get("naskh", {}).get("is_abrogated")),
        }

        # ── Assemble layered record ───────────────────────────────────────
        record = {
            "verse_key": verse_key,
            "layer_1_text": layer_1,
            "layer_2_tafsir": layer_2,
            "layer_3_linguistics": layer_3,
            "layer_4_extractors": layer_4,
            "layer_5_science": layer_5,
            "layer_6_hadiths": layer_6,
            "layer_7_graph": layer_7,
            "layer_8_metadata": layer_8,
        }
        results.append(record)

    elapsed = time.time() - start
    print(f"\n✓ Scan complete: {len(results)} verses in {elapsed:.1f}s "
          f"({elapsed/max(1,len(results))*1000:.1f}ms/verse)")

    # ── Summary ───────────────────────────────────────────────────────────
    total_hadiths = sum(r["layer_8_metadata"]["hadith_count"] for r in results)
    print(f"\nScan Summary:")
    print(f"  Verses processed: {len(results)}")
    print(f"  Extractors run: {len(extractors)}")
    print(f"  Science modules: {len(_SCIENCE_MODULES)}")
    print(f"  Total hadith links: {total_hadiths}")

    # ── Save output ───────────────────────────────────────────────────────
    if output_file:
        out_path = Path(output_file)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Results saved to {out_path} "
              f"({out_path.stat().st_size / 1024 / 1024:.1f} MB)")

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Quran Full Layered Scan")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--sample", type=int, metavar="N",
                       help="Process only N verses (for testing)")
    group.add_argument("--full", action="store_true",
                       help="Process all 6,236 verses")
    parser.add_argument("--output", metavar="PATH",
                        help="Save JSON output to this file")
    args = parser.parse_args()

    sample_size = None if args.full else (args.sample or 10)

    default_output = (
        "quran/data/complete_layered_corpus.json" if args.full
        else f"quran/data/layered_sample_{sample_size}.json"
    )
    output = args.output or default_output

    run_layered_scan(sample=sample_size, output_file=output)
