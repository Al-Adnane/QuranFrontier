"""
Tests for Tasks 24-30: Knowledge Graph + APIs integration.

Covers:
  - KnowledgeGraphBuilder  (Task 25)
  - LayerIntegrator        (Task 24)
  - KGExporter             (Task 28)
  - APIDocumentationGenerator (Task 29)
  - DeploymentConfig       (Task 30)
  - GraphQLResolverRegistry (Task 27)
  - REST API stub          (Task 26)
"""

import json
import sys
import os
import pytest

# Make sure the project root is on sys.path so imports work when pytest is run
# from any directory.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ---------------------------------------------------------------------------
# Import the modules under test
# ---------------------------------------------------------------------------
from nomos.integration.knowledge_graph import KnowledgeGraphBuilder
from nomos.integration.layer_integrator import LayerIntegrator
from nomos.integration.kg_exporter import KGExporter
from nomos.api.documentation import APIDocumentationGenerator
from nomos.deployment.deploy_config import DeploymentConfig
from nomos.api.graphql_api import GraphQLResolverRegistry
from nomos.api.rest_api import QuranFrontierAPIStub


# ===========================================================================
# Fixtures
# ===========================================================================

@pytest.fixture
def kg():
    """Fresh KnowledgeGraphBuilder with a few nodes and edges."""
    builder = KnowledgeGraphBuilder()
    builder.add_node("1:1", "verse", {"surah": 1, "ayah": 1, "translation": "In the name of Allah"})
    builder.add_node("1:2", "verse", {"surah": 1, "ayah": 2, "translation": "All praise is due to Allah"})
    builder.add_node("tawhid", "concept", {"label": "Monotheism", "domain": "theology"})
    builder.add_node("ibn_kathir", "scholar", {"label": "Ibn Kathir", "era": "medieval"})
    builder.add_edge("1:1", "tawhid", "relates_to", weight=0.9)
    builder.add_edge("ibn_kathir", "1:1", "interprets", weight=1.0)
    return builder


@pytest.fixture
def small_graph_dict():
    """A minimal graph dict for exporter tests."""
    return {
        "nodes": [
            {"id": "v1", "type": "verse", "data": {"label": "Verse 1", "surah": 1}},
            {"id": "c1", "type": "concept", "data": {"label": "Tawhid"}},
        ],
        "edges": [
            {"source": "v1", "target": "c1", "edge_type": "relates_to", "weight": 0.8}
        ],
    }


# ===========================================================================
# KnowledgeGraphBuilder tests (Task 25)
# ===========================================================================

