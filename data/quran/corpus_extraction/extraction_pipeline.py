"""Extraction pipeline for running all 20 extractors on the full Quranic corpus.

This module orchestrates the extraction process:
1. Loads all 6,236 verses
2. Runs each verse through all 20 extractors (from ExtractorRegistry)
3. Adds hadith cross-references via HadithBridge
4. Returns aggregated results with structure: {verse_key, verse_text, extractors, hadiths}
"""

import time
from typing import List, Dict, Any
from pathlib import Path

from data.quran.corpus_extraction.loaders import load_quran_corpus
from data.quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry

# Hadith bridge — lazy import to avoid circular dependencies
_hadith_bridge = None

def _get_hadith_bridge():
    """Lazy-load the HadithBridge singleton."""
    global _hadith_bridge
    if _hadith_bridge is None:
        try:
            from data.quran.hadith_bridge import HadithBridge
            _hadith_bridge = HadithBridge()
            _hadith_bridge._ensure_loaded()
        except Exception:
            _hadith_bridge = None  # Gracefully degrade if bridge unavailable
    return _hadith_bridge


def run_extraction_pipeline() -> List[Dict[str, Any]]:
    """Run all 20 extractors on all 6,236 verses of the Quranic corpus.

    Process:
    1. Load corpus (6,236 verses)
    2. Initialize ExtractorRegistry (20 extractors)
    3. For each verse:
       - Run through each of the 20 extractors
       - Capture results with proper error handling
    4. Return aggregated results

    Returns:
        List of extraction results, one per verse:
        [
            {
                'verse_key': '1:1',
                'verse_text': 'بِسْمِ اللَّهِ...',
                'surah': 1,
                'ayah': 1,
                'extractors': {
                    'naskh': {...extraction result...},
                    'asbab': {...},
                    ...all 20 extractors...
                },
                'extraction_timestamp': '2026-03-18T...',
                'extractor_count': 20
            },
            ...6,236 verses total...
        ]

    Raises:
        FileNotFoundError: If corpus cannot be loaded
        ValueError: If corpus is incomplete
    """
    print("Loading Quranic corpus...")
    corpus = load_quran_corpus()
    print(f"✓ Loaded {len(corpus)} verses")

    print("Initializing ExtractorRegistry...")
    registry = ExtractorRegistry()
    extractors = registry.all_extractors()
    extractor_names = sorted(extractors.keys())
    print(f"✓ Registered {len(extractors)} extractors: {', '.join(extractor_names)}")

    results = []
    start_time = time.time()

    for idx, verse in enumerate(corpus):
        if (idx + 1) % 500 == 0:
            elapsed = time.time() - start_time
            rate = (idx + 1) / elapsed
            remaining = (len(corpus) - idx - 1) / rate if rate > 0 else 0
            print(f"Processing verses {idx + 1}/{len(corpus)} "
                  f"({rate:.0f} verses/sec, ~{remaining:.0f}s remaining)...")

        verse_key = verse.get('verse_key')
        verse_text = verse.get('text', '')

        extraction_result = {
            'verse_key': verse_key,
            'verse_text': verse_text,
            'surah': verse.get('surah'),
            'ayah': verse.get('ayah'),
            'extractors': {}
        }

        # Run each extractor
        for extractor_name, extractor in extractors.items():
            try:
                # Determine which method to call based on extractor interface
                if hasattr(extractor, 'extract'):
                    output = extractor.extract(verse_text)
                elif hasattr(extractor, 'analyze'):
                    output = extractor.analyze(verse_text)
                elif hasattr(extractor, 'classify'):
                    output = extractor.classify(verse_text)
                elif hasattr(extractor, 'map_to_maqasid'):
                    output = extractor.map_to_maqasid(verse_text)
                elif hasattr(extractor, 'extract_maxims'):
                    output = extractor.extract_maxims(verse_text)
                elif hasattr(extractor, 'tag'):
                    output = extractor.tag(verse_text)
                elif hasattr(extractor, 'detect'):
                    output = extractor.detect(verse_text)
                elif hasattr(extractor, 'map'):
                    output = extractor.map(verse_text)
                else:
                    output = {'status': 'skipped', 'reason': 'no compatible method found'}

                extraction_result['extractors'][extractor_name] = output

            except Exception as e:
                # Capture errors but don't stop pipeline
                extraction_result['extractors'][extractor_name] = {
                    'status': 'error',
                    'error_message': str(e),
                    'error_type': type(e).__name__
                }

        # ── Hadith cross-reference layer ────────────────────────────────
        bridge = _get_hadith_bridge()
        if bridge and verse_key:
            hadith_refs = bridge.get_hadiths_for_verse(verse_key, min_grade="Sahih", limit=5)
            extraction_result['hadiths'] = hadith_refs
        else:
            extraction_result['hadiths'] = []

        results.append(extraction_result)

    elapsed = time.time() - start_time
    print(f"✓ Extraction pipeline complete: {len(corpus)} verses × 20 extractors "
          f"in {elapsed:.1f}s ({elapsed/len(corpus)*1000:.1f}ms/verse)")

    return results


def count_extraction_errors(results: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count extraction errors by extractor.

    Args:
        results: Results from run_extraction_pipeline()

    Returns:
        Dict mapping extractor names to error counts
    """
    error_counts = {}

    for result in results:
        for extractor_name, extraction in result['extractors'].items():
            if isinstance(extraction, dict) and extraction.get('status') == 'error':
                error_counts[extractor_name] = error_counts.get(extractor_name, 0) + 1

    return error_counts


def count_extraction_nulls(results: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count null/empty extraction results by extractor.

    Args:
        results: Results from run_extraction_pipeline()

    Returns:
        Dict mapping extractor names to null counts
    """
    null_counts = {}

    for result in results:
        for extractor_name, extraction in result['extractors'].items():
            # Check if extraction is None, empty dict, or explicitly marked as null
            is_null = (
                extraction is None or
                (isinstance(extraction, dict) and not extraction) or
                (isinstance(extraction, dict) and extraction.get('status') == 'null')
            )
            if is_null:
                null_counts[extractor_name] = null_counts.get(extractor_name, 0) + 1

    return null_counts


def get_extraction_summary(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate summary statistics for extraction results.

    Args:
        results: Results from run_extraction_pipeline()

    Returns:
        Dict with counts and statistics
    """
    error_counts = count_extraction_errors(results)
    null_counts = count_extraction_nulls(results)

    return {
        'total_verses': len(results),
        'total_extractors': 20,
        'total_extractions': len(results) * 20,
        'error_counts_by_extractor': error_counts,
        'null_counts_by_extractor': null_counts,
        'total_errors': sum(error_counts.values()),
        'total_nulls': sum(null_counts.values()),
        'error_rate': sum(error_counts.values()) / (len(results) * 20) if len(results) > 0 else 0
    }
