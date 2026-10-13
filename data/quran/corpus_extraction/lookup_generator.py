"""Generate lookup tables from extraction results.

This module takes extraction results and generates 20 JSON lookup files,
one per extractor, with complete coverage of all 6,236 verses.

Output structure:
- 20 files named {extractor_name}_lookup.json
- Each file contains 6,236 verse entries
- Each entry includes verse_key, verse_text, extraction_results, validation info
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

from data.quran.corpus_extraction.extraction_pipeline import run_extraction_pipeline, get_extraction_summary
from data.quran.corpus_extraction.ansari_validator import AnsariValidator


def generate_lookup_tables(output_dir: str = None, validate: bool = True) -> Dict[str, str]:
    """Generate 20 lookup tables from full extraction results.

    Process:
    1. Run full extraction pipeline (6,236 verses × 20 extractors)
    2. Optionally validate TIER_2+ results via Ansari
    3. Group results by extractor
    4. Write 20 JSON lookup files to output directory
    5. Return mapping of extractor names to file paths

    Args:
        output_dir: Directory to write lookup files (default: corpus_extraction/data/lookups/)
        validate: Whether to validate TIER_2+ extractions via Ansari (default: True)

    Returns:
        Dict mapping extractor names to lookup file paths

    Raises:
        ValueError: If extraction results are invalid
    """
    if output_dir is None:
        output_dir = str(Path(__file__).resolve().parents[2]) + '/quran/corpus_extraction/data/lookups'

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_path}")

    # Run extraction pipeline
    print("Step 1: Running extraction pipeline...")
    extraction_results = run_extraction_pipeline()
    print(f"✓ Extracted {len(extraction_results)} verses × 20 extractors")

    # Get summary
    summary = get_extraction_summary(extraction_results)
    print(f"  Error rate: {summary['error_rate']:.2%}")
    print(f"  Total null results: {summary['total_nulls']}")

    # Optionally validate
    if validate:
        print("\nStep 2: Validating extractions via Ansari API...")
        validator = AnsariValidator()
        validation_report = validator.validate_all_extractions(extraction_results)
        print(f"✓ Validation complete:")
        print(f"  Auto-approved (TIER_1): {validation_report['auto_approved']}")
        print(f"  API-approved (TIER_2+): {validation_report['api_approved']}")
        print(f"  Flagged for review: {validation_report['flagged']}")
        print(f"  Overall approval rate: {validation_report['approval_rate']:.2%}")
    else:
        print("\nStep 2: Validation skipped")

    # Group results by extractor
    print("\nStep 3: Grouping results by extractor...")
    extractor_lookups = {}

    # Initialize lookup structure for each extractor
    extractor_names = [
        'naskh', 'asbab', 'balagha', 'qiraat', 'cross_reference', 'asmaul_husna',
        'maqasid', 'addressee', 'emotional_valence', 'geographic', 'qawaid', 'botany',
        'ring_composition', 'ecological_ethics', 'character_network', 'pedagogical',
        'biblical_intertextuality', 'translation_variance', 'embryology', 'phonosemantics'
    ]

    for extractor_name in extractor_names:
        extractor_lookups[extractor_name] = []

    # Build lookup entries
    for result in extraction_results:
        verse_key = result['verse_key']
        verse_text = result['verse_text']

        for extractor_name, extraction in result['extractors'].items():
            if extractor_name not in extractor_lookups:
                continue  # Skip science modules added in Phase 5 (use separate lookup path)
            lookup_entry = {
                'verse_key': verse_key,
                'verse_text': verse_text,
                'extraction_result': extraction,
                'extraction_timestamp': datetime.utcnow().isoformat(),
                'surah': result['surah'],
                'ayah': result['ayah']
            }
            extractor_lookups[extractor_name].append(lookup_entry)

    # Write lookup files
    print("\nStep 4: Writing lookup files...")
    written_files = {}

    for extractor_name, entries in extractor_lookups.items():
        filename = f"{extractor_name}_lookup.json"
        filepath = output_path / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(entries, f, ensure_ascii=False, indent=2)

        written_files[extractor_name] = str(filepath)
        file_size_mb = filepath.stat().st_size / (1024 * 1024)
        print(f"✓ {filename}: {len(entries)} verses ({file_size_mb:.1f} MB)")

    print(f"\n✓ Generated {len(written_files)} lookup files in {output_path}")
    return written_files


def verify_lookups(lookup_dir: str = None) -> Dict[str, Any]:
    """Verify integrity of generated lookup files.

    Args:
        lookup_dir: Directory containing lookup files (default: corpus_extraction/data/lookups/)

    Returns:
        Verification report dict
    """
    if lookup_dir is None:
        lookup_dir = str(Path(__file__).resolve().parents[2]) + '/quran/corpus_extraction/data/lookups'

    lookup_path = Path(lookup_dir)
    report = {
        'files_found': 0,
        'total_verses': 0,
        'null_count': 0,
        'error_count': 0,
        'files': {}
    }

    if not lookup_path.exists():
        report['error'] = f"Directory not found: {lookup_path}"
        return report

    # Find all *_lookup.json files
    lookup_files = sorted(lookup_path.glob('*_lookup.json'))
    report['files_found'] = len(lookup_files)

    for filepath in lookup_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        file_report = {
            'verse_count': len(data),
            'file_size_mb': filepath.stat().st_size / (1024 * 1024),
            'nulls': 0,
            'errors': 0
        }

        for entry in data:
            result = entry.get('extraction_result')
            if result is None or result == {}:
                file_report['nulls'] += 1
                report['null_count'] += 1

            if isinstance(result, dict) and result.get('status') == 'error':
                file_report['errors'] += 1
                report['error_count'] += 1

        report['files'][filepath.name] = file_report
        report['total_verses'] += len(data)

    return report


def get_extractor_tier(extractor_name: str) -> str:
    """Get scholarly tier for an extractor.

    Args:
        extractor_name: Name of the extractor

    Returns:
        One of: 'TIER_1_CLASSICAL', 'TIER_2_MODERATE', 'TIER_3_MODERN', 'TIER_4_SPECULATIVE'
    """
    tier_1 = {
        'naskh', 'asbab', 'balagha', 'qiraat', 'cross_reference', 'asmaul_husna'
    }
    tier_2 = {
        'maqasid', 'addressee', 'emotional_valence', 'geographic', 'qawaid', 'botany'
    }
    tier_3 = {
        'ring_composition', 'ecological_ethics', 'character_network', 'pedagogical',
        'biblical_intertextuality', 'translation_variance'
    }
    tier_4 = {'embryology', 'phonosemantics'}

    if extractor_name in tier_1:
        return 'TIER_1_CLASSICAL'
    elif extractor_name in tier_2:
        return 'TIER_2_MODERATE'
    elif extractor_name in tier_3:
        return 'TIER_3_MODERN'
    elif extractor_name in tier_4:
        return 'TIER_4_SPECULATIVE'
    else:
        return 'UNKNOWN'
