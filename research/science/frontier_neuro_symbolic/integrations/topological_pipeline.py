"""End-to-End Topological Pipeline for Quranic Analysis.

Integrates all topological/categorical framework components into a single
pipeline that flows data through:

  1. QuranicComplex (simplicial)   — builds verse graph
  2. PersistentHomology             — extracts topological invariants
  3. CohomologyComputer             — computes cohomological invariants
  4. SheafConvLayer                  — propagates features via sheaf restriction maps
  5. CategoricalLayer (Heyting)     — verifies via intuitionistic logic
  6. SheafSemantics                  — glues local interpretations into global sections

Usage::

    pipeline = TopologicalPipeline(embed_dim=64, device="cpu")
    result = pipeline.run(surah=2, start_ayah=255, end_ayah=257)
    print(result.betti_numbers)       # {0: 1, 1: 3}
    print(result.cohesion_score)      # 0.87
    print(result.sheaf_global_section)  # tensor(...)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn

# ── Local imports (relative within frontierqu) ────────────────────────
# Wrapped in try/except so the module degrades gracefully when run
# outside the full package environment.

_HAS_SIMPLICIAL = False
_HAS_PERSISTENCE = False
_HAS_COHOMOLOGY = False
_HAS_SHEAF = False
_HAS_CATEGORICAL = False

try:
    from frontierqu.core.simplicial import QuranicComplex
    _HAS_SIMPLICIAL = True
except ImportError:
    QuranicComplex = None  # type: ignore

try:
    from frontierqu.topology.persistent_homology import (
        PersistenceDiagram,
        PersistencePair,
        _vietoris_rips_persistence,
    )
    _HAS_PERSISTENCE = True
except ImportError:
    try:
        import sys, os
        _topo_dir = os.path.join(os.path.dirname(__file__), "..", "..", "src", "topology")
        sys.path.insert(0, os.path.normpath(_topo_dir))
        from persistent_homology import (
            PersistenceDiagram,
            PersistencePair,
            _vietoris_rips_persistence,
        )
        _HAS_PERSISTENCE = True
    except ImportError:
        PersistenceDiagram = None  # type: ignore

try:
    from frontierqu.reasoning.dag_naskh.cohomology import CohomologyComputer
    _HAS_COHOMOLOGY = True
except ImportError:
    try:
        import sys, os
        _coh_dir = os.path.join(os.path.dirname(__file__), "..", "dag_naskh")
        sys.path.insert(0, os.path.normpath(_coh_dir))
        from cohomology import CohomologyComputer
        _HAS_COHOMOLOGY = True
    except ImportError:
        CohomologyComputer = None  # type: ignore

try:
    from frontierqu.reasoning.sheaf_nn.sheaf_layer import SheafConvLayer
    _HAS_SHEAF = True
except ImportError:
    try:
        import sys, os
        _sheaf_dir = os.path.join(os.path.dirname(__file__), "..", "sheaf_nn")
        sys.path.insert(0, os.path.normpath(_sheaf_dir))
        from sheaf_layer import SheafConvLayer
        _HAS_SHEAF = True
    except ImportError:
        SheafConvLayer = None  # type: ignore

try:
    from frontierqu.reasoning.three_world.categorical_layer import (
        HeyingAlgebra,
        SheafSemantics,
    )
    _HAS_CATEGORICAL = True
except ImportError:
    try:
        import sys, os
        _cat_dir = os.path.join(os.path.dirname(__file__), "..", "three_world")
        sys.path.insert(0, os.path.normpath(_cat_dir))
        from categorical_layer import HeyingAlgebra, SheafSemantics
        _HAS_CATEGORICAL = True
    except ImportError:
        HeyingAlgebra = None  # type: ignore
        SheafSemantics = None  # type: ignore


# ── Result dataclass ──────────────────────────────────────────────────

@dataclass
class TopologicalResult:
    """Full result from the end-to-end topological pipeline."""

    # Stage 1: Simplicial complex
    num_vertices: int = 0
    num_edges: int = 0
    num_triangles: int = 0

    # Stage 2: Persistent homology
    betti_numbers: Dict[int, int] = field(default_factory=dict)
    persistence_pairs: List[Dict[str, float]] = field(default_factory=list)
    total_persistence: float = 0.0

    # Stage 3: Cohomology
    cohomology_dimensions: Dict[int, int] = field(default_factory=dict)
    cohesion_score: float = 0.0

    # Stage 4: Sheaf propagation
    sheaf_features: Optional[np.ndarray] = None
    sheaf_residual_norm: float = 0.0

    # Stage 5: Categorical verification
    heyting_truth_values: Dict[str, float] = field(default_factory=dict)
    intuitionistic_validity: float = 0.0

    # Stage 6: Global section
    sheaf_global_section: Optional[np.ndarray] = None
    gluing_error: float = 0.0

    # Meta
    stages_completed: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


# ── Pipeline ──────────────────────────────────────────────────────────

class TopologicalPipeline:
    """End-to-end pipeline integrating all topological/categorical modules.

    Parameters
    ----------
    embed_dim : int
        Embedding dimension for verse features (default 64).
    sheaf_hidden : int
        Hidden dimension for sheaf convolution (default 32).
    max_cohomology_degree : int
        Maximum cohomology degree to compute (default 3).
    device : str
        Torch device ("cpu" or "cuda").
    """

    def __init__(
        self,
        embed_dim: int = 64,
        sheaf_hidden: int = 32,
        max_cohomology_degree: int = 3,
        device: str = "cpu",
    ) -> None:
        self.embed_dim = embed_dim
        self.sheaf_hidden = sheaf_hidden
        self.max_cohomology_degree = max_cohomology_degree
        self.device = torch.device(device)

        # Lazily initialised per-run
        self._sheaf_layer: Optional[nn.Module] = None

    # ── Stage 1: Build simplicial complex ─────────────────────────────

    def _stage_simplicial(
        self,
        verse_keys: List[Tuple[int, int]],
    ) -> Tuple[np.ndarray, List[Tuple[int, int]], int, TopologicalResult]:
        """Build a sub-complex from the given verses.

        Returns distance matrix, edge list, triangle count, and partial result.
        """
        result = TopologicalResult()
        n = len(verse_keys)
        result.num_vertices = n

        # Build distance matrix from verse proximity
        dist = np.full((n, n), 2.0)
        np.fill_diagonal(dist, 0.0)
        edges: List[Tuple[int, int]] = []
        triangles = 0

        key_to_idx = {k: i for i, k in enumerate(verse_keys)}

        for i in range(n):
            for j in range(i + 1, n):
                v1, v2 = verse_keys[i], verse_keys[j]

                # Sequential proximity (same surah, within 5 verses)
                if v1[0] == v2[0] and abs(v1[1] - v2[1]) <= 5:
                    d = 0.5 + 0.1 * abs(v1[1] - v2[1])
                    dist[i, j] = d
                    dist[j, i] = d
                    edges.append((i, j))
                # Same surah, farther apart
                elif v1[0] == v2[0]:
                    d = 1.0 + 0.01 * abs(v1[1] - v2[1])
                    d = min(d, 1.8)
                    dist[i, j] = d
                    dist[j, i] = d
                    if d < 1.5:
                        edges.append((i, j))
                # Cross-surah proximity (adjacent surahs)
                elif abs(v1[0] - v2[0]) == 1:
                    dist[i, j] = 1.2
                    dist[j, i] = 1.2
                    edges.append((i, j))

        # Count triangles via edge adjacency
        adj = set()
        for e in edges:
            adj.add(frozenset(e))
        for i in range(n):
            for j in range(i + 1, n):
                if frozenset((i, j)) not in adj:
                    continue
                for k in range(j + 1, n):
                    if (
                        frozenset((i, k)) in adj
                        and frozenset((j, k)) in adj
                    ):
                        triangles += 1

        result.num_edges = len(edges)
        result.num_triangles = triangles
        result.stages_completed.append("simplicial_complex")

        return dist, edges, triangles, result

    # ── Stage 2: Persistent homology ──────────────────────────────────

    def _stage_persistence(
        self,
        dist: np.ndarray,
        edges: List[Tuple[int, int]],
        result: TopologicalResult,
    ) -> TopologicalResult:
        """Compute persistence diagram from distance matrix."""
        if not _HAS_PERSISTENCE:
            result.warnings.append("persistent_homology not available")
            return result

        diagram = _vietoris_rips_persistence(dist, edges)

        # Extract Betti numbers
        for dim in range(3):
            result.betti_numbers[dim] = diagram.betti(dim)

        # Persistence pairs
        total_pers = 0.0
        for pair in diagram.pairs:
            p = pair.persistence
            if p != float("inf"):
                total_pers += p
            result.persistence_pairs.append(
                {
                    "dimension": pair.dimension,
                    "birth": pair.birth,
                    "death": pair.death if pair.death != float("inf") else -1,
                    "persistence": p if p != float("inf") else -1,
                }
            )
        result.total_persistence = total_pers
        result.stages_completed.append("persistent_homology")
        return result

    # ── Stage 3: Cohomology ───────────────────────────────────────────

    def _stage_cohomology(
        self,
        features: torch.Tensor,
        result: TopologicalResult,
    ) -> TopologicalResult:
        """Compute cohomological invariants from verse features."""
        if not _HAS_COHOMOLOGY:
            result.warnings.append("cohomology not available")
            return result

        n = features.shape[0]
        dim = features.shape[1]
        computer = CohomologyComputer(
            dimension=dim,
            embedding_dim=dim,
            max_degree=min(self.max_cohomology_degree, n - 1),
        )

        # Compute cohomology groups
        cohom = computer.compute_cohomology_groups(features, threshold=0.5)
        for degree, basis in cohom.items():
            if isinstance(basis, np.ndarray):
                result.cohomology_dimensions[degree] = basis.shape[1] if basis.ndim > 1 else 1
            else:
                result.cohomology_dimensions[degree] = 0

        # Compute cohesion score
        result.cohesion_score = computer.compute_semantic_cohesion(
            features, threshold=0.5
        )
        result.stages_completed.append("cohomology")
        return result

    # ── Stage 4: Sheaf convolution ────────────────────────────────────

    def _stage_sheaf(
        self,
        features: torch.Tensor,
        edges: List[Tuple[int, int]],
        result: TopologicalResult,
    ) -> Tuple[torch.Tensor, TopologicalResult]:
        """Propagate features through sheaf convolution layer."""
        if not _HAS_SHEAF:
            result.warnings.append("sheaf_layer not available")
            return features, result

        n = features.shape[0]
        n_edges = len(edges)
        if n_edges == 0:
            result.warnings.append("no edges for sheaf propagation")
            return features, result

        # Build edge index tensor
        if edges:
            src = torch.tensor([e[0] for e in edges], dtype=torch.long)
            dst = torch.tensor([e[1] for e in edges], dtype=torch.long)
            edge_index = torch.stack([
                torch.cat([src, dst]),
                torch.cat([dst, src]),
            ])  # (2, 2*n_edges) undirected
        else:
            edge_index = torch.zeros(2, 0, dtype=torch.long)

        # Create sheaf layer
        in_ch = features.shape[1]
        out_ch = self.sheaf_hidden
        layer = SheafConvLayer(
            in_channels=in_ch,
            out_channels=out_ch,
            num_nodes=n,
            num_edges=n_edges * 2,  # undirected → double
        )
        layer.to(self.device)

        with torch.no_grad():
            out = layer(features.to(self.device), edge_index.to(self.device))

        result.sheaf_features = out.detach().cpu().numpy()
        result.sheaf_residual_norm = float(
            torch.norm(out - out.mean(dim=0, keepdim=True)).item()
        )
        result.stages_completed.append("sheaf_convolution")
        return out, result

    # ── Stage 5: Categorical verification ─────────────────────────────

    def _stage_categorical(
        self,
        features: torch.Tensor,
        result: TopologicalResult,
    ) -> TopologicalResult:
        """Verify consistency via Heyting algebra truth values."""
        if not _HAS_CATEGORICAL:
            result.warnings.append("categorical_layer not available")
            return result

        ha = HeyingAlgebra()
        feat_np = features.detach().cpu().numpy()

        # Compute pairwise consistency (conjunction of normalised similarities)
        norms = np.linalg.norm(feat_np, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-10)
        normalised = feat_np / norms

        n = normalised.shape[0]
        truth_vals: Dict[str, float] = {}

        # Self-consistency: each verse feature has positive norm
        self_consistent = np.mean(norms.flatten() > 0.1)
        truth_vals["self_consistency"] = ha.partial(float(self_consistent))

        # Pairwise coherence: mean cosine similarity
        if n > 1:
            sim_matrix = normalised @ normalised.T
            upper_tri = sim_matrix[np.triu_indices(n, k=1)]
            coherence = float(np.mean(upper_tri))
            truth_vals["pairwise_coherence"] = ha.partial((coherence + 1) / 2)
        else:
            truth_vals["pairwise_coherence"] = ha.true_value()

        # Conjunction of all truth values (overall validity)
        overall = ha.true_value()
        for v in truth_vals.values():
            overall = ha.conjunction(overall, v)
        truth_vals["overall"] = overall

        # Intuitionistic validity: check double negation gap
        dn_gap = abs(ha.double_negation(overall) - overall)
        truth_vals["double_negation_gap"] = dn_gap

        result.heyting_truth_values = truth_vals
        result.intuitionistic_validity = overall
        result.stages_completed.append("categorical_verification")
        return result

    # ── Stage 6: Global section assembly ──────────────────────────────

    def _stage_global_section(
        self,
        features: torch.Tensor,
        verse_keys: List[Tuple[int, int]],
        result: TopologicalResult,
    ) -> TopologicalResult:
        """Assemble global section from local sheaf sections."""
        if not _HAS_CATEGORICAL:
            result.warnings.append("sheaf_semantics not available")
            return result

        semantics = SheafSemantics()

        # Create topological space from verse keys
        space = {f"{s}:{a}" for s, a in verse_keys}
        sheaf = semantics.create_sheaf(space)

        # Assign local sections from features
        feat_np = features.detach().cpu().numpy()
        for i, key in enumerate(verse_keys):
            point = f"{key[0]}:{key[1]}"
            sheaf["sections"][frozenset([point])] = feat_np[i]

        # Glue local sections into global section
        # Global section = weighted average where weights come from
        # restriction map consistency
        n = len(verse_keys)
        if n == 0:
            result.gluing_error = 0.0
            return result

        # Compute restriction consistency weights
        norms = np.linalg.norm(feat_np, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-10)
        normalised = feat_np / norms

        # Weight = softmax of norms (more confident sections get more weight)
        weights = np.exp(norms.flatten() - norms.max())
        weights = weights / weights.sum()

        # Global section = weighted combination
        global_section = np.sum(feat_np * weights[:, np.newaxis], axis=0)
        result.sheaf_global_section = global_section

        # Gluing error: how well does the global section restrict to locals?
        errors = []
        for i in range(n):
            # Restriction of global to local: project global onto local direction
            local = feat_np[i]
            proj = np.dot(global_section, local) / (np.dot(local, local) + 1e-10) * local
            errors.append(float(np.linalg.norm(proj - local)))
        result.gluing_error = float(np.mean(errors))

        result.stages_completed.append("global_section_assembly")
        return result

    # ── Public API ────────────────────────────────────────────────────

    def run(
        self,
        surah: int = 2,
        start_ayah: int = 255,
        end_ayah: int = 257,
        features: Optional[torch.Tensor] = None,
        verse_keys: Optional[List[Tuple[int, int]]] = None,
    ) -> TopologicalResult:
        """Run the full end-to-end topological pipeline.

        Parameters
        ----------
        surah : int
            Surah number (default 2).
        start_ayah : int
            Starting ayah (default 255, Ayat al-Kursi).
        end_ayah : int
            Ending ayah (default 257).
        features : torch.Tensor, optional
            Pre-computed verse feature embeddings (n_verses, embed_dim).
            If None, random features are generated.
        verse_keys : list, optional
            Explicit list of (surah, ayah) tuples. Overrides surah/start/end.

        Returns
        -------
        TopologicalResult
            Complete results from all 6 stages.
        """
        # Build verse keys
        if verse_keys is None:
            verse_keys = [(surah, a) for a in range(start_ayah, end_ayah + 1)]
        n = len(verse_keys)

        # Generate features if not provided
        if features is None:
            rng = np.random.default_rng(seed=hash(tuple(verse_keys)) % (2**31))
            feat_np = rng.standard_normal((n, self.embed_dim)).astype(np.float32)
            features = torch.from_numpy(feat_np)

        # Stage 1: Simplicial complex
        dist, edges, tri_count, result = self._stage_simplicial(verse_keys)

        # Stage 2: Persistent homology
        result = self._stage_persistence(dist, edges, result)

        # Stage 3: Cohomology
        result = self._stage_cohomology(features, result)

        # Stage 4: Sheaf convolution
        sheaf_out, result = self._stage_sheaf(features, edges, result)

        # Stage 5: Categorical verification
        result = self._stage_categorical(sheaf_out, result)

        # Stage 6: Global section assembly
        result = self._stage_global_section(sheaf_out, verse_keys, result)

        return result

    def run_surah(self, surah: int) -> TopologicalResult:
        """Run the pipeline on an entire surah."""
        try:
            from frontierqu.data.quran_metadata import VERSE_COUNTS
            n_verses = VERSE_COUNTS.get(surah, 7)
        except ImportError:
            # Fallback to known verse counts for popular surahs
            counts = {1: 7, 2: 286, 3: 200, 36: 83, 55: 78, 112: 4, 114: 6}
            n_verses = counts.get(surah, 20)

        verse_keys = [(surah, a) for a in range(1, n_verses + 1)]
        return self.run(verse_keys=verse_keys)

    def run_theme(self, theme: str) -> TopologicalResult:
        """Run the pipeline on a thematic group of verses."""
        try:
            from frontierqu.data.cross_references import THEMATIC_GROUPS
            if theme not in THEMATIC_GROUPS:
                raise ValueError(f"Unknown theme: {theme}")
            verse_keys = THEMATIC_GROUPS[theme]
        except ImportError:
            raise ImportError("THEMATIC_GROUPS not available")

        return self.run(verse_keys=verse_keys)


# ── Convenience function ──────────────────────────────────────────────

def analyze_verses(
    verse_keys: List[Tuple[int, int]],
    embed_dim: int = 64,
) -> Dict[str, Any]:
    """Quick analysis of a set of verses through the full pipeline.

    Parameters
    ----------
    verse_keys : list of (surah, ayah) tuples
    embed_dim : int

    Returns
    -------
    dict with all topological/categorical results
    """
    pipeline = TopologicalPipeline(embed_dim=embed_dim)
    result = pipeline.run(verse_keys=verse_keys)

    return {
        "simplicial": {
            "vertices": result.num_vertices,
            "edges": result.num_edges,
            "triangles": result.num_triangles,
        },
        "persistent_homology": {
            "betti_numbers": result.betti_numbers,
            "total_persistence": result.total_persistence,
            "n_persistence_pairs": len(result.persistence_pairs),
        },
        "cohomology": {
            "dimensions": result.cohomology_dimensions,
            "cohesion_score": result.cohesion_score,
        },
        "sheaf": {
            "residual_norm": result.sheaf_residual_norm,
            "feature_shape": (
                list(result.sheaf_features.shape)
                if result.sheaf_features is not None
                else None
            ),
        },
        "categorical": {
            "truth_values": result.heyting_truth_values,
            "intuitionistic_validity": result.intuitionistic_validity,
        },
        "global_section": {
            "gluing_error": result.gluing_error,
            "section_norm": (
                float(np.linalg.norm(result.sheaf_global_section))
                if result.sheaf_global_section is not None
                else None
            ),
        },
        "stages_completed": result.stages_completed,
        "warnings": result.warnings,
    }


if __name__ == "__main__":
    # Demo: Analyze Ayat al-Kursi and surrounding verses
    print("=" * 70)
    print("TopologicalPipeline — End-to-End Demo")
    print("=" * 70)

    pipeline = TopologicalPipeline(embed_dim=64)

    # Test 1: Small verse range
    r1 = pipeline.run(surah=2, start_ayah=255, end_ayah=260)
    print(f"\nSurah 2:255-260")
    print(f"  Vertices: {r1.num_vertices}, Edges: {r1.num_edges}, Triangles: {r1.num_triangles}")
    print(f"  Betti numbers: {r1.betti_numbers}")
    print(f"  Total persistence: {r1.total_persistence:.4f}")
    print(f"  Cohesion score: {r1.cohesion_score:.4f}")
    print(f"  Sheaf residual: {r1.sheaf_residual_norm:.4f}")
    print(f"  Intuitionistic validity: {r1.intuitionistic_validity:.4f}")
    print(f"  Gluing error: {r1.gluing_error:.4f}")
    print(f"  Stages: {r1.stages_completed}")
    if r1.warnings:
        print(f"  Warnings: {r1.warnings}")

    # Test 2: Quick analysis API
    print(f"\nQuick analysis of Surah 112 (Al-Ikhlas):")
    keys = [(112, a) for a in range(1, 5)]
    analysis = analyze_verses(keys)
    for stage, data in analysis.items():
        if stage not in ("stages_completed", "warnings"):
            print(f"  {stage}: {data}")

    print(f"\nStages completed: {analysis['stages_completed']}")
    print("Done.")
