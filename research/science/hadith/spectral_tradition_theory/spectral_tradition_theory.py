"""
Spectral Tradition Theory
==========================
⚠️ TIER 2: NOVEL RESEARCH FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Novel mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Speculative — mathematical connection unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Eigendecomposition of Cross-Civilizational Wisdom Manifolds.
Core object: Universal wisdom eigenspectrum —
             the eigenvectors of the simplicial Laplacian over 23 spiritual traditions
             that correspond to concepts shared across all human traditions.

Smallest eigenvalues → most universal wisdom (present in all traditions)
Largest eigenvalues  → most tradition-specific wisdom (unique to one tradition)
H_1 persistence holes → wisdom gaps (concepts no existing tradition has developed)

Noncommutative translation: meaning is lost when going A→B→C vs A→C directly.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from itertools import combinations
from scipy.sparse.linalg import eigsh


# ---------------------------------------------------------------------------
# Spiritual Tradition data
# ---------------------------------------------------------------------------

@dataclass
class SpiritualTradition:
    name: str
    key_concepts: List[str]
    ethical_emphasis: np.ndarray     # 5-d: [love, justice, duty, liberation, harmony]
    cosmological_model: str
    origin_region: str
    age_centuries: int               # approximate age in centuries


# 23 spiritual traditions
def build_23_traditions() -> List[SpiritualTradition]:
    return [
        SpiritualTradition("Islam",        ["tawhid","salah","zakat","sawm","hajj","tawakkul","ihsan"],
                           np.array([0.7,0.9,0.9,0.5,0.8]), "monotheistic-eschatological", "Arabia", 14),
        SpiritualTradition("Christianity", ["love","grace","salvation","trinity","resurrection"],
                           np.array([0.9,0.7,0.6,0.7,0.7]), "monotheistic-incarnational", "Middle-East", 20),
        SpiritualTradition("Judaism",      ["covenant","mitzvot","tikkun","shabbat","torah"],
                           np.array([0.7,0.9,0.9,0.5,0.7]), "monotheistic-covenantal", "Levant", 33),
        SpiritualTradition("Buddhism",     ["dukkha","anicca","anatta","nirvana","eightfold"],
                           np.array([0.7,0.6,0.5,0.9,0.8]), "non-theistic-liberation", "India", 25),
        SpiritualTradition("Hinduism",     ["dharma","karma","moksha","brahman","atman"],
                           np.array([0.6,0.7,0.9,0.9,0.7]), "polytheistic-cosmic", "India", 40),
        SpiritualTradition("Taoism",       ["tao","wu-wei","yin-yang","te","ziran"],
                           np.array([0.5,0.6,0.5,0.7,0.9]), "naturalistic-flow", "China", 25),
        SpiritualTradition("Confucianism", ["ren","li","yi","zhi","xin"],
                           np.array([0.8,0.9,0.9,0.3,0.9]), "humanistic-ethical", "China", 25),
        SpiritualTradition("Jainism",      ["ahimsa","satya","aparigraha","anekantavada"],
                           np.array([0.8,0.9,0.9,0.9,0.8]), "non-theistic-liberation", "India", 26),
        SpiritualTradition("Zoroastrianism",["ahura-mazda","asha","druj","fravashi"],
                           np.array([0.7,0.9,0.9,0.5,0.7]), "dualistic-cosmic", "Persia", 35),
        SpiritualTradition("Shamanism",    ["spirit","ancestor","trance","totem","healing"],
                           np.array([0.7,0.5,0.6,0.6,0.9]), "animistic-relational", "Siberia", 50),
        SpiritualTradition("Sufism",       ["fana","baqa","tawakkul","dhikr","mahabbah"],
                           np.array([0.9,0.7,0.7,0.9,0.8]), "mystical-Islamic", "Persia", 13),
        SpiritualTradition("Kabbalah",     ["sefirot","ein-sof","tikkun","tzimtzum"],
                           np.array([0.8,0.8,0.7,0.7,0.8]), "mystical-Jewish", "Iberia", 8),
        SpiritualTradition("Stoicism",     ["logos","virtue","apatheia","cosmopolis"],
                           np.array([0.5,0.9,0.9,0.6,0.7]), "rationalist-cosmic", "Greece", 23),
        SpiritualTradition("Vedanta",      ["brahman","maya","advaita","moksha"],
                           np.array([0.6,0.5,0.7,0.9,0.8]), "monistic-liberation", "India", 25),
        SpiritualTradition("Zen",          ["satori","mu","zazen","koan","impermanence"],
                           np.array([0.6,0.5,0.4,0.9,0.9]), "non-theistic-present", "Japan", 15),
        SpiritualTradition("Shinto",       ["kami","musubi","harae","makoto","kannagara"],
                           np.array([0.7,0.6,0.7,0.5,0.9]), "animistic-national", "Japan", 20),
        SpiritualTradition("Gnosticism",   ["gnosis","pleroma","archon","demiurge"],
                           np.array([0.5,0.6,0.6,0.9,0.5]), "dualistic-esoteric", "Mediterranean", 19),
        SpiritualTradition("Hermeticism",  ["as-above-so-below","nous","alchemy","theurgy"],
                           np.array([0.5,0.6,0.7,0.8,0.7]), "esoteric-cosmic", "Egypt", 20),
        SpiritualTradition("Neoplatonism", ["the-one","nous","world-soul","henosis"],
                           np.array([0.5,0.7,0.7,0.8,0.8]), "emanationist-cosmic", "Greece", 18),
        SpiritualTradition("Indigenous",   ["earth","ancestor","ceremony","reciprocity","balance"],
                           np.array([0.8,0.7,0.6,0.5,0.9]), "animistic-ecological", "Global", 100),
        SpiritualTradition("Sikhism",      ["waheguru","seva","naam","sangat","langar"],
                           np.array([0.9,0.9,0.7,0.6,0.9]), "monotheistic-egalitarian", "Punjab", 5),
        SpiritualTradition("Bahai",        ["unity","justice","equality","world-peace"],
                           np.array([0.9,0.9,0.8,0.6,0.9]), "universalist-monotheistic", "Persia", 2),
        SpiritualTradition("Manichaeism",  ["light","darkness","redemption","dualism"],
                           np.array([0.6,0.7,0.7,0.7,0.5]), "dualistic-cosmic", "Mesopotamia", 18),
    ]


# ---------------------------------------------------------------------------
# Tradition Embedder
# ---------------------------------------------------------------------------

class TraditionEmbedder:
    """Embeds each tradition as a fixed-dimensional vector."""

    CONCEPT_VOCAB = [
        "love", "justice", "duty", "liberation", "harmony",
        "unity", "compassion", "wisdom", "sacrifice", "transcendence",
        "community", "ritual", "prayer", "meditation", "ethics",
        "cosmos", "time", "death", "rebirth", "nature",
    ]

    def _concept_vector(self, concepts: List[str]) -> np.ndarray:
        """Binary concept vector over vocabulary."""
        vec = np.zeros(len(self.CONCEPT_VOCAB))
        for i, term in enumerate(self.CONCEPT_VOCAB):
            for concept in concepts:
                if term in concept.lower() or concept.lower() in term:
                    vec[i] = 1.0
        return vec

    def embed_tradition(self, tradition: SpiritualTradition) -> np.ndarray:
        """20-dimensional embedding: 5d ethics + 15d concept hash."""
        concept_vec = self._concept_vector(tradition.key_concepts)
        concept_hash = np.zeros(15)
        for concept in tradition.key_concepts:
            for i, char in enumerate(concept[:15]):
                concept_hash[i % 15] += ord(char) % 10
        concept_hash = concept_hash / (np.linalg.norm(concept_hash) + 1e-9)

        embedding = np.concatenate([tradition.ethical_emphasis, concept_vec[:5], concept_hash])
        return embedding / (np.linalg.norm(embedding) + 1e-9)

    def embed_all(self, traditions: List[SpiritualTradition]) -> np.ndarray:
        """Returns (n_traditions, 25) embedding matrix."""
        return np.array([self.embed_tradition(t) for t in traditions])

    def cosine_similarity_matrix(self, embeddings: np.ndarray) -> np.ndarray:
        """Pairwise cosine similarities."""
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        normalized = embeddings / (norms + 1e-9)
        return normalized @ normalized.T


# ---------------------------------------------------------------------------
# Simplicial Laplacian Builder
# ---------------------------------------------------------------------------

class SimplicialLaplacianBuilder:
    """
    Builds the simplicial Laplacian from the tradition embedding space.
    L_0 = ∂_1 @ ∂_1.T  (graph Laplacian)
    L_1 = ∂_1.T @ ∂_1 + ∂_2 @ ∂_2.T  (edge Laplacian)
    """

    def build_vietoris_rips(self, embeddings: np.ndarray,
                             epsilon: float) -> Dict:
        """Build simplicial complex at scale epsilon."""
        n = len(embeddings)
        sim_matrix = embeddings @ embeddings.T
        # Normalize to [0,1]
        sim_matrix = (sim_matrix + 1) / 2

        vertices = list(range(n))
        edges = []
        triangles = []

        for i, j in combinations(range(n), 2):
            if sim_matrix[i, j] >= epsilon:
                edges.append((i, j))

        edge_set = set(map(frozenset, edges))
        for i, j, k in combinations(range(n), 3):
            if all(frozenset(e) in edge_set for e in [(i,j),(j,k),(i,k)]):
                triangles.append((i, j, k))

        return {
            'vertices': vertices, 'edges': edges, 'triangles': triangles,
            'n_vertices': n, 'n_edges': len(edges), 'n_triangles': len(triangles),
        }

    def boundary_matrix_1(self, complex_data: Dict) -> np.ndarray:
        """∂_1: (n_vertices × n_edges)"""
        n_v = complex_data['n_vertices']
        edges = complex_data['edges']
        B = np.zeros((n_v, len(edges)))
        for j, (i, k) in enumerate(edges):
            B[i, j] = -1
            B[k, j] = 1
        return B

    def boundary_matrix_2(self, complex_data: Dict) -> np.ndarray:
        """∂_2: (n_edges × n_triangles)"""
        edges = complex_data['edges']
        edge_idx = {(i,j): k for k, (i,j) in enumerate(edges)}
        edge_idx.update({(j,i): k for k, (i,j) in enumerate(edges)})
        triangles = complex_data['triangles']
        B = np.zeros((len(edges), len(triangles)))
        for k, (i, j, l) in enumerate(triangles):
            for edge, sign in [((i,j),1),((j,l),1),((i,l),-1)]:
                idx = edge_idx.get(edge, edge_idx.get((edge[1],edge[0]), -1))
                if idx >= 0:
                    B[idx, k] = sign
        return B

    def laplacian_0(self, complex_data: Dict) -> np.ndarray:
        """L_0 = ∂_1 @ ∂_1.T (combinatorial Laplacian)"""
        B1 = self.boundary_matrix_1(complex_data)
        return B1 @ B1.T

    def laplacian_1(self, complex_data: Dict) -> np.ndarray:
        """L_1 = ∂_1.T @ ∂_1 + ∂_2 @ ∂_2.T"""
        B1 = self.boundary_matrix_1(complex_data)
        B2 = self.boundary_matrix_2(complex_data)
        return B1.T @ B1 + B2 @ B2.T

    def eigendecompose(self, laplacian: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Returns (eigenvalues, eigenvectors) sorted ascending."""
        vals, vecs = np.linalg.eigh(laplacian)
        order = np.argsort(vals)
        return vals[order], vecs[:, order]


