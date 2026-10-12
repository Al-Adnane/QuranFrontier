"""
Tier 1, Project 2: Hyperbolic Quran Embeddings (Poincaré Ball)
===============================================================
H-GCN for hierarchical theological concept embedding.

Key Insight: Theological concepts are inherently hierarchical:
  Tawhid → Attributes → Laws → Stories → Details

Euclidean space (AraBERT) distorts this hierarchy. 
Hyperbolic space (Poincaré ball) preserves it naturally.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import MessagePassing
from torch_geometric.data import Data, DataLoader
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math


class PoincareMath:
    """
    Mathematical operations in Poincaré ball model of hyperbolic space.
    
    The Poincaré ball is the open unit ball B^c = {x ∈ R^d : ||x|| < 1}
    with curvature -c where c > 0.
    """
    
    @staticmethod
    def expmap(x: torch.Tensor, v: torch.Tensor, c: float = 1.0) -> torch.Tensor:
        """
        Exponential map: project tangent vector v at point x to manifold.
        """
        sqrt_c = torch.sqrt(torch.tensor(c))
        x_norm = torch.norm(x, p=2, dim=-1, keepdim=True)
        
        # Ensure x is in the ball
        x_norm = torch.clamp(x_norm, max=1 - 1e-7)
        
        v_norm = torch.norm(v, p=2, dim=-1, keepdim=True)
        
        # Hyperbolic distance
        alpha = sqrt_c * v_norm
        tanh_alpha = torch.tanh(alpha)
        
        # Exponential map formula
        exp_x = x + (v / v_norm) * tanh_alpha / sqrt_c
        
        # Project back to ball if needed
        exp_x_norm = torch.norm(exp_x, p=2, dim=-1, keepdim=True)
        exp_x = exp_x / torch.clamp(exp_x_norm, min=1e-7) * torch.clamp(exp_x_norm, max=1 - 1e-7)
        
        return exp_x
    
    @staticmethod
    def logmap(x: torch.Tensor, y: torch.Tensor, c: float = 1.0) -> torch.Tensor:
        """
        Logarithmic map: project point y to tangent space at x.
        """
        sqrt_c = torch.sqrt(torch.tensor(c))
        
        # Vector from x to y in tangent space
        diff = y - x
        inner = torch.sum(x * diff, dim=-1, keepdim=True)
        x_norm_sq = torch.sum(x * x, dim=-1, keepdim=True)
        
        # Logarithmic map formula
        log_x = (2.0 / sqrt_c) * torch.atanh(
            sqrt_c * torch.norm(diff, p=2, dim=-1, keepdim=True) / 
            (1 + c * inner)
        ) * diff / torch.clamp(torch.norm(diff, p=2, dim=-1, keepdim=True), min=1e-7)
        
        return log_x
    
    @staticmethod
    def dist(x: torch.Tensor, y: torch.Tensor, c: float = 1.0) -> torch.Tensor:
        """
        Hyperbolic distance in Poincaré ball.
        """
        sqrt_c = torch.sqrt(torch.tensor(c))
        
        # Möbius difference
        diff = x - y
        inner = torch.sum(x * y, dim=-1, keepdim=True)
        x_norm_sq = torch.sum(x * x, dim=-1, keepdim=True)
        y_norm_sq = torch.sum(y * y, dim=-1, keepdim=True)
        
        # Distance formula
        numerator = torch.norm(diff, p=2, dim=-1) ** 2
        denominator = (1 - c * x_norm_sq) * (1 - c * y_norm_sq)
        
        dist = (2.0 / sqrt_c) * torch.atanh(
            torch.sqrt(c * numerator / denominator + 1e-7)
        )
        
        return dist
    
    @staticmethod
    def mobius_add(x: torch.Tensor, y: torch.Tensor, c: float = 1.0) -> torch.Tensor:
        """
        Möbius addition in Poincaré ball.
        """
        x_norm_sq = torch.sum(x * x, dim=-1, keepdim=True)
        y_norm_sq = torch.sum(y * y, dim=-1, keepdim=True)
        inner = torch.sum(x * y, dim=-1, keepdim=True)
        
        numerator = (1 + 2 * c * inner + c * y_norm_sq) * x + \
                    (1 - c * x_norm_sq) * y
        denominator = 1 + 2 * c * inner + c ** 2 * x_norm_sq * y_norm_sq
        
        return numerator / torch.clamp(denominator, min=1e-7)
    
    @staticmethod
    def mobius_matvec(A: torch.Tensor, x: torch.Tensor, c: float = 1.0) -> torch.Tensor:
        """
        Möbius matrix-vector multiplication.
        """
        Ax = torch.matmul(x, A.transpose(-2, -1))
        Ax_norm = torch.norm(Ax, p=2, dim=-1, keepdim=True)
        x_norm = torch.norm(x, p=2, dim=-1, keepdim=True)
        
        # Scale to stay in ball
        scale = torch.atanh(torch.clamp(Ax_norm, max=1 - 1e-7)) / \
                torch.clamp(torch.atanh(torch.clamp(x_norm, max=1 - 1e-7)), min=1e-7)
        
        return Ax / torch.clamp(Ax_norm, min=1e-7) * scale
    
    @staticmethod
    def project(x: torch.Tensor, c: float = 1.0) -> torch.Tensor:
        """
        Project point to Poincaré ball (ensure ||x|| < 1/sqrt(c)).
        """
        max_norm = 1.0 / math.sqrt(c) - 1e-7
        x_norm = torch.norm(x, p=2, dim=-1, keepdim=True)
        return x / torch.clamp(x_norm, min=1e-7) * torch.clamp(x_norm, max=max_norm)


class HyperbolicGCNLayer(MessagePassing):
    """
    Graph Convolutional Layer in Hyperbolic Space (Poincaré Ball).
    
    Implements H-GCN from "Hyperbolic Graph Convolutional Neural Networks" (ICLR 2020).
    """
    
    def __init__(
        self,
        in_features: int,
        out_features: int,
        curvature: float = 1.0,
        dropout: float = 0.1,
        bias: bool = True
    ):
        super().__init__(aggr='mean')
        self.in_features = in_features
        self.out_features = out_features
        self.curvature = curvature
        self.dropout = dropout
        
        # Linear transformation in tangent space
        self.linear = nn.Linear(in_features, out_features, bias=bias)
        
        # Attention mechanism for neighbor weighting
        self.attention = nn.Sequential(
            nn.Linear(in_features * 2, 1),
            nn.Sigmoid()
        )
        
        self.dropout_layer = nn.Dropout(dropout)
    
    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        edge_attr: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass through hyperbolic GCN layer.
        
        Args:
            x: Node features in Poincaré ball (N, in_features)
            edge_index: Graph connectivity (2, E)
            edge_attr: Optional edge features
        """
        # Project to tangent space at origin for linear transformation
        x_tangent = PoincareMath.logmap(
            torch.zeros_like(x[:, :1]), x, self.curvature
        ).squeeze(-1)
        
        # Apply linear transformation
        x_transformed = self.linear(x_tangent)
        x_transformed = self.dropout_layer(x_transformed)
        
        # Map back to Poincaré ball
        x_hyper = PoincareMath.expmap(
            torch.zeros_like(x[:, :1]), x_transformed, self.curvature
        )
        
        # Message passing with attention
        if edge_index.shape[1] > 0:
            x_agg = self.propagate(edge_index, x=x_hyper, edge_attr=edge_attr)
            
            # Möbius addition of self-loop and aggregated neighbors
            x_out = PoincareMath.mobius_add(x_hyper, x_agg, self.curvature)
        else:
            x_out = x_hyper
        
        # Ensure we stay in the ball
        x_out = PoincareMath.project(x_out, self.curvature)
        
        return x_out
    
    def message(
        self,
        x_i: torch.Tensor,
        x_j: torch.Tensor,
        edge_attr: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """Compute messages from neighbors."""
        # Compute attention weights
        if edge_attr is not None:
            concat = torch.cat([x_i, x_j, edge_attr], dim=-1)
        else:
            concat = torch.cat([x_i, x_j], dim=-1)
        
        attention_weights = self.attention(concat)
        
        return x_j * attention_weights


class HyperbolicQuranEmbedder(nn.Module):
    """
    Complete Hyperbolic Embedding model for Quranic concepts.
    
    Architecture:
    - Input: AraBERT embeddings or one-hot concept IDs
    - Layers: Multiple H-GCN layers
    - Output: Hyperbolic embeddings preserving theological hierarchy
    """
    
    def __init__(
        self,
        num_concepts: int,
        embedding_dim: int = 64,
        hidden_dim: int = 128,
        num_layers: int = 3,
        curvature: float = 1.0,
        dropout: float = 0.2
    ):
        super().__init__()
        self.num_concepts = num_concepts
        self.embedding_dim = embedding_dim
        self.curvature = curvature
        
        # Initial embedding layer
        self.concept_embeddings = nn.Embedding(num_concepts, embedding_dim)
        
        # Hyperbolic GCN layers
        self.hgcn_layers = nn.ModuleList()
        
        in_dim = embedding_dim
        for i in range(num_layers):
            out_dim = hidden_dim if i < num_layers - 1 else embedding_dim
            self.hgcn_layers.append(
                HyperbolicGCNLayer(in_dim, out_dim, curvature, dropout)
            )
            in_dim = out_dim
        
        # Hierarchy regularization
        self.hierarchy_loss_weight = 0.1
    
    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        edge_attr: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass through hyperbolic embedder.
        
        Args:
            x: Concept indices (N,) or features (N, embedding_dim)
            edge_index: Theological hierarchy graph (2, E)
            edge_attr: Optional edge attributes
        """
        # Get initial embeddings
        if x.dim() == 1:
            h = self.concept_embeddings(x)
        else:
            h = x
        
        # Project to Poincaré ball
        h = PoincareMath.project(h, self.curvature)
        
        # Pass through H-GCN layers
        for layer in self.hgcn_layers:
            h = layer(h, edge_index, edge_attr)
        
        return h
    
    def hierarchy_loss(
        self,
        embeddings: torch.Tensor,
        parent_indices: torch.Tensor,
        child_indices: torch.Tensor
    ) -> torch.Tensor:
        """
        Regularization loss to enforce hierarchical structure.
        
        Parents should be closer to origin (more general),
        children should be further (more specific).
        """
        parent_emb = embeddings[parent_indices]
        child_emb = embeddings[child_indices]
        
        # Parent norms should be smaller than child norms
        parent_norm = torch.norm(parent_emb, p=2, dim=-1)
        child_norm = torch.norm(child_emb, p=2, dim=-1)
        
        # Margin ranking: child_norm > parent_norm + margin
        margin = 0.1
        loss = F.relu(parent_norm - child_norm + margin).mean()
        
        return loss
    
    def reconstruct_hierarchy(
        self,
        embeddings: torch.Tensor,
        threshold: float = 0.5
    ) -> List[Tuple[int, int]]:
        """
        Reconstruct hierarchy from hyperbolic embeddings.
        
        Closer to origin = more general concept.
        """
        norms = torch.norm(embeddings, p=2, dim=-1)
        hierarchy_edges = []
        
        # Sort by norm (distance from origin)
        sorted_indices = torch.argsort(norms)
        
        # Each concept is child of concepts with smaller norm
        for i, idx in enumerate(sorted_indices):
            for j in range(i):
                parent_idx = sorted_indices[j]
                dist = PoincareMath.dist(
                    embeddings[parent_idx:parent_idx+1],
                    embeddings[idx:idx+1],
                    self.curvature
                )
                if dist.item() < threshold:
                    hierarchy_edges.append((parent_idx.item(), idx.item()))
        
        return hierarchy_edges


class TheologicalHierarchyDataset:
    """
    Dataset of theological concept hierarchies.
    
    Example hierarchy:
    Tawhid (Oneness of God)
    ├── Attributes
    │   ├── Mercy
    │   ├── Justice
    │   └── Knowledge
    ├── Laws
    │   ├── Prayer
    │   ├── Fasting
    │   └── Charity
    └── Stories
        ├── Prophets
        └── Past Nations
    """
    
    def __init__(self):
        self.concepts = {}
        self.hierarchy_edges = []  # (parent, child) pairs
        self.concept_data = {}
    
    def add_concept(
        self,
        concept_id: int,
        name: str,
        category: str,
        arabic: Optional[str] = None,
        quranic_refs: Optional[List[str]] = None
    ):
        """Add a theological concept."""
        self.concepts[concept_id] = {
            "name": name,
            "category": category,
            "arabic": arabic or "",
            "quranic_refs": quranic_refs or []
        }
    
    def add_hierarchy_edge(self, parent_id: int, child_id: int):
        """Add parent-child relationship."""
        self.hierarchy_edges.append((parent_id, child_id))
    
    def build_example_hierarchy(self) -> 'TheologicalHierarchyDataset':
        """Build example theological hierarchy."""
        # Top level
        self.add_concept(0, "Tawhid", "theology", "التوحيد", ["112:1"])
        self.add_concept(1, "Attributes", "theology", "الصفات", ["59:22-24"])
        self.add_concept(2, "Laws", "fiqh", "الأحكام", ["5:3"])
        self.add_concept(3, "Stories", "narrative", "القصص", ["12:3"])
        
        # Attributes subcategories
        self.add_concept(10, "Mercy", "attribute", "الرحمة", ["1:1"])
        self.add_concept(11, "Justice", "attribute", "العدل", ["4:40"])
        self.add_concept(12, "Knowledge", "attribute", "العلم", ["2:255"])
        self.add_concept(13, "Power", "attribute", "القدرة", ["2:20"])
        
        # Laws subcategories
        self.add_concept(20, "Prayer", "law", "الصلاة", ["2:43"])
        self.add_concept(21, "Fasting", "law", "الصوم", ["2:183"])
        self.add_concept(22, "Charity", "law", "الزكاة", ["2:43"])
        self.add_concept(23, "Pilgrimage", "law", "الحج", ["3:97"])
        
        # Stories subcategories
        self.add_concept(30, "Prophets", "narrative", "الأنبياء", ["21:105"])
        self.add_concept(31, "Past Nations", "narrative", "الأمم السابقة", ["11:100"])
        
        # Prophet subcategories
        self.add_concept(300, "Musa", "prophet", "موسى", ["20:9-98"])
        self.add_concept(301, "Isa", "prophet", "عيسى", ["19:16-34"])
        self.add_concept(302, "Ibrahim", "prophet", "إبراهيم", ["6:74-83"])
        
        # Build hierarchy edges
        edges = [
            (0, 1), (0, 2), (0, 3),  # Tawhid → Attributes, Laws, Stories
            (1, 10), (1, 11), (1, 12), (1, 13),  # Attributes → specific
            (2, 20), (2, 21), (2, 22), (2, 23),  # Laws → specific
            (3, 30), (3, 31),  # Stories → Prophets, Past Nations
            (30, 300), (30, 301), (30, 302)  # Prophets → specific
        ]
        
        for parent, child in edges:
            self.add_hierarchy_edge(parent, child)
        
        return self
    
    def to_pyg_data(self) -> Data:
        """Convert to PyTorch Geometric Data format."""
        num_nodes = len(self.concepts)
        
        # Create edge index (bidirectional for GCN)
        edges = self.hierarchy_edges.copy()
        for parent, child in self.hierarchy_edges:
            edges.append((child, parent))  # Add reverse edges
        
        edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous()
        
        # Create node features (category embeddings)
        categories = ["theology", "attribute", "fiqh", "law", "narrative", "prophet"]
        cat_to_idx = {c: i for i, c in enumerate(categories)}
        
        x = torch.zeros(num_nodes, len(categories))
        for concept_id, data in self.concepts.items():
            cat_idx = cat_to_idx.get(data["category"], 0)
            x[concept_id, cat_idx] = 1.0
        
        return Data(x=x, edge_index=edge_index)


# Example usage
if __name__ == "__main__":
    # Build theological hierarchy dataset
    dataset = TheologicalHierarchyDataset()
    dataset.build_example_hierarchy()
    
    print(f"Concepts: {len(dataset.concepts)}")
    print(f"Hierarchy edges: {len(dataset.hierarchy_edges)}")
    
    # Convert to PyG format
    data = dataset.to_pyg_data()
    print(f"Data shape: {data.x.shape}, Edges: {data.edge_index.shape}")
    
    # Create model
    model = HyperbolicQuranEmbedder(
        num_concepts=len(dataset.concepts),
        embedding_dim=32,
        hidden_dim=64,
        num_layers=3,
        curvature=1.0
    )
    
    # Forward pass
    x = torch.arange(len(dataset.concepts))
    embeddings = model(x, data.edge_index)
    
    print(f"\nEmbedding shape: {embeddings.shape}")
    print(f"Embedding norms (should increase down hierarchy):")
    
    norms = torch.norm(embeddings, p=2, dim=-1)
    for concept_id, data in dataset.concepts.items():
        print(f"  {data['name']:15s}: {norms[concept_id].item():.4f}")
    
    # Reconstruct hierarchy
    reconstructed = model.reconstruct_hierarchy(embeddings, threshold=1.0)
    print(f"\nReconstructed hierarchy edges: {len(reconstructed)}")
    
    # Compute hierarchy loss
    parent_indices = torch.tensor([p for p, c in dataset.hierarchy_edges])
    child_indices = torch.tensor([c for p, c in dataset.hierarchy_edges])
    h_loss = model.hierarchy_loss(embeddings, parent_indices, child_indices)
    print(f"Hierarchy loss: {h_loss.item():.4f}")
