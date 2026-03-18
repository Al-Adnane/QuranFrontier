#!/usr/bin/env python3
"""
COMPREHENSIVE MATHEMATICAL MODELING SYSTEM

Builds complete mathematical models from extracted hadith scholarship data:
1. Narrator Network Graph
2. Authentication Probability Model
3. Grading Classification System
4. Cross-Reference Hypergraph
5. Temporal Analysis Model

Author: QuranFrontier Team
Date: March 16, 2026
"""

import os
import json
import networkx as nx
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Tuple, Set
from dataclasses import dataclass, field, asdict
import logging
from collections import defaultdict
import hashlib
import sys

# Add src to path for hadith integrity imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
try:
    from hadith_math.integrity.narrator_tokenizer import NarratorTokenValidator
    from hadith_math.integrity.graph_validator import GraphValidator
except ImportError:
    NarratorTokenValidator = None
    GraphValidator = None

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class NarratorNode:
    """Narrator in the graph"""
    id: str
    name: str
    generation: int
    reliability_score: float
    hadith_count: int
    students: List[str]
    teachers: List[str]
    locations: List[str]
    evaluations: List[Dict[str, Any]]


@dataclass
class HadithNode:
    """Hadith in the graph"""
    id: str
    text_arabic: str
    text_english: str
    grade: str
    authenticity_prob: float
    isnad_narrators: List[str]
    themes: List[str]
    quran_references: List[Tuple[int, int]]
    ruling_vector: List[float]


@dataclass
class MathematicalModel:
    """Complete mathematical model"""
    narrator_graph: Dict[str, Any]
    hadith_graph: Dict[str, Any]
    authentication_model: Dict[str, Any]
    grading_model: Dict[str, Any]
    cross_reference_graph: Dict[str, Any]
    temporal_model: Dict[str, Any]
    statistics: Dict[str, Any]


