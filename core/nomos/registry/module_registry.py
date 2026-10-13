"""Science Module Registry.

Comprehensive registry of all science modules across domains for Phase 2 extraction.
Supports discovery, loading, and management of modules.
"""

from typing import Dict, List, Optional, Any
import os
import importlib.util
from pathlib import Path


# ==================== Module Definitions ====================

SCIENCE_MODULES = {
    'algebraic_topology': {
        'modules': [
            'research/science/fiqh/algebraic_topology_salah/__init__.py',
            'research/science/fiqh/algebraic_topology_salah/algebraic_topology_salah.py',
        ],
        'tests': [],
        'description': 'Algebraic topology applied to Quranic structure'
    },
    'bayesian_networks': {
        'modules': [
            'research/science/fiqh/bayesian_fiqh_network/__init__.py',
            'research/science/fiqh/bayesian_fiqh_network/bayesian_fiqh_network.py',
        ],
        'tests': [],
        'description': 'Bayesian networks for jurisprudence inference'
    },
    'biology': {
        'modules': [
            'research/science/biology/information_geometry_evolution.py',
            'research/science/biology/optimal_transport_single_cell.py',
            'research/science/biology/stochastic_gene_expression.py',
        ],
        'tests': [],
        'description': 'Biological information processing'
    },
    'causal_inference': {
        'modules': [
            'research/science/quran/causal_abrogation_mechanics/__init__.py',
            'research/science/quran/causal_abrogation_mechanics/causal_abrogation_mechanics.py',
            'research/science/hadith/causal_inference_sunnah/__init__.py',
            'research/science/hadith/causal_inference_sunnah/causal_inference_sunnah.py',
        ],
        'tests': [],
        'description': 'Causal inference methods for Islamic tradition'
    },
    'cellular_automata': {
        'modules': [
            'research/science/quran/cellular_automata_tafsir/__init__.py',
            'research/science/quran/cellular_automata_tafsir/cellular_automata_tafsir.py',
        ],
        'tests': [],
        'description': 'Cellular automata models of Quranic interpretation'
    },
    'chemistry': {
        'modules': [
            'research/science/chemistry/information_geometry_molecules.py',
            'research/science/chemistry/stochastic_reaction_kinetics.py',
        ],
        'tests': [],
        'description': 'Chemical information processing'
    },
    'climate': {
        'modules': [
            'research/science/climate/nonequilibrium_climate.py',
            'research/science/climate/percolation_tipping_points.py',
        ],
        'tests': [],
        'description': 'Climate dynamics and phase transitions'
    },
    'cohomological_hermeneutics': {
        'modules': [
            'research/science/quran/cohomological_hermeneutics/__init__.py',
            'research/science/quran/cohomological_hermeneutics/cohomological_hermeneutics.py',
        ],
        'tests': [],
        'description': 'Cohomological methods in Quranic hermeneutics'
    },
    'conformal_field_theory': {
        'modules': [
            'research/science/quran/conformal_quran_theory/__init__.py',
            'research/science/quran/conformal_quran_theory/conformal_quran_theory.py',
        ],
        'tests': [],
        'description': 'Conformal field theory applied to Quranic text'
    },
    'crystallography': {
        'modules': [
            'research/science/hadith/crystallographic_hadith/__init__.py',
            'research/science/hadith/crystallographic_hadith/crystallographic_hadith.py',
        ],
        'tests': [],
        'description': 'Crystallographic structure of Hadith chains'
    },
    'cymatic_mechanics': {
        'modules': [
            'research/science/quran/cymatic_tajwid_mechanics/__init__.py',
            'research/science/quran/cymatic_tajwid_mechanics/cymatic_tajwid_mechanics.py',
        ],
        'tests': [],
        'description': 'Cymatics applied to Quranic recitation'
    },
    'entropy_theory': {
        'modules': [
            'research/science/quran/entropy_tafsir_compression/__init__.py',
            'research/science/quran/entropy_tafsir_compression/entropy_tafsir_compression.py',
        ],
        'tests': [],
        'description': 'Information entropy in Quranic interpretation'
    },
    'ergodic_theory': {
        'modules': [
            'research/science/quran/ergodic_recitation/__init__.py',
            'research/science/quran/ergodic_recitation/ergodic_recitation.py',
        ],
        'tests': [],
        'description': 'Ergodic theory of Quranic recitation'
    },
    'floer_homology': {
        'modules': [
            'research/science/fiqh/floer_ibadah/__init__.py',
            'research/science/fiqh/floer_ibadah/floer_ibadah.py',
        ],
        'tests': [],
        'description': 'Floer homology in Islamic worship'
    },
    'fractal_geometry': {
        'modules': [
            'research/science/quran/fractal_arabesque_dimension/__init__.py',
            'research/science/quran/fractal_arabesque_dimension/fractal_arabesque_dimension.py',
        ],
        'tests': [],
        'description': 'Fractal dimensions in Islamic art patterns'
    },
    'free_energy_principle': {
        'modules': [
            'research/science/quran/free_energy_revelation/__init__.py',
            'research/science/quran/free_energy_revelation/free_energy_revelation.py',
        ],
        'tests': [],
        'description': 'Free energy principle applied to revelation'
    },
    'frontier_neuro_symbolic': {
        'modules': [
            'research/science/ai/frontier_neuro_symbolic/__init__.py',
        ],
        'tests': [],
        'description': 'Neuro-symbolic integration for Quran'
    },
    'game_theory': {
        'modules': [
            'research/science/akhlaq/game_theory_shura/__init__.py',
            'research/science/akhlaq/game_theory_shura/game_theory_shura.py',
        ],
        'tests': [],
        'description': 'Game theory in Islamic consultation'
    },
    'geometric_langlands': {
        'modules': [
            'research/science/fiqh/geometric_langlands_fiqh/__init__.py',
            'research/science/fiqh/geometric_langlands_fiqh/geometric_langlands_fiqh.py',
        ],
        'tests': [],
        'description': 'Geometric Langlands program in Islamic jurisprudence'
    },
    'geometric_waqf': {
        'modules': [
            'research/science/quran/geometric_waqf/__init__.py',
            'research/science/quran/geometric_waqf/geometric_waqf.py',
        ],
        'tests': [],
        'description': 'Geometric methods in Islamic endowments'
    },
    'ijma_renormalization': {
        'modules': [
            'research/science/fiqh/ijma_renormalization_group/__init__.py',
            'research/science/fiqh/ijma_renormalization_group/ijma_renormalization_group.py',
        ],
        'tests': [],
        'description': 'Renormalization group theory in Islamic consensus'
    },
    'information_geometry': {
        'modules': [
            'research/science/aqidah/information_geometry_iman/__init__.py',
            'research/science/aqidah/information_geometry_iman/information_geometry_iman.py',
        ],
        'tests': [],
        'description': 'Information geometry of Islamic faith'
    },
    'knot_theory': {
        'modules': [
            'research/science/hadith/knot_theory_isnad/__init__.py',
            'research/science/hadith/knot_theory_isnad/knot_theory_isnad.py',
        ],
        'tests': [],
        'description': 'Knot theory applied to Hadith chains'
    },
    'maqasid_optimal_transport': {
        'modules': [
            'research/science/fiqh/maqasid_optimal_transport/__init__.py',
            'research/science/fiqh/maqasid_optimal_transport/maqasid_optimal_transport.py',
        ],
        'tests': [],
        'description': 'Optimal transport in Islamic objectives'
    },
    'medicine': {
        'modules': [
            'research/science/medicine/bayesian_diagnostic.py',
            'research/science/medicine/causal_inference_treatment.py',
        ],
        'tests': [],
        'description': 'Medical information processing'
    },
    'mirror_symmetry': {
        'modules': [
            'research/science/fiqh/mirror_symmetry_shariah/__init__.py',
            'research/science/fiqh/mirror_symmetry_shariah/mirror_symmetry_shariah.py',
        ],
        'tests': [],
        'description': 'Mirror symmetry in Islamic law'
    },
    'morphogenetic': {
        'modules': [
            'research/science/quran/morphogenetic_grammar/__init__.py',
            'research/science/quran/morphogenetic_grammar/morphogenetic_grammar.py',
        ],
        'tests': [],
        'description': 'Morphogenetic grammar of Islamic texts'
    },
    'neuroscience': {
        'modules': [
            'research/science/neuroscience/__init__.py',
            'research/science/neuroscience/active_inference_perception.py',
            'research/science/neuroscience/spectral_connectome.py',
            'research/science/neuroscience/tda_neural_activity.py',
        ],
        'tests': [],
        'description': 'Neuroscience and brain dynamics'
    },
    'nonequilibrium_dynamics': {
        'modules': [
            'research/science/akhlaq/nonequilibrium_dawah/__init__.py',
            'research/science/akhlaq/nonequilibrium_dawah/nonequilibrium_dawah.py',
        ],
        'tests': [],
        'description': 'Nonequilibrium dynamics in Islamic preaching'
    },
    'normative_topology': {
        'modules': [
            'research/science/akhlaq/normative_topology/__init__.py',
            'research/science/akhlaq/normative_topology/normative_topology.py',
        ],
        'tests': [],
        'description': 'Topological methods for normative analysis'
    },
    'operadic_fiqh': {
        'modules': [
            'research/science/fiqh/operadic_fiqh/__init__.py',
            'research/science/fiqh/operadic_fiqh/operadic_fiqh.py',
        ],
        'tests': [],
        'description': 'Operadic algebra in Islamic jurisprudence'
    },
    'padic_analysis': {
        'modules': [
            'research/science/quran/padic_quran/__init__.py',
            'research/science/quran/padic_quran/padic_quran.py',
        ],
        'tests': [],
        'description': 'P-adic analysis of Quranic structure'
    },
    'persistent_homology': {
        'modules': [
            'research/science/mind/persistent_homology_mystical/__init__.py',
            'research/science/mind/persistent_homology_mystical/persistent_homology_mystical.py',
        ],
        'tests': [],
        'description': 'Persistent homology in Islamic mysticism'
    },
    'phylosemantic': {
        'modules': [
            'research/science/quran/phylosemantic_linguistics/__init__.py',
            'research/science/quran/phylosemantic_linguistics/phylosemantic_linguistics.py',
        ],
        'tests': [],
        'description': 'Phylogenetic semantics of Islamic texts'
    },
    'physics': {
        'modules': [
            'research/science/physics/random_matrix_quantum_chaos.py',
            'research/science/physics/renormalization_group_critical.py',
            'research/science/physics/topological_phases_matter.py',
        ],
        'tests': [],
        'description': 'Advanced physics and quantum systems'
    },
    'quantum_isnad': {
        'modules': [
            'research/science/hadith/quantum_isnad_verification/__init__.py',
            'research/science/hadith/quantum_isnad_verification/quantum_isnad_verification.py',
        ],
        'tests': [],
        'description': 'Quantum methods for Hadith verification'
    },
    'quantum_field_theory': {
        'modules': [
            'research/science/fiqh/quantum_maqasid_field_theory/__init__.py',
            'research/science/fiqh/quantum_maqasid_field_theory/quantum_maqasid_field_theory.py',
        ],
        'tests': [],
        'description': 'Quantum field theory in Islamic objectives'
    },
    'quantum_walk': {
        'modules': [
            'research/science/quran/quantum_walk_tafsir/__init__.py',
            'research/science/quran/quantum_walk_tafsir/quantum_walk_tafsir.py',
        ],
        'tests': [],
        'description': 'Quantum walks in Quranic interpretation'
    },
    'random_matrix_theory': {
        'modules': [
            'research/science/hadith/random_matrix_hadith/__init__.py',
            'research/science/hadith/random_matrix_hadith/random_matrix_hadith.py',
        ],
        'tests': [],
        'description': 'Random matrix theory for Hadith analysis'
    },
    'rhetorical_thermodynamics': {
        'modules': [
            'research/science/quran/rhetorical_thermodynamics/__init__.py',
            'research/science/quran/rhetorical_thermodynamics/rhetorical_thermodynamics.py',
        ],
        'tests': [],
        'description': 'Thermodynamic principles in Islamic rhetoric'
    },
    'sacred_information': {
        'modules': [
            'research/science/aqidah/sacred_information_geometry/__init__.py',
            'research/science/aqidah/sacred_information_geometry/sacred_information_geometry.py',
        ],
        'tests': [],
        'description': 'Information geometry of sacred texts'
    },
    'scriptural_phase_transition': {
        'modules': [
            'research/science/quran/scriptural_phase_transition/__init__.py',
            'research/science/quran/scriptural_phase_transition/scriptural_phase_transition.py',
        ],
        'tests': [],
        'description': 'Phase transitions in scriptural analysis'
    },
    'spectral_graph': {
        'modules': [
            'research/science/quran/spectral_graph_quran/__init__.py',
            'research/science/quran/spectral_graph_quran/spectral_graph_quran.py',
        ],
        'tests': [],
        'description': 'Spectral graph theory on Quranic networks'
    },
    'spectral_tradition': {
        'modules': [
            'research/science/hadith/spectral_tradition_theory/__init__.py',
            'research/science/hadith/spectral_tradition_theory/spectral_tradition_theory.py',
        ],
        'tests': [],
        'description': 'Spectral methods for Islamic tradition'
    },
    'stochastic_jurisprudence': {
        'modules': [
            'research/science/fiqh/stochastic_jurisprudence/__init__.py',
            'research/science/fiqh/stochastic_jurisprudence/stochastic_jurisprudence.py',
        ],
        'tests': [],
        'description': 'Stochastic processes in Islamic law'
    },
    'stochastic_tawbah': {
        'modules': [
            'research/science/akhlaq/stochastic_tawbah/__init__.py',
            'research/science/akhlaq/stochastic_tawbah/stochastic_tawbah.py',
        ],
        'tests': [],
        'description': 'Stochastic models of repentance'
    },
    'study_quran_integration': {
        'modules': [
            'research/science/quran/study_quran_integration/__init__.py',
            'research/science/quran/study_quran_integration/integrator.py',
            'research/science/quran/study_quran_integration/parser.py',
        ],
        'tests': [],
        'description': 'Integration with Study Quran resources'
    },
    'sufic_renormalization': {
        'modules': [
            'research/science/mind/sufic_renormalization_group/__init__.py',
            'research/science/mind/sufic_renormalization_group/sufic_renormalization_group.py',
        ],
        'tests': [],
        'description': 'Renormalization in Sufi spiritual states'
    },
    'symplectic_geometry': {
        'modules': [
            'research/science/fiqh/symplectic_jurisprudence/__init__.py',
            'research/science/fiqh/symplectic_jurisprudence/symplectic_jurisprudence.py',
        ],
        'tests': [],
        'description': 'Symplectic geometry in Islamic jurisprudence'
    },
    'tajweed_wavelet': {
        'modules': [
            'research/science/quran/tajweed_wavelet_tomography/__init__.py',
            'research/science/quran/tajweed_wavelet_tomography/tajweed_wavelet_tomography.py',
        ],
        'tests': [],
        'description': 'Wavelet analysis of Quranic recitation'
    },
    'topological_consciousness': {
        'modules': [
            'research/science/mind/topological_consciousness/__init__.py',
            'research/science/mind/topological_consciousness/topological_consciousness.py',
        ],
        'tests': [],
        'description': 'Topological approaches to Islamic consciousness'
    },
    'toposophic_ontology': {
        'modules': [
            'research/science/aqidah/toposophic_ontology/__init__.py',
            'research/science/aqidah/toposophic_ontology/toposophic_ontology.py',
        ],
        'tests': [],
        'description': 'Transcendent ontology and topology'
    },
    'tropical_geometry': {
        'modules': [
            'research/science/fiqh/tropical_jurisprudence/__init__.py',
            'research/science/fiqh/tropical_jurisprudence/tropical_jurisprudence.py',
        ],
        'tests': [],
        'description': 'Tropical geometry in Islamic jurisprudence'
    },
    'turing_computation': {
        'modules': [
            'research/science/quran/turing_arabesque/__init__.py',
            'research/science/quran/turing_arabesque/turing_arabesque.py',
        ],
        'tests': [],
        'description': 'Turing computation in Islamic patterns'
    },
    'zakat_hydrodynamics': {
        'modules': [
            'research/science/fiqh/zakat_hydrodynamics/__init__.py',
            'research/science/fiqh/zakat_hydrodynamics/zakat_hydrodynamics.py',
        ],
        'tests': [],
        'description': 'Hydrodynamic flow of Islamic wealth distribution'
    },
}