class TestKnowledgeGraphBuilder:

    def test_add_node_stores_node(self, kg):
        """Newly added node is retrievable via export."""
        exported = kg.export_to_json()
        node_ids = [n["id"] for n in exported["nodes"]]
        assert "1:1" in node_ids

    def test_add_node_unknown_type_raises(self):
        builder = KnowledgeGraphBuilder()
        with pytest.raises(ValueError, match="Unknown node type"):
            builder.add_node("x", "invalid_type", {})

    def test_add_edge_creates_connection(self, kg):
        """Edge between two nodes is reflected in statistics."""
        stats = kg.get_statistics()
        assert stats["edge_count"] >= 2

    def test_add_edge_missing_source_raises(self):
        builder = KnowledgeGraphBuilder()
        builder.add_node("a", "verse", {})
        with pytest.raises(KeyError):
            builder.add_edge("nonexistent", "a", "relates_to")

    def test_add_edge_missing_target_raises(self):
        builder = KnowledgeGraphBuilder()
        builder.add_node("a", "verse", {})
        with pytest.raises(KeyError):
            builder.add_edge("a", "nonexistent", "relates_to")

    def test_add_edge_unknown_type_raises(self):
        builder = KnowledgeGraphBuilder()
        builder.add_node("a", "verse", {})
        builder.add_node("b", "concept", {})
        with pytest.raises(ValueError, match="Unknown edge type"):
            builder.add_edge("a", "b", "unknown_edge")

    def test_get_statistics_returns_dict_with_counts(self, kg):
        stats = kg.get_statistics()
        assert isinstance(stats, dict)
        assert "node_count" in stats
        assert "edge_count" in stats
        assert "density" in stats
        assert stats["node_count"] == 4
        assert stats["edge_count"] == 2

    def test_export_to_json_structure(self, kg):
        exported = kg.export_to_json()
        assert isinstance(exported, dict)
        assert "nodes" in exported
        assert "edges" in exported
        assert "metadata" in exported
        assert len(exported["nodes"]) == 4
        assert len(exported["edges"]) == 2

    def test_get_neighbors_returns_list(self, kg):
        neighbours = kg.get_neighbors("1:1")
        assert isinstance(neighbours, list)
        # "tawhid" should be a neighbour of "1:1"
        neighbour_ids = [n["id"] for n in neighbours]
        assert "tawhid" in neighbour_ids

    def test_build_from_verses(self):
        builder = KnowledgeGraphBuilder()
        verses = [
            {"key": "2:1", "surah": 2, "ayah": 1, "text_arabic": "الم", "translation": "Alif Lam Mim"},
            {"key": "2:2", "surah": 2, "ayah": 2, "text_arabic": "...", "translation": "This is the Book"},
        ]
        builder.build_from_verses(verses)
        stats = builder.get_statistics()
        assert stats["node_count"] == 2

    def test_build_from_concepts(self):
        builder = KnowledgeGraphBuilder()
        concepts = {
            "tawhid": {"label": "Monotheism", "domain": "theology"},
            "salah": {"label": "Prayer", "domain": "ibadah", "parent": "tawhid"},
        }
        builder.build_from_concepts(concepts)
        stats = builder.get_statistics()
        assert stats["node_count"] == 2

    def test_export_to_rdf_returns_string(self, kg):
        rdf = kg.export_to_rdf()
        assert isinstance(rdf, str)
        assert "@prefix qf:" in rdf
        assert "rdf:type" in rdf

    def test_statistics_avg_degree(self, kg):
        stats = kg.get_statistics()
        # avg_degree = 2 * edges / nodes = 2*2/4 = 1.0
        assert stats["avg_degree"] == pytest.approx(1.0, abs=0.01)


# ===========================================================================
# LayerIntegrator tests (Task 24)
# ===========================================================================

class TestLayerIntegrator:

    def test_get_integration_status_returns_dict(self):
        integrator = LayerIntegrator()
        status = integrator.get_integration_status()
        assert isinstance(status, dict)
        assert "layers" in status
        assert "all_integrated" in status

    def test_get_integration_status_has_all_layers(self):
        integrator = LayerIntegrator()
        status = integrator.get_integration_status()
        for layer in LayerIntegrator.LAYERS:
            assert layer in status["layers"], f"Layer '{layer}' missing from status"

    def test_integrate_all_layers_returns_dict(self):
        integrator = LayerIntegrator()
        result = integrator.integrate_all_layers()
        assert isinstance(result, dict)
        assert "layers" in result
        assert "summary" in result

    def test_resolve_conflicts_handles_empty(self):
        integrator = LayerIntegrator()
        resolved = integrator.resolve_conflicts({})
        assert isinstance(resolved, dict)

    def test_create_unified_model_returns_dict(self):
        integrator = LayerIntegrator()
        layer_data = {layer: {"node_count": 0, "edge_count": 0, "status": "integrated"} for layer in LayerIntegrator.LAYERS}
        unified = integrator.create_unified_model(layer_data)
        assert isinstance(unified, dict)
        assert "model_version" in unified
        assert "summary" in unified


# ===========================================================================
# KGExporter tests (Task 28)
# ===========================================================================

