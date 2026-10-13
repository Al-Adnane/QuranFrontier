"""Tests for the QueryRouter class.

Tests routing functionality, domain handling, and module discovery.
"""

import pytest
from core.nomos.core.query_router import QueryRouter


class TestQueryRouter:
    """Test suite for QueryRouter class."""

    def setup_method(self):
        """Initialize router before each test."""
        self.router = QueryRouter()

    def test_router_initialization(self):
        """Test that router initializes correctly."""
        assert self.router is not None
        assert self.router.index is not None
        assert len(self.router.domain_handlers) > 0
        assert isinstance(self.router.domain_handlers, dict)

    def test_route_query_quranic(self):
        """Test routing a Quranic query."""
        result = self.router.route_query("What does the Quran say about knowledge?", "quranic_studies")
        assert result['domain'] == 'quranic_studies'
        assert result['status'] == 'routed'
        assert 'query' in result
        assert result['query'] == "What does the Quran say about knowledge?"
        assert 'modules' in result
        assert 'module_count' in result

    def test_route_query_science(self):
        """Test routing a science query."""
        result = self.router.route_query("What is physics?", "physics")
        assert result['status'] == 'routed'
        assert result['domain'] == 'science'
        assert 'modules' in result
        assert isinstance(result['modules'], list)

    def test_route_query_hadith(self):
        """Test routing a Hadith query."""
        result = self.router.route_query("What does the Hadith say about charity?", "hadith")
        assert result['domain'] == 'hadith'
        assert result['status'] == 'routed'
        assert 'query' in result
        assert 'module_count' in result

    def test_get_available_domains(self):
        """Test retrieving list of available domains."""
        domains = self.router.get_available_domains()
        assert isinstance(domains, list)
        assert len(domains) > 0
        assert 'quranic_studies' in domains
        assert 'hadith' in domains
        assert 'physics' in domains

    def test_get_routing_info(self):
        """Test retrieving routing configuration info."""
        info = self.router.get_routing_info()
        assert isinstance(info, dict)
        assert 'domains' in info
        assert 'handlers' in info
        assert 'modules_indexed' in info
        assert 'indexed_modules' in info
        assert 'domain_count' in info
        assert 'type_count' in info
        assert info['handlers'] == len(self.router.domain_handlers)

    def test_route_query_unknown_domain(self):
        """Test routing to unknown domain returns error."""
        result = self.router.route_query("Test query", "unknown_domain")
        assert 'error' in result
        assert 'Unknown domain' in result['error']

    def test_route_query_all_domains(self):
        """Test routing without specific domain tries all domains."""
        result = self.router.route_query("General query")
        assert isinstance(result, dict)
        assert len(result) > 0
        for domain_name, handler_result in result.items():
            assert isinstance(handler_result, dict)

    def test_domain_handlers_registered(self):
        """Test that all expected domain handlers are registered."""
        expected_domains = [
            'quranic_studies', 'hadith', 'mathematics', 'physics',
            'biology', 'chemistry', 'neuroscience', 'geology',
            'astronomy', 'genetics', 'quantum_physics', 'traditions'
        ]
        for domain in expected_domains:
            assert domain in self.router.domain_handlers
            assert callable(self.router.domain_handlers[domain])

    def test_handle_quranic_returns_dict(self):
        """Test _handle_quranic returns proper dict structure."""
        result = self.router._handle_quranic("Test Quranic query")
        assert isinstance(result, dict)
        assert result['domain'] == 'quranic_studies'
        assert result['status'] == 'routed'

    def test_handle_hadith_returns_dict(self):
        """Test _handle_hadith returns proper dict structure."""
        result = self.router._handle_hadith("Test Hadith query")
        assert isinstance(result, dict)
        assert result['domain'] == 'hadith'
        assert result['status'] == 'routed'

    def test_handle_science_returns_dict(self):
        """Test _handle_science returns proper dict structure."""
        result = self.router._handle_science("Test science query")
        assert isinstance(result, dict)
        assert result['domain'] == 'science'
        assert result['status'] == 'routed'
        # Science handler limits results to top 5
        assert len(result['modules']) <= 5

    def test_handle_traditions_returns_dict(self):
        """Test _handle_traditions returns proper dict structure."""
        result = self.router._handle_traditions("Test traditions query")
        assert isinstance(result, dict)
        assert result['domain'] == 'traditions'
        assert result['status'] == 'routed'

    def test_route_query_preserves_query_text(self):
        """Test that query text is preserved in results."""
        query_text = "Complex query about Islamic jurisprudence"
        result = self.router.route_query(query_text, "quranic_studies")
        assert result['query'] == query_text

    def test_routing_info_handlers_count(self):
        """Test that routing info correctly counts handlers."""
        info = self.router.get_routing_info()
        assert info['handlers'] == len(self.router.domain_handlers)

    def test_router_modules_indexed_non_negative(self):
        """Test that module counts are non-negative."""
        info = self.router.get_routing_info()
        assert info['modules_indexed'] >= 0
        assert info['indexed_modules'] >= 0
        assert info['domain_count'] >= 0
        assert info['type_count'] >= 0