# Test modules registry
TEST_MODULES = {
    'root_tests': [
        'research/science/fiqh/rizq_stochastic_distribution/test_rizq_stochastic_distribution.py',
        'research/science/akhlaq/tawakkul_trust_stochastic/test_tawakkul_trust_stochastic.py',
    ]
}


# ==================== Module Registry Class ====================

class ModuleRegistry:
    """Registry for science modules with discovery and loading capabilities."""

    def __init__(self, base_path: str = "."):
        """Initialize the module registry.

        Args:
            base_path: Base path for resolving module paths
        """
        self.base_path = base_path
        self.modules = SCIENCE_MODULES
        self.test_modules = TEST_MODULES
        self._loaded_modules = {}

    def get_modules(self, domain: str) -> List[str]:
        """Get all modules for a specific domain.

        Args:
            domain: Domain name (e.g., 'physics', 'biology')

        Returns:
            List of module paths in the domain
        """
        if domain not in self.modules:
            return []
        return self.modules[domain].get('modules', [])

    def get_all_modules(self) -> List[str]:
        """Get all registered modules across all domains.

        Returns:
            List of all module paths
        """
        all_modules = []
        for domain_info in self.modules.values():
            all_modules.extend(domain_info.get('modules', []))
        return all_modules

    def get_all_test_modules(self) -> List[str]:
        """Get all registered test modules.

        Returns:
            List of all test module paths
        """
        all_tests = []
        for test_list in self.test_modules.values():
            all_tests.extend(test_list)
        return all_tests

    def get_domains(self) -> List[str]:
        """Get all registered domains.

        Returns:
            List of domain names
        """
        return sorted(list(self.modules.keys()))

    def get_domain_info(self, domain: str) -> Dict[str, Any]:
        """Get detailed information about a domain.

        Args:
            domain: Domain name

        Returns:
            Dictionary with domain metadata
        """
        if domain not in self.modules:
            return {}
        return self.modules[domain]

    def register_module(self, domain: str, module_path: str,
                       test_path: Optional[str] = None):
        """Register a new module in the registry.

        Args:
            domain: Domain name
            module_path: Path to the module
            test_path: Optional path to test file
        """
        if domain not in self.modules:
            self.modules[domain] = {
                'modules': [],
                'tests': [],
                'description': f'{domain} modules'
            }

        if module_path not in self.modules[domain]['modules']:
            self.modules[domain]['modules'].append(module_path)

        if test_path and test_path not in self.modules[domain]['tests']:
            self.modules[domain]['tests'].append(test_path)

    def load_module(self, module_path: str) -> Optional[Any]:
        """Load a module by path.

        Args:
            module_path: Path to the module file

        Returns:
            Loaded module or None if loading fails
        """
        if module_path in self._loaded_modules:
            return self._loaded_modules[module_path]

        full_path = os.path.join(self.base_path, module_path)

        if not os.path.exists(full_path):
            return None

        try:
            spec = importlib.util.spec_from_file_location(
                module_path.replace('/', '.').replace('.py', ''),
                full_path
            )
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                self._loaded_modules[module_path] = module
                return module
        except Exception as e:
            print(f"Failed to load module {module_path}: {e}")

        return None

    def get_statistics(self) -> Dict[str, Any]:
        """Get registry statistics.

        Returns:
            Dictionary with various statistics
        """
        all_modules = self.get_all_modules()
        all_tests = self.get_all_test_modules()

        return {
            'total_domains': len(self.modules),
            'total_modules': len(all_modules),
            'total_test_modules': len(all_tests),
            'domains': self.get_domains(),
            'modules_per_domain': {
                domain: len(self.get_modules(domain))
                for domain in self.get_domains()
            }
        }

    def validate_registry(self) -> Dict[str, Any]:
        """Validate that all registered modules exist.

        Returns:
            Dictionary with validation results
        """
        missing = []
        found = 0

        for module_path in self.get_all_modules():
            full_path = os.path.join(self.base_path, module_path)
            if os.path.exists(full_path):
                found += 1
            else:
                missing.append(module_path)

        for test_path in self.get_all_test_modules():
            full_path = os.path.join(self.base_path, test_path)
            if os.path.exists(full_path):
                found += 1
            else:
                missing.append(test_path)

        return {
            'total_files': found + len(missing),
            'found': found,
            'missing': missing,
            'validation_passed': len(missing) == 0
        }


