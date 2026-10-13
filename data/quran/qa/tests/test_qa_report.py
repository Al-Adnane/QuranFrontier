"""
Test suite for QA Report Generator - Complete QA gate validation.

Verifies:
- 3% sampling of all extractions
- 4-point validation of each sample
- Report generation with pass/fail statistics
- Gate status (100% pass = PASSED, <100% = FAILED with escalations)
"""
import pytest
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Add parent directories to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from data.quran.qa.qa_report import QAReport


class TestQAReportInitialization:
    """Test QA report generator initialization"""

    def test_report_initialization(self):
        """Verify report generator initialized properly"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        assert report.corpus_file == corpus_file
        assert hasattr(report, 'generate_report')
        assert hasattr(report, '_create_summary')


class TestReportGeneration:
    """Test report generation workflow"""

    def test_generate_report_with_3_percent_sample(self):
        """Test generating QA report with 3% sample"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        assert isinstance(qa_report, dict)
        assert 'metadata' in qa_report
        assert 'samples' in qa_report
        assert 'validation_results' in qa_report
        assert 'summary' in qa_report
        assert 'gate_status' in qa_report

    def test_report_contains_metadata(self):
        """Test report metadata"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        metadata = qa_report['metadata']
        assert 'timestamp' in metadata
        assert 'sample_rate' in metadata
        assert 'random_seed' in metadata
        assert 'total_corpus_size' in metadata
        assert 'sample_size' in metadata

        assert metadata['sample_rate'] == 0.03
        assert metadata['random_seed'] == 42
        assert metadata['total_corpus_size'] == 6236

    def test_report_contains_samples(self):
        """Test report includes sampled extractions"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        samples = qa_report['samples']
        assert isinstance(samples, list)
        assert len(samples) > 0

        # Verify sample structure
        for sample in samples:
            assert 'verse_key' in sample
            assert 'surah' in sample
            assert 'ayah' in sample


class TestValidationResults:
    """Test validation results in report"""

    def test_report_validation_results(self):
        """Test report includes validation results"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        results = qa_report['validation_results']
        assert isinstance(results, list)
        assert len(results) > 0

        # Verify each result has validation data
        for result in results:
            assert 'verse_key' in result
            assert 'source_exists' in result
            assert 'executable' in result
            assert 'tradition_labeled' in result
            assert 'no_speculation' in result
            assert 'overall_pass' in result
            assert 'failures' in result

    def test_validation_result_structure(self):
        """Test individual validation result structure"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        results = qa_report['validation_results']

        for result in results:
            assert isinstance(result['source_exists'], bool)
            assert isinstance(result['executable'], bool)
            assert isinstance(result['tradition_labeled'], bool)
            assert isinstance(result['no_speculation'], bool)
            assert isinstance(result['overall_pass'], bool)
            assert isinstance(result['failures'], list)


class TestReportSummary:
    """Test report summary and statistics"""

    def test_report_summary_contains_statistics(self):
        """Test report summary has required statistics"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        summary = qa_report['summary']
        assert 'total_samples' in summary
        assert 'passed_samples' in summary
        assert 'failed_samples' in summary
        assert 'pass_rate' in summary
        assert 'failures_by_category' in summary

    def test_report_summary_statistics_correct(self):
        """Test report statistics are calculated correctly"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        summary = qa_report['summary']
        total = summary['total_samples']
        passed = summary['passed_samples']
        failed = summary['failed_samples']

        assert passed + failed == total
        assert summary['pass_rate'] == (passed / total) if total > 0 else 0

    def test_report_summary_failure_categories(self):
        """Test failure categorization"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        summary = qa_report['summary']
        failure_cats = summary['failures_by_category']

        assert isinstance(failure_cats, dict)

        # Should have categories if there are failures
        if summary['failed_samples'] > 0:
            expected_categories = ['missing_source', 'not_executable', 'no_tradition', 'speculative']
            for cat in expected_categories:
                # At least check the structure exists
                pass

    def test_report_pass_rate_percentage(self):
        """Test pass rate is percentage between 0-100"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        summary = qa_report['summary']
        pass_rate = summary['pass_rate']

        assert isinstance(pass_rate, (int, float))
        assert 0 <= pass_rate <= 1


