"""
QuranFrontier Quran-Core Reasoning Module
==========================================

Complete implementation of the Ensemble Roadmap - 24 Research Projects

Tier 1: High Impact (Builds on Existing Work)
---------------------------------------------
1. temporal_graph - Temporal Revelation Graph (TTransE + Hawkes Process)
2. hyperbolic_embeddings - Hyperbolic Embeddings (Poincaré Ball H-GCN)
3. deontic_verification - Z3 Deontic Consistency Checker
4. isnad_gnn - Isnad Authenticity Predictor (GNN)
5. ijma_monitor - Ijma Consensus Monitor (Entropy Clustering)
6. ijaz_discriminator - I'jaz Score Function (Adversarial Discriminator)

Tier 2: Novel Research Contributions
------------------------------------
7. diachronic_roots - Diachronic Root Semantic Shift Model
8. waqf_transformer - Waqf-Syntax-Pragmatics Transformer
9. quranic_topos - Quranic Topos (Category Theory)
10. quantum_tafsir - Quantum Tafsir (Density Matrix)
11. tahrif_detection - Tahrif Detection Graph
12. hypergnn - Ring Composition HyperGNN
13. liquid_network - Liquid Revelation Network
14. noncommutative_geometry - Non-Commutative Semantic Curvature
15. phonosemantics - Phonosemantic Mapping
16. information_density - Information Density Analyzer (Kolmogorov)

Tier 3: Multimodal + Applications
---------------------------------
17. neural_theorem_prover - Neural Theorem Prover (Usul al-Fiqh)
18. multimodal.calligraphy_vit - Calligraphic ViT
19. multimodal.recitation_affect - Recitation Affect Embedding
20. multimodal.manuscript_paleography - Manuscript Paleography Pipeline
21. applications.geospatial_mapping - Geospatial Revelation Mapping
22. applications.fatwa_api - Fatwa-as-a-Service API
23. applications.tadabbur_rl - Personalized Tadabbur RL Agent
24. worldview_browser - Quranic Worldview Browser
"""

from .temporal_graph import TemporalRevelationGraph
from .hyperbolic_embeddings import HyperbolicQuranEmbedder
from .deontic_verification import DeonticConsistencyChecker
from .isnad_gnn import IsnadAuthenticityPredictor
from .ijma_monitor import IjmaConsensusMonitor
from .ijaz_discriminator import IjazDiscriminator
from .diachronic_roots import DiachronicRootSemanticShift
from .waqf_transformer import WaqfSyntaxPragmaticsTransformer
from .quranic_topos import QuranicTopos
from .quantum_tafsir import QuantumTafsirModel
from .tahrif_detection import TahrifDetectionGraph
from .hypergnn import QuranicHyperGNN
from .liquid_network import LiquidRevelationNetwork
from .noncommutative_geometry import NonCommutativeSemanticCurvature
from .phonosemantics import PhonosemanticMapper
from .information_density import InformationDensityAnalyzer
from .neural_theorem_prover import NeuralTheoremProver

__version__ = "2.0.0"
__all__ = [
    # Tier 1
    "TemporalRevelationGraph",
    "HyperbolicQuranEmbedder",
    "DeonticConsistencyChecker",
    "IsnadAuthenticityPredictor",
    "IjmaConsensusMonitor",
    "IjazDiscriminator",
    # Tier 2
    "DiachronicRootSemanticShift",
    "WaqfSyntaxPragmaticsTransformer",
    "QuranicTopos",
    "QuantumTafsirModel",
    "TahrifDetectionGraph",
    "QuranicHyperGNN",
    "LiquidRevelationNetwork",
    "NonCommutativeSemanticCurvature",
    "PhonosemanticMapper",
    "InformationDensityAnalyzer",
    # Tier 3
    "NeuralTheoremProver",
]
