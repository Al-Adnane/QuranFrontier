"""
Test suite for Phase 5.5 QA Validation Gate - 4-point validation logic.

Tests:
1. ValidationResult dataclass and passed_all_points() method
2. Point 1: Source Exists (valid Islamic scholar + classical work)
3. Point 2: Executable (valid JSON, queryable via API + Neo4j)
4. Point 3: Tradition Labeled (_tradition="Islamic" present)
5. Point 4: No Modern Mapping (no modern science terminology)
"""

import pytest
import sys
import os
from typing import Dict, Any

# Add parent directories to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from data.quran.qa.validation_gate import (
    ValidationResult,
    ValidationGateResult,
    ValidationGate,
    run_qa_gate
)


class TestValidationResultDataclass:
    """Test ValidationResult dataclass"""

    def test_validation_result_creation(self):
        """Test creating ValidationResult instance"""
        result = ValidationResult(
            verse_key="1:1",
            extractor_id="test_extractor",
            point1_source_exists=True,
            point2_executable=True,
            point3_tradition_labeled=True,
            point4_no_modern_mapping=True
        )

        assert result.verse_key == "1:1"
        assert result.extractor_id == "test_extractor"
        assert result.point1_source_exists is True
        assert result.point2_executable is True
        assert result.point3_tradition_labeled is True
        assert result.point4_no_modern_mapping is True

    def test_validation_result_passed_all_points_true(self):
        """Test passed_all_points() returns True when all pass"""
        result = ValidationResult(
            verse_key="1:1",
            extractor_id="test",
            point1_source_exists=True,
            point2_executable=True,
            point3_tradition_labeled=True,
            point4_no_modern_mapping=True
        )

        assert result.passed_all_points() is True

    def test_validation_result_passed_all_points_false_point1(self):
        """Test passed_all_points() returns False when point 1 fails"""
        result = ValidationResult(
            verse_key="1:1",
            extractor_id="test",
            point1_source_exists=False,
            point2_executable=True,
            point3_tradition_labeled=True,
            point4_no_modern_mapping=True
        )

        assert result.passed_all_points() is False

    def test_validation_result_passed_all_points_false_point2(self):
        """Test passed_all_points() returns False when point 2 fails"""
        result = ValidationResult(
            verse_key="1:1",
            extractor_id="test",
            point1_source_exists=True,
            point2_executable=False,
            point3_tradition_labeled=True,
            point4_no_modern_mapping=True
        )

        assert result.passed_all_points() is False

    def test_validation_result_passed_all_points_false_point3(self):
        """Test passed_all_points() returns False when point 3 fails"""
        result = ValidationResult(
            verse_key="1:1",
            extractor_id="test",
            point1_source_exists=True,
            point2_executable=True,
            point3_tradition_labeled=False,
            point4_no_modern_mapping=True
        )

        assert result.passed_all_points() is False

    def test_validation_result_passed_all_points_false_point4(self):
        """Test passed_all_points() returns False when point 4 fails"""
        result = ValidationResult(
            verse_key="1:1",
            extractor_id="test",
            point1_source_exists=True,
            point2_executable=True,
            point3_tradition_labeled=True,
            point4_no_modern_mapping=False
        )

        assert result.passed_all_points() is False

    def test_validation_result_to_dict(self):
        """Test converting ValidationResult to dict"""
        result = ValidationResult(
            verse_key="1:1",
            extractor_id="test",
            point1_source_exists=True,
            point2_executable=True,
            point3_tradition_labeled=True,
            point4_no_modern_mapping=True,
            source_feedback="Sources: Ibn Kathir"
        )

        result_dict = result.to_dict()
        assert result_dict['verse_key'] == "1:1"
        assert result_dict['passed_all_points'] is True


