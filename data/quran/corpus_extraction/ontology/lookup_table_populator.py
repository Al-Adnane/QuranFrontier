"""
Populate lookup tables for all 20 extractors across 6,236 verses.

Creates JSON lookup files for each extractor:
- Processes all 6,236 Quranic verses
- Validates sources via Ansari API
- Includes failed extractions with error field
- Saves to: quran/corpus_extraction/ontology/lookup_tables/{extractor_name}_lookup.json

Progress:
- Prints every 100 verses per extractor
- Shows completion status
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from data.quran.corpus_extraction.ontology.verse_corpus_loader import VerseCorpusLoader
from data.quran.corpus_extraction.ontology.ansari_validator import AnsariValidator
from data.quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry


class LookupTablePopulator:
    """Populates lookup tables for all extractors."""

    def __init__(self):
        """Initialize populator with loader, validator, and registry."""
        self.loader = VerseCorpusLoader()
        self.validator = AnsariValidator()
        self.registry = ExtractorRegistry()

    def get_extractor_names(self) -> List[str]:
        """Get list of all 20 extractor names."""
        return self.registry.list_extractors()

    def _get_extractor(self, extractor_name: str):
        """Get an extractor instance by name."""
        return self.registry.get_extractor(extractor_name)

    def populate(self, output_dir: str = None) -> Dict[str, Path]:
        """
        Populate lookup tables for all extractors.

        For each of the 20 extractors:
            For each of the 6,236 verses:
                - Run extractor.extract(verse_text)
                - Validate via Ansari API
                - Append to lookup table with metadata

        Args:
            output_dir: Directory to save lookup tables.
                       Defaults to quran/corpus_extraction/ontology/lookup_tables/

        Returns:
            Dictionary mapping extractor names to their output file paths.
        """
        if output_dir is None:
            output_dir = str(Path(__file__).resolve().parents[3]) + '/quran/corpus_extraction/ontology/lookup_tables'

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Load all verses once
        verses = self.loader.load()
        print(f"\nLoaded {len(verses)} verses from corpus")

        # Get all extractors
        extractor_names = self.get_extractor_names()
        print(f"Processing {len(extractor_names)} extractors")

        results = {}

        # For each extractor
        for extractor_idx, extractor_name in enumerate(extractor_names, 1):
            print(f"\n[{extractor_idx}/{len(extractor_names)}] Processing {extractor_name}...")

            try:
                extractor = self._get_extractor(extractor_name)
                lookup_entries = []

                # For each verse
                for verse_idx, verse in enumerate(verses, 1):
                    try:
                        # Extract from verse
                        extraction = extractor.extract(verse['text'])

                        # Validate via Ansari
                        validation = self.validator.validate_source_chain(extractor_name)

                        # Create lookup entry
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
                        # Include failed extraction with error field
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

                    # Print progress every 100 verses
                    if verse_idx % 100 == 0:
                        print(f"  {extractor_name}: {verse_idx}/{len(verses)} verses processed")

                # Save lookup table for this extractor
                output_file = output_path / f"{extractor_name}_lookup.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(lookup_entries, f, ensure_ascii=False, indent=2)

                results[extractor_name] = output_file
                print(f"✓ {extractor_name}: Saved {len(lookup_entries)} entries to {output_file}")

            except Exception as e:
                print(f"✗ {extractor_name}: Error - {e}")
                results[extractor_name] = None

        print(f"\n✓ Lookup table population complete")
        print(f"  Created {len([r for r in results.values() if r])} lookup files")

        return results

    def verify_coverage(self, output_dir: str = None) -> Dict[str, Any]:
        """
        Verify coverage of all verses and extractors.

        Returns:
            Coverage report with statistics.
        """
        if output_dir is None:
            output_dir = str(Path(__file__).resolve().parents[3]) + '/quran/corpus_extraction/ontology/lookup_tables'

        output_path = Path(output_dir)
        expected_verses = 6236
        expected_extractors = 20

        report = {
            'total_verses': expected_verses,
            'total_extractors': expected_extractors,
            'files_found': 0,
            'extractors_complete': 0,
            'total_entries': 0,
            'failed_entries': 0,
        }

        if not output_path.exists():
            print(f"Output directory not found: {output_path}")
            return report

        json_files = list(output_path.glob('*_lookup.json'))
        report['files_found'] = len(json_files)

        for json_file in json_files:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if isinstance(data, list):
                if len(data) == expected_verses:
                    report['extractors_complete'] += 1

                report['total_entries'] += len(data)

                # Count failed entries
                failed = sum(1 for entry in data if 'error' in entry)
                report['failed_entries'] += failed

        return report
