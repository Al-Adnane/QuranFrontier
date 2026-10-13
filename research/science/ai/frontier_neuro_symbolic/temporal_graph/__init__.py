"""
Tier 1, Project 1: Temporal Revelation Graph
=============================================
TTransE + Hawkes Process for modeling revelation dynamics over 23 years.

Key Features:
- Time-stamped edges from Asbab al-nuzul
- Temporal Knowledge Graph Embeddings (TTransE)
- Hawkes Process for revelation intensity modeling
- Query: "How does concept X evolve from Meccan to Medinan?"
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
class RevelationEvent:
    """A revelation event with temporal and contextual information."""
    verse_id: str  # e.g., "2:255"
    surah: int
    verse: int
    timestamp: float  # Years since first revelation (0-23)
    location: str  # "mecca", "medina", "tabuk", etc.
    asbab_category: str  # "legal", "theological", "narrative", "eschatological"
    historical_context: str
    related_events: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "verse_id": self.verse_id,
            "surah": self.surah,
            "verse": self.verse,
            "timestamp": self.timestamp,
            "location": self.location,
            "asbab_category": self.asbab_category,
            "historical_context": self.historical_context,
            "related_events": self.related_events
        }


@dataclass
class TemporalEdge:
    """A temporal edge in the revelation graph."""
    source: str  # Concept/verse ID
    target: str  # Concept/verse ID
    relation: str  # e.g., "REFINES", "ABROGATES", "CONTEXTUALIZES", "ANTECEDENT_TO"
    timestamp: float
    strength: float = 1.0
    metadata: Dict = field(default_factory=dict)


class TTransEModel(nn.Module):
    """
    Temporal TransE for knowledge graph embeddings with time-aware scoring.
    
    Extends TransE with temporal decay and time-specific relation embeddings.
    """
    
    def __init__(
        self,
        num_entities: int,
        num_relations: int,
        embedding_dim: int = 128,
        temporal_decay: float = 0.95,
        time_buckets: int = 24  # 23 years + 1
    ):
        super().__init__()
        self.num_entities = num_entities
        self.num_relations = num_relations
        self.embedding_dim = embedding_dim
        self.temporal_decay = temporal_decay
        self.time_buckets = time_buckets
        
        # Entity embeddings
        self.entity_embeddings = nn.Embedding(num_entities, embedding_dim)
        
        # Relation embeddings (time-specific)
        self.relation_embeddings = nn.Embedding(num_relations, embedding_dim)
        self.time_embeddings = nn.Embedding(time_buckets, embedding_dim)
        
        # Temporal projection layers
        self.temporal_projection = nn.Sequential(
            nn.Linear(embedding_dim * 2, embedding_dim),
            nn.Tanh(),
            nn.Linear(embedding_dim, embedding_dim)
        )
        
        # Initialize with Xavier
        nn.init.xavier_uniform_(self.entity_embeddings.weight)
        nn.init.xavier_uniform_(self.relation_embeddings.weight)
        nn.init.xavier_uniform_(self.time_embeddings.weight)
    
    def _get_time_bucket(self, timestamp: float) -> int:
        """Convert continuous timestamp to discrete bucket."""
        bucket = int(timestamp * (self.time_buckets - 1) / 23.0)
        return min(max(bucket, 0), self.time_buckets - 1)
    
    def score(
        self,
        head: torch.Tensor,
        relation: torch.Tensor,
        tail: torch.Tensor,
        timestamp: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Compute temporal TransE score: -||h + r_t - t||
        
        Where r_t is time-modulated relation embedding.
        """
        # Get time embedding if timestamp provided
        if timestamp is not None:
            time_bucket = self._get_time_bucket(timestamp.item())
            time_emb = self.time_embeddings(torch.tensor(time_bucket, device=timestamp.device))
            # Modulate relation by time
            relation_mod = self.temporal_projection(
                torch.cat([self.relation_embeddings(relation), time_emb], dim=-1)
            )
        else:
            relation_mod = self.relation_embeddings(relation)
        
        # TransE scoring
        head_emb = self.entity_embeddings(head)
        tail_emb = self.entity_embeddings(tail)
        
        score = -torch.norm(head_emb + relation_mod - tail_emb, p=2, dim=-1)
        return score
    
    def forward(
        self,
        heads: torch.Tensor,
        relations: torch.Tensor,
        tails: torch.Tensor,
        timestamps: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """Forward pass for batch of triples."""
        scores = []
        for i in range(len(heads)):
            score = self.score(heads[i], relations[i], tails[i], 
                             timestamps[i] if timestamps is not None else None)
            scores.append(score)
        return torch.stack(scores)
    
    def loss(
        self,
        positive_heads: torch.Tensor,
        positive_relations: torch.Tensor,
        positive_tails: torch.Tensor,
        negative_heads: torch.Tensor,
        negative_relations: torch.Tensor,
        negative_tails: torch.Tensor,
        timestamps: Optional[torch.Tensor] = None,
        margin: float = 1.0
    ) -> torch.Tensor:
        """Margin ranking loss with negative sampling."""
        pos_scores = self(positive_heads, positive_relations, positive_tails, timestamps)
        neg_scores = self(negative_heads, negative_relations, negative_tails, timestamps)
        
        return torch.mean(F.relu(margin - pos_scores + neg_scores))


class HawkesProcess(nn.Module):
    """
    Hawkes Process for modeling revelation intensity over time.
    
    Models self-exciting events where past revelations increase probability of future ones.
    """
    
    def __init__(
        self,
        num_event_types: int,
        decay_rate: float = 0.5,
        baseline_intensity: float = 0.1
    ):
        super().__init__()
        self.num_event_types = num_event_types
        self.decay_rate = decay_rate
        self.baseline_intensity = baseline_intensity
        
        # Excitation matrix (how much each event type excites others)
        self.excitation_matrix = nn.Parameter(
            torch.randn(num_event_types, num_event_types) * 0.1
        )
        
        # Temporal kernel parameters
        self.kernel_alpha = nn.Parameter(torch.ones(num_event_types) * 0.5)
        self.kernel_beta = nn.Parameter(torch.ones(num_event_types) * self.decay_rate)
    
    def intensity(
        self,
        time: float,
        event_history: List[Tuple[float, int]]  # (timestamp, event_type)
    ) -> torch.Tensor:
        """
        Compute intensity function at time t.
        
        λ(t) = μ + Σ α * exp(-β * (t - t_i))
        """
        intensity = torch.full((self.num_event_types,), self.baseline_intensity)
        
        for event_time, event_type in event_history:
            if event_time < time:
                time_diff = time - event_time
                decay = torch.exp(-self.kernel_beta * time_diff)
                excitation = self.excitation_matrix[:, event_type] * self.kernel_alpha * decay
                intensity = intensity + excitation
        
        return intensity
    
    def log_likelihood(
        self,
        events: List[Tuple[float, int]],  # (timestamp, event_type)
        time_window: float = 23.0
    ) -> torch.Tensor:
        """
        Compute log-likelihood of observed events under Hawkes process.
        """
        if not events:
            return torch.tensor(0.0)
        
        events_sorted = sorted(events, key=lambda x: x[0])
        log_likelihood = torch.tensor(0.0)
        
        # Sum of log intensities at event times
        for i, (event_time, event_type) in enumerate(events_sorted):
            history = events_sorted[:i]
            intensity_at_event = self.intensity(event_time, history)[event_type]
            log_likelihood = log_likelihood + torch.log(intensity_at_event + 1e-10)
        
        # Subtract integral of intensity over time window
        # Approximate with numerical integration
        num_points = 100
        time_points = torch.linspace(0, time_window, num_points)
        integral = torch.tensor(0.0)
        
        for t in time_points:
            intensity_t = self.intensity(t.item(), events_sorted)
            integral = integral + intensity_t.sum()
        
        integral = integral * (time_window / num_points)
        log_likelihood = log_likelihood - integral
        
        return log_likelihood


class TemporalRevelationGraph:
    """
    Main class for Temporal Revelation Graph.
    
    Combines TTransE embeddings with Hawkes Process for comprehensive
    temporal modeling of Quranic revelation.
    """
    
    def __init__(
        self,
        embedding_dim: int = 128,
        num_event_types: int = 10
    ):
        self.embedding_dim = embedding_dim
        self.num_event_types = num_event_types
        
        # Data structures
        self.entities: Dict[str, int] = {}  # entity_id -> entity_idx
        self.relations: Dict[str, int] = {}  # relation_type -> relation_idx
        self.events: List[RevelationEvent] = []
        self.edges: List[TemporalEdge] = []
        
        # Models
        self.ttranse_model: Optional[TTransEModel] = None
        self.hawkes_process = HawkesProcess(num_event_types)
        
        # Entity type mapping
        self.entity_types = {
            "verse": 0,
            "concept": 1,
            "event": 2,
            "person": 3,
            "location": 4
        }
    
    def add_entity(self, entity_id: str, entity_type: str = "verse") -> int:
        """Add entity to graph, return its index."""
        if entity_id not in self.entities:
            self.entities[entity_id] = len(self.entities)
        return self.entities[entity_id]
    
    def add_relation(self, relation_type: str) -> int:
        """Add relation type, return its index."""
        if relation_type not in self.relations:
            self.relations[relation_type] = len(self.relations)
        return self.relations[relation_type]
    
    def add_event(self, event: RevelationEvent):
        """Add a revelation event."""
        self.events.append(event)
        self.add_entity(event.verse_id, "verse")
    
    def add_edge(self, edge: TemporalEdge):
        """Add a temporal edge."""
        self.edges.append(edge)
        self.add_entity(edge.source)
        self.add_entity(edge.target)
        self.add_relation(edge.relation)
    
    def build_from_asbab_data(self, asbab_data: List[Dict]):
        """
        Build graph from Asbab al-nuzul data.
        
        Expected format:
        {
            "verse_id": "2:255",
            "surah": 2,
            "verse": 255,
            "timestamp": 5.2,  # years since first revelation
            "location": "medina",
            "category": "legal",
            "context": "...",
            "related_concepts": ["throne", "knowledge", "power"]
        }
        """
        for item in asbab_data:
            event = RevelationEvent(
                verse_id=item["verse_id"],
                surah=item["surah"],
                verse=item["verse"],
                timestamp=item["timestamp"],
                location=item["location"],
                asbab_category=item["category"],
                historical_context=item.get("context", "")
            )
            self.add_event(event)
            
            # Add edges to related concepts
            for concept in item.get("related_concepts", []):
                self.add_edge(TemporalEdge(
                    source=concept,
                    target=event.verse_id,
                    relation="CONTEXTUALIZES",
                    timestamp=event.timestamp
                ))
    
    def initialize_model(self):
        """Initialize TTransE model after data loading."""
        self.ttranse_model = TTransEModel(
            num_entities=len(self.entities),
            num_relations=len(self.relations),
            embedding_dim=self.embedding_dim
        )
    
    def train(
        self,
        num_epochs: int = 100,
        batch_size: int = 64,
        learning_rate: float = 0.001,
        negative_samples: int = 5
    ) -> List[float]:
        """
        Train TTransE model on temporal triples.
        """
        if self.ttranse_model is None:
            self.initialize_model()
        
        optimizer = torch.optim.Adam(self.ttranse_model.parameters(), lr=learning_rate)
        
        # Prepare training data
        triples = []
        for edge in self.edges:
            if edge.source in self.entities and edge.target in self.entities:
                triples.append((
                    self.entities[edge.source],
                    self.relations[edge.relation],
                    self.entities[edge.target],
                    edge.timestamp
                ))
        
        if not triples:
            print("No training triples available")
            return []
        
        losses = []
        
        for epoch in range(num_epochs):
            epoch_loss = 0.0
            np.random.shuffle(triples)
            
            for i in range(0, len(triples), batch_size):
                batch = triples[i:i+batch_size]
                
                heads = torch.tensor([t[0] for t in batch])
                relations = torch.tensor([t[1] for t in batch])
                tails = torch.tensor([t[2] for t in batch])
                timestamps = torch.tensor([t[3] for t in batch], dtype=torch.float)
                
                # Generate negative samples
                neg_heads = torch.randint(0, len(self.entities), (len(batch),))
                neg_tails = torch.randint(0, len(self.entities), (len(batch),))
                
                optimizer.zero_grad()
                
                loss = self.ttranse_model.loss(
                    heads, relations, tails,
                    neg_heads, relations, neg_tails,
                    timestamps
                )
                
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item()
            
            avg_loss = epoch_loss / (len(triples) / batch_size)
            losses.append(avg_loss)
            
            if (epoch + 1) % 10 == 0:
                print(f"Epoch {epoch+1}/{num_epochs}, Loss: {avg_loss:.4f}")
        
        return losses
    
    def query_evolution(self, concept: str) -> Dict:
        """
        Query how a concept evolves over revelation timeline.
        
        Example: "How does 'Jihad' evolve from Q 73:10 (Meccan patience) 
                  to Q 2:190 (Medinan regulation)?"
        """
        if concept not in self.entities or self.ttranse_model is None:
            return {"error": "Concept not found or model not trained"}
        
        concept_idx = self.entities[concept]
        concept_emb = self.ttranse_model.entity_embeddings(
            torch.tensor(concept_idx)
        ).detach()
        
        # Find related verses across time periods
        evolution = {
            "concept": concept,
            "meccan_verses": [],
            "medinan_verses": [],
            "semantic_shift": None
        }
        
        # Analyze edges involving this concept
        for edge in self.edges:
            if edge.source == concept or edge.target == concept:
                period = "meccan" if edge.timestamp < 13 else "medinan"
                evolution[f"{period}_verses"].append({
                    "verse": edge.target if edge.source == concept else edge.source,
                    "timestamp": edge.timestamp,
                    "relation": edge.relation
                })
        
        return evolution
    
    def get_revelation_intensity(self, time: float) -> torch.Tensor:
        """Get revelation intensity at a given time point."""
        event_history = [(e.timestamp, 0) for e in self.events]  # Simplified event type
        return self.hawkes_process.intensity(time, event_history)
    
    def export_graph(self, filepath: str):
        """Export graph to JSON."""
        data = {
            "entities": self.entities,
            "relations": self.relations,
            "events": [e.to_dict() for e in self.events],
            "edges": [
                {
                    "source": e.source,
                    "target": e.target,
                    "relation": e.relation,
                    "timestamp": e.timestamp,
                    "strength": e.strength
                }
                for e in self.edges
            ]
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @classmethod
    def load_graph(cls, filepath: str) -> 'TemporalRevelationGraph':
        """Load graph from JSON."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        graph = cls()
        graph.entities = data["entities"]
        graph.relations = data["relations"]
        graph.events = [RevelationEvent(**e) for e in data["events"]]
        graph.edges = [TemporalEdge(**e) for e in data["edges"]]
        
        return graph


# Example usage and testing
if __name__ == "__main__":
    # Create sample data
    sample_asbab = [
        {
            "verse_id": "73:10",
            "surah": 73,
            "verse": 10,
            "timestamp": 3.5,
            "location": "mecca",
            "category": "theological",
            "context": "Early Meccan period - patience in face of persecution",
            "related_concepts": ["jihad", "patience", "prayer"]
        },
        {
            "verse_id": "2:190",
            "surah": 2,
            "verse": 190,
            "timestamp": 15.2,
            "location": "medina",
            "category": "legal",
            "context": "Medinan period - regulation of fighting",
            "related_concepts": ["jihad", "fighting", "justice"]
        },
        {
            "verse_id": "1:1",
            "surah": 1,
            "verse": 1,
            "timestamp": 0.5,
            "location": "mecca",
            "category": "theological",
            "context": "Opening of the Quran",
            "related_concepts": ["mercy", "compassion", "divine_names"]
        }
    ]
    
    # Build and train
    graph = TemporalRevelationGraph(embedding_dim=64)
    graph.build_from_asbab_data(sample_asbab)
    
    # Add some concept edges
    graph.add_edge(TemporalEdge(
        source="jihad",
        target="patience",
        relation="REFINES",
        timestamp=3.5
    ))
    graph.add_edge(TemporalEdge(
        source="jihad",
        target="fighting",
        relation="EXTENDS",
        timestamp=15.2
    ))
    
    print(f"Graph built with {len(graph.entities)} entities, {len(graph.relations)} relations")
    print(f"Events: {len(graph.events)}, Edges: {len(graph.edges)}")
    
    # Train model
    graph.initialize_model()
    losses = graph.train(num_epochs=50, batch_size=32, learning_rate=0.01)
    
    # Query evolution
    evolution = graph.query_evolution("jihad")
    print(f"\nJihad evolution: {json.dumps(evolution, indent=2)}")
    
    # Export
    graph.export_graph("temporal_revelation_graph.json")
    print("\nGraph exported to temporal_revelation_graph.json")