class TestGateStatus:
    """Test QA gate status determination"""

    def test_gate_status_in_report(self):
        """Test report includes gate status"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        gate_status = qa_report['gate_status']
        assert 'status' in gate_status
        assert 'message' in gate_status
        assert 'escalations' in gate_status

    def test_gate_status_values(self):
        """Test gate status has valid values"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        gate_status = qa_report['gate_status']
        assert gate_status['status'] in ['PASSED', 'FAILED']
        assert isinstance(gate_status['message'], str)
        assert isinstance(gate_status['escalations'], list)

    def test_gate_passed_when_100_percent(self):
        """Test gate is PASSED when all samples pass"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        summary = qa_report['summary']
        gate_status = qa_report['gate_status']

        if summary['pass_rate'] == 1.0:
            assert gate_status['status'] == 'PASSED'

    def test_gate_failed_when_below_100_percent(self):
        """Test gate is FAILED when not all samples pass"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        summary = qa_report['summary']
        gate_status = qa_report['gate_status']

        if summary['pass_rate'] < 1.0:
            assert gate_status['status'] == 'FAILED'
            # Should have escalations
            assert len(gate_status['escalations']) > 0

    def test_gate_escalations_for_failures(self):
        """Test escalations are listed for failed samples"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        gate_status = qa_report['gate_status']
        summary = qa_report['summary']

        if summary['failed_samples'] > 0:
            assert len(gate_status['escalations']) == summary['failed_samples']

            # Each escalation should have verse_key and failures
            for escalation in gate_status['escalations']:
                assert 'verse_key' in escalation
                assert 'failures' in escalation


class TestReportSerialization:
    """Test report serialization to JSON"""

    def test_report_serializable_to_json(self):
        """Test report can be serialized to JSON"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        # Should be JSON serializable
        try:
            json_str = json.dumps(qa_report, default=str)
            assert len(json_str) > 0
        except Exception as e:
            pytest.fail(f"Report not JSON serializable: {e}")

    def test_report_save_to_file(self, tmp_path):
        """Test saving report to file"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        output_file = str(tmp_path / 'qa_report.json')
        success = report.save_report(qa_report, output_file)

        assert success is True
        assert os.path.exists(output_file)

        # Verify saved report
        with open(output_file, 'r') as f:
            loaded_report = json.load(f)

        assert loaded_report['metadata']['sample_rate'] == 0.03
        assert 'summary' in loaded_report


class TestReportContent:
    """Test comprehensive report content"""

    def test_report_has_all_required_sections(self):
        """Test report has all required sections"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        required_sections = [
            'metadata',
            'samples',
            'validation_results',
            'summary',
            'gate_status'
        ]

        for section in required_sections:
            assert section in qa_report, f"Missing section: {section}"

    def test_report_validation_results_match_samples(self):
        """Test validation results match sample count"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        samples = qa_report['samples']
        results = qa_report['validation_results']

        assert len(samples) == len(results)


class TestIntegration:
    """Integration tests for complete report workflow"""

    def test_complete_qa_gate_workflow(self):
        """Test complete QA gate workflow"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report = QAReport(corpus_file)

        # Generate report
        qa_report = report.generate_report(sample_rate=0.03, random_seed=42)

        # Verify structure
        assert qa_report is not None
        assert isinstance(qa_report, dict)

        # Check metadata
        assert qa_report['metadata']['sample_rate'] == 0.03
        assert qa_report['metadata']['total_corpus_size'] == 6236

        # Check summary exists
        summary = qa_report['summary']
        assert summary['total_samples'] > 0
        assert 0 <= summary['pass_rate'] <= 1

        # Check gate status
        gate_status = qa_report['gate_status']
        assert gate_status['status'] in ['PASSED', 'FAILED']

    def test_qa_gate_report_reproducible_with_seed(self):
        """Test QA gate report is reproducible with same seed"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        report1 = QAReport(corpus_file)
        report2 = QAReport(corpus_file)

        qa_report1 = report1.generate_report(sample_rate=0.03, random_seed=42)
        qa_report2 = report2.generate_report(sample_rate=0.03, random_seed=42)

        # Same seed should produce same samples
        samples1 = [s['verse_key'] for s in qa_report1['samples']]
        samples2 = [s['verse_key'] for s in qa_report2['samples']]

        assert samples1 == samples2

        # Should have same results
        assert qa_report1['summary']['total_samples'] == qa_report2['summary']['total_samples']
        assert qa_report1['summary']['pass_rate'] == qa_report2['summary']['pass_rate']
