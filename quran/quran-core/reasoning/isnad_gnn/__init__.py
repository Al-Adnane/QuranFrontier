"""
Tier 1, Project 4: Isnad Authenticity Predictor (GNN)
======================================================
Graph Neural Network for hadith chain authenticity prediction.

Analyzes narrator chains (isnad) using:
- Narrator features (generation, geography, transmission frequency)
- Edge features (haddatha/akhbara/anba'a, written/oral, temporal gap)
- Chain structure patterns

Output: P(authentic | chain structure, narrator features)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, GATConv, global_mean_pool
from torch_geometric.data import Data, Batch
import numpy as np
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import json
import math


class NarratorReliability(Enum):
    """Narrator reliability grades."""
    THIQA = "thiqa"              # Trustworthy (highest)
    SADUQ = "saduq"             # Truthful
    SADUQ_YAHIM = "saduq_yahim" # Truthful but makes mistakes
    LAYYIN = "layyin"           # Lenient
    DAIF = "daif"               # Weak
    MATRUK = "matruk"           # Abandoned
    KADHDHAB = "kadhdhab"       # Liar (lowest)


@dataclass
class Narrator:
    """A hadith narrator (rawi)."""
    narrator_id: str
    name: str
    arabic_name: str
    generation: int  # Tabiqa layer (1-15)
    death_year: Optional[int]  # Hijri year
    location: str  # Primary location
    reliability: NarratorReliability
    total_narrations: int
    teachers: List[str] = field(default_factory=list)
    students: List[str] = field(default_factory=list)
    specializations: List[str] = field(default_factory=list)
    
    def to_feature_vector(self, dim: int = 32) -> torch.Tensor:
        """Convert narrator to feature vector."""
        features = torch.zeros(dim)
        
        # Generation (normalized)
        features[0] = self.generation / 15.0
        
        # Reliability encoding
        reliability_map = {
            NarratorReliability.THIQA: 1.0,
            NarratorReliability.SADUQ: 0.8,
            NarratorReliability.SADUQ_YAHIM: 0.6,
            NarratorReliability.LAYYIN: 0.4,
            NarratorReliability.DAIF: 0.2,
            NarratorReliability.MATRUK: 0.1,
            NarratorReliability.KADHDHAB: 0.0
        }
        features[1] = reliability_map.get(self.reliability, 0.5)
        
        # Total narrations (log normalized)
        features[2] = math.log1p(self.total_narrations) / 10.0
        
        # Number of teachers (connectivity)
        features[3] = min(len(self.teachers) / 50.0, 1.0)
        
        # Number of students (influence)
        features[4] = min(len(self.students) / 50.0, 1.0)
        
        return features


@dataclass
class NarratorEdge:
    """Edge between narrators in isnad chain."""
    source: str  # Student (narrating from)
    target: str  # Teacher (narrated by)
    transmission_type: str  # "haddatha", "akhbara", "anba'a", "sami'tu"
    is_written: bool
    temporal_gap: int  # Years between death of teacher and birth of student
    meeting_probability: float  # Estimated probability they met
    
    def to_feature_vector(self, dim: int = 8) -> torch.Tensor:
        """Convert edge to feature vector."""
        features = torch.zeros(dim)
        
        # Transmission type encoding
        type_map = {
            "haddatha": 1.0,    # Most direct
            "akhbara": 0.8,
            "anba'a": 0.6,
            "sami'tu": 1.0,     # "I heard"
            "an": 0.5           # Ambiguous "from"
        }
        features[0] = type_map.get(self.transmission_type, 0.5)
        
        # Written vs oral
        features[1] = 1.0 if self.is_written else 0.0
        
        # Temporal gap (inverse - smaller is better)
        features[2] = 1.0 / (1.0 + self.temporal_gap)
        
        # Meeting probability
        features[3] = self.meeting_probability
        
        # Strong connection indicators
        features[4] = 1.0 if self.transmission_type in ["haddatha", "sami'tu"] else 0.0
        features[5] = 1.0 if self.temporal_gap < 5 else 0.0
        features[6] = 1.0 if self.meeting_probability > 0.8 else 0.0
        features[7] = 1.0 if self.is_written and self.temporal_gap < 10 else 0.0
        
        return features


@dataclass
class IsnadChain:
    """A complete isnad chain."""
    hadith_id: str
    narrators: List[str]  # In order from collector back to Prophet
    edges: List[NarratorEdge]
    grade: Optional[str] = None  # "sahih", "hasan", "daif", etc.
    collector: str = ""
    book: str = ""
    
    def to_graph(self, narrators_db: Dict[str, Narrator]) -> Data:
        """Convert isnad chain to PyTorch Geometric graph."""
        num_nodes = len(self.narrators)
        
        if num_nodes == 0:
            return Data()
        
        # Node features
        x = torch.stack([
            narrators_db[n].to_feature_vector() 
            for n in self.narrators 
            if n in narrators_db
        ])
        
        # Edge index and features
        if len(self.edges) > 0:
            edge_index = []
            edge_attr = []
            
            for i, edge in enumerate(self.edges):
                if edge.source in narrators_db and edge.target in narrators_db:
                    source_idx = self.narrators.index(edge.source)
                    target_idx = self.narrators.index(edge.target)
                    edge_index.append([target_idx, source_idx])  # Reverse direction
                    edge_attr.append(edge.to_feature_vector())
            
            if edge_index:
                edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
                edge_attr = torch.stack(edge_attr)
            else:
                edge_index = torch.zeros((2, 0), dtype=torch.long)
                edge_attr = torch.zeros((0, 8))
        else:
            edge_index = torch.zeros((2, 0), dtype=torch.long)
            edge_attr = torch.zeros((0, 8))
        
        # Graph label (authenticity score)
        grade_map = {"sahih": 1.0, "hasan": 0.7, "daif": 0.3, "mawdu": 0.0}
        y = torch.tensor([grade_map.get(self.grade, 0.5)])
        
        return Data(x=x, edge_index=edge_index, edge_attr=edge_attr, y=y)


class IsnadGCN(nn.Module):
    """
    Graph Neural Network for isnad authenticity prediction.
    
    Architecture:
    - Input: Narrator features + edge features
    - Layers: GCN + GAT for different aspects
    - Output: Authenticity probability
    """
    
    def __init__(
        self,
        node_input_dim: int = 32,
        edge_input_dim: int = 8,
        hidden_dim: int = 64,
        num_layers: int = 3,
        dropout: float = 0.3
    ):
        super().__init__()
        
        # Node feature encoder
        self.node_encoder = nn.Sequential(
            nn.Linear(node_input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout)
        )
        
        # Edge feature encoder
        self.edge_encoder = nn.Sequential(
            nn.Linear(edge_input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout)
        )
        
        # GCN layers for structural learning
        self.gcn_layers = nn.ModuleList()
        for i in range(num_layers):
            in_dim = hidden_dim if i > 0 else hidden_dim
            out_dim = hidden_dim
            self.gcn_layers.append(GCNConv(in_dim, out_dim))
        
        # GAT layer for attention over narrators
        self.gat_layer = GATConv(hidden_dim, hidden_dim, heads=4, dropout=dropout)
        
        # Classifier
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 4, hidden_dim),  # 4 heads from GAT
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
            nn.Sigmoid()
        )
        
        # Chain pattern detectors
        self.temporal_gap_detector = nn.Linear(1, 16)
        self.transmission_type_detector = nn.Linear(5, 16)  # 5 transmission types
    
    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        edge_attr: torch.Tensor,
        batch: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass through Isnad GCN.
        """
        # Encode node features
        h = self.node_encoder(x)
        
        # Encode edge features (for attention)
        edge_emb = self.edge_encoder(edge_attr)
        
        # Apply GCN layers
        for i, gcn in enumerate(self.gcn_layers):
            h = gcn(h, edge_index)
            if i < len(self.gcn_layers) - 1:
                h = F.relu(h)
        
        # Apply GAT for attention
        h = self.gat_layer(h, edge_index)
        
        # Global pooling
        if batch is not None:
            h = global_mean_pool(h, batch)
        else:
            h = h.mean(dim=0, keepdim=True)
        
        # Classify
        authenticity = self.classifier(h)
        
        return authenticity


