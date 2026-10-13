"""Unified index for discovering modules across all domains.

Provides a central index for discovering and loading all modules
from quran, hadith, science, and traditions.
"""

from typing import Dict, List, Optional
import importlib.util
import os
from core.nomos.registry.module_registry import ModuleRegistry


class ModuleIndex:
    """Unified index for discovering modules across all domains."""

    def __init__(self):
        """Initialize module index with all sources."""
        self.registry = ModuleRegistry()
        self.modules = {}
        self.metadata = {}
        self._index_all_modules()

    def _index_all_modules(self):
        """Index all registered modules."""
        for module_path in self.registry.get_all_modules():
            try:
                domain = self._extract_domain(module_path)
                self.metadata[module_path] = {
                    'domain': domain,
                    'path': module_path,
                    'type': self._detect_type(module_path),
                    'indexed': True
                }
            except Exception as e:
                self.metadata[module_path] = {'error': str(e), 'indexed': False}

    def _extract_domain(self, module_path: str) -> str:
        """Extract domain from module path.

        Args:
            module_path: Module path (e.g., science/physics/quantum.py)

        Returns:
            Domain name extracted from the path
        """
        # Example: science/mathematics/linear_algebra.py → mathematics
        #          research/science/physics/quantum.py → physics
        #          research/science/fiqh/floer_ibadah/... → fiqh (Islamic field)
        parts = module_path.split('/')
        if len(parts) > 2 and parts[0] == 'research' and parts[1] == 'science':
            return parts[2]
        if len(parts) > 1:
            return parts[1]
        return 'unknown'

    def _detect_type(self, module_path: str) -> str:
        """Detect module type: algorithm, model, application, etc.

        Args:
            module_path: Module path to analyze

        Returns:
            Type classification of the module
        """
        if 'algorithm' in module_path:
            return 'algorithm'
        elif 'model' in module_path:
            return 'model'
        elif 'application' in module_path:
            return 'application'
        else:
            return 'module'

    def get_module(self, module_path: str):
        """Load and return module.

        Args:
            module_path: Path to the module to load

        Returns:
            Loaded module object

        Raises:
            ImportError: If module cannot be loaded
        """
        if module_path in self.modules:
            return self.modules[module_path]

        try:
            spec = importlib.util.spec_from_file_location(
                module_path.replace('/', '.').replace('.py', ''),
                module_path
            )
            if spec is None or spec.loader is None:
                raise ImportError(f"Could not create spec for {module_path}")

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.modules[module_path] = module
            return module
        except Exception as e:
            raise ImportError(f"Failed to load {module_path}: {e}")

    def search_by_domain(self, domain: str) -> List[str]:
        """Find all modules in a domain.

        Args:
            domain: Domain name to search for

        Returns:
            List of module paths in the domain
        """
        return [p for p, meta in self.metadata.items() if meta.get('domain') == domain]

    def search_by_type(self, module_type: str) -> List[str]:
        """Find all modules of a type.

        Args:
            module_type: Type to search for (e.g., 'algorithm', 'model')

        Returns:
            List of module paths of the given type
        """
        return [p for p, meta in self.metadata.items() if meta.get('type') == module_type]

    def get_statistics(self) -> Dict:
        """Get index statistics.

        Returns:
            Dictionary with index statistics including total modules,
            indexed count, domain count, and type count
        """
        return {
            'total_modules': len(self.metadata),
            'indexed': sum(1 for m in self.metadata.values() if m.get('indexed')),
            'domains': len(set(m.get('domain') for m in self.metadata.values() if m.get('domain') != 'unknown')),
            'types': len(set(m.get('type') for m in self.metadata.values() if m.get('type')))
        }
