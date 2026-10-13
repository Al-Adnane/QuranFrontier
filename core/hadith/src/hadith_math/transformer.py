"""
Hadith Mathematical Transformation Engine

Core module for transforming hadith collections into mathematical structures:
- Isnad graph construction
- Authentication scoring
- Matn semantic encoding
- Theme classification
- Cross-reference linking

Author: QuranFrontier Team
Date: March 16, 2026
"""

import numpy as np
import networkx as nx
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
import json
from pathlib import Path
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Grade(Enum):
    """Hadith authentication grades"""
    SAHIH = "Sahih"  # Authentic
    HASAN = "Hasan"  # Good
    DAEIF = "Da'if"  # Weak
    MAWDU = "Mawdu'"  # Fabricated
    MUALLAQ = "Mu'allaq"  # Suspended
    MURSAL = "Mursal"  # Unconnected


@dataclass
class Narrator:
    """Narrator in isnad chain"""
    id: str
    name: str
    name_variants: List[str] = field(default_factory=list)
    birth_year: Optional[int] = None  # Islamic Hijri
    death_year: Optional[int] = None
    locations: List[str] = field(default_factory=list)
    reliability_score: float = 0.5
    adalah_score: float = 0.5  # Moral uprightness
    dabt_score: float = 0.5  # Precision
    scholar_evaluations: List[Dict] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.name_variants:
            self.name_variants = [self.name]


@dataclass
class IsnadChain:
    """Chain of narration"""
    narrators: List[Narrator]
    collection: str
    chain_number: int
    temporal_valid: bool = True
    strength_score: float = 0.0
    edge_weights: List[float] = field(default_factory=list)
    
    def compute_strength(self) -> float:
        """Compute overall chain strength"""
        if not self.narrators:
            return 0.0
        
        # Narrator reliability product
        narrator_scores = [n.reliability_score for n in self.narrators]
        narrator_strength = np.prod(narrator_scores)
        
        # Edge connectivity
        if self.edge_weights:
            edge_strength = np.mean(self.edge_weights)
        else:
            edge_strength = 1.0
        
        # Temporal validity bonus
        temporal_bonus = 1.0 if self.temporal_valid else 0.5
        
        self.strength_score = narrator_strength * edge_strength * temporal_bonus
        return self.strength_score


@dataclass
class Matn:
    """Text content of hadith"""
    text_arabic: str
    text_english: str
    semantic_graph: Optional[nx.DiGraph] = None
    ruling_vector: np.ndarray = field(default_factory=lambda: np.array([0.2, 0.2, 0.2, 0.2, 0.2]))
    themes: List[Tuple[str, float]] = field(default_factory=list)
    linguistic_markers: Dict[str, List[str]] = field(default_factory=dict)
    
    def __post_init__(self):
        if self.ruling_vector.shape != (5,):
            self.ruling_vector = np.array([0.2, 0.2, 0.2, 0.2, 0.2])
        # Normalize
        total = np.sum(self.ruling_vector)
        if total > 0:
            self.ruling_vector = self.ruling_vector / total


@dataclass
class Hadith:
    """Complete hadith representation"""
    id: str
    collection: str
    book_number: int
    hadith_number: int
    isnad: IsnadChain
    matn: Matn
    grade: str = ""
    grade_scholar: str = ""
    authenticity_prob: float = 0.0
    quran_references: List[Tuple[int, int]] = field(default_factory=list)
    related_hadith: List[str] = field(default_factory=list)
    fiqh_rulings: List[Dict] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)