class IsnadAuthenticityPredictor:
    """
    Complete isnad authenticity prediction system.
    
    Enhanced with OCR integration for automatic chain extraction
    from classical hadith scholarship texts.
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.narrators_db: Dict[str, Narrator] = {}
        self.chains: List[IsnadChain] = []
        self.model = IsnadGCN()
        self.ocr_extractions_cache: List[Dict] = []  # Cache OCR-derived chains
        
        if model_path:
            self.load_model(model_path)
    
    def load_from_ocr_extractions(self, ocr_data_path: str) -> int:
        """
        Load isnad chains from OCR extraction results.
        
        Args:
            ocr_data_path: Path to OCR-extracted isnad chains JSON
        
        Returns:
            Number of chains loaded
        """
        import json
        from pathlib import Path
        
        ocr_path = Path(ocr_data_path)
        if not ocr_path.exists():
            logger.warning(f"OCR data not found: {ocr_data_path}")
            return 0
        
        with open(ocr_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        chains_loaded = 0
        for chain_data in data.get("chains", []):
            try:
                # Convert OCR extraction to IsnadChain
                edges = [
                    NarratorEdge(
                        source=e.get("source", ""),
                        target=e.get("target", ""),
                        transmission_type=e.get("transmission_type", "haddatha"),
                        is_written=e.get("is_written", False),
                        temporal_gap=e.get("temporal_gap", 10),
                        meeting_probability=e.get("meeting_probability", 0.5)
                    )
                    for e in chain_data.get("edges", [])
                ]
                
                chain = IsnadChain(
                    hadith_id=chain_data.get("hadith_id", f"ocr_{chains_loaded}"),
                    narrators=chain_data.get("narrators", []),
                    edges=edges,
                    grade=chain_data.get("grade"),
                    collector=chain_data.get("source_book", "OCR"),
                    book=""
                )
                
                self.add_chain(chain)
                self.ocr_extractions_cache.append(chain_data)
                chains_loaded += 1
                
            except Exception as e:
                logger.warning(f"Failed to load OCR chain: {e}")
        
        logger.info(f"Loaded {chains_loaded} chains from OCR data")
        return chains_loaded
    
    def add_narrator(self, narrator: Narrator):
        """Add narrator to database."""
        self.narrators_db[narrator.narrator_id] = narrator
    
    def add_chain(self, chain: IsnadChain):
        """Add isnad chain."""
        self.chains.append(chain)
    
    def load_narrators_biographical_db(self, db_path: str):
        """
        Load narrators from biographical database.
        
        Expected format: JSON with narrator details
        """
        with open(db_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for n_data in data:
            narrator = Narrator(
                narrator_id=n_data["id"],
                name=n_data["name"],
                arabic_name=n_data.get("arabic_name", ""),
                generation=n_data.get("generation", 5),
                death_year=n_data.get("death_year"),
                location=n_data.get("location", "unknown"),
                reliability=NarratorReliability(n_data.get("reliability", "saduq")),
                total_narrations=n_data.get("total_narrations", 0),
                teachers=n_data.get("teachers", []),
                students=n_data.get("students", []),
                specializations=n_data.get("specializations", [])
            )
            self.add_narrator(narrator)
    
    def load_chains_from_dataset(self, dataset_path: str):
        """Load isnad chains from dataset."""
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for c_data in data:
            edges = [
                NarratorEdge(
                    source=e["source"],
                    target=e["target"],
                    transmission_type=e.get("transmission_type", "haddatha"),
                    is_written=e.get("is_written", False),
                    temporal_gap=e.get("temporal_gap", 10),
                    meeting_probability=e.get("meeting_probability", 0.5)
                )
                for e in c_data.get("edges", [])
            ]
            
            chain = IsnadChain(
                hadith_id=c_data["hadith_id"],
                narrators=c_data["narrators"],
                edges=edges,
                grade=c_data.get("grade"),
                collector=c_data.get("collector", ""),
                book=c_data.get("book", "")
            )
            self.add_chain(chain)
    
    def train(
        self,
        num_epochs: int = 100,
        batch_size: int = 32,
        learning_rate: float = 0.001
    ) -> List[float]:
        """Train the authenticity predictor."""
        optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)
        criterion = nn.BCELoss()
        
        # Prepare training data
        graphs = []
        for chain in self.chains:
            if chain.grade:  # Only labeled chains
                graph = chain.to_graph(self.narrators_db)
                if graph.x.shape[0] > 0:
                    graphs.append(graph)
        
        if not graphs:
            print("No training data available")
            return []
        
        losses = []
        
        for epoch in range(num_epochs):
            epoch_loss = 0.0
            np.random.shuffle(graphs)
            
            for i in range(0, len(graphs), batch_size):
                batch_graphs = graphs[i:i+batch_size]
                batch = Batch.from_data_list(batch_graphs)
                
                optimizer.zero_grad()
                
                # Forward pass
                predictions = self.model(
                    batch.x,
                    batch.edge_index,
                    batch.edge_attr,
                    batch.batch
                )
                
                # Compute loss
                loss = criterion(predictions.squeeze(), batch.y.squeeze())
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item()
            
            avg_loss = epoch_loss / (len(graphs) / batch_size)
            losses.append(avg_loss)
            
            if (epoch + 1) % 10 == 0:
                print(f"Epoch {epoch+1}/{num_epochs}, Loss: {avg_loss:.4f}")
        
        return losses
    
    def predict_authenticity(self, chain: IsnadChain) -> Dict:
        """
        Predict authenticity of an isnad chain.
        
        Returns detailed analysis including:
        - Overall authenticity score
        - Weak links identification
        - Chain pattern analysis
        """
        self.model.eval()
        
        graph = chain.to_graph(self.narrators_db)
        
        if graph.x.shape[0] == 0:
            return {"error": "No narrators found in database"}
        
        with torch.no_grad():
            prediction = self.model(
                graph.x.unsqueeze(0),
                graph.edge_index,
                graph.edge_attr
            )
            
            authenticity_score = prediction.item()
        
        # Analyze weak links
        weak_links = []
        for i, narrator_id in enumerate(chain.narrators):
            if narrator_id in self.narrators_db:
                narrator = self.narrators_db[narrator_id]
                if narrator.reliability in [
                    NarratorReliability.DAIF,
                    NarratorReliability.MATRUK,
                    NarratorReliability.KADHDHAB
                ]:
                    weak_links.append({
                        "position": i,
                        "narrator": narrator.name,
                        "reliability": narrator.reliability.value
                    })
        
        # Analyze temporal gaps
        temporal_issues = []
        for edge in chain.edges:
            if edge.temporal_gap > 20:
                temporal_issues.append({
                    "from": edge.source,
                    "to": edge.target,
                    "gap_years": edge.temporal_gap
                })
        
        # Grade classification
        if authenticity_score >= 0.85:
            grade = "sahih"
        elif authenticity_score >= 0.65:
            grade = "hasan"
        elif authenticity_score >= 0.4:
            grade = "daif"
        else:
            grade = "mawdu"
        
        return {
            "hadith_id": chain.hadith_id,
            "authenticity_score": authenticity_score,
            "predicted_grade": grade,
            "actual_grade": chain.grade,
            "weak_links": weak_links,
            "temporal_issues": temporal_issues,
            "chain_length": len(chain.narrators),
            "collector": chain.collector
        }
    
    def save_model(self, path: str):
        """Save trained model."""
        torch.save(self.model.state_dict(), path)
    
    def load_model(self, path: str):
        """Load trained model."""
        self.model.load_state_dict(torch.load(path))
        self.model.eval()


# Example usage
if __name__ == "__main__":
    predictor = IsnadAuthenticityPredictor()
    
    # Add sample narrators
    narrators = [
        Narrator("n1", "Abu Hurairah", "أبو هريرة", 1, 59, "Medina",
                NarratorReliability.THIQA, 5374, [], ["n2"]),
        Narrator("n2", "Sa'id ibn al-Musayyib", "سعيد بن المسيب", 2, 94, "Medina",
                NarratorReliability.THIQA, 623, ["n1"], ["n3"]),
        Narrator("n3", "Al-Zuhri", "الزهري", 3, 124, "Damascus",
                NarratorReliability.THIQA, 892, ["n2"], ["n4"]),
        Narrator("n4", "Malik", "مالك", 4, 179, "Medina",
                NarratorReliability.THIQA, 1720, ["n3"], ["n5"]),
        Narrator("n5", "Al-Bukhari", "البخاري", 9, 256, "Bukhara",
                NarratorReliability.THIQA, 7563, ["n4"], []),
    ]
    
    for n in narrators:
        predictor.add_narrator(n)
    
    # Add sample isnad chain
    edges = [
        NarratorEdge("n2", "n1", "haddatha", False, 35, 0.95),
        NarratorEdge("n3", "n2", "haddatha", False, 30, 0.90),
        NarratorEdge("n4", "n3", "haddatha", False, 55, 0.85),
        NarratorEdge("n5", "n4", "haddatha", True, 77, 0.70),
    ]
    
    chain = IsnadChain(
        hadith_id="bukhari_1",
        narrators=["n5", "n4", "n3", "n2", "n1"],
        edges=edges,
        grade="sahih",
        collector="Al-Bukhari",
        book="Sahih Al-Bukhari"
    )
    
    predictor.add_chain(chain)
    
    # Predict authenticity
    result = predictor.predict_authenticity(chain)
    print("=== Isnad Authenticity Prediction ===\n")
    print(json.dumps(result, indent=2))
    
    # Example with weak chain
    weak_narrator = Narrator("n_weak", "Unknown Narrator", "مجهول", 5, None, "Unknown",
                            NarratorReliability.DAIF, 10, [], [])
    predictor.add_narrator(weak_narrator)
    
    weak_chain = IsnadChain(
        hadith_id="weak_1",
        narrators=["n5", "n4", "n_weak"],
        edges=[
            NarratorEdge("n4", "n5", "an", False, 77, 0.5),
            NarratorEdge("n_weak", "n4", "an", False, 100, 0.2),
        ],
        grade="daif"
    )
    
    result = predictor.predict_authenticity(weak_chain)
    print("\n=== Weak Chain Analysis ===\n")
    print(json.dumps(result, indent=2))
