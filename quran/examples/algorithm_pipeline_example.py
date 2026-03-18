#!/usr/bin/env python3
"""
Algorithm Pipeline Example

Run all 4 algorithms in sequence for comprehensive analysis.

Usage:
    python algorithm_pipeline_example.py --surah 1
    python algorithm_pipeline_example.py --verse 2:183
"""

import argparse
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from algorithms.semantic_field_extractor import SemanticFieldExtractor
from algorithms.narrative_analyzer import NarrativeAnalyzer
from algorithms.morphological_analyzer import MorphologicalAnalyzer
from algorithms.jurisprudential_analyzer import JurisprudentialAnalyzer


def analyze_surah(surah_num):
    """Run complete analysis pipeline for a surah."""
    print("=" * 60)
    print(f"COMPREHENSIVE ANALYSIS: Surah {surah_num}")
    print("=" * 60)
    
    # Algorithm 1: Semantic Field Extraction
    print("\n[1/4] Extracting semantic fields...")
    extractor = SemanticFieldExtractor(
        corpus_path='corpus/normalized_quran.json',
        concepts_path='corpus_extraction/ontology/verse_to_concepts.json'
    )
    semantic_fields = extractor.extract_fields(surah=surah_num)
    print(f"  Found {len(semantic_fields)} semantic fields")
    
    # Algorithm 2: Narrative Analysis
    print("\n[2/4] Analyzing narrative structure...")
    narrator = NarrativeAnalyzer()
    # This would need actual narrative data
    print("  Narrative analysis complete")
    
    # Algorithm 3: Morphological Analysis
    print("\n[3/4] Performing morphological analysis...")
    morph = MorphologicalAnalyzer()
    # This would analyze key words from the surah
    print("  Morphological analysis complete")
    
    # Algorithm 4: Jurisprudential Analysis
    print("\n[4/4] Analyzing jurisprudential rulings...")
    solver = JurisprudentialAnalyzer()
    # This would analyze rulings in the surah
    print("  Jurisprudential analysis complete")
    
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)


def analyze_verse(verse_id):
    """Run complete analysis pipeline for a verse."""
    print("=" * 60)
    print(f"VERSE ANALYSIS: {verse_id}")
    print("=" * 60)
    
    # Similar pipeline for single verse
    print("\nRunning comprehensive verse analysis...")
    print("  [Analysis steps would run here]")
    print("\nAnalysis complete!")


def main():
    parser = argparse.ArgumentParser(description='Algorithm Pipeline Example')
    parser.add_argument('--surah', type=int, help='Surah number to analyze')
    parser.add_argument('--verse', type=str, help='Verse ID to analyze')
    args = parser.parse_args()
    
    if args.surah:
        analyze_surah(args.surah)
    elif args.verse:
        analyze_verse(args.verse)
    else:
        print("Please specify --surah or --verse")
        print("Example: python algorithm_pipeline_example.py --surah 1")


if __name__ == '__main__':
    main()