class HadithMathematicalTransformer:
    """
    Main transformer class for converting hadith data
    into mathematical structures
    """
    
    def __init__(self):
        self.narrator_graph = nx.DiGraph()
        self.hadith_collection: Dict[str, Hadith] = {}
        self.theme_index: Dict[str, List[str]] = {}
        self.quran_cross_ref: Dict[Tuple[int, int], List[str]] = {}
        
        # Narrator database (to be populated)
        self.narrators_db: Dict[str, Narrator] = {}
        
        # Theme hierarchy
        self.theme_hierarchy = {
            "Islamic Knowledge": [
                "Aqidah", "Fiqh", "Tazkiyah", "Muamalat",
                "Munakahat", "Jinayat", "Adab", "Dua",
                "Seerah", "Maghazi", "Tafsir", "Hadith Sciences"
            ]
        }
        
        # Linguistic markers for ruling extraction
        self.linguistic_markers = {
            "obligation": ["يجب", "أمر", "افترض", "كتب"],
            "recommendation": ["يستحب", "أحب", "ندب", "رغب"],
            "permissibility": ["أباح", "جوز", "رخص", "لا بأس"],
            "dislike": ["كره", "نهى", "أفضل تركه"],
            "prohibition": ["حرم", "حظر", "منع", "لا يجوز"]
        }
    
    def build_narrator_graph(self, hadiths: List[Dict]) -> nx.DiGraph:
        """
        Build narrator graph from core.hadith isnads
        
        Args:
            hadiths: List of hadith dictionaries with isnad data
        
        Returns:
            Directed graph of narrator relationships
        """
        logger.info("Building narrator graph...")
        
        for hadith in hadiths:
            isnad_data = hadith.get("isnad", [])
            
            if not isnad_data:
                continue
            
            # Add edges between consecutive narrators
            for i in range(len(isnad_data) - 1):
                current = isnad_data[i]
                next_narrator = isnad_data[i + 1]
                
                # Get or create narrator nodes
                current_name = current.get("name", "")
                next_name = next_narrator.get("name", "")
                
                if current_name not in self.narrator_graph:
                    self.narrator_graph.add_node(
                        current_name,
                        generation=current.get("generation", 0),
                        hadith_count=0
                    )
                
                if next_name not in self.narrator_graph:
                    self.narrator_graph.add_node(
                        next_name,
                        generation=next_narrator.get("generation", 0),
                        hadith_count=0
                    )
                
                # Add edge (transmission direction: from Prophet outward)
                self.narrator_graph.add_edge(
                    current_name,
                    next_name,
                    weight=1.0,
                    collection=hadith.get("collection", "")
                )
                
                # Update hadith count
                self.narrator_graph.nodes[next_name]["hadith_count"] += 1
        
        logger.info(f"✓ Narrator graph built: {self.narrator_graph.number_of_nodes()} narrators, "
                   f"{self.narrator_graph.number_of_edges()} transmissions")
        
        return self.narrator_graph
    
    def compute_narrator_reliability(self, narrator_name: str) -> float:
        """
        Compute narrator reliability score based on scholarly evaluations
        
        Args:
            narrator_name: Name of the narrator
        
        Returns:
            Reliability score in [0, 1]
        """
        # Check if already computed
        if narrator_name in self.narrators_db:
            narrator = self.narrators_db[narrator_name]
            return (narrator.adalah_score * narrator.dabt_score) ** 0.5
        
        # Default scores (to be replaced with actual scholar evaluations)
        adalah = 0.8  # Default moral uprightness
        dabt = 0.7  # Default precision
        
        reliability = (adalah * dabt) ** 0.5
        return reliability
    
    def validate_temporal_chain(self, isnad_data: List[Dict]) -> bool:
        """
        Validate temporal consistency of isnad chain
        
        Args:
            isnad_data: List of narrator dictionaries with birth/death years
        
        Returns:
            True if temporally valid
        """
        for i in range(len(isnad_data) - 1):
            current = isnad_data[i]
            next_narrator = isnad_data[i + 1]
            
            # Check if we have temporal data
            if "death_year" in current and "birth_year" in next_narrator:
                # Current narrator must have lived when next was born
                min_transmission_age = 15  # Minimum age for hadith transmission
                
                if current["death_year"] < next_narrator["birth_year"] - min_transmission_age:
                    logger.warning(f"Temporal inconsistency: {current.get('name')} → "
                                 f"{next_narrator.get('name')}")
                    return False
        
        return True
    
    def compute_isnad_strength(self, isnad_data: List[Dict], collection: str) -> float:
        """
        Compute overall isnad chain strength
        
        Args:
            isnad_data: List of narrator dictionaries
            collection: Collection name
        
        Returns:
            Strength score in [0, 1]
        """
        if not isnad_data:
            return 0.0
        
        # Narrator reliability product
        narrator_scores = []
        edge_weights = []
        
        for narrator_info in isnad_data:
            name = narrator_info.get("name", "")
            reliability = self.compute_narrator_reliability(name)
            narrator_scores.append(reliability)
        
        # Geometric mean of narrator scores
        if narrator_scores:
            narrator_strength = np.exp(np.mean(np.log(np.array(narrator_scores) + 1e-10)))
        else:
            narrator_strength = 0.0
        
        # Temporal validity
        temporal_valid = self.validate_temporal_chain(isnad_data)
        temporal_factor = 1.0 if temporal_valid else 0.5
        
        # Collection bonus (Sahih collections get higher base)
        collection_bonus = {
            "Sahih al-Bukhari": 1.0,
            "Sahih Muslim": 0.98,
            "Muwatta Malik": 0.95,
            "Sunan an-Nasa'i": 0.90,
            "Sunan Abi Dawud": 0.88,
            "Jami` at-Tirmidhi": 0.85,
            "Sunan Ibn Majah": 0.80,
        }.get(collection, 0.75)
        
        # Combined strength
        strength = narrator_strength * temporal_factor * collection_bonus
        
        return min(1.0, max(0.0, strength))
    
    def extract_ruling_vector(self, matn_text: str) -> np.ndarray:
        """
        Extract deontic ruling vector from matn text
        
        Args:
            matn_text: Arabic text of hadith
        
        Returns:
            5-dimensional ruling vector
        """
        ruling_vector = np.zeros(5)
        
        # Count linguistic markers
        for category, markers in self.linguistic_markers.items():
            for marker in markers:
                if marker in matn_text:
                    idx = list(self.linguistic_markers.keys()).index(category)
                    ruling_vector[idx] += 1
        
        # Apply softmax for normalization
        if np.sum(ruling_vector) > 0:
            ruling_vector = ruling_vector / np.sum(ruling_vector)
        else:
            # Default uniform distribution
            ruling_vector = np.ones(5) / 5
        
        return ruling_vector
    
    def classify_themes(self, matn_text: str, collection: str = "") -> List[Tuple[str, float]]:
        """
        Classify hadith into thematic categories
        
        Args:
            matn_text: Text content
            collection: Collection name
        
        Returns:
            List of (theme, confidence) tuples
        """
        # Simple keyword-based classification (to be replaced with ML model)
        theme_keywords = {
            "Aqidah": ["إيمان", "توحيد", "الله", "رسول", "جنة", "نار", "بعث"],
            "Fiqh": ["صلاة", "زكاة", "صوم", "حج", "طهارة", "وضوء"],
            "Muamalat": ["بيع", "شراء", "ربا", "تجارة", "مال", "دين"],
            "Munakahat": ["نكاح", "طلاق", "زواج", "زوج", "زوجة", "ولد"],
            "Adab": ["أدب", "بر", "صلة", "إحسان", "خلق"],
            "Dua": ["دعاء", "استغفار", "ذكر", "تسبيح"],
            "Tazkiyah": ["تزكية", "إخلاص", "نية", "تقوى", "ورع"]
        }
        
        theme_scores = {}
        
        for theme, keywords in theme_keywords.items():
            score = sum(1 for keyword in keywords if keyword in matn_text)
            if score > 0:
                theme_scores[theme] = score / len(keywords)
        
        # Normalize and sort
        total = sum(theme_scores.values())
        if total > 0:
            theme_scores = {k: v/total for k, v in theme_scores.items()}
        
        sorted_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_themes[:5]  # Top 5 themes
    
    def transform_hadith(self, hadith_data: Dict) -> Hadith:
        """
        Transform raw hadith data into mathematical representation
        
        Args:
            hadith_data: Raw hadith dictionary
        
        Returns:
            Hadith object with mathematical structures
        """
        # Extract isnad
        isnad_data = hadith_data.get("isnad", [])
        narrators = [
            Narrator(
                id=f"n_{i}_{n.get('name', '').replace(' ', '_')}",
                name=n.get("name", ""),
                metadata={"generation": n.get("generation", 0)}
            )
            for i, n in enumerate(isnad_data)
        ]
        
        isnad_chain = IsnadChain(
            narrators=narrators,
            collection=hadith_data.get("collection", ""),
            chain_number=hadith_data.get("hadith_number", 0),
            temporal_valid=self.validate_temporal_chain(isnad_data),
            edge_weights=[1.0] * (len(narrators) - 1) if len(narrators) > 1 else []
        )
        
        # Compute isnad strength
        isnad_strength = self.compute_isnad_strength(
            isnad_data,
            hadith_data.get("collection", "")
        )
        isnad_chain.strength_score = isnad_strength
        
        # Extract matn - handle both key naming conventions
        matn_text_ar = hadith_data.get("arabic", "") or hadith_data.get("hadith_text", "")
        matn_text_en = hadith_data.get("english", "") or hadith_data.get("hadith_text_english", "")
        
        ruling_vector = self.extract_ruling_vector(matn_text_ar)
        themes = self.classify_themes(matn_text_ar)
        
        matn = Matn(
            text_arabic=matn_text_ar,
            text_english=matn_text_en,
            ruling_vector=ruling_vector,
            themes=themes,
            linguistic_markers={
                k: [m for m in v if m in matn_text_ar]
                for k, v in self.linguistic_markers.items()
            }
        )
        
        # Compute authenticity probability
        grade = hadith_data.get("grade", "")
        grade_mapping = {
            "Sahih": 0.95,
            "Hasan": 0.80,
            "Da'if": 0.50,
            "Mawdu'": 0.10
        }
        
        base_prob = grade_mapping.get(grade, 0.70)
        authenticity_prob = 0.7 * base_prob + 0.3 * isnad_strength
        
        # Create hadith object
        hadith = Hadith(
            id=hadith_data.get("id", f"h_{len(self.hadith_collection)}"),
            collection=hadith_data.get("collection", ""),
            book_number=hadith_data.get("book", 1),
            hadith_number=hadith_data.get("hadith_number", 0),
            isnad=isnad_chain,
            matn=matn,
            grade=grade,
            authenticity_prob=authenticity_prob,
            metadata=hadith_data
        )
        
        return hadith
    
    def transform_collection(self, hadiths: List[Dict]) -> Dict[str, Hadith]:
        """
        Transform entire hadith collection
        
        Args:
            hadiths: List of hadith dictionaries
        
        Returns:
            Dictionary of transformed hadiths
        """
        logger.info(f"Transforming collection of {len(hadiths)} hadiths...")
        
        transformed = {}
        
        for i, hadith_data in enumerate(hadiths):
            try:
                hadith = self.transform_hadith(hadith_data)
                transformed[hadith.id] = hadith
                
                # Update theme index
                for theme, score in hadith.matn.themes:
                    if theme not in self.theme_index:
                        self.theme_index[theme] = []
                    self.theme_index[theme].append(hadith.id)
                
                if (i + 1) % 1000 == 0:
                    logger.info(f"  Processed {i + 1}/{len(hadiths)} hadiths")
                    
            except Exception as e:
                logger.error(f"Error transforming hadith {i}: {str(e)}")
                continue
        
        self.hadith_collection.update(transformed)
        
        logger.info(f"✓ Transformed {len(transformed)} hadiths")
        
        return transformed
    
    def build_quran_cross_reference(
        self,
        quran_data_path: Optional[str] = None
    ) -> Dict[Tuple[int, int], List[str]]:
        """
        Build cross-references between Quran verses and hadiths
        
        Args:
            quran_data_path: Path to Quran mathematical data
        
        Returns:
            Dictionary mapping (surah, ayah) to hadith IDs
        """
        logger.info("Building Quran-Hadith cross-references...")
        
        # This would integrate with existing Quran mathematical model
        # For now, create placeholder structure
        
        # Example: Known hadith explaining specific verses
        known_references = {
            (2, 183): ["bukhari_1901", "muslim_1151"],  # Fasting
            (2, 185): ["bukhari_1900", "muslim_1081"],  # Ramadan
            (5, 6): ["bukhari_135", "muslim_226"],  # Wudu
            (17, 78): ["bukhari_521", "muslim_632"],  # Prayer times
        }
        
        self.quran_cross_ref = known_references
        
        logger.info(f"✓ Built cross-reference index: {len(self.quran_cross_ref)} verses")
        
        return self.quran_cross_ref
    
    def export_mathematical_representation(
        self,
        output_dir: str,
        format: str = "json"
    ) -> None:
        """
        Export mathematical representation to files
        
        Args:
            output_dir: Output directory
            format: Export format (json, graphml, npz)
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Exporting mathematical representation to {output_dir}...")
        
        # Export hadiths
        hadiths_export = []
        for hadith_id, hadith in self.hadith_collection.items():
            hadith_dict = {
                "id": hadith.id,
                "collection": hadith.collection,
                "book_number": hadith.book_number,
                "hadith_number": hadith.hadith_number,
                "grade": hadith.grade,
                "authenticity_prob": hadith.authenticity_prob,
                "isnad": {
                    "narrators": [
                        {"name": n.name, "generation": n.generation}
                        for n in hadith.isnad.narrators
                    ],
                    "strength_score": hadith.isnad.strength_score,
                    "temporal_valid": hadith.isnad.temporal_valid
                },
                "matn": {
                    "arabic": hadith.matn.text_arabic,
                    "english": hadith.matn.text_english,
                    "ruling_vector": hadith.matn.ruling_vector.tolist(),
                    "themes": hadith.matn.themes,
                    "linguistic_markers": hadith.matn.linguistic_markers
                },
                "quran_references": hadith.quran_references,
                "related_hadith": hadith.related_hadith
            }
            hadiths_export.append(hadith_dict)
        
        if format == "json":
            # Save hadiths
            with open(output_path / "hadith_mathematical.json", 'w', encoding='utf-8') as f:
                json.dump(hadiths_export, f, ensure_ascii=False, indent=2)
            
            # Save narrator graph
            nx.write_graphml(
                self.narrator_graph,
                output_path / "narrator_graph.graphml"
            )
            
            # Save theme index
            with open(output_path / "theme_index.json", 'w', encoding='utf-8') as f:
                json.dump(self.theme_index, f, indent=2)
            
            # Save cross-references
            cross_ref_serializable = {
                f"{s}:{a}": hadiths
                for (s, a), hadiths in self.quran_cross_ref.items()
            }
            with open(output_path / "quran_cross_ref.json", 'w', encoding='utf-8') as f:
                json.dump(cross_ref_serializable, f, indent=2)
        
        logger.info(f"✓ Exported {len(hadiths_export)} hadiths")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get transformation statistics"""
        grades = {}
        collections = {}
        
        for hadith in self.hadith_collection.values():
            grade = hadith.grade or "Unknown"
            grades[grade] = grades.get(grade, 0) + 1
            
            collection = hadith.collection
            collections[collection] = collections.get(collection, 0) + 1
        
        return {
            "total_hadiths": len(self.hadith_collection),
            "narrators": self.narrator_graph.number_of_nodes(),
            "transmissions": self.narrator_graph.number_of_edges(),
            "themes": len(self.theme_index),
            "quran_references": len(self.quran_cross_ref),
            "grade_distribution": grades,
            "collection_distribution": collections,
            "avg_authenticity": np.mean([
                h.authenticity_prob for h in self.hadith_collection.values()
            ])
        }


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Transform Hadith to Mathematical Format")
    parser.add_argument("--input", required=True, help="Input hadith JSON file")
    parser.add_argument("--output", default="hadith/data/mathematical", help="Output directory")
    parser.add_argument("--quran-data", help="Path to Quran mathematical data")
    
    args = parser.parse_args()
    
    # Load hadith data
    logger.info(f"Loading hadith data from {args.input}...")
    with open(args.input, 'r', encoding='utf-8') as f:
        hadith_data = json.load(f)
    
    # Initialize transformer
    transformer = HadithMathematicalTransformer()
    
    # Transform
    if isinstance(hadith_data, list):
        transformer.transform_collection(hadith_data)
    else:
        transformer.transform_collection([hadith_data])
    
    # Build cross-references
    transformer.build_quran_cross_reference(args.quran_data)
    
    # Export
    transformer.export_mathematical_representation(args.output)
    
    # Print statistics
    stats = transformer.get_statistics()
    logger.info("\n=== Transformation Statistics ===")
    for key, value in stats.items():
        logger.info(f"{key}: {value}")


if __name__ == "__main__":
    main()
