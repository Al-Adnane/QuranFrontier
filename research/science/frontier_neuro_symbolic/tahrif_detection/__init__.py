"""
Tier 2, Project 4: Tahrif Detection Graph
==========================================
Optimal transport alignment of Quranic narratives to 126 tradition variants.

Detects textual distortion (tahrif) by comparing:
- Quranic narratives vs Biblical/Talmudic/Syriac variants
- Distortion score per version
- Example: Q 19:27-33 (Jesus speaks from cradle) vs Infancy Gospel of Thomas

Uses optimal transport for semantic alignment.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import numpy as np
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import json


class TraditionSource(Enum):
    """Sources for comparative narrative analysis."""
    QURAN = "quran"
    HEBREW_BIBLE = "hebrew_bible"
    NEW_TESTAMENT = "new_testament"
    TALMUD = "talmud"
    INFANCY_GOSPEL_THOMAS = "infancy_gospel_thomas"
    PROTOEVANGELIUM_JAMES = "protoevangelium_james"
    SYRIAC_TRADITION = "syriac"
    ETHIOPIAN_TRADITION = "ethiopian"
    PERSIAN_TRADITION = "persian"


@dataclass
class NarrativeVariant:
    """A narrative variant from a tradition source."""
    variant_id: str
    source: TraditionSource
    narrative_type: str  # "prophet_story", "miracle", "creation", "eschatology"
    text: str
    original_language: str
    date_estimate: int  # CE year (negative for BCE)
    manuscript_tradition: str
    related_quranic_verses: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "variant_id": self.variant_id,
            "source": self.source.value,
            "narrative_type": self.narrative_type,
            "text": self.text,
            "original_language": self.original_language,
            "date_estimate": self.date_estimate,
            "manuscript_tradition": self.manuscript_tradition,
            "related_quranic_verses": self.related_quranic_verses
        }


@dataclass
class DistortionResult:
    """Result of tahrif (distortion) analysis."""
    quranic_verse: str
    tradition_variant: str
    distortion_score: float  # 0 = identical, 1 = completely different
    distortion_type: str  # "omission", "addition", "modification", "chronological"
    semantic_distance: float
    structural_distance: float
    alignment_confidence: float
    
    def to_dict(self) -> dict:
        return {
            "quranic_verse": self.quranic_verse,
            "tradition_variant": self.tradition_variant,
            "distortion_score": self.distortion_score,
            "distortion_type": self.distortion_type,
            "semantic_distance": self.semantic_distance,
            "structural_distance": self.structural_distance,
            "alignment_confidence": self.alignment_confidence
        }


class OptimalTransportAligner(nn.Module):
    """
    Optimal transport for semantic alignment of narratives.
    
    Uses Sinkhorn algorithm for efficient computation.
    """
    
    def __init__(
        self,
        embedding_dim: int = 256,
        sinkhorn_iterations: int = 50,
        epsilon: float = 0.1
    ):
        super().__init__()
        self.embedding_dim = embedding_dim
        self.sinkhorn_iterations = sinkhorn_iterations
        self.epsilon = epsilon
        
        # Cost network (learns semantic distance)
        self.cost_network = nn.Sequential(
            nn.Linear(embedding_dim * 2, 512),
            nn.ReLU(),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Linear(256, 1)
        )
    
    def compute_cost_matrix(
        self,
        embeddings1: torch.Tensor,
        embeddings2: torch.Tensor
    ) -> torch.Tensor:
        """
        Compute cost matrix between two sets of embeddings.
        
        C[i,j] = cost of aligning token i with token j
        """
        n1, d = embeddings1.shape
        n2 = embeddings2.shape[0]
        
        # Expand for pairwise computation
        e1_expanded = embeddings1.unsqueeze(1).expand(n1, n2, d)
        e2_expanded = embeddings2.unsqueeze(0).expand(n1, n2, d)
        
        # Concatenate and compute cost
        concat = torch.cat([e1_expanded, e2_expanded], dim=-1)
        cost = self.cost_network(concat).squeeze(-1)
        
        return cost
    
    def sinkhorn(
        self,
        cost_matrix: torch.Tensor,
        a: torch.Tensor,
        b: torch.Tensor
    ) -> torch.Tensor:
        """
        Sinkhorn algorithm for optimal transport.
        
        Args:
            cost_matrix: C of shape (n, m)
            a: Source distribution (n,)
            b: Target distribution (m,)
        
        Returns:
            Transport plan P of shape (n, m)
        """
        n, m = cost_matrix.shape
        
        # Initialize scaling vectors
        u = torch.ones(n, device=cost_matrix.device)
        v = torch.ones(m, device=cost_matrix.device)
        
        # Gibbs kernel
        K = torch.exp(-cost_matrix / self.epsilon)
        
        # Sinkhorn iterations
        for _ in range(self.sinkhorn_iterations):
            u = a / (K @ v + 1e-10)
            v = b / (K.t() @ u + 1e-10)
        
        # Compute transport plan
        P = torch.diag(u) @ K @ torch.diag(v)
        
        return P
    
    def transport_distance(
        self,
        embeddings1: torch.Tensor,
        embeddings2: torch.Tensor,
        weights1: Optional[torch.Tensor] = None,
        weights2: Optional[torch.Tensor] = None
    ) -> Tuple[float, torch.Tensor]:
        """
        Compute optimal transport distance between two texts.
        
        Returns:
        - Wasserstein distance
        - Transport plan
        """
        # Default uniform weights
        if weights1 is None:
            weights1 = torch.ones(embeddings1.shape[0]) / embeddings1.shape[0]
        if weights2 is None:
            weights2 = torch.ones(embeddings2.shape[0]) / embeddings2.shape[0]
        
        # Compute cost matrix
        C = self.compute_cost_matrix(embeddings1, embeddings2)
        
        # Compute transport plan
        P = self.sinkhorn(C, weights1, weights2)
        
        # Wasserstein distance
        distance = (P * C).sum().item()
        
        return distance, P


class TahrifDetectionGraph:
    """
    Graph-based tahrif detection system.
    
    Nodes: Narrative variants from different traditions
    Edges: Distortion relationships with scores
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.variants: Dict[str, NarrativeVariant] = {}
        self.quranic_narratives: Dict[str, List[str]] = {}  # verse -> narrative elements
        
        # Optimal transport aligner
        self.aligner = OptimalTransportAligner()
        
        # Embedding model (would use multilingual BERT in practice)
        self.embedding_dim = 256
        self.embedding_model = nn.Linear(768, self.embedding_dim)  # From mBERT
        
        # Distortion results cache
        self.distortion_cache: Dict[str, DistortionResult] = {}
        
        if model_path:
            self.load_model(model_path)
    
    def add_variant(self, variant: NarrativeVariant):
        """Add narrative variant to graph."""
        self.variants[variant.variant_id] = variant
    
    def add_quranic_narrative(self, verse_id: str, narrative_elements: List[str]):
        """Add Quranic narrative elements for a verse."""
        self.quranic_narratives[verse_id] = narrative_elements
    
    def compute_embeddings(self, text: str) -> torch.Tensor:
        """
        Compute embeddings for text.
        
        In full implementation, would use multilingual BERT.
        """
        # Mock embedding (replace with actual model)
        # In practice: tokenizer + mBERT + projection
        random_emb = torch.randn(min(len(text.split()), 50), 768)
        return self.embedding_model(random_emb)
    
    def detect_distortion(
        self,
        quranic_verse: str,
        tradition_variant_id: str
    ) -> DistortionResult:
        """
        Detect distortion between Quranic verse and tradition variant.
        """
        if tradition_variant_id not in self.variants:
            return DistortionResult(
                quranic_verse=quranic_verse,
                tradition_variant=tradition_variant_id,
                distortion_score=1.0,
                distortion_type="unknown",
                semantic_distance=1.0,
                structural_distance=1.0,
                alignment_confidence=0.0
            )
        
        variant = self.variants[tradition_variant_id]
        
        # Compute embeddings
        quran_emb = self.compute_embeddings(quranic_verse)
        variant_emb = self.compute_embeddings(variant.text)
        
        # Compute optimal transport distance
        semantic_distance, transport_plan = self.aligner.transport_distance(
            quran_emb, variant_emb
        )
        
        # Compute structural distance (simplified)
        quran_words = set(quranic_verse.lower().split())
        variant_words = set(variant.text.lower().split())
        jaccard = len(quran_words & variant_words) / max(len(quran_words | variant_words), 1)
        structural_distance = 1 - jaccard
        
        # Determine distortion type
        if semantic_distance < 0.3:
            distortion_type = "minimal"
        elif structural_distance > semantic_distance:
            distortion_type = "chronological"
        elif len(variant.text) > len(quranic_verse) * 1.5:
            distortion_type = "addition"
        elif len(variant.text) < len(quranic_verse) * 0.5:
            distortion_type = "omission"
        else:
            distortion_type = "modification"
        
        # Combined distortion score
        distortion_score = 0.6 * semantic_distance + 0.4 * structural_distance
        
        # Alignment confidence
        confidence = 1.0 - transport_plan.std().item() if transport_plan.numel() > 0 else 0.5
        
        result = DistortionResult(
            quranic_verse=quranic_verse,
            tradition_variant=tradition_variant_id,
            distortion_score=distortion_score,
            distortion_type=distortion_type,
            semantic_distance=semantic_distance,
            structural_distance=structural_distance,
            alignment_confidence=min(max(confidence, 0), 1)
        )
        
        self.distortion_cache[f"{quranic_verse}_{tradition_variant_id}"] = result
        
        return result
    
    def analyze_narrative(
        self,
        quranic_verse: str,
        narrative_type: str
    ) -> Dict:
        """
        Analyze all variants of a narrative type.
        
        Example: Q 19:27-33 vs all infancy gospel variants
        """
        # Find related variants
        related_variants = [
            v for v in self.variants.values()
            if v.narrative_type == narrative_type and
            quranic_verse in v.related_quranic_verses
        ]
        
        if not related_variants:
            return {"error": "No related variants found"}
        
        # Compute distortion for each
        results = []
        for variant in related_variants:
            result = self.detect_distortion(quranic_verse, variant.variant_id)
            results.append(result.to_dict())
        
        # Aggregate statistics
        avg_distortion = sum(r["distortion_score"] for r in results) / len(results)
        
        # Group by source
        by_source = {}
        for r in results:
            variant = self.variants.get(r["tradition_variant"])
            if variant:
                source = variant.source.value
                if source not in by_source:
                    by_source[source] = []
                by_source[source].append(r)
        
        return {
            "quranic_verse": quranic_verse,
            "narrative_type": narrative_type,
            "num_variants": len(results),
            "average_distortion": avg_distortion,
            "results": results,
            "by_source": by_source
        }
    
    def build_comparison_graph(self) -> Dict:
        """Build full comparison graph."""
        nodes = []
        edges = []
        
        # Add nodes
        for variant_id, variant in self.variants.items():
            nodes.append({
                "id": variant_id,
                "source": variant.source.value,
                "type": variant.narrative_type,
                "date": variant.date_estimate
            })
        
        # Add Quranic nodes
        for verse_id in self.quranic_narratives:
            nodes.append({
                "id": verse_id,
                "source": "quran",
                "type": "quranic_narrative"
            })
        
        # Add edges (distortion relationships)
        for verse_id in self.quranic_narratives:
            for variant_id, variant in self.variants.items():
                if verse_id in variant.related_quranic_verses:
                    result = self.detect_distortion(verse_id, variant_id)
                    edges.append({
                        "source": verse_id,
                        "target": variant_id,
                        "distortion_score": result.distortion_score,
                        "distortion_type": result.distortion_type
                    })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "num_nodes": len(nodes),
            "num_edges": len(edges)
        }
    
    def export_results(self, filepath: str):
        """Export analysis results to JSON."""
        graph = self.build_comparison_graph()
        
        data = {
            "variants": {k: v.to_dict() for k, v in self.variants.items()},
            "quranic_narratives": self.quranic_narratives,
            "comparison_graph": graph,
            "distortion_cache": {k: v.to_dict() for k, v in self.distortion_cache.items()}
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def save_model(self, path: str):
        """Save embedding model."""
        torch.save(self.embedding_model.state_dict(), path)
    
    def load_model(self, path: str):
        """Load embedding model."""
        self.embedding_model.load_state_dict(torch.load(path))
        self.embedding_model.eval()


# Example usage
if __name__ == "__main__":
    detector = TahrifDetectionGraph()
    
    # Add Quranic narrative (Q 19:27-33 - Jesus speaks from cradle)
    detector.add_quranic_narrative("19:27-33", [
        "Mary brings baby Jesus to temple",
        "People accuse her",
        "Baby Jesus speaks from cradle",
        "Declares prophethood"
    ])
    
    # Add tradition variants
    variants = [
        NarrativeVariant(
            variant_id="igt_1",
            source=TraditionSource.INFANCY_GOSPEL_THOMAS,
            narrative_type="miracle",
            text="The child Jesus spoke to the priests in the temple...",
            original_language="greek",
            date_estimate=150,
            manuscript_tradition="byzantine",
            related_quranic_verses=["19:27-33"]
        ),
        NarrativeVariant(
            variant_id="pj_1",
            source=TraditionSource.PROTOEVANGELIUM_JAMES,
            narrative_type="miracle",
            text="Mary was found with child and brought before the priest...",
            original_language="greek",
            date_estimate=145,
            manuscript_tradition="alexandrian",
            related_quranic_verses=["19:27-33"]
        ),
        NarrativeVariant(
            variant_id="syriac_1",
            source=TraditionSource.SYRIAC_TRADITION,
            narrative_type="miracle",
            text="The blessed Mary presented the child at the temple...",
            original_language="syriac",
            date_estimate=400,
            manuscript_tradition="west_syriac",
            related_quranic_verses=["19:27-33"]
        ),
    ]
    
    for variant in variants:
        detector.add_variant(variant)
    
    # Analyze narrative
    result = detector.analyze_narrative("19:27-33", "miracle")
    
    print("=== Tahrif Detection Analysis ===\n")
    print(f"Quranic Verse: {result.get('quranic_verse')}")
    print(f"Narrative Type: {result.get('narrative_type')}")
    print(f"Num Variants: {result.get('num_variants')}")
    print(f"Average Distortion: {result.get('average_distortion'):.4f}")
    
    print("\nResults by Variant:")
    for r in result.get("results", []):
        print(f"\n  {r['tradition_variant']}:")
        print(f"    Distortion Score: {r['distortion_score']:.4f}")
        print(f"    Distortion Type: {r['distortion_type']}")
        print(f"    Semantic Distance: {r['semantic_distance']:.4f}")
        print(f"    Alignment Confidence: {r['alignment_confidence']:.4f}")
    
    # Build comparison graph
    graph = detector.build_comparison_graph()
    print(f"\n=== Comparison Graph ===")
    print(f"Nodes: {graph['num_nodes']}")
    print(f"Edges: {graph['num_edges']}")
    
    # Export results
    detector.export_results("tahrif_detection_results.json")
    print("\nResults exported to tahrif_detection_results.json")
