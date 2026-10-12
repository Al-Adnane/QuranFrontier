#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quranic Word Modules Pipeline - Complete processing pipeline.

This pipeline:
1. Extracts words from Quran corpus
2. Analyzes morphology
3. Generates embeddings
4. Builds relationships
5. Creates individual word modules (~15,000 modules)
6. Builds knowledge graphs

Usage:
    python pipeline.py --extract --analyze --generate --output-dir ./modules
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import logging

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from word_modules.core.extractor import WordExtractor
from word_modules.core.morphological import MorphologicalAnalyzer
from word_modules.core.module_generator import ModuleGenerator, WordModuleData
from word_modules.agents.coordinator import MultiAgentCoordinator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WordModulePipeline:
    """
    Complete pipeline for generating Quranic word modules.
    """
    
    def __init__(self, output_dir: str = "./word_modules_output"):
        """
        Initialize pipeline.
        
        Args:
            output_dir: Directory for all outputs
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Subdirectories
        self.data_dir = self.output_dir / "data"
        self.modules_dir = self.output_dir / "modules"
        self.graphs_dir = self.output_dir / "graphs"
        
        for d in [self.data_dir, self.modules_dir, self.graphs_dir]:
            d.mkdir(exist_ok=True)
        
        # Components
        self.extractor = WordExtractor()
        self.morph_analyzer = MorphologicalAnalyzer()
        self.module_generator = ModuleGenerator(str(self.modules_dir))
        self.agent_coordinator: Optional[MultiAgentCoordinator] = None
        
        # Data storage
        self.extracted_words: Dict = {}
        self.agent_results: Dict = {}
        self.generated_modules: List[str] = []
        
    def run_extraction(self) -> Dict:
        """
        Step 1: Extract words from Quran corpus.
        
        Returns:
            Dictionary of extracted words
        """
        logger.info("="*70)
        logger.info("STEP 1: WORD EXTRACTION")
        logger.info("="*70)
        
        output_file = self.data_dir / "extracted_words.json"
        
        words = self.extractor.run_extraction(str(output_file))
        self.extracted_words = words
        
        stats = self.extractor.get_word_statistics()
        logger.info(f"Extraction complete:")
        logger.info(f"  Total occurrences: {stats['total_occurrences']}")
        logger.info(f"  Unique words: {stats['unique_words']}")
        logger.info(f"  Verses processed: {stats['verses_processed']}")
        logger.info(f"  Avg words/verse: {stats['avg_words_per_verse']}")
        
        return words
    
    def run_agent_analysis(self, max_workers: Optional[int] = None) -> Dict:
        """
        Step 2: Run multi-agent analysis on extracted words.
        
        Args:
            max_workers: Number of parallel workers
            
        Returns:
            Dictionary of agent results
        """
        logger.info("="*70)
        logger.info("STEP 2: MULTI-AGENT ANALYSIS")
        logger.info("="*70)
        
        if not self.extracted_words:
            logger.error("No extracted words. Run extraction first.")
            return {}
        
        self.agent_coordinator = MultiAgentCoordinator(max_workers=max_workers)
        
        # Prepare word data
        words_data = []
        for word, entry in self.extracted_words.items():
            word_data = {
                "word": entry.word,
                "normalized": entry.normalized,
                "count": entry.count,
                "occurrences": [
                    {
                        "verse_key": occ.verse_key,
                        "surah": occ.surah,
                        "ayah": occ.ayah,
                        "position": occ.position
                    }
                    for occ in entry.occurrences
                ],
                "contexts": {
                    occ.verse_key: {
                        "context_before": occ.context_before,
                        "context_after": occ.context_after,
                        "full_verse": occ.full_verse
                    }
                    for occ in entry.occurrences
                }
            }
            words_data.append((word, word_data))
        
        # Run parallel processing
        results_file = self.agent_coordinator.process_parallel_batches(
            words_data,
            str(self.data_dir),
            checkpoint_interval=1000
        )
        
        # Load results
        with open(results_file, 'r', encoding='utf-8') as f:
            self.agent_results = json.load(f)
        
        logger.info(f"Agent analysis complete: {len(self.agent_results)} words processed")
        
        return self.agent_results
    
    def run_module_generation(self, limit: Optional[int] = None):
        """
        Step 3: Generate individual Python modules for each word.
        
        Args:
            limit: Optional limit on number of modules to generate (for testing)
        """
        logger.info("="*70)
        logger.info("STEP 3: MODULE GENERATION")
        logger.info("="*70)
        
        if not self.extracted_words:
            logger.error("No extracted words. Run extraction first.")
            return
        
        words_data = []
        count = 0
        
        for word, entry in self.extracted_words.items():
            if limit and count >= limit:
                break
            
            # Get agent results for this word
            agent_data = self.agent_results.get(word, {})
            
            # Extract morphological data
            morph_data = agent_data.get("morphological", {})
            if morph_data.get("success"):
                morph = morph_data.get("data", {})
            else:
                # Fallback to direct analysis
                analysis = self.morph_analyzer.analyze(word)
                morph = analysis.to_dict()
            
            # Extract semantic data
            semantic_data = agent_data.get("semantic", {})
            embeddings = {}
            semantic_field = {}
            if semantic_data.get("success"):
                sem = semantic_data.get("data", {})
                embeddings = sem.get("embeddings", {})
                semantic_field = sem.get("semantic_field", {})
            
            # Extract tafsir data
            tafsir_data = agent_data.get("tafsir", {})
            tafsir_refs = {}
            if tafsir_data.get("success"):
                tafsir_refs = tafsir_data.get("data", {}).get("tafsir_refs", {})
            
            # Extract relationship data
            rel_data = agent_data.get("relationship", {})
            cooccurrences = {}
            if rel_data.get("success"):
                cooccurrences = rel_data.get("data", {}).get("cooccurrences", {})
            
            # Create module data
            module_data = WordModuleData(
                word=entry.word,
                normalized=entry.normalized,
                transliteration=self.module_generator.transliterate(word),
                root=morph.get("root"),
                pattern=morph.get("pattern"),
                pos=morph.get("pos", "unknown"),
                gender=morph.get("gender"),
                number=morph.get("number"),
                count=entry.count,
                occurrences=[
                    {
                        "verse_key": occ.verse_key,
                        "position": occ.position,
                        "surah": occ.surah,
                        "ayah": occ.ayah
                    }
                    for occ in entry.occurrences
                ],
                contexts={
                    occ.verse_key: {
                        "context_before": occ.context_before,
                        "context_after": occ.context_after,
                        "full_verse": occ.full_verse
                    }
                    for occ in entry.occurrences
                },
                embeddings=embeddings,
                semantic_field=semantic_field,
                tafsir_refs=tafsir_refs,
                cooccurrences=cooccurrences
            )
            
            words_data.append(module_data)
            count += 1
            
            if count % 1000 == 0:
                logger.info(f"Prepared {count} words for module generation...")
        
        logger.info(f"Generating {len(words_data)} word modules...")
        
        # Generate modules
        self.generated_modules = self.module_generator.generate_modules_batch(
            words_data,
            batch_size=100
        )
        
        # Generate index
        self.module_generator.generate_index_file(words_data)
        
        logger.info(f"Module generation complete: {len(self.generated_modules)} modules created")
    
    def build_relationship_graphs(self):
        """
        Step 4: Build relationship graphs from word data.
        """
        logger.info("="*70)
        logger.info("STEP 4: BUILDING RELATIONSHIP GRAPHS")
        logger.info("="*70)
        
        if not self.extracted_words:
            logger.error("No extracted words. Run extraction first.")
            return
        
        # Build co-occurrence graph
        cooccurrence_graph = {"nodes": [], "edges": []}
        
        # Add nodes
        for word, entry in self.extracted_words.items():
            cooccurrence_graph["nodes"].append({
                "id": word,
                "count": entry.count,
                "label": entry.word
            })
        
        # Add edges from co-occurrence data
        edge_count = 0
        for word, agent_data in self.agent_results.items():
            rel_data = agent_data.get("relationship", {})
            if rel_data.get("success"):
                coocs = rel_data.get("data", {}).get("cooccurrences", {})
                for other_word, score in coocs.items():
                    if score > 0.5:  # Threshold
                        cooccurrence_graph["edges"].append({
                            "source": word,
                            "target": other_word,
                            "weight": score
                        })
                        edge_count += 1
        
        # Save graph
        graph_file = self.graphs_dir / "cooccurrence_graph.json"
        with open(graph_file, 'w', encoding='utf-8') as f:
            json.dump(cooccurrence_graph, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Co-occurrence graph: {len(cooccurrence_graph['nodes'])} nodes, {edge_count} edges")
        
        # Build root-based graph
        root_graph = {"roots": {}, "words": {}}
        
        for word, agent_data in self.agent_results.items():
            morph_data = agent_data.get("morphological", {})
            if morph_data.get("success"):
                root = morph_data.get("data", {}).get("root")
                if root:
                    if root not in root_graph["roots"]:
                        root_graph["roots"][root] = []
                    root_graph["roots"][root].append(word)
                    root_graph["words"][word] = root
        
        root_file = self.graphs_dir / "root_graph.json"
        with open(root_file, 'w', encoding='utf-8') as f:
            json.dump(root_graph, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Root graph: {len(root_graph['roots'])} unique roots")
    
    def run_full_pipeline(
        self,
        extract: bool = True,
        analyze: bool = True,
        generate: bool = True,
        graphs: bool = True,
        max_workers: Optional[int] = None,
        module_limit: Optional[int] = None
    ):
        """
        Run complete pipeline.
        
        Args:
            extract: Run word extraction
            analyze: Run agent analysis
            generate: Run module generation
            graphs: Build relationship graphs
            max_workers: Number of parallel workers
            module_limit: Limit modules generated (for testing)
        """
        start_time = datetime.now()
        logger.info("="*70)
        logger.info("QURANIC WORD MODULES PIPELINE")
        logger.info("="*70)
        logger.info(f"Output directory: {self.output_dir}")
        logger.info(f"Start time: {start_time}")
        
        if extract:
            self.run_extraction()
        
        if analyze:
            self.run_agent_analysis(max_workers=max_workers)
        
        if generate:
            self.run_module_generation(limit=module_limit)
        
        if graphs:
            self.build_relationship_graphs()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("="*70)
        logger.info("PIPELINE COMPLETE")
        logger.info("="*70)
        logger.info(f"End time: {end_time}")
        logger.info(f"Duration: {duration:.2f}s ({duration/60:.2f}m)")
        logger.info(f"Output: {self.output_dir}")
        
        # Summary
        summary = {
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "duration_seconds": duration,
            "output_directory": str(self.output_dir),
            "statistics": {
                "extracted_words": len(self.extracted_words),
                "processed_by_agents": len(self.agent_results),
                "generated_modules": len(self.generated_modules)
            }
        }
        
        summary_file = self.output_dir / "pipeline_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Summary saved to: {summary_file}")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Quranic Word Modules Pipeline"
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[2]) + '/quran/word_modules/output',
        help="Output directory for all generated files"
    )
    parser.add_argument(
        "--extract",
        action="store_true",
        help="Run word extraction"
    )
    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Run agent analysis"
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        help="Generate word modules"
    )
    parser.add_argument(
        "--graphs",
        action="store_true",
        help="Build relationship graphs"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run complete pipeline"
    )
    parser.add_argument(
        "--max-workers",
        type=int,
        default=None,
        help="Maximum parallel workers"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of modules (for testing)"
    )
    
    args = parser.parse_args()
    
    # If --all, enable all steps
    if args.all:
        args.extract = True
        args.analyze = True
        args.generate = True
        args.graphs = True
    
    # If no steps specified, show help
    if not any([args.extract, args.analyze, args.generate, args.graphs]):
        parser.print_help()
        return
    
    # Run pipeline
    pipeline = WordModulePipeline(output_dir=args.output_dir)
    pipeline.run_full_pipeline(
        extract=args.extract,
        analyze=args.analyze,
        generate=args.generate,
        graphs=args.graphs,
        max_workers=args.max_workers,
        module_limit=args.limit
    )


if __name__ == "__main__":
    main()