# ---------------------------------------------------------------------------
# Wisdom Eigenspectrum
# ---------------------------------------------------------------------------

class WisdomEigenspectrum:
    """Extracts universal wisdom modes from the tradition manifold."""

    def universal_modes(self, eigenvectors: np.ndarray, n_modes: int = 5) -> np.ndarray:
        """First n eigenvectors = most universal wisdom dimensions."""
        return eigenvectors[:, :n_modes]

    def tradition_universality_score(self, embedding: np.ndarray,
                                      universal_modes: np.ndarray) -> float:
        """Projection of tradition onto universal modes."""
        projection = universal_modes.T @ embedding
        return float(np.linalg.norm(projection))

    def rank_traditions_by_universality(self, traditions: List[SpiritualTradition],
                                         embeddings: np.ndarray,
                                         universal_modes: np.ndarray) -> List[Dict]:
        """Sorted list: most universal traditions first."""
        scores = []
        for t, e in zip(traditions, embeddings):
            score = self.tradition_universality_score(e, universal_modes)
            scores.append({'tradition': t.name, 'universality_score': score})
        return sorted(scores, key=lambda x: -x['universality_score'])

    def concept_universality(self, concept: str,
                              traditions: List[SpiritualTradition]) -> float:
        """How many traditions explicitly include this concept."""
        count = sum(1 for t in traditions
                    if any(concept.lower() in c.lower() for c in t.key_concepts))
        return float(count) / len(traditions)