class TestKGExporter:

    def test_export_json_ld_returns_string(self, small_graph_dict):
        exporter = KGExporter()
        result = exporter.export_json_ld(small_graph_dict)
        assert isinstance(result, str)
        parsed = json.loads(result)
        assert "@context" in parsed
        assert "@graph" in parsed

    def test_export_json_ld_contains_nodes(self, small_graph_dict):
        exporter = KGExporter()
        result = exporter.export_json_ld(small_graph_dict)
        parsed = json.loads(result)
        assert len(parsed["@graph"]) == 2

    def test_export_rdf_turtle_returns_string(self, small_graph_dict):
        exporter = KGExporter()
        result = exporter.export_rdf_turtle(small_graph_dict)
        assert isinstance(result, str)
        assert "@prefix qf:" in result

    def test_export_neo4j_cypher_returns_string_with_create(self, small_graph_dict):
        exporter = KGExporter()
        result = exporter.export_neo4j_cypher(small_graph_dict)
        assert isinstance(result, str)
        assert "CREATE" in result

    def test_export_neo4j_cypher_has_relationships(self, small_graph_dict):
        exporter = KGExporter()
        result = exporter.export_neo4j_cypher(small_graph_dict)
        assert "MATCH" in result

    def test_export_graphml_returns_xml_string(self, small_graph_dict):
        exporter = KGExporter()
        result = exporter.export_graphml(small_graph_dict)
        assert isinstance(result, str)
        assert "<graphml" in result
        assert "<node" in result
        assert "<edge" in result

    def test_export_empty_graph(self):
        exporter = KGExporter()
        empty = {"nodes": [], "edges": []}
        jld = exporter.export_json_ld(empty)
        parsed = json.loads(jld)
        assert parsed["@graph"] == []

        cypher = exporter.export_neo4j_cypher(empty)
        assert isinstance(cypher, str)


# ===========================================================================
# APIDocumentationGenerator tests (Task 29)
# ===========================================================================

class TestAPIDocumentationGenerator:

    def test_generate_openapi_spec_returns_dict(self):
        gen = APIDocumentationGenerator()
        spec = gen.generate_openapi_spec()
        assert isinstance(spec, dict)

    def test_openapi_spec_has_required_keys(self):
        gen = APIDocumentationGenerator()
        spec = gen.generate_openapi_spec()
        assert "openapi" in spec
        assert spec["openapi"].startswith("3.")
        assert "info" in spec
        assert "paths" in spec
        assert "components" in spec

    def test_openapi_spec_has_all_endpoints(self):
        gen = APIDocumentationGenerator()
        spec = gen.generate_openapi_spec()
        paths = spec["paths"]
        assert "/verses/{verse_key}" in paths
        assert "/search" in paths
        assert "/validate" in paths

    def test_generate_usage_examples_returns_dict(self):
        gen = APIDocumentationGenerator()
        examples = gen.generate_usage_examples()
        assert isinstance(examples, dict)
        assert len(examples) >= 4

    def test_usage_examples_have_curl_and_python(self):
        gen = APIDocumentationGenerator()
        examples = gen.generate_usage_examples()
        for key, ex in examples.items():
            assert "curl" in ex, f"No curl example for '{key}'"
            assert "python" in ex, f"No python example for '{key}'"

    def test_generate_sdk_template_python(self):
        gen = APIDocumentationGenerator()
        sdk = gen.generate_sdk_template("python")
        assert isinstance(sdk, str)
        assert "class QuranFrontierClient" in sdk
        assert "def get_verse" in sdk

    def test_generate_sdk_template_javascript(self):
        gen = APIDocumentationGenerator()
        sdk = gen.generate_sdk_template("javascript")
        assert isinstance(sdk, str)
        assert "QuranFrontierClient" in sdk

    def test_generate_sdk_template_unsupported_raises(self):
        gen = APIDocumentationGenerator()
        with pytest.raises(ValueError, match="Unsupported language"):
            gen.generate_sdk_template("cobol")


# ===========================================================================
# DeploymentConfig tests (Task 30)
# ===========================================================================