class TestPoint1SourceExists:
    """Test Point 1: Source Exists validation"""

    def test_point1_with_valid_source_attribution(self):
        """Test point 1 passes with valid source_attribution"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'source_attribution': {
                'sources': ['Ibn Kathir']
            }
        }

        assert gate._check_point1_source_exists(extraction) is True

    def test_point1_with_al_razi(self):
        """Test point 1 passes with al-Razi"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'source_attribution': {
                'sources': ['al-Razi']
            }
        }

        assert gate._check_point1_source_exists(extraction) is True

    def test_point1_with_multiple_valid_sources(self):
        """Test point 1 with multiple valid sources"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'source_attribution': {
                'sources': ['Ibn Sina', 'al-Ghazali', 'Ibn al-Qayyim']
            }
        }

        assert gate._check_point1_source_exists(extraction) is True

    def test_point1_with_tafsirs(self):
        """Test point 1 passes with tafsirs (Islamic sources)"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'tafsirs': {
                'ibn_kathir': {'text': 'Some tafsir'},
                'al_tabari': {'text': 'Another tafsir'}
            }
        }

        assert gate._check_point1_source_exists(extraction) is True

    def test_point1_with_islamic_source_reference(self):
        """Test point 1 passes with islamic_source_reference"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'islamic_source_reference': 'Ibn Kathir, Tafsir al-Quran al-Azim'
        }

        assert gate._check_point1_source_exists(extraction) is True

    def test_point1_fails_without_source(self):
        """Test point 1 fails without valid source"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'content': 'Some content'
        }

        assert gate._check_point1_source_exists(extraction) is False

    def test_point1_fails_with_empty_sources(self):
        """Test point 1 fails with empty sources list"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'source_attribution': {
                'sources': []
            }
        }

        assert gate._check_point1_source_exists(extraction) is False

    def test_point1_fails_with_unknown_source(self):
        """Test point 1 fails with unknown source"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'source_attribution': {
                'sources': ['Unknown Author', 'Random Scholar']
            }
        }

        assert gate._check_point1_source_exists(extraction) is False


class TestPoint2Executable:
    """Test Point 2: Executable validation"""

    def test_point2_with_extraction_content(self):
        """Test point 2 passes with extraction content"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'result': {
                'data': {
                    'extraction': 'Some meaningful extraction text'
                }
            }
        }

        assert gate._check_point2_executable(extraction) is True

    def test_point2_with_direct_extraction(self):
        """Test point 2 passes with direct extraction field"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'Direct extraction content'
        }

        assert gate._check_point2_executable(extraction) is True

    def test_point2_with_domain_content(self):
        """Test point 2 passes with domain-specific content"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'embryology_content': {
                'concepts': ['concept1', 'concept2']
            }
        }

        assert gate._check_point2_executable(extraction) is True

    def test_point2_with_tafsir_content(self):
        """Test point 2 passes with tafsir content"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'tafsirs': {
                'ibn_kathir': {
                    'text': 'Non-empty tafsir text'
                }
            }
        }

        assert gate._check_point2_executable(extraction) is True

    def test_point2_with_semantic_analysis(self):
        """Test point 2 passes with semantic analysis"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'semantic_analysis': {
                'key_terms': ['term1', 'term2']
            }
        }

        assert gate._check_point2_executable(extraction) is True

    def test_point2_fails_without_content(self):
        """Test point 2 fails without any content"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'source_attribution': {'sources': ['Ibn Kathir']},
            'metadata': {'some': 'data'}  # Just metadata, no actual content
        }

        assert gate._check_point2_executable(extraction) is False

    def test_point2_fails_with_empty_extraction(self):
        """Test point 2 fails with empty extraction"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': '',  # Empty string doesn't pass
            'metadata': {'some': 'data'}
        }

        assert gate._check_point2_executable(extraction) is False


class TestPoint3TraditionLabeled:
    """Test Point 3: Tradition Labeled validation"""

    def test_point3_with_tradition_field_islamic(self):
        """Test point 3 passes with _tradition='Islamic'"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            '_tradition': 'Islamic'
        }

        assert gate._check_point3_tradition_labeled(extraction) is True

    def test_point3_with_tradition_field_lowercase(self):
        """Test point 3 passes with lowercase islamic"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            '_tradition': 'islamic'
        }

        assert gate._check_point3_tradition_labeled(extraction) is True

    def test_point3_with_tafsirs(self):
        """Test point 3 passes with tafsirs (implies Islamic)"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'tafsirs': {
                'ibn_kathir': {'text': 'Some text'}
            }
        }

        assert gate._check_point3_tradition_labeled(extraction) is True

    def test_point3_with_islamic_source_reference(self):
        """Test point 3 passes with islamic_source_reference"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'islamic_source_reference': 'Some Islamic source'
        }

        assert gate._check_point3_tradition_labeled(extraction) is True

    def test_point3_with_metadata_tradition(self):
        """Test point 3 passes with metadata.tradition"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'metadata': {
                'tradition': 'Islamic'
            }
        }

        assert gate._check_point3_tradition_labeled(extraction) is True

    def test_point3_fails_without_tradition(self):
        """Test point 3 fails without tradition label"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'content': 'Some content'
        }

        assert gate._check_point3_tradition_labeled(extraction) is False

    def test_point3_fails_with_wrong_tradition(self):
        """Test point 3 fails with non-Islamic tradition"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            '_tradition': 'Biblical'
        }

        assert gate._check_point3_tradition_labeled(extraction) is False


