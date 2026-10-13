"""Query router for directing queries to appropriate domain modules.

Routes user queries to appropriate domain modules (quran, hadith, science, traditions)
based on query content and domain specification.
"""

from typing import Dict, List, Optional, Any
from core.nomos.core.module_index import ModuleIndex


class QueryRouter:
    """Route queries to appropriate domain modules."""

    def __init__(self):
        """Initialize router with module index."""
        self.index = ModuleIndex()
        self.domain_handlers = {}
        self._register_handlers()

    def _register_handlers(self):
        """Register domain-specific handlers."""
        self.domain_handlers = {
            'quranic_studies': self._handle_quranic,
            'hadith': self._handle_hadith,
            'mathematics': self._handle_science,
            'physics': self._handle_science,
            'biology': self._handle_science,
            'chemistry': self._handle_science,
            'neuroscience': self._handle_science,
            'geology': self._handle_science,
            'astronomy': self._handle_science,
            'genetics': self._handle_science,
            'quantum_physics': self._handle_science,
            'traditions': self._handle_traditions,
        }

    def route_query(self, query: str, domain: Optional[str] = None) -> Dict[str, Any]:
        """Route query to appropriate module(s).

        Args:
            query: User query string
            domain: Optional specific domain to search

        Returns:
            Dict with results from appropriate modules
        """
        if domain:
            handler = self.domain_handlers.get(domain)
            if handler:
                return handler(query)
            return {'error': f'Unknown domain: {domain}'}

        # Try all domains
        results = {}
        for domain_name, handler in self.domain_handlers.items():
            try:
                results[domain_name] = handler(query)
            except Exception as e:
                results[domain_name] = {'error': str(e)}

        return results

    def _handle_quranic(self, query: str) -> Dict:
        """Handle Quranic queries.

        Args:
            query: User query about Quranic content

        Returns:
            Dict with routing info and available modules
        """
        modules = self.index.search_by_domain('quranic_studies')
        return {
            'domain': 'quranic_studies',
            'query': query,
            'modules': modules,
            'module_count': len(modules),
            'status': 'routed'
        }

    def _handle_hadith(self, query: str) -> Dict:
        """Handle Hadith queries.

        Args:
            query: User query about Hadith content

        Returns:
            Dict with routing info
        """
        modules = self.index.search_by_domain('hadith')
        return {
            'domain': 'hadith',
            'query': query,
            'modules': modules,
            'module_count': len(modules),
            'status': 'routed'
        }

    def _handle_science(self, query: str) -> Dict:
        """Handle science queries.

        Args:
            query: User query about scientific topics

        Returns:
            Dict with routing info and top modules
        """
        modules = self.index.search_by_type('algorithm')
        return {
            'domain': 'science',
            'query': query,
            'modules': modules[:5],  # Top 5 results
            'module_count': len(modules),
            'status': 'routed'
        }

    def _handle_traditions(self, query: str) -> Dict:
        """Handle traditions queries.

        Args:
            query: User query about traditions

        Returns:
            Dict with routing info
        """
        modules = self.index.search_by_domain('traditions')
        return {
            'domain': 'traditions',
            'query': query,
            'modules': modules,
            'module_count': len(modules),
            'status': 'routed'
        }

    def get_available_domains(self) -> List[str]:
        """Get list of available domains.

        Returns:
            List of domain names that can be routed to
        """
        return list(self.domain_handlers.keys())

    def get_routing_info(self) -> Dict:
        """Get routing configuration info.

        Returns:
            Dict with routing configuration and statistics
        """
        stats = self.index.get_statistics()
        return {
            'domains': self.get_available_domains(),
            'handlers': len(self.domain_handlers),
            'modules_indexed': stats['total_modules'],
            'indexed_modules': stats['indexed'],
            'domain_count': stats['domains'],
            'type_count': stats['types']
        }