class TestDeploymentConfig:

    def test_get_config_returns_dict(self):
        dc = DeploymentConfig()
        config = dc.get_config("development")
        assert isinstance(config, dict)

    def test_get_config_has_required_fields(self):
        dc = DeploymentConfig()
        for env in DeploymentConfig.ENVIRONMENTS:
            config = dc.get_config(env)
            assert "app_name" in config, f"Missing app_name in {env}"
            assert "database" in config, f"Missing database in {env}"
            assert "ports" in config, f"Missing ports in {env}"

    def test_get_config_unknown_env_raises(self):
        dc = DeploymentConfig()
        with pytest.raises(ValueError, match="Unknown environment"):
            dc.get_config("canary")

    def test_validate_config_passes_for_valid(self):
        dc = DeploymentConfig()
        config = dc.get_config("staging")
        assert dc.validate_config(config) is True

    def test_validate_config_fails_for_missing_key(self):
        dc = DeploymentConfig()
        config = dc.get_config("development")
        del config["database"]
        assert dc.validate_config(config) is False

    def test_generate_docker_compose_returns_string(self):
        dc = DeploymentConfig()
        compose = dc.generate_docker_compose()
        assert isinstance(compose, str)

    def test_generate_docker_compose_has_services(self):
        dc = DeploymentConfig()
        compose = dc.generate_docker_compose()
        assert "api" in compose
        assert "postgres" in compose
        assert "redis" in compose

    def test_production_has_more_workers_than_dev(self):
        dc = DeploymentConfig()
        dev = dc.get_config("development")
        prod = dc.get_config("production")
        assert prod["workers"] > dev["workers"]


# ===========================================================================
# GraphQL resolver registry tests (Task 27)
# ===========================================================================

class TestGraphQLResolverRegistry:

    def test_resolve_concepts_returns_list(self):
        reg = GraphQLResolverRegistry()
        result = reg.execute("concepts")
        assert "data" in result
        assert isinstance(result["data"]["concepts"], list)

    def test_resolve_sources_returns_list(self):
        reg = GraphQLResolverRegistry()
        result = reg.execute("sources")
        assert "data" in result
        assert isinstance(result["data"]["sources"], list)

    def test_resolve_claims_returns_list(self):
        reg = GraphQLResolverRegistry()
        result = reg.execute("claims")
        assert "data" in result
        assert isinstance(result["data"]["claims"], list)

    def test_resolve_uncertainty_returns_dict(self):
        reg = GraphQLResolverRegistry()
        result = reg.execute("uncertainty", {"claimId": "claim_001"})
        assert "data" in result
        u = result["data"]["uncertainty"]
        assert "confidence" in u

    def test_resolve_get_verse_valid_key(self):
        reg = GraphQLResolverRegistry()
        result = reg.execute("getVerse", {"verseId": "2:255"})
        assert "data" in result
        verse = result["data"]["getVerse"]
        assert verse is not None
        assert verse["surah"] == 2
        assert verse["ayah"] == 255

    def test_resolve_get_verse_invalid_key_returns_none(self):
        reg = GraphQLResolverRegistry()
        result = reg.execute("getVerse", {"verseId": "not-a-verse"})
        assert "data" in result
        assert result["data"]["getVerse"] is None

    def test_unknown_operation_returns_error(self):
        reg = GraphQLResolverRegistry()
        result = reg.execute("nonexistentOperation")
        assert "errors" in result

    def test_get_schema_definition_returns_string(self):
        reg = GraphQLResolverRegistry()
        schema_sdl = reg.get_schema_definition()
        assert isinstance(schema_sdl, str)


# ===========================================================================
# REST API stub tests (Task 26)
# ===========================================================================

class TestRESTAPIStub:

    def test_validate_claim_returns_dict(self):
        stub = QuranFrontierAPIStub()
        result = stub.validate_claim("Salah is obligatory five times daily")
        assert isinstance(result, dict)
        assert "valid" in result
        assert "confidence" in result

    def test_search_returns_list(self):
        stub = QuranFrontierAPIStub()
        results = stub.search("test_query_xyz")
        assert isinstance(results, list)

    def test_get_verse_returns_none_for_unknown(self):
        stub = QuranFrontierAPIStub()
        result = stub.get_verse("999:999")
        # Either None or an empty dict is acceptable for a missing verse
        assert result is None or isinstance(result, dict)

    def test_get_kg_neighbors_returns_list(self):
        stub = QuranFrontierAPIStub()
        result = stub.get_kg_neighbors("some_node")
        assert isinstance(result, list)