class TestPoint4NoModernMapping:
    """Test Point 4: No Modern Mapping validation"""

    def test_point4_passes_with_classical_terms(self):
        """Test point 4 passes with classical Islamic terms"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'This discusses the creation according to classical Islamic understanding'
        }

        assert gate._check_point4_no_modern_mapping(extraction) is True

    def test_point4_fails_with_zygote(self):
        """Test point 4 fails with 'zygote'"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'The zygote formation is mentioned in the verse'
        }

        assert gate._check_point4_no_modern_mapping(extraction) is False

    def test_point4_fails_with_blastocyst(self):
        """Test point 4 fails with 'blastocyst'"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'The blastocyst stage is described here'
        }

        assert gate._check_point4_no_modern_mapping(extraction) is False

    def test_point4_fails_with_embryo(self):
        """Test point 4 fails with 'embryo'"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'The embryo development is mentioned'
        }

        assert gate._check_point4_no_modern_mapping(extraction) is False

    def test_point4_fails_with_enzyme(self):
        """Test point 4 fails with 'enzyme'"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'Enzymes catalyze reactions in the body'
        }

        assert gate._check_point4_no_modern_mapping(extraction) is False

    def test_point4_fails_with_DNA(self):
        """Test point 4 fails with 'DNA'"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'DNA is the genetic material'
        }

        assert gate._check_point4_no_modern_mapping(extraction) is False

    def test_point4_passes_without_forbidden_terms(self):
        """Test point 4 passes when no forbidden terms present"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'This discusses creation in classical Islamic perspective',
            'tafsirs': {
                'ibn_kathir': {
                    'text': 'Ibn Kathir discusses the stages of creation according to Islamic sources'
                }
            }
        }

        assert gate._check_point4_no_modern_mapping(extraction) is True

    def test_point4_case_insensitive(self):
        """Test point 4 is case-insensitive"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            'extraction': 'This mentions ZYGOTE formation'
        }

        assert gate._check_point4_no_modern_mapping(extraction) is False


