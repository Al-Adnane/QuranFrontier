"""
Science Module Registry

Tracks all science modules with metadata including tier,
validation status, and Islamic concept mappings.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
from datetime import datetime
import json
from pathlib import Path


@dataclass
class ModuleMetadata:
    """Metadata for a science module."""
    module_name: str
    tier: str  # "Tier 1", "Tier 2", "Tier 3"
    status: str  # "validated", "research_only", "speculative", "unproven"
    description: str
    islamic_concepts: List[str]  # Quran concepts this module relates to
    mathematical_foundation: str  # e.g., "Category Theory", "Quantum Mechanics"
    peer_reviewed: bool = False
    theological_review_date: Optional[str] = None
    ansari_approved: bool = False
    ansari_review_date: Optional[str] = None
    wave: int = 1  # Implementation wave (1, 2, 3, etc.)
    created_date: str = ""

    def __post_init__(self):
        if not self.created_date:
            self.created_date = datetime.now().isoformat()


class ModuleRegistry:
    """Registry for all science modules in the project."""

    # All science modules with metadata (58 total)
    MODULES = {
        # ── Tier 1: Real Mathematics, Novel Islamic Connection ──────────────
        "information_geometry_iman": ModuleMetadata(
            module_name="information_geometry_iman",
            tier="Tier 1",
            status="research_only",
            description="Information geometry applied to Islamic faith (iman)",
            islamic_concepts=["iman", "knowledge", "revelation"],
            mathematical_foundation="Information Geometry",
            wave=1,
        ),
        "qadar_causal_inference": ModuleMetadata(
            module_name="qadar_causal_inference",
            tier="Tier 1",
            status="research_only",
            description="Causal inference applied to Islamic predestination",
            islamic_concepts=["qadar", "causality", "divine will"],
            mathematical_foundation="Causal Inference",
            wave=1,
        ),
        "algebraic_topology_salah": ModuleMetadata(
            module_name="algebraic_topology_salah",
            tier="Tier 1",
            status="research_only",
            description="Algebraic topology applied to the structure of salah (prayer)",
            islamic_concepts=["salah", "prayer", "ritual"],
            mathematical_foundation="Algebraic Topology",
            wave=2,
        ),
        "bayesian_fiqh_network": ModuleMetadata(
            module_name="bayesian_fiqh_network",
            tier="Tier 1",
            status="research_only",
            description="Bayesian network models for Islamic jurisprudential reasoning",
            islamic_concepts=["fiqh", "ijtihad", "legal reasoning"],
            mathematical_foundation="Bayesian Networks",
            wave=2,
        ),
        "causal_abrogation_mechanics": ModuleMetadata(
            module_name="causal_abrogation_mechanics",
            tier="Tier 1",
            status="research_only",
            description="Causal inference framework for Quranic abrogation (naskh)",
            islamic_concepts=["naskh", "abrogation", "quran"],
            mathematical_foundation="Causal Inference",
            wave=2,
        ),
        "causal_inference_sunnah": ModuleMetadata(
            module_name="causal_inference_sunnah",
            tier="Tier 1",
            status="research_only",
            description="Causal inference applied to Sunnah transmission and authenticity",
            islamic_concepts=["sunnah", "hadith", "causality"],
            mathematical_foundation="Causal Inference",
            wave=2,
        ),
        "cellular_automata_tafsir": ModuleMetadata(
            module_name="cellular_automata_tafsir",
            tier="Tier 1",
            status="research_only",
            description="Cellular automata models for emergent patterns in Quranic exegesis",
            islamic_concepts=["tafsir", "quran", "interpretation"],
            mathematical_foundation="Cellular Automata",
            wave=2,
        ),
        "entropy_tafsir_compression": ModuleMetadata(
            module_name="entropy_tafsir_compression",
            tier="Tier 1",
            status="research_only",
            description="Information-theoretic entropy applied to compression of tafsir texts",
            islamic_concepts=["tafsir", "quran", "information"],
            mathematical_foundation="Information Theory",
            wave=2,
        ),
        "ergodic_recitation": ModuleMetadata(
            module_name="ergodic_recitation",
            tier="Tier 1",
            status="research_only",
            description="Ergodic theory applied to Quranic recitation patterns",
            islamic_concepts=["tilawah", "tajweed", "recitation"],
            mathematical_foundation="Ergodic Theory",
            wave=2,
        ),
        "fractal_arabesque_dimension": ModuleMetadata(
            module_name="fractal_arabesque_dimension",
            tier="Tier 1",
            status="research_only",
            description="Fractal dimension analysis of Islamic arabesque geometric art",
            islamic_concepts=["arabesque", "art", "geometry"],
            mathematical_foundation="Fractal Geometry",
            wave=2,
        ),
        "game_theory_shura": ModuleMetadata(
            module_name="game_theory_shura",
            tier="Tier 1",
            status="research_only",
            description="Game theory applied to Islamic consultative governance (shura)",
            islamic_concepts=["shura", "governance", "consultation"],
            mathematical_foundation="Game Theory",
            wave=2,
        ),
        "geometric_waqf": ModuleMetadata(
            module_name="geometric_waqf",
            tier="Tier 1",
            status="research_only",
            description="Geometric analysis of Islamic endowment (waqf) allocation structures",
            islamic_concepts=["waqf", "endowment", "charity"],
            mathematical_foundation="Differential Geometry",
            wave=2,
        ),
        "nonequilibrium_dawah": ModuleMetadata(
            module_name="nonequilibrium_dawah",
            tier="Tier 1",
            status="research_only",
            description="Non-equilibrium statistical mechanics of Islamic outreach (dawah) dynamics",
            islamic_concepts=["dawah", "propagation", "community"],
            mathematical_foundation="Non-equilibrium Statistical Mechanics",
            wave=2,
        ),
        "quantum_walk_tafsir": ModuleMetadata(
            module_name="quantum_walk_tafsir",
            tier="Tier 1",
            status="research_only",
            description="Quantum walk algorithms for traversing conceptual graphs in tafsir",
            islamic_concepts=["tafsir", "quran", "interpretation"],
            mathematical_foundation="Quantum Walks",
            wave=2,
        ),
        "random_matrix_hadith": ModuleMetadata(
            module_name="random_matrix_hadith",
            tier="Tier 1",
            status="research_only",
            description="Random matrix theory applied to statistical patterns in hadith corpora",
            islamic_concepts=["hadith", "isnad", "statistics"],
            mathematical_foundation="Random Matrix Theory",
            wave=2,
        ),
        "spectral_graph_quran": ModuleMetadata(
            module_name="spectral_graph_quran",
            tier="Tier 1",
            status="research_only",
            description="Spectral graph theory for analysis of Quranic concept networks",
            islamic_concepts=["quran", "concepts", "network"],
            mathematical_foundation="Spectral Graph Theory",
            wave=2,
        ),
        "stochastic_tawbah": ModuleMetadata(
            module_name="stochastic_tawbah",
            tier="Tier 1",
            status="research_only",
            description="Stochastic process models for repentance (tawbah) dynamics",
            islamic_concepts=["tawbah", "repentance", "spirituality"],
            mathematical_foundation="Stochastic Processes",
            wave=2,
        ),

        # ── Tier 2: Novel Conjectures ────────────────────────────────────────
        "geometric_langlands_fiqh": ModuleMetadata(
            module_name="geometric_langlands_fiqh",
            tier="Tier 2",
            status="speculative",
            description="Geometric Langlands program applied to Islamic jurisprudence",
            islamic_concepts=["fiqh", "ijtihad", "legal sources"],
            mathematical_foundation="Geometric Langlands",
            peer_reviewed=False,
            wave=1,
        ),
        "quantum_isnad_verification": ModuleMetadata(
            module_name="quantum_isnad_verification",
            tier="Tier 3",
            status="speculative",
            description="Quantum channel theory applied to hadith authentication",
            islamic_concepts=["isnad", "hadith", "authentication"],
            mathematical_foundation="Quantum Information Theory",
            peer_reviewed=False,
            wave=1,
        ),
        "cohomological_hermeneutics": ModuleMetadata(
            module_name="cohomological_hermeneutics",
            tier="Tier 2",
            status="speculative",
            description="Cohomological methods applied to Quranic hermeneutics",
            islamic_concepts=["tafsir", "hermeneutics", "quran"],
            mathematical_foundation="Cohomology Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "conformal_quran_theory": ModuleMetadata(
            module_name="conformal_quran_theory",
            tier="Tier 2",
            status="speculative",
            description="Conformal field theory analogies applied to Quranic structure",
            islamic_concepts=["quran", "structure", "revelation"],
            mathematical_foundation="Conformal Field Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "crystallographic_hadith": ModuleMetadata(
            module_name="crystallographic_hadith",
            tier="Tier 2",
            status="speculative",
            description="Crystallographic symmetry analysis of hadith chain patterns",
            islamic_concepts=["hadith", "isnad", "patterns"],
            mathematical_foundation="Crystallography / Group Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "cymatic_tajwid_mechanics": ModuleMetadata(
            module_name="cymatic_tajwid_mechanics",
            tier="Tier 2",
            status="speculative",
            description="Cymatics and acoustic mechanics applied to tajweed recitation rules",
            islamic_concepts=["tajweed", "recitation", "acoustics"],
            mathematical_foundation="Acoustics / Wave Mechanics",
            peer_reviewed=False,
            wave=2,
        ),
        "floer_ibadah": ModuleMetadata(
            module_name="floer_ibadah",
            tier="Tier 2",
            status="speculative",
            description="Floer homology applied to the topology of worship (ibadah) spaces",
            islamic_concepts=["ibadah", "worship", "topology"],
            mathematical_foundation="Floer Homology",
            peer_reviewed=False,
            wave=2,
        ),
        "free_energy_revelation": ModuleMetadata(
            module_name="free_energy_revelation",
            tier="Tier 2",
            status="speculative",
            description="Free energy principle (Friston) applied to revelation and prophecy",
            islamic_concepts=["wahi", "revelation", "prophecy"],
            mathematical_foundation="Free Energy Principle",
            peer_reviewed=False,
            wave=2,
        ),
        "ijma_renormalization_group": ModuleMetadata(
            module_name="ijma_renormalization_group",
            tier="Tier 2",
            status="speculative",
            description="Renormalization group flow as model for scholarly consensus (ijma)",
            islamic_concepts=["ijma", "consensus", "scholarship"],
            mathematical_foundation="Renormalization Group",
            peer_reviewed=False,
            wave=2,
        ),
        "knot_theory_isnad": ModuleMetadata(
            module_name="knot_theory_isnad",
            tier="Tier 2",
            status="speculative",
            description="Knot theory applied to the entanglement structure of isnad chains",
            islamic_concepts=["isnad", "hadith", "chain"],
            mathematical_foundation="Knot Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "maqasid_optimal_transport": ModuleMetadata(
            module_name="maqasid_optimal_transport",
            tier="Tier 2",
            status="speculative",
            description="Optimal transport theory applied to maqasid al-shariah objectives",
            islamic_concepts=["maqasid", "shariah", "objectives"],
            mathematical_foundation="Optimal Transport Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "morphogenetic_grammar": ModuleMetadata(
            module_name="morphogenetic_grammar",
            tier="Tier 2",
            status="speculative",
            description="Morphogenetic field theory applied to Arabic grammatical development",
            islamic_concepts=["arabic", "grammar", "language"],
            mathematical_foundation="Morphogenetic Fields",
            peer_reviewed=False,
            wave=2,
        ),
        "normative_topology": ModuleMetadata(
            module_name="normative_topology",
            tier="Tier 2",
            status="speculative",
            description="Topological methods applied to normative Islamic ethics",
            islamic_concepts=["ethics", "normative", "fiqh"],
            mathematical_foundation="Topology",
            peer_reviewed=False,
            wave=2,
        ),
        "operadic_fiqh": ModuleMetadata(
            module_name="operadic_fiqh",
            tier="Tier 2",
            status="speculative",
            description="Operad theory applied to compositional structure of fiqh reasoning",
            islamic_concepts=["fiqh", "legal reasoning", "composition"],
            mathematical_foundation="Operad Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "padic_quran": ModuleMetadata(
            module_name="padic_quran",
            tier="Tier 2",
            status="speculative",
            description="p-adic number theory applied to Quranic numerical patterns",
            islamic_concepts=["quran", "numerology", "structure"],
            mathematical_foundation="p-adic Number Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "phylosemantic_linguistics": ModuleMetadata(
            module_name="phylosemantic_linguistics",
            tier="Tier 2",
            status="speculative",
            description="Phylogenetic methods applied to semantic evolution in Quranic Arabic",
            islamic_concepts=["arabic", "semantics", "linguistics"],
            mathematical_foundation="Phylogenetics",
            peer_reviewed=False,
            wave=2,
        ),
        "quantum_maqasid_field_theory": ModuleMetadata(
            module_name="quantum_maqasid_field_theory",
            tier="Tier 2",
            status="speculative",
            description="Quantum field theory framework for maqasid al-shariah",
            islamic_concepts=["maqasid", "shariah", "objectives"],
            mathematical_foundation="Quantum Field Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "rhetorical_thermodynamics": ModuleMetadata(
            module_name="rhetorical_thermodynamics",
            tier="Tier 2",
            status="speculative",
            description="Thermodynamic analogies applied to Quranic rhetorical structures",
            islamic_concepts=["balaghah", "rhetoric", "quran"],
            mathematical_foundation="Thermodynamics",
            peer_reviewed=False,
            wave=2,
        ),
        "sacred_information_geometry": ModuleMetadata(
            module_name="sacred_information_geometry",
            tier="Tier 2",
            status="speculative",
            description="Information geometry of sacred texts and divine knowledge",
            islamic_concepts=["knowledge", "revelation", "quran"],
            mathematical_foundation="Information Geometry",
            peer_reviewed=False,
            wave=2,
        ),
        "scriptural_phase_transition": ModuleMetadata(
            module_name="scriptural_phase_transition",
            tier="Tier 2",
            status="speculative",
            description="Phase transition theory applied to Quranic revelation periods",
            islamic_concepts=["revelation", "quran", "meccan", "medinan"],
            mathematical_foundation="Statistical Physics / Phase Transitions",
            peer_reviewed=False,
            wave=2,
        ),
        "spectral_tradition_theory": ModuleMetadata(
            module_name="spectral_tradition_theory",
            tier="Tier 2",
            status="speculative",
            description="Spectral analysis of Islamic scholarly tradition networks",
            islamic_concepts=["hadith", "isnad", "tradition"],
            mathematical_foundation="Spectral Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "stochastic_jurisprudence": ModuleMetadata(
            module_name="stochastic_jurisprudence",
            tier="Tier 2",
            status="speculative",
            description="Stochastic models for probabilistic Islamic jurisprudential rulings",
            islamic_concepts=["fiqh", "probability", "legal ruling"],
            mathematical_foundation="Stochastic Processes",
            peer_reviewed=False,
            wave=2,
        ),
        "sufic_renormalization_group": ModuleMetadata(
            module_name="sufic_renormalization_group",
            tier="Tier 2",
            status="speculative",
            description="Renormalization group applied to Sufi spiritual stations and states",
            islamic_concepts=["tasawwuf", "maqamat", "ahwal"],
            mathematical_foundation="Renormalization Group",
            peer_reviewed=False,
            wave=2,
        ),
        "symplectic_jurisprudence": ModuleMetadata(
            module_name="symplectic_jurisprudence",
            tier="Tier 2",
            status="speculative",
            description="Symplectic geometry applied to the phase space of jurisprudential decisions",
            islamic_concepts=["fiqh", "legal reasoning", "geometry"],
            mathematical_foundation="Symplectic Geometry",
            peer_reviewed=False,
            wave=2,
        ),
        "tajweed_wavelet_tomography": ModuleMetadata(
            module_name="tajweed_wavelet_tomography",
            tier="Tier 2",
            status="speculative",
            description="Wavelet tomography applied to acoustic analysis of tajweed recitation",
            islamic_concepts=["tajweed", "recitation", "acoustics"],
            mathematical_foundation="Wavelet Analysis",
            peer_reviewed=False,
            wave=2,
        ),
        "tropical_jurisprudence": ModuleMetadata(
            module_name="tropical_jurisprudence",
            tier="Tier 2",
            status="speculative",
            description="Tropical geometry applied to optimization problems in Islamic law",
            islamic_concepts=["fiqh", "legal reasoning", "optimization"],
            mathematical_foundation="Tropical Geometry",
            peer_reviewed=False,
            wave=2,
        ),
        "turing_arabesque": ModuleMetadata(
            module_name="turing_arabesque",
            tier="Tier 2",
            status="speculative",
            description="Turing pattern formation applied to generative rules of arabesque design",
            islamic_concepts=["arabesque", "art", "pattern"],
            mathematical_foundation="Turing Patterns / Reaction-Diffusion",
            peer_reviewed=False,
            wave=2,
        ),
        "zakat_hydrodynamics": ModuleMetadata(
            module_name="zakat_hydrodynamics",
            tier="Tier 2",
            status="speculative",
            description="Hydrodynamic flow models for zakat wealth distribution dynamics",
            islamic_concepts=["zakat", "charity", "wealth"],
            mathematical_foundation="Fluid Dynamics",
            peer_reviewed=False,
            wave=2,
        ),

        # ── Additional Tier 1/2 modules discovered in science/ ───────────────
        "rizq_stochastic_distribution": ModuleMetadata(
            module_name="rizq_stochastic_distribution",
            tier="Tier 2",
            status="speculative",
            description="Stochastic distribution theory applied to divinely apportioned sustenance (rizq)",
            islamic_concepts=["rizq", "tawakkul", "provision", "divine apportionment"],
            mathematical_foundation="Stochastic Processes",
            peer_reviewed=False,
            wave=2,
        ),
        "sabr_patience_temporal_discounting": ModuleMetadata(
            module_name="sabr_patience_temporal_discounting",
            tier="Tier 2",
            status="speculative",
            description="Temporal discounting models of Islamic patience and delayed gratification (sabr)",
            islamic_concepts=["sabr", "patience", "akhira", "temporal preference"],
            mathematical_foundation="Temporal Discounting / Behavioral Economics",
            peer_reviewed=False,
            wave=2,
        ),
        "tawhid_unity_field": ModuleMetadata(
            module_name="tawhid_unity_field",
            tier="Tier 2",
            status="speculative",
            description="Unified field theory analogies applied to the Islamic doctrine of divine oneness (tawhid)",
            islamic_concepts=["tawhid", "oneness", "aqeedah", "unity"],
            mathematical_foundation="Unified Field Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "qalb_heart_dynamical": ModuleMetadata(
            module_name="qalb_heart_dynamical",
            tier="Tier 2",
            status="speculative",
            description="Dynamical systems theory applied to the Islamic concept of the heart (qalb) and spiritual states",
            islamic_concepts=["qalb", "heart", "spiritual state", "purification"],
            mathematical_foundation="Dynamical Systems Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "qarin_companion_higher_gauge": ModuleMetadata(
            module_name="qarin_companion_higher_gauge",
            tier="Tier 2",
            status="speculative",
            description="Higher gauge theory as a model of the jinn companion (qarin) concept",
            islamic_concepts=["qarin", "jinn", "companion", "unseen"],
            mathematical_foundation="Higher Gauge Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "qasas_narrative_complexity": ModuleMetadata(
            module_name="qasas_narrative_complexity",
            tier="Tier 2",
            status="speculative",
            description="Computational complexity and narrative theory applied to Quranic stories (qasas)",
            islamic_concepts=["qasas", "narrative", "quran", "prophets"],
            mathematical_foundation="Computational Complexity / Narrative Theory",
            peer_reviewed=False,
            wave=2,
        ),
        "qibla_directional_alignment": ModuleMetadata(
            module_name="qibla_directional_alignment",
            tier="Tier 1",
            status="research_only",
            description="Differential geometry and geodesics applied to qibla direction computation",
            islamic_concepts=["qibla", "salah", "kaaba", "direction"],
            mathematical_foundation="Differential Geometry / Geodesy",
            wave=2,
        ),
        "frontier_neuro_symbolic": ModuleMetadata(
            module_name="frontier_neuro_symbolic",
            tier="Tier 2",
            status="speculative",
            description="Neuro-symbolic AI integration for Quranic reasoning and knowledge extraction",
            islamic_concepts=["quran", "tafsir", "knowledge", "ijtihad"],
            mathematical_foundation="Neuro-Symbolic AI",
            peer_reviewed=False,
            wave=2,
        ),
        "study_quran_integration": ModuleMetadata(
            module_name="study_quran_integration",
            tier="Tier 1",
            status="research_only",
            description="Integration layer for the Study Quran commentary dataset",
            islamic_concepts=["tafsir", "quran", "commentary", "scholarship"],
            mathematical_foundation="Knowledge Integration",
            wave=1,
        ),

        # ── Tier 3: Metaphorical Models ──────────────────────────────────────
        "mirror_symmetry_shariah": ModuleMetadata(
            module_name="mirror_symmetry_shariah",
            tier="Tier 3",
            status="research_only",
            description="Mirror symmetry as metaphor for Shariah-Haqiqah duality",
            islamic_concepts=["shariah", "haqiqah", "esoteric", "exoteric"],
            mathematical_foundation="Mirror Symmetry",
            wave=1,
        ),
        "persistent_homology_mystical": ModuleMetadata(
            module_name="persistent_homology_mystical",
            tier="Tier 3",
            status="unproven",
            description="Persistent homology applied to mystical/spiritual topological structures",
            islamic_concepts=["tasawwuf", "spirituality", "mysticism"],
            mathematical_foundation="Persistent Homology / TDA",
            peer_reviewed=False,
            wave=3,
        ),
        "topological_consciousness": ModuleMetadata(
            module_name="topological_consciousness",
            tier="Tier 3",
            status="unproven",
            description="Topological models of consciousness applied to Islamic metaphysics",
            islamic_concepts=["ruh", "consciousness", "soul"],
            mathematical_foundation="Topology",
            peer_reviewed=False,
            wave=3,
        ),
        "toposophic_ontology": ModuleMetadata(
            module_name="toposophic_ontology",
            tier="Tier 3",
            status="unproven",
            description="Topos-theoretic ontology for Islamic metaphysical categories",
            islamic_concepts=["ontology", "existence", "metaphysics"],
            mathematical_foundation="Topos Theory",
            peer_reviewed=False,
            wave=3,
        ),
    }

    @property
    def _registry(self) -> Dict[str, ModuleMetadata]:
        """Alias for registry attribute (backwards compatibility)."""
        return self.registry

    def __init__(self, registry_file: Optional[str] = None):
        self.registry: Dict[str, ModuleMetadata] = self.MODULES.copy()
        self.registry_file = registry_file
        if registry_file and Path(registry_file).exists():
            self._load_from_file()

    def add_module(self, metadata: ModuleMetadata) -> None:
        """Register a new module."""
        self.registry[metadata.module_name] = metadata

    def get_module(self, module_name: str) -> Optional[ModuleMetadata]:
        """Get metadata for a module."""
        return self.registry.get(module_name)

    def get_all_modules(self) -> Dict[str, ModuleMetadata]:
        """Get all registered modules."""
        return self.registry.copy()

    def get_modules_by_tier(self, tier: str) -> Dict[str, ModuleMetadata]:
        """Get modules by tier (Tier 1, Tier 2, Tier 3)."""
        return {
            name: meta
            for name, meta in self.registry.items()
            if meta.tier == tier
        }

    def get_modules_by_status(self, status: str) -> Dict[str, ModuleMetadata]:
        """Get modules by validation status."""
        return {
            name: meta
            for name, meta in self.registry.items()
            if meta.status == status
        }

    def get_modules_by_concept(self, concept: str) -> Dict[str, ModuleMetadata]:
        """Get modules related to an Islamic concept."""
        return {
            name: meta
            for name, meta in self.registry.items()
            if concept in meta.islamic_concepts
        }

    def mark_ansari_approved(
        self,
        module_name: str,
        approval_date: Optional[str] = None
    ) -> bool:
        """Mark a module as approved by Ansari validation."""
        if module_name not in self.registry:
            return False

        module = self.registry[module_name]
        module.ansari_approved = True
        module.ansari_review_date = approval_date or datetime.now().isoformat()
        return True

    def mark_peer_reviewed(
        self,
        module_name: str,
        review_date: Optional[str] = None
    ) -> bool:
        """Mark a module as peer-reviewed."""
        if module_name not in self.registry:
            return False

        module = self.registry[module_name]
        module.peer_reviewed = True
        module.theological_review_date = review_date or datetime.now().isoformat()
        return True

    def save_to_file(self, filepath: str) -> None:
        """Save registry to JSON file."""
        data = {
            'timestamp': datetime.now().isoformat(),
            'total_modules': len(self.registry),
            'modules': {
                name: asdict(meta)
                for name, meta in self.registry.items()
            }
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def _load_from_file(self) -> None:
        """Load registry from JSON file."""
        try:
            with open(self.registry_file, 'r') as f:
                data = json.load(f)
            for name, meta_dict in data.get('modules', {}).items():
                self.registry[name] = ModuleMetadata(**meta_dict)
        except Exception as e:
            print(f"Error loading registry: {e}")

    def get_statistics(self) -> Dict[str, any]:
        """Get statistics about the registry."""
        tiers = {}
        statuses = {}
        for module in self.registry.values():
            tiers[module.tier] = tiers.get(module.tier, 0) + 1
            statuses[module.status] = statuses.get(module.status, 0) + 1

        approved = sum(1 for m in self.registry.values() if m.ansari_approved)
        peer_reviewed = sum(1 for m in self.registry.values() if m.peer_reviewed)

        return {
            'total_modules': len(self.registry),
            'by_tier': tiers,
            'by_status': statuses,
            'ansari_approved': approved,
            'peer_reviewed': peer_reviewed,
        }