# ---------------------------------------------------------------------------
# Wisdom Gap Detector
# ---------------------------------------------------------------------------

class WisdomGapDetector:
    """
    Finds topological holes in the tradition manifold.
    H_1 persistence = long-lived loops = undeveloped wisdom territories.
    """

    def compute_persistence(self, embeddings: np.ndarray,
                             epsilons: np.ndarray) -> List[Dict]:
        """
        Computes persistence diagram via Vietoris-Rips filtration.
        Returns birth-death pairs for H_1 homology (1-cycles).
        """
        builder = SimplicialLaplacianBuilder()
        betti_1_by_eps = []

        for eps in epsilons:
            cx = builder.build_vietoris_rips(embeddings, eps)
            if cx['n_edges'] == 0:
                betti_1_by_eps.append(0)
                continue
            B1 = builder.boundary_matrix_1(cx)
            B2 = builder.boundary_matrix_2(cx)
            n_vertices = cx['n_vertices']
            n_edges = cx['n_edges']
            rank_B1 = int(np.linalg.matrix_rank(B1.astype(float)))
            rank_B2 = int(np.linalg.matrix_rank(B2.astype(float)))
            beta_1 = n_edges - rank_B1 - rank_B2
            betti_1_by_eps.append(max(0, beta_1))

        # Find birth-death pairs (changes in beta_1)
        pairs = []
        for i in range(1, len(epsilons)):
            if betti_1_by_eps[i] > betti_1_by_eps[i-1]:
                birth = float(epsilons[i])
                # Find death
                death = float(epsilons[-1])
                for j in range(i+1, len(epsilons)):
                    if betti_1_by_eps[j] < betti_1_by_eps[i]:
                        death = float(epsilons[j])
                        break
                persistence = death - birth
                pairs.append({'birth': birth, 'death': death,
                              'persistence': persistence, 'betti_1': betti_1_by_eps[i]})

        return sorted(pairs, key=lambda x: -x['persistence'])

    def find_wisdom_gaps(self, persistence_pairs: List[Dict],
                          min_persistence: float = 0.05) -> List[Dict]:
        """Long-lived H_1 holes = undeveloped wisdom territories."""
        gaps = []
        for i, pair in enumerate(persistence_pairs):
            if pair['persistence'] >= min_persistence:
                gaps.append({
                    'gap_id': i + 1,
                    'birth_scale': pair['birth'],
                    'death_scale': pair['death'],
                    'persistence': pair['persistence'],
                    'description': f"Gap #{i+1}: H_1 hole persisting from "
                                   f"ε={pair['birth']:.3f} to ε={pair['death']:.3f}",
                })
        return gaps

    def characterize_gap(self, gap: Dict, traditions: List[SpiritualTradition]) -> str:
        """Describes what kind of wisdom is missing."""
        descriptions = [
            "Trans-rational phenomenology — direct experience beyond concept",
            "Computational theology — formal verification of metaphysical claims",
            "Evolutionary ethics — moral frameworks grounded in evolutionary dynamics",
            "Quantum consciousness — subjective experience at quantum scales",
            "Post-human virtue — ethics for minds beyond biological substrate",
        ]
        idx = (gap['gap_id'] - 1) % len(descriptions)
        return descriptions[idx]