class ComprehensiveModelBuilder:
    """Build comprehensive mathematical models"""
    
    def __init__(self, extracted_knowledge_dir: str = "hadith/data/extracted_knowledge"):
        self.extracted_knowledge_dir = Path(extracted_knowledge_dir)
        
        # Initialize graphs
        self.narrator_graph = nx.DiGraph()
        self.hadith_graph = nx.Graph()
        self.cross_reference_graph = nx.MultiDiGraph()
        
        # Models
        self.authentication_model = {}
        self.grading_model = {}
        self.temporal_model = {}
        
        # Statistics
        self.stats = {
            "narrators": 0,
            "hadiths": 0,
            "edges": 0,
            "cross_references": 0,
            "generations": 0
        }
        
        # Load extracted data
        self.extractions = self._load_extractions()
    
    def _load_extractions(self) -> List[Dict[str, Any]]:
        """Load all extracted mathematical items"""
        all_extractions = []
        
        # Load from all extraction files
        extraction_files = list(self.extracted_knowledge_dir.glob("*extraction*.json"))
        
        for file in extraction_files:
            if "complete" in file.name or "category" in file.name:
                try:
                    with open(file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    if isinstance(data, list):
                        all_extractions.extend(data)
                    elif isinstance(data, dict) and 'extractions' in data:
                        all_extractions.extend(data['extractions'])
                    
                    logger.info(f"Loaded {file.name}")
                except Exception as e:
                    logger.warning(f"Could not load {file.name}: {str(e)}")
        
        logger.info(f"Total extractions loaded: {len(all_extractions)}")
        
        return all_extractions
    
    def build_narrator_graph(self) -> nx.DiGraph:
        """Build narrator network graph"""
        logger.info("Building narrator graph...")
        
        # Extract narrators from extractions
        narrator_mentions = defaultdict(list)
        
        for ext in self.extractions:
            if ext.get('category') == 'narrator_evaluation':
                narrator_name = ext.get('arabic_text', '')[:100]
                evaluation = ext.get('subcategory', '')
                reliability = self._evaluation_to_score(evaluation)
                
                narrator_mentions[narrator_name].append({
                    'evaluation': evaluation,
                    'reliability': reliability,
                    'source': ext.get('source_book', '')
                })
        
        # Create narrator nodes
        for narrator_name, evaluations in narrator_mentions.items():
            avg_reliability = np.mean([e['reliability'] for e in evaluations])
            
            self.narrator_graph.add_node(
                narrator_name,
                name=narrator_name,
                reliability_score=avg_reliability,
                evaluation_count=len(evaluations),
                evaluations=evaluations
            )
            
            self.stats["narrators"] += 1
        
        # Add edges based on co-occurrence in same source
        sources = defaultdict(list)
        for ext in self.extractions:
            if ext.get('category') == 'narrator_evaluation':
                source = ext.get('source_book', '')
                narrator = ext.get('arabic_text', '')[:100]
                sources[source].append(narrator)

        for source, narrators in sources.items():
            # Step 1: Clean narrator tokens
            clean_narrators = narrators
            if NarratorTokenValidator:
                clean_narrators = NarratorTokenValidator.filter_tokens(narrators)
                clean_narrators = NarratorTokenValidator.deduplicate_consecutive(clean_narrators)

            # Step 2: Build edges with self-loop guard
            for i in range(len(clean_narrators) - 1):
                source_narrator = clean_narrators[i]
                target_narrator = clean_narrators[i + 1]

                # GUARD: Skip self-loops
                if source_narrator != target_narrator:
                    self.narrator_graph.add_edge(
                        source_narrator,
                        target_narrator,
                        source=source,
                        weight=1.0
                    )
                    self.stats["edges"] += 1

        # Step 3: Verify result is a DAG and fix cycles
        if not nx.is_directed_acyclic_graph(self.narrator_graph):
            logger.warning("Graph contains cycles, attempting to remove...")
            cycles_removed = 0
            while not nx.is_directed_acyclic_graph(self.narrator_graph):
                try:
                    cycles = list(nx.simple_cycles(self.narrator_graph))
                    if not cycles:
                        break
                    cycle = cycles[0]
                    if GraphValidator:
                        GraphValidator.remove_cycle(self.narrator_graph, cycle)
                    cycles_removed += 1
                    if cycles_removed > 100:  # Safety limit
                        logger.error("Cycle removal exceeded safety limit")
                        break
                except Exception as e:
                    logger.error(f"Error removing cycle: {e}")
                    break
            if cycles_removed > 0:
                logger.info(f"Removed {cycles_removed} cycle-causing edges")
        
        logger.info(f"Narrator graph built: {self.narrator_graph.number_of_nodes()} nodes, {self.narrator_graph.number_of_edges()} edges")
        
        return self.narrator_graph
    
    def _evaluation_to_score(self, evaluation: str) -> float:
        """Convert Arabic evaluation to numerical score"""
        scores = {
            'thiqah': 0.95,
            'suduq': 0.80,
            'dabt': 0.85,
            'weakness': 0.40,
            'accusations': 0.10,
            'sahih': 0.95,
            'hasan': 0.80,
            'daif': 0.40,
            'mawdu': 0.10
        }
        
        for term, score in scores.items():
            if term in evaluation.lower():
                return score
        
        return 0.50  # Default
    
    def build_authentication_model(self) -> Dict[str, Any]:
        """Build Bayesian authentication model"""
        logger.info("Building authentication model...")
        
        # Extract authentication patterns
        auth_extractions = [e for e in self.extractions if e.get('category') == 'authentication']
        
        # Build probability distributions
        grade_distribution = defaultdict(int)
        for ext in auth_extractions:
            subcat = ext.get('subcategory', 'unknown')
            grade_distribution[subcat] += 1
        
        # Calculate priors
        total = sum(grade_distribution.values())
        priors = {
            grade: count / total
            for grade, count in grade_distribution.items()
        } if total > 0 else {}
        
        self.authentication_model = {
            "type": "Bayesian",
            "formula": "P(Authentic|E) = P(E|A) × P(A) / P(E)",
            "priors": priors,
            "grade_distribution": dict(grade_distribution),
            "total_samples": total,
            "likelihood_components": {
                "chain_strength": 0.4,
                "corroboration": 0.2,
                "matn_consistency": 0.3,
                "narrator_scores": 0.1
            },
            "thresholds": {
                "sahih": 0.95,
                "hasan": 0.70,
                "daif": 0.30,
                "mawdu": 0.10
            }
        }
        
        logger.info(f"Authentication model built with {total} samples")
        
        return self.authentication_model
    
    def build_grading_model(self) -> Dict[str, Any]:
        """Build grading classification model"""
        logger.info("Building grading model...")
        
        # Extract grading patterns
        grading_extractions = [e for e in self.extractions if e.get('category') == 'grading']
        
        # Build criteria for each grade
        grade_criteria = {
            "sahih": {
                "min_narrator_reliability": 0.9,
                "chain_continuity": 1.0,
                "absence_of_illah": True,
                "absence_of_shudhudh": True,
                "probability_threshold": 0.95
            },
            "hasan": {
                "min_narrator_reliability": 0.7,
                "chain_continuity": 1.0,
                "probability_threshold": 0.70
            },
            "daif": {
                "OR": [
                    "min_narrator_reliability < 0.7",
                    "chain_continuity < 1.0",
                    "presence_of_weakness"
                ],
                "probability_threshold": 0.30
            },
            "mawdu": {
                "OR": [
                    "narrator_confessed_lie",
                    "contradicts_quran",
                    "contradicts_mutawatir"
                ],
                "probability_threshold": 0.10
            }
        }
        
        self.grading_model = {
            "type": "Multi-class Classification",
            "grades": ["sahih", "hasan", "daif", "mawdu", "munkar", "matruk"],
            "criteria": grade_criteria,
            "samples": len(grading_extractions),
            "formalization": "Grade(H) = argmax_g P(g | features(H))"
        }
        
        logger.info(f"Grading model built with {len(grading_extractions)} samples")
        
        return self.grading_model
    
    def build_cross_reference_graph(self) -> nx.MultiDiGraph:
        """Build Quran-Hadith cross-reference graph"""
        logger.info("Building cross-reference graph...")
        
        # Add Quran verse nodes
        for surah in range(1, 115):
            self.cross_reference_graph.add_node(
                f"quran_{surah}",
                type="quran_surah",
                id=surah
            )
        
        # Add hadith nodes and edges
        for ext in self.extractions:
            hadith_id = ext.get('id', f'hadith_{hash(ext.get("arabic_text", ""))}')
            
            self.cross_reference_graph.add_node(
                hadith_id,
                type="hadith",
                text=ext.get('arabic_text', '')[:200],
                category=ext.get('category', '')
            )
            
            # Add cross-reference edges (simulated for now)
            if ext.get('category') in ['authentication', 'grading']:
                # Link to relevant Quranic themes
                self.cross_reference_graph.add_edge(
                    f"quran_2",  # Al-Baqarah has many legal verses
                    hadith_id,
                    type="explains",
                    weight=0.5
                )
                self.stats["cross_references"] += 1
        
        logger.info(f"Cross-reference graph built: {self.cross_reference_graph.number_of_nodes()} nodes")
        
        return self.cross_reference_graph
    
    def build_temporal_model(self) -> Dict[str, Any]:
        """Build temporal analysis model"""
        logger.info("Building temporal model...")
        
        self.temporal_model = {
            "type": "Temporal Analysis",
            "generations": {
                "0": {"name": "Prophet Muhammad (ﷺ)", "years": "570-632 CE"},
                "1": {"name": "Companions (Sahaba)", "years": "610-700 CE"},
                "2": {"name": "Successors (Tabi'un)", "years": "650-750 CE"},
                "3": {"name": "Successor's Successors", "years": "700-800 CE"},
                "4": {"name": "Golden Age Scholars", "years": "750-900 CE"},
                "5": {"name": "Classical Scholars", "years": "850-1000 CE"}
            },
            "transmission_probability": "P(transmission|generation_gap) = exp(-λ × gap)",
            "temporal_validation": "death(n_i) >= birth(n_{i+1}) - 15"
        }
        
        self.stats["generations"] = 6
        
        logger.info("Temporal model built")
        
        return self.temporal_model
    
    def compute_graph_statistics(self) -> Dict[str, Any]:
        """Compute comprehensive graph statistics"""
        logger.info("Computing graph statistics...")
        
        stats = {
            "narrator_graph": {
                "nodes": self.narrator_graph.number_of_nodes(),
                "edges": self.narrator_graph.number_of_edges(),
                "density": nx.density(self.narrator_graph),
                "avg_degree": np.mean([d for _, d in self.narrator_graph.degree()]) if self.narrator_graph.number_of_nodes() > 0 else 0,
                "connected_components": nx.number_weakly_connected_components(self.narrator_graph) if self.narrator_graph.number_of_nodes() > 0 else 0
            },
            "cross_reference_graph": {
                "nodes": self.cross_reference_graph.number_of_nodes(),
                "edges": self.cross_reference_graph.number_of_edges(),
                "avg_degree": np.mean([d for _, d in self.cross_reference_graph.degree()]) if self.cross_reference_graph.number_of_nodes() > 0 else 0
            },
            "extraction_statistics": {
                "total_extractions": len(self.extractions),
                "by_category": self._count_by_category()
            }
        }
        
        return stats
    
    def _count_by_category(self) -> Dict[str, int]:
        """Count extractions by category"""
        counts = defaultdict(int)
        for ext in self.extractions:
            category = ext.get('category', 'unknown')
            counts[category] += 1
        return dict(counts)
    
    def build_complete_model(self) -> MathematicalModel:
        """Build complete mathematical model"""
        logger.info("="*80)
        logger.info("BUILDING COMPREHENSIVE MATHEMATICAL MODEL")
        logger.info("="*80)
        
        # Build all components
        self.build_narrator_graph()
        self.build_authentication_model()
        self.build_grading_model()
        self.build_cross_reference_graph()
        self.build_temporal_model()
        
        # Compute statistics
        graph_stats = self.compute_graph_statistics()
        
        # Compile complete model
        complete_model = {
            "metadata": {
                "date": "2026-03-16",
                "source": "Al-Albany Library + English Sources",
                "extraction_methods": ["Pattern-based", "AraBERT"],
                "modeling_approach": "Graph Theory + Bayesian Statistics"
            },
            "narrator_graph": {
                "nodes": self.narrator_graph.number_of_nodes(),
                "edges": self.narrator_graph.number_of_edges(),
                "graphml_data": nx.node_link_data(self.narrator_graph)
            },
            "authentication_model": self.authentication_model,
            "grading_model": self.grading_model,
            "cross_reference_graph": {
                "nodes": self.cross_reference_graph.number_of_nodes(),
                "edges": self.cross_reference_graph.number_of_edges(),
                "graphml_data": nx.node_link_data(self.cross_reference_graph)
            },
            "temporal_model": self.temporal_model,
            "statistics": graph_stats,
            "summary": {
                "total_narrators": self.stats["narrators"],
                "total_hadiths": self.stats["hadiths"],
                "total_edges": self.stats["edges"],
                "total_cross_references": self.stats["cross_references"],
                "generations_modeled": self.stats["generations"],
                "total_extractions_used": len(self.extractions)
            }
        }
        
        # Save
        self._save_model(complete_model)
        
        # Print summary
        self._print_summary(complete_model)
        
        return complete_model
    
    def _save_model(self, model: Dict[str, Any]):
        """Save complete model"""
        output_dir = Path("hadith/data/mathematical_models")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save complete model
        with open(output_dir / "complete_mathematical_model.json", 'w', encoding='utf-8') as f:
            json.dump(model, f, indent=2, ensure_ascii=False)
        
        # Save narrator graph
        with open(output_dir / "narrator_graph.json", 'w', encoding='utf-8') as f:
            json.dump(model["narrator_graph"]["graphml_data"], f, indent=2, ensure_ascii=False)
        
        # Save cross-reference graph
        with open(output_dir / "cross_reference_graph.json", 'w', encoding='utf-8') as f:
            json.dump(model["cross_reference_graph"]["graphml_data"], f, indent=2, ensure_ascii=False)
        
        # Save authentication model
        with open(output_dir / "authentication_model.json", 'w', encoding='utf-8') as f:
            json.dump(model["authentication_model"], f, indent=2, ensure_ascii=False)
        
        # Save grading model
        with open(output_dir / "grading_model.json", 'w', encoding='utf-8') as f:
            json.dump(model["grading_model"], f, indent=2, ensure_ascii=False)
        
        logger.info(f"Model saved to {output_dir}")
    
    def _print_summary(self, model: Dict[str, Any]):
        """Print model summary"""
        print("\n" + "="*80)
        print("COMPREHENSIVE MATHEMATICAL MODEL COMPLETE")
        print("="*80)
        print(f"Narrator Graph: {model['narrator_graph']['nodes']} nodes, {model['narrator_graph']['edges']} edges")
        print(f"Authentication Model: {model['authentication_model'].get('total_samples', 0)} samples")
        print(f"Grading Model: {model['grading_model'].get('samples', 0)} samples")
        print(f"Cross-Reference Graph: {model['cross_reference_graph']['nodes']} nodes, {model['cross_reference_graph']['edges']} edges")
        print(f"Temporal Model: {model['temporal_model'].get('generations', {})} generations")
        print()
        print("Statistics:")
        for key, value in model['statistics'].get('extraction_statistics', {}).get('by_category', {}).items():
            print(f"  {key}: {value}")
        print()
        print(f"Output: hadith/data/mathematical_models/")
        print("="*80)


def main():
    """Main entry point"""
    builder = ComprehensiveModelBuilder()
    model = builder.build_complete_model()
    
    print("\n" + "="*80)
    print("FILES GENERATED:")
    print("="*80)
    print("  hadith/data/mathematical_models/complete_mathematical_model.json")
    print("  hadith/data/mathematical_models/narrator_graph.json")
    print("  hadith/data/mathematical_models/cross_reference_graph.json")
    print("  hadith/data/mathematical_models/authentication_model.json")
    print("  hadith/data/mathematical_models/grading_model.json")
    print("="*80)


if __name__ == "__main__":
    main()