class TestValidationGateIntegration:
    """Test ValidationGate integration"""

    def test_validate_extraction_all_points_pass(self):
        """Test validate_extraction with all 4 points passing"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            '_tradition': 'Islamic',
            'source_attribution': {
                'sources': ['Ibn Kathir']
            },
            'extraction': 'Classical Islamic interpretation',
            'tafsirs': {
                'ibn_kathir': {'text': 'Some tafsir'}
            }
        }

        result = gate.validate_extraction(extraction, extractor_id="test")
        assert result.passed_all_points() is True
        assert result.point1_source_exists is True
        assert result.point2_executable is True
        assert result.point3_tradition_labeled is True
        assert result.point4_no_modern_mapping is True

    def test_validate_extraction_point1_fails(self):
        """Test validate_extraction with point 1 failing"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            '_tradition': 'Islamic',
            'extraction': 'Some content',
            # No sources provided - no tafsirs, no source_attribution
        }

        result = gate.validate_extraction(extraction, extractor_id="test")
        assert result.passed_all_points() is False
        assert result.point1_source_exists is False

    def test_validate_extraction_modern_term_detected(self):
        """Test validate_extraction detects modern terminology"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1',
            '_tradition': 'Islamic',
            'source_attribution': {'sources': ['Ibn Kathir']},
            'extraction': 'The zygote formation is discussed',
            'tafsirs': {'ibn_kathir': {'text': 'text'}}
        }

        result = gate.validate_extraction(extraction, extractor_id="test")
        assert result.passed_all_points() is False
        assert result.point4_no_modern_mapping is False


class TestRunQAGate:
    """Test run_qa_gate function"""

    def test_run_qa_gate_returns_validation_gate_result(self):
        """Test run_qa_gate returns ValidationGateResult"""
        result = run_qa_gate(sample_size=0.01)  # Small sample for speed
        assert isinstance(result, ValidationGateResult)

    def test_run_qa_gate_calculates_statistics(self):
        """Test run_qa_gate calculates correct statistics"""
        result = run_qa_gate(sample_size=0.01)
        assert result.samples_validated > 0
        assert result.samples_passed >= 0
        assert result.samples_failed >= 0
        assert result.samples_passed + result.samples_failed == result.samples_validated

    def test_run_qa_gate_calculates_pass_rate(self):
        """Test run_qa_gate calculates correct pass rate"""
        result = run_qa_gate(sample_size=0.01)
        expected_rate = result.samples_passed / result.samples_validated
        assert abs(result.pass_rate - expected_rate) < 0.001

    def test_run_qa_gate_generates_report(self):
        """Test run_qa_gate generates readable report"""
        result = run_qa_gate(sample_size=0.01)
        report = result.report()
        assert "QA VALIDATION GATE REPORT" in report
        assert "POPULATION & SAMPLING" in report
        assert "RESULTS" in report
        assert "ACCEPTANCE CRITERIA" in report

    def test_validation_gate_result_report_format(self):
        """Test ValidationGateResult.report() format"""
        result = ValidationGateResult(
            total_population=155900,
            sample_size=4677,
            samples_validated=4677,
            samples_passed=4677,
            samples_failed=0,
            pass_rate=1.0,
            gate_status="PASSED"
        )

        report = result.report()
        assert "✓ APPROVED" in report
        assert "100.00%" in report
        assert "4,677" in report


class TestValidationGateEdgeCases:
    """Test edge cases in validation"""

    def test_extraction_with_minimal_fields(self):
        """Test validation with minimal extraction"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '1:1'
        }

        result = gate.validate_extraction(extraction)
        assert result.verse_key == '1:1'
        # Should fail most/all points with minimal data
        assert not result.passed_all_points()

    def test_extraction_with_multiple_sources(self):
        """Test extraction with multiple valid sources"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '2:1',
            '_tradition': 'Islamic',
            'source_attribution': {
                'sources': ['Ibn Kathir', 'al-Razi', 'al-Zamakhshari']
            },
            'extraction': 'Multiple sources cited',
            'tafsirs': {'ibn_kathir': {'text': 'text'}}
        }

        result = gate.validate_extraction(extraction)
        assert result.passed_all_points() is True

    def test_extraction_with_mixed_valid_invalid_sources(self):
        """Test extraction with mix of valid and invalid sources"""
        gate = ValidationGate()
        extraction = {
            'verse_key': '3:1',
            'source_attribution': {
                'sources': ['Unknown Author', 'Ibn Kathir', 'Random Scholar']
            }
        }

        # Should pass point 1 if at least one valid source exists
        assert gate._check_point1_source_exists(extraction) is True


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
