"""
Tests for the Discourse Layer (Tasks 19-23).
Covers ClaimExtractor, TafsirIntegrator, DiscourseAnalyzer,
ArgumentMapper, and DiscourseExporter.
"""
import json
import os
import tempfile
import pytest

# Ensure the project root is importable
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from nomos.discourse import (
    ClaimExtractor,
    TafsirIntegrator,
    DiscourseAnalyzer,
    ArgumentMapper,
    DiscourseExporter,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def extractor():
    return ClaimExtractor()


@pytest.fixture
def integrator():
    return TafsirIntegrator()


@pytest.fixture
def analyzer():
    return DiscourseAnalyzer()


@pytest.fixture
def mapper():
    return ArgumentMapper()


@pytest.fixture
def exporter():
    return DiscourseExporter()


# ---------------------------------------------------------------------------
# Task 19 - ClaimExtractor
# ---------------------------------------------------------------------------

class TestClaimExtractor:

    def test_extract_claims_returns_list(self, extractor):
        result = extractor.extract_claims("The universe was created. God is one.")
        assert isinstance(result, list)

    def test_extract_claims_non_empty_text(self, extractor):
        result = extractor.extract_claims("Allah is the creator of all things.")
        assert len(result) >= 1

    def test_extract_claims_empty_text(self, extractor):
        result = extractor.extract_claims("")
        assert result == []

    def test_claim_has_required_keys(self, extractor):
        result = extractor.extract_claims("The Quran mentions astronomy facts.")
        assert all("id" in c and "text" in c and "type" in c for c in result)

    def test_classify_claim_returns_valid_type(self, extractor):
        claim = {"text": "The Quran describes water as the origin of life."}
        ctype = extractor.classify_claim(claim)
        assert ctype in ClaimExtractor.CLAIM_TYPES

    def test_classify_scientific_claim(self, extractor):
        claim = {"text": "The biology of the cell involves complex chemistry and physics."}
        ctype = extractor.classify_claim(claim)
        assert ctype == "scientific"

    def test_classify_theological_claim(self, extractor):
        claim = {"text": "Iman in Allah is the foundation of worship and prayer."}
        ctype = extractor.classify_claim(claim)
        assert ctype == "theological"

    def test_classify_legal_claim(self, extractor):
        claim = {"text": "Fiqh scholars issued a fatwa declaring it halal under sharia law."}
        ctype = extractor.classify_claim(claim)
        assert ctype == "legal"

    def test_link_to_concepts_returns_dict(self, extractor):
        claim = {"id": "c1", "text": "Tawhid is central to Islamic theology."}
        concepts = ["Tawhid", "prayer", "science"]
        result = extractor.link_to_concepts(claim, concepts)
        assert isinstance(result, dict)
        assert "linked_concepts" in result

    def test_link_to_concepts_finds_match(self, extractor):
        claim = {"id": "c1", "text": "Tawhid is the unity of God."}
        concepts = ["Tawhid", "Shirk"]
        result = extractor.link_to_concepts(claim, concepts)
        assert "Tawhid" in result["linked_concepts"]

    def test_batch_extract_returns_flat_list(self, extractor):
        texts = [
            "The Quran is the word of Allah.",
            "History shows the migration to Medina.",
        ]
        result = extractor.batch_extract(texts)
        assert isinstance(result, list)
        assert len(result) >= 2


# ---------------------------------------------------------------------------
# Task 20 - TafsirIntegrator
# ---------------------------------------------------------------------------

class TestTafsirIntegrator:

    def test_scholars_constant_non_empty(self, integrator):
        assert len(TafsirIntegrator.SCHOLARS) > 0

    def test_integrate_tafsirs_returns_dict(self, integrator):
        tafsirs = [
            {"scholar": "Ibn Kathir", "text": "Bismillah means in the name of Allah."},
            {"scholar": "Al-Tabari", "text": "Bismillah is a blessing at the start."},
        ]
        result = integrator.integrate_tafsirs("1:1", tafsirs)
        assert isinstance(result, dict)
        assert result["verse"] == "1:1"

    def test_integrate_tafsirs_has_required_keys(self, integrator):
        tafsirs = [{"scholar": "Ibn Kathir", "text": "Test."}]
        result = integrator.integrate_tafsirs("2:255", tafsirs)
        for key in ("verse", "scholars", "consensus", "differences", "interpretations"):
            assert key in result

    def test_find_consensus_returns_dict(self, integrator):
        interps = [
            {"scholar": "A", "text": "Allah is one God."},
            {"scholar": "B", "text": "Allah is one creator."},
        ]
        result = integrator.find_consensus(interps)
        assert isinstance(result, dict)
        assert "consensus_rate" in result

    def test_find_consensus_rate_in_range(self, integrator):
        interps = [
            {"scholar": "A", "text": "Allah is merciful."},
            {"scholar": "B", "text": "Allah is merciful and compassionate."},
            {"scholar": "C", "text": "Allah is the most merciful."},
        ]
        result = integrator.find_consensus(interps)
        assert 0.0 <= result["consensus_rate"] <= 1.0

    def test_identify_differences_returns_list(self, integrator):
        interps = [
            {"scholar": "A", "text": "The verse speaks of mercy."},
            {"scholar": "B", "text": "The verse speaks of divine power."},
        ]
        result = integrator.identify_differences(interps)
        assert isinstance(result, list)

    def test_identify_differences_single_interpretation(self, integrator):
        interps = [{"scholar": "A", "text": "Only one view."}]
        result = integrator.identify_differences(interps)
        assert result == []

    def test_build_tafsir_network_returns_dict(self, integrator):
        verse_interps = {
            "1:1": [
                {"scholar": "Ibn Kathir", "text": "Bismillah."},
                {"scholar": "Al-Tabari", "text": "Opening blessing."},
            ]
        }
        result = integrator.build_tafsir_network(verse_interps)
        assert "nodes" in result and "edges" in result


# ---------------------------------------------------------------------------
# Task 21 - DiscourseAnalyzer
# ---------------------------------------------------------------------------

class TestDiscourseAnalyzer:

    def test_analyze_discourse_returns_dict(self, analyzer):
        claims = [{"id": "c1", "scholar": "A"}, {"id": "c2", "scholar": "B"}]
        result = analyzer.analyze_discourse(claims, ["A", "B"])
        assert isinstance(result, dict)

    def test_analyze_discourse_has_agreement_rate(self, analyzer):
        claims = [{"id": "c1", "scholar": "A"}]
        result = analyzer.analyze_discourse(claims, ["A"])
        assert "agreement_rate" in result
        assert 0.0 <= result["agreement_rate"] <= 1.0

    def test_calculate_agreement_score_returns_float(self, analyzer):
        interps = [
            {"scholar": "A", "position": "affirmative"},
            {"scholar": "B", "position": "affirmative"},
            {"scholar": "C", "position": "negative"},
        ]
        score = analyzer.calculate_agreement_score("c1", interps)
        assert isinstance(score, float)

    def test_calculate_agreement_score_in_range(self, analyzer):
        interps = [
            {"scholar": "A", "position": "yes"},
            {"scholar": "B", "position": "yes"},
            {"scholar": "C", "position": "no"},
        ]
        score = analyzer.calculate_agreement_score("c1", interps)
        assert 0.0 <= score <= 1.0

    def test_calculate_agreement_score_full_agreement(self, analyzer):
        interps = [
            {"scholar": "A", "position": "same"},
            {"scholar": "B", "position": "same"},
        ]
        score = analyzer.calculate_agreement_score("c1", interps)
        assert score == 1.0

    def test_calculate_agreement_score_empty(self, analyzer):
        score = analyzer.calculate_agreement_score("c1", [])
        assert score == 0.0

    def test_map_discourse_network_returns_dict(self, analyzer):
        scholars = ["A", "B"]
        shared = {"claim1": ["A", "B"]}
        result = analyzer.map_discourse_network(scholars, shared)
        assert "nodes" in result and "edges" in result

    def test_track_disagreement_returns_dict(self, analyzer):
        claim = {"id": "c1", "text": "Test claim"}
        interps = [
            {"scholar": "A", "position": "yes"},
            {"scholar": "B", "position": "no"},
        ]
        result = analyzer.track_disagreement(claim, interps)
        assert isinstance(result, dict)
        assert "agreement_score" in result
        assert "disagreement_type" in result

    def test_track_disagreement_type_values(self, analyzer):
        valid_types = {"none", "minor", "moderate", "major"}
        claim = {"id": "c1"}
        interps = [{"scholar": "A", "position": "x"}, {"scholar": "B", "position": "y"}]
        result = analyzer.track_disagreement(claim, interps)
        assert result["disagreement_type"] in valid_types


# ---------------------------------------------------------------------------
# Task 22 - ArgumentMapper
# ---------------------------------------------------------------------------

class TestArgumentMapper:

    def test_map_argument_returns_dict(self, mapper):
        result = mapper.map_argument("Because Allah is one, therefore we worship him alone.")
        assert isinstance(result, dict)

    def test_map_argument_has_required_keys(self, mapper):
        result = mapper.map_argument("Since the Quran states it, therefore it is true.")
        for key in ("premises", "conclusions", "evidence", "structure"):
            assert key in result

    def test_map_argument_premises_is_list(self, mapper):
        result = mapper.map_argument("Because it is forbidden, hence we avoid it.")
        assert isinstance(result["premises"], list)

    def test_map_argument_conclusions_is_list(self, mapper):
        result = mapper.map_argument("Since prayer is obligatory, therefore we must pray.")
        assert isinstance(result["conclusions"], list)

    def test_map_argument_detects_premise(self, mapper):
        # "since" is an explicit premise marker; "therefore" is a conclusion marker
        text = "Since prayer purifies the soul. Therefore it is obligatory."
        result = mapper.map_argument(text)
        assert len(result["premises"]) >= 1

    def test_map_argument_detects_conclusion(self, mapper):
        text = "Given that Allah is merciful. Therefore we hope for His forgiveness."
        result = mapper.map_argument(text)
        assert len(result["conclusions"]) >= 1

    def test_map_argument_empty_text(self, mapper):
        result = mapper.map_argument("")
        assert result["structure"] == "empty"

    def test_identify_premises_returns_list(self, mapper):
        argument = {"text": "Because it is true, therefore accept it."}
        result = mapper.identify_premises(argument)
        assert isinstance(result, list)

    def test_validate_argument_returns_dict(self, mapper):
        argument = {
            "premises": ["Because the Quran says so"],
            "conclusions": ["Therefore it is obligatory"],
            "evidence": ["Quran 2:183"],
        }
        result = mapper.validate_argument(argument)
        assert isinstance(result, dict)

    def test_validate_argument_has_validity_keys(self, mapper):
        argument = {
            "premises": ["Premise one"],
            "conclusions": ["Conclusion one"],
            "evidence": [],
        }
        result = mapper.validate_argument(argument)
        assert "is_valid" in result
        assert "is_sound" in result
        assert "strength_score" in result

    def test_validate_argument_strength_in_range(self, mapper):
        argument = {
            "premises": ["P1", "P2"],
            "conclusions": ["C1"],
            "evidence": ["Hadith reference"],
        }
        result = mapper.validate_argument(argument)
        assert 0.0 <= result["strength_score"] <= 1.0

    def test_validate_argument_no_premises_not_valid(self, mapper):
        argument = {"premises": [], "conclusions": ["C1"], "evidence": []}
        result = mapper.validate_argument(argument)
        assert result["is_valid"] is False

    def test_build_argument_chain_returns_dict(self, mapper):
        args = [
            {"text": "Because Allah is one, therefore worship is due to Him."},
            {"text": "Since worship is due to Him, hence prayer is obligatory."},
        ]
        result = mapper.build_argument_chain(args)
        assert "nodes" in result and "edges" in result and "chains" in result


# ---------------------------------------------------------------------------
# Task 23 - DiscourseExporter
# ---------------------------------------------------------------------------

class TestDiscourseExporter:

    def test_export_claims_creates_file(self, exporter, tmp_path):
        claims = [{"id": "c1", "text": "Test claim", "type": "theological"}]
        out = str(tmp_path / "claims_out.json")
        exporter.export_claims(claims, out)
        assert os.path.exists(out)

    def test_export_claims_valid_json(self, exporter, tmp_path):
        claims = [{"id": "c1", "text": "Test", "type": "scientific"}]
        out = str(tmp_path / "claims_out.json")
        exporter.export_claims(claims, out)
        with open(out) as fh:
            data = json.load(fh)
        assert "claims" in data
        assert data["metadata"]["total_claims"] == 1

    def test_generate_discourse_report_returns_dict(self, exporter):
        analysis = {
            "total_claims": 100,
            "agreement_rate": 0.75,
            "disagreement_clusters": [["A", "B"]],
            "scholars": ["A", "B", "C"],
        }
        result = exporter.generate_discourse_report(analysis)
        assert isinstance(result, dict)

    def test_generate_discourse_report_has_summary(self, exporter):
        analysis = {"total_claims": 50, "agreement_rate": 0.5, "scholars": ["X"]}
        result = exporter.generate_discourse_report(analysis)
        assert "summary" in result

    def test_generate_discourse_report_consensus_level(self, exporter):
        analysis = {"total_claims": 10, "agreement_rate": 0.8, "scholars": []}
        result = exporter.generate_discourse_report(analysis)
        assert result["summary"]["consensus_level"] == "high"

    def test_generate_discourse_report_low_consensus(self, exporter):
        analysis = {"total_claims": 10, "agreement_rate": 0.2, "scholars": []}
        result = exporter.generate_discourse_report(analysis)
        assert result["summary"]["consensus_level"] == "low"

    def test_export_tafsir_network_creates_file(self, exporter, tmp_path):
        network = {"nodes": [{"id": "A"}], "edges": []}
        out = str(tmp_path / "network.json")
        exporter.export_tafsir_network(network, out)
        assert os.path.exists(out)

    def test_export_tafsir_network_valid_json(self, exporter, tmp_path):
        network = {"nodes": [], "edges": []}
        out = str(tmp_path / "net.json")
        exporter.export_tafsir_network(network, out)
        with open(out) as fh:
            data = json.load(fh)
        assert "network" in data

    def test_create_visualization_data_returns_dict(self, exporter):
        discourse_data = {
            "nodes": [{"id": "A"}, {"id": "B"}],
            "edges": [{"source": "A", "target": "B"}],
        }
        result = exporter.create_visualization_data(discourse_data)
        assert isinstance(result, dict)
        assert "nodes" in result and "edges" in result

    def test_create_visualization_data_enriches_nodes(self, exporter):
        discourse_data = {
            "nodes": [{"id": "A"}, {"id": "B"}],
            "edges": [{"source": "A", "target": "B"}],
        }
        result = exporter.create_visualization_data(discourse_data)
        for node in result["nodes"]:
            assert "degree" in node