# ==================== Convenience Functions ====================

def get_registry(base_path: str = ".") -> ModuleRegistry:
    """Get a module registry instance.

    Args:
        base_path: Base path for module resolution

    Returns:
        ModuleRegistry instance
    """
    return ModuleRegistry(base_path)


def list_all_modules() -> List[str]:
    """List all registered modules.

    Returns:
        List of all module paths
    """
    registry = get_registry()
    return registry.get_all_modules()


def get_domain_modules(domain: str) -> List[str]:
    """Get modules for a specific domain.

    Args:
        domain: Domain name

    Returns:
        List of modules in the domain
    """
    registry = get_registry()
    return registry.get_modules(domain)


if __name__ == "__main__":
    registry = get_registry()
    stats = registry.get_statistics()

    print("=" * 60)
    print("SCIENCE MODULE REGISTRY STATISTICS")
    print("=" * 60)
    print(f"Total Domains: {stats['total_domains']}")
    print(f"Total Modules: {stats['total_modules']}")
    print(f"Total Test Modules: {stats['total_test_modules']}")
    print()
    print("Modules per Domain:")
    for domain, count in sorted(stats['modules_per_domain'].items()):
        print(f"  {domain}: {count}")
    print()

    # Validation
    validation = registry.validate_registry()
    print(f"Validation: {validation['validation_passed']}")
    print(f"Files Found: {validation['found']}/{validation['total_files']}")
    if validation['missing']:
        print(f"Missing Files: {len(validation['missing'])}")
        for missing in validation['missing'][:5]:
            print(f"  - {missing}")
        if len(validation['missing']) > 5:
            print(f"  ... and {len(validation['missing']) - 5} more")
