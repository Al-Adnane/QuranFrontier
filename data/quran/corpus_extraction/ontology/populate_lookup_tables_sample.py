#!/usr/bin/env python3
"""
Sample script to populate lookup tables with first 100 verses.
Use this as a test before running full population on all 6,236 verses.

This demonstrates:
- Loading verses from corpus
- Running extractors
- Validating via Ansari
- Saving lookup tables

Full population run details:
- Expected time: ~10-20 minutes (20 extractors × 6,236 verses)
- Output size: ~200-500 MB (20 files × 25-30 KB each)
- Error handling: Failed extractions included with error field
"""

import json
import sys
from pathlib import Path
from data.quran.corpus_extraction.ontology.verse_corpus_loader import VerseCorpusLoader
from data.quran.corpus_extraction.ontology.ansari_validator import AnsariValidator
from data.quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry


def populate_sample(sample_size: int = 100):
    """Populate lookup tables with first N verses."""
    output_dir = Path(str(Path(__file__).resolve().parents[3]) + '/quran/corpus_extraction/ontology/lookup_tables')
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load verses
    loader = VerseCorpusLoader()
    verses = loader.load()[:sample_size]  # First N verses
    print(f"Loaded {len(verses)} verses")

    # Initialize validator and registry
    validator = AnsariValidator()
    registry = ExtractorRegistry()

    # Get extractors
    extractor_names = sorted(list(registry.all_extractors().keys()))
    print(f"Processing {len(extractor_names)} extractors")

    # For each extractor
    for extractor_idx, extractor_name in enumerate(extractor_names, 1):
        print(f"\n[{extractor_idx}/{len(extractor_names)}] {extractor_name}...")

        extractor = registry.all_extractors()[extractor_name]
        lookup_entries = []

        # For each verse
        for verse_idx, verse in enumerate(verses, 1):
            try:
                # Extract
                extraction = extractor.extract(verse['text'])

                # Validate
                validation = validator.validate_source_chain(extractor_name)

                # Build entry
                entry = {
                    'verse_id': verse['full_reference'],
                    'surah': verse['surah'],
                    'ayah': verse['ayah'],
                    'source_attribution': extractor_name,
                    'ansari_validated': {
                        'valid': validation['valid'],
                        'confidence': validation['confidence'],
                    },
                    'extraction': extraction,
                }

                lookup_entries.append(entry)

            except Exception as e:
                # Include error
                entry = {
                    'verse_id': verse['full_reference'],
                    'surah': verse['surah'],
                    'ayah': verse['ayah'],
                    'source_attribution': extractor_name,
                    'ansari_validated': {
                        'valid': False,
                        'confidence': 0.0,
                    },
                    'error': str(e),
                }
                lookup_entries.append(entry)

            if verse_idx % 20 == 0:
                print(f"  {verse_idx}/{len(verses)} verses")

        # Save
        output_file = output_dir / f"{extractor_name}_lookup.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(lookup_entries, f, ensure_ascii=False, indent=2)

        print(f"  Saved {len(lookup_entries)} entries to {output_file}")

    print(f"\nSample complete. {len(extractor_names)} lookup files created.")
    print(f"Output: {output_dir}")


if __name__ == "__main__":
    populate_sample(sample_size=100)