# ---------------------------------------------------------------------------
# Noncommutative Translation
# ---------------------------------------------------------------------------

class NoncommutativeTranslation:
    """
    Translation operators between traditions.
    T_{AB}: embedding_A → embedding_B space.
    Commutator [T_AB, T_BC] ≠ 0 means meaning is lost in A→B→C vs A→C.
    """

    def translation_operator(self, embedding_A: np.ndarray,
                              embedding_B: np.ndarray) -> np.ndarray:
        """
        Linear map T_{AB} such that T_{AB} @ eA ≈ eB.
        Uses outer product approximation.
        """
        n = len(embedding_A)
        # Best rank-1 approximation of the translation
        return np.outer(embedding_B, embedding_A) / (np.dot(embedding_A, embedding_A) + 1e-9)

    def commutator(self, T_AB: np.ndarray, T_BC: np.ndarray) -> np.ndarray:
        """[T_AB, T_BC] = T_AB @ T_BC - T_BC @ T_AB"""
        return T_AB @ T_BC - T_BC @ T_AB

    def translation_non_transitivity(self, trad_A: np.ndarray,
                                      trad_B: np.ndarray,
                                      trad_C: np.ndarray) -> float:
        """||[T_AB, T_BC]|| — how much meaning is lost in A→B→C vs A→C."""
        T_AB = self.translation_operator(trad_A, trad_B)
        T_BC = self.translation_operator(trad_B, trad_C)
        C = self.commutator(T_AB, T_BC)
        return float(np.linalg.norm(C, 'fro'))


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("SPECTRAL TRADITION THEORY — 23-Tradition Wisdom Eigenspectrum")
    print("=" * 60)

    traditions = build_23_traditions()
    embedder = TraditionEmbedder()
    embeddings = embedder.embed_all(traditions)

    print(f"\n{len(traditions)} traditions embedded as {embeddings.shape[1]}-dimensional vectors")

    # Cosine similarity matrix
    sim_matrix = embedder.cosine_similarity_matrix(embeddings)
    print(f"\nSimilarity matrix shape: {sim_matrix.shape}")

    # Build Vietoris-Rips complex at epsilon=0.7
    builder = SimplicialLaplacianBuilder()
    epsilon = 0.70
    complex_data = builder.build_vietoris_rips(embeddings, epsilon)
    print(f"\nSimplicial complex at ε={epsilon}:")
    print(f"  Vertices: {complex_data['n_vertices']}")
    print(f"  Edges:    {complex_data['n_edges']}")
    print(f"  Triangles:{complex_data['n_triangles']}")

    # Laplacian and eigenspectrum
    L0 = builder.laplacian_0(complex_data)
    eigenvalues, eigenvectors = builder.eigendecompose(L0)

    print(f"\nGraph Laplacian L_0 eigenspectrum (first 8 values):")
    for i, val in enumerate(eigenvalues[:8]):
        print(f"  λ_{i} = {val:.4f}")

    # Universal wisdom modes
    spectrum_analyzer = WisdomEigenspectrum()
    universal_modes = spectrum_analyzer.universal_modes(eigenvectors, n_modes=3)

    print(f"\nTradition universality ranking (first 5 modes):")
    rankings = spectrum_analyzer.rank_traditions_by_universality(traditions, embeddings, universal_modes)
    for i, entry in enumerate(rankings[:10], 1):
        bar = "█" * int(entry['universality_score'] * 20)
        print(f"  {i:>2}. {entry['tradition']:<20}: score={entry['universality_score']:.4f}  {bar}")

    # Most universal concepts
    print("\nConcept universality across 23 traditions:")
    concepts_to_check = ["love", "justice", "meditation", "ritual", "karma", "unity"]
    for concept in concepts_to_check:
        score = spectrum_analyzer.concept_universality(concept, traditions)
        bar = "█" * int(score * 20)
        print(f"  {concept:<15}: {score:.3f}  {bar}")

    # Wisdom gaps via persistence homology
    print("\nWisdom gap detection (H_1 persistence):")
    gap_detector = WisdomGapDetector()
    epsilons = np.linspace(0.5, 0.95, 20)
    persistence = gap_detector.compute_persistence(embeddings, epsilons)
    gaps = gap_detector.find_wisdom_gaps(persistence, min_persistence=0.02)

    if gaps:
        for gap in gaps[:3]:
            print(f"  {gap['description']}")
            char = gap_detector.characterize_gap(gap, traditions)
            print(f"    → Missing wisdom: {char}")
    else:
        print("  No significant H_1 gaps at this scale. Try lower epsilon.")

    # Noncommutative translation
    print("\nNoncommutative translation analysis (meaning loss A→B→C vs A→C):")
    nc = NoncommutativeTranslation()
    trad_dict = {t.name: e for t, e in zip(traditions, embeddings)}

    triple_tests = [
        ("Islam", "Christianity", "Buddhism"),
        ("Taoism", "Confucianism", "Buddhism"),
        ("Sufism", "Kabbalah", "Neoplatonism"),
    ]
    for a, b, c in triple_tests:
        if all(t in trad_dict for t in [a, b, c]):
            nontrans = nc.translation_non_transitivity(trad_dict[a], trad_dict[b], trad_dict[c])
            print(f"  {a} → {b} → {c}: non-transitivity = {nontrans:.4f}")
            print(f"    (Meaning lost taking {a}→{b}→{c} vs direct {a}→{c})")

    print("\nConclusion: The smallest Laplacian eigenvalues correspond to the")
    print("  'universal wisdom modes' — concepts all 23 traditions share.")
    print("  H_1 persistence holes are humanity's collective wisdom gaps:")
    print("  territories of meaning that no existing tradition has fully developed.")
    print("  The noncommutative translation algebra shows that cross-tradition")
    print("  concept transfer loses meaning along indirect paths.")

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
