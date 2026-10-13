"""
Tier 1, Project 5: Ijma Consensus Monitor (Entropy Clustering)
================================================================
Automated consensus checking across tafsir interpretations.

Measures scholarly agreement/disagreement using:
- Entropy of tafsir cluster distribution
- C > 0.9 = established consensus
- 0.5-0.9 = disputed
- < 0.5 = novel/divergent

Tracks ijma evolution from Tabari → Zamakhshari → Razi → Modern.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import numpy as np
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
import json
from collections import defaultdict
import math


@dataclass
class TafsirInterpretation:
    """A single tafsir interpretation of a verse."""
    tafsir_id: str
    verse_id: str
    scholar: str
    scholar_death_year: int  # Hijri year
    school: str  # "sunni", "shia", "mutazili", "sufi", etc.
    interpretation_text: str
    arabic_text: str
    interpretation_type: str  # "literal", "metaphorical", "legal", "mystical"
    deontic_claims: List[Dict] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "tafsir_id": self.tafsir_id,
            "verse_id": self.verse_id,
            "scholar": self.scholar,
            "scholar_death_year": self.scholar_death_year,
            "school": self.school,
            "interpretation_text": self.interpretation_text,
            "arabic_text": self.arabic_text,
            "interpretation_type": self.interpretation_type,
            "deontic_claims": self.deontic_claims
        }


@dataclass
class ConsensusResult:
    """Result of consensus analysis for a verse."""
    verse_id: str
    consensus_score: float  # 0-1, higher = more agreement
    consensus_level: str  # "established", "disputed", "novel"
    num_interpretations: int
    schools_represented: List[str]
    dominant_interpretation: Optional[str]
    minority_interpretations: List[str]
    entropy: float
    cluster_distribution: Dict[str, float]
    historical_evolution: List[Dict] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "verse_id": self.verse_id,
            "consensus_score": self.consensus_score,
            "consensus_level": self.consensus_level,
            "num_interpretations": self.num_interpretations,
            "schools_represented": self.schools_represented,
            "dominant_interpretation": self.dominant_interpretation,
            "minority_interpretations": self.minority_interpretations,
            "entropy": self.entropy,
            "cluster_distribution": self.cluster_distribution,
            "historical_evolution": self.historical_evolution
        }


class TafsirEmbeddingModel(nn.Module):
    """
    Embedding model for tafsir interpretations.
    
    Maps interpretations to vector space for clustering.
    """
    
    def __init__(
        self,
        vocab_size: int = 32000,
        embedding_dim: int = 256,
        hidden_dim: int = 512
    ):
        super().__init__()
        
        self.embedding = nn.Embedding(vocab_size, embedding_dim)
        
        self.encoder = nn.Sequential(
            nn.Linear(embedding_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, embedding_dim)
        )
        
        # Projection for contrastive learning
        self.projection = nn.Linear(embedding_dim, embedding_dim)
    
    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        """Get interpretation embedding."""
        emb = self.embedding(input_ids)
        emb = emb.mean(dim=1)  # Mean pooling
        emb = self.encoder(emb)
        return emb
    
    def contrastive_loss(
        self,
        anchor_emb: torch.Tensor,
        positive_emb: torch.Tensor,
        negative_embs: List[torch.Tensor],
        temperature: float = 0.07
    ) -> torch.Tensor:
        """
        InfoNCE contrastive loss for tafsir embeddings.
        
        Similar interpretations should be close, different ones far.
        """
        # Normalize embeddings
        anchor_emb = F.normalize(anchor_emb, p=2, dim=-1)
        positive_emb = F.normalize(positive_emb, p=2, dim=-1)
        negative_embs = [F.normalize(e, p=2, dim=-1) for e in negative_embs]
        
        # Positive similarity
        pos_sim = torch.exp(torch.dot(anchor_emb, positive_emb) / temperature)
        
        # Negative similarities
        neg_sims = sum(
            torch.exp(torch.dot(anchor_emb, neg) / temperature)
            for neg in negative_embs
        )
        
        # InfoNCE loss
        loss = -torch.log(pos_sim / (pos_sim + neg_sims + 1e-10))
        
        return loss


class IjmaConsensusMonitor:
    """
    Monitor scholarly consensus (ijma) across tafsir interpretations.
    
    Uses entropy-based clustering to measure agreement levels.
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.interpretations: Dict[str, List[TafsirInterpretation]] = defaultdict(list)
        self.embedding_model = TafsirEmbeddingModel()
        self.embeddings_cache: Dict[str, torch.Tensor] = {}
        
        if model_path:
            self.load_model(model_path)
    
    def add_interpretation(self, interpretation: TafsirInterpretation):
        """Add a tafsir interpretation."""
        self.interpretations[interpretation.verse_id].append(interpretation)
    
    def load_tafsir_dataset(self, filepath: str):
        """Load tafsir dataset from JSON."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            interpretation = TafsirInterpretation(
                tafsir_id=item["tafsir_id"],
                verse_id=item["verse_id"],
                scholar=item["scholar"],
                scholar_death_year=item.get("scholar_death_year", 0),
                school=item.get("school", "sunni"),
                interpretation_text=item.get("interpretation_text", ""),
                arabic_text=item.get("arabic_text", ""),
                interpretation_type=item.get("interpretation_type", "literal"),
                deontic_claims=item.get("deontic_claims", [])
            )
            self.add_interpretation(interpretation)
    
    def compute_embeddings(self, tokenizer=None) -> Dict[str, torch.Tensor]:
        """Compute embeddings for all interpretations."""
        self.embedding_model.eval()
        
        all_embeddings = {}
        
        for verse_id, interpretations in self.interpretations.items():
            verse_embeddings = []
            
            for interp in interpretations:
                # Create cache key
                cache_key = f"{verse_id}_{interp.tafsir_id}"
                
                if cache_key in self.embeddings_cache:
                    emb = self.embeddings_cache[cache_key]
                else:
                    # Tokenize and embed
                    if tokenizer:
                        tokens = tokenizer(interp.arabic_text, return_tensors="pt")
                        input_ids = tokens["input_ids"]
                    else:
                        # Mock tokenization
                        input_ids = torch.randint(0, 32000, (1, 50))
                    
                    with torch.no_grad():
                        emb = self.embedding_model(input_ids)
                    
                    self.embeddings_cache[cache_key] = emb
                
                verse_embeddings.append(emb)
            
            if verse_embeddings:
                all_embeddings[verse_id] = torch.cat(verse_embeddings, dim=0)
        
        return all_embeddings
    
    def compute_consensus(self, verse_id: str) -> ConsensusResult:
        """
        Compute consensus score for a verse.
        
        Uses entropy of interpretation cluster distribution.
        """
        if verse_id not in self.interpretations:
            return ConsensusResult(
                verse_id=verse_id,
                consensus_score=0.0,
                consensus_level="unknown",
                num_interpretations=0,
                schools_represented=[],
                dominant_interpretation=None,
                minority_interpretations=[],
                entropy=0.0,
                cluster_distribution={}
            )
        
        interpretations = self.interpretations[verse_id]
        
        # Cluster by interpretation type and school
        clusters = defaultdict(list)
        schools = set()
        
        for interp in interpretations:
            # Create cluster key based on interpretation type and deontic claims
            cluster_key = interp.interpretation_type
            if interp.deontic_claims:
                # Add deontic signature to cluster key
                deontic_sig = "-".join(
                    sorted(f"{c.get('action', '')}:{c.get('mode', '')}" 
                           for c in interp.deontic_claims)
                )
                cluster_key = f"{cluster_key}:{deontic_sig}"
            
            clusters[cluster_key].append(interp)
            schools.add(interp.school)
        
        # Compute cluster distribution
        total = len(interpretations)
        cluster_distribution = {
            k: len(v) / total for k, v in clusters.items()
        }
        
        # Compute entropy
        entropy = 0.0
        for prob in cluster_distribution.values():
            if prob > 0:
                entropy -= prob * math.log2(prob)
        
        # Normalize entropy (max entropy = log2(num_clusters))
        max_entropy = math.log2(max(len(clusters), 2))
        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0
        
        # Consensus score (inverse of normalized entropy)
        consensus_score = 1.0 - normalized_entropy
        
        # Determine consensus level
        if consensus_score >= 0.9:
            consensus_level = "established"
        elif consensus_score >= 0.5:
            consensus_level = "disputed"
        else:
            consensus_level = "novel"
        
        # Find dominant and minority interpretations
        sorted_clusters = sorted(clusters.items(), key=lambda x: len(x[1]), reverse=True)
        dominant = sorted_clusters[0][0] if sorted_clusters else None
        minority = [c[0] for c in sorted_clusters[1:]] if len(sorted_clusters) > 1 else []
        
        # Historical evolution analysis
        historical_evolution = self._analyze_historical_evolution(interpretations)
        
        return ConsensusResult(
            verse_id=verse_id,
            consensus_score=consensus_score,
            consensus_level=consensus_level,
            num_interpretations=len(interpretations),
            schools_represented=list(schools),
            dominant_interpretation=dominant,
            minority_interpretations=minority,
            entropy=entropy,
            cluster_distribution=cluster_distribution,
            historical_evolution=historical_evolution
        )
    
    def _analyze_historical_evolution(
        self,
        interpretations: List[TafsirInterpretation]
    ) -> List[Dict]:
        """Analyze how interpretation evolved over time."""
        # Sort by scholar death year
        sorted_interps = sorted(
            interpretations,
            key=lambda x: x.scholar_death_year
        )
        
        # Group by century
        centuries = defaultdict(list)
        for interp in sorted_interps:
            century = (interp.scholar_death_year // 100) * 100
            centuries[century].append(interp.interpretation_type)
        
        evolution = []
        for century in sorted(centuries.keys()):
            types = centuries[century]
            type_dist = defaultdict(int)
            for t in types:
                type_dist[t] += 1
            
            evolution.append({
                "century": f"{century}H",
                "num_scholars": len(types),
                "interpretation_distribution": dict(type_dist)
            })
        
        return evolution
    
    def monitor_all_verses(self) -> Dict[str, ConsensusResult]:
        """Compute consensus for all verses."""
        results = {}
        for verse_id in self.interpretations:
            results[verse_id] = self.compute_consensus(verse_id)
        return results
    
    def find_disputed_verses(self, threshold: float = 0.7) -> List[str]:
        """Find verses with disputed interpretations."""
        disputed = []
        for verse_id in self.interpretations:
            result = self.compute_consensus(verse_id)
            if result.consensus_score < threshold:
                disputed.append(verse_id)
        return disputed
    
    def find_consensus_verses(self, threshold: float = 0.9) -> List[str]:
        """Find verses with established consensus."""
        consensus = []
        for verse_id in self.interpretations:
            result = self.compute_consensus(verse_id)
            if result.consensus_score >= threshold:
                consensus.append(verse_id)
        return consensus
    
    def export_results(self, filepath: str):
        """Export consensus results to JSON."""
        results = self.monitor_all_verses()
        
        data = {
            "verse_consensus": {
                vid: r.to_dict() for vid, r in results.items()
            },
            "summary": {
                "total_verses": len(results),
                "established_consensus": len([
                    r for r in results.values() 
                    if r.consensus_level == "established"
                ]),
                "disputed": len([
                    r for r in results.values() 
                    if r.consensus_level == "disputed"
                ]),
                "novel": len([
                    r for r in results.values() 
                    if r.consensus_level == "novel"
                ])
            }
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
    monitor = IjmaConsensusMonitor()
    
    # Add sample tafsir interpretations for Al-Fatihah 1:1
    interpretations = [
        TafsirInterpretation(
            tafsir_id="tabari_1_1",
            verse_id="1:1",
            scholar="Al-Tabari",
            scholar_death_year=310,
            school="sunni",
            interpretation_text="Beginning with Allah's name is blessed",
            arabic_text="البدء باسم الله تبرك",
            interpretation_type="literal"
        ),
        TafsirInterpretation(
            tafsir_id="razi_1_1",
            verse_id="1:1",
            scholar="Fakhr al-Razi",
            scholar_death_year=606,
            school="sunni",
            interpretation_text="The basmala contains all divine attributes",
            arabic_text="البسملة تحتوي جميع الصفات الإلهية",
            interpretation_type="theological"
        ),
        TafsirInterpretation(
            tafsir_id="ibn_arabi_1_1",
            verse_id="1:1",
            scholar="Ibn Arabi",
            scholar_death_year=638,
            school="sufi",
            interpretation_text="The name contains all existence",
            arabic_text="الاسم يحتوي جميع الوجود",
            interpretation_type="mystical"
        ),
        TafsirInterpretation(
            tafsir_id="zamakhshari_1_1",
            verse_id="1:1",
            scholar="Al-Zamakhshari",
            scholar_death_year=538,
            school="mutazili",
            interpretation_text="Beginning with praise is rhetorical excellence",
            arabic_text="البدء بالحمد بلاغة",
            interpretation_type="rhetorical"
        ),
    ]
    
    for interp in interpretations:
        monitor.add_interpretation(interp)
    
    # Compute consensus
    result = monitor.compute_consensus("1:1")
    
    print("=== Ijma Consensus Analysis ===\n")
    print(f"Verse: {result.verse_id}")
    print(f"Consensus Score: {result.consensus_score:.4f}")
    print(f"Consensus Level: {result.consensus_level}")
    print(f"Num Interpretations: {result.num_interpretations}")
    print(f"Schools: {result.schools_represented}")
    print(f"Entropy: {result.entropy:.4f}")
    print(f"\nCluster Distribution:")
    for cluster, prob in result.cluster_distribution.items():
        print(f"  {cluster}: {prob:.2%}")
    print(f"\nHistorical Evolution:")
    for ev in result.historical_evolution:
        print(f"  {ev['century']}: {ev['interpretation_distribution']}")
    
    # Export results
    monitor.export_results("ijma_consensus_results.json")
    print("\nResults exported to ijma_consensus_results.json")
