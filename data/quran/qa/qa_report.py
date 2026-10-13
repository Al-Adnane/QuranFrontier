"""
QA Report Generator - Complete QA gate validation.

Generates comprehensive QA reports with:
- 3% sampling of all extractions
- 4-point validation of each sample
- Pass/fail statistics
- Gate status (100% pass = PASSED, <100% = FAILED with escalations)
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any

from data.quran.qa.qa_sampler import QASampler
from data.quran.qa.qa_validator import QAValidator


class QAReport:
    """Generate comprehensive QA validation reports"""

    def __init__(self, corpus_file: str):
        """
        Initialize report generator.

        Args:
            corpus_file: Path to complete_corpus.json
        """
        self.corpus_file = corpus_file
        self.sampler = QASampler(corpus_file)
        self.validator = QAValidator()

    def generate_report(self, sample_rate: float = 0.03, random_seed: int = 42) -> Dict[str, Any]:
        """
        Generate complete QA validation report.

        Args:
            sample_rate: Percentage to sample (default 0.03 = 3%)
            random_seed: Random seed for reproducibility

        Returns:
            Complete QA report with metadata, samples, results, summary, and gate status
        """
        # Get samples
        samples = self.sampler.sample(sample_rate=sample_rate, random_seed=random_seed)

        # Validate each sample
        validation_results = self.validator.validate_batch(samples)

        # Create summary
        summary = self._create_summary(validation_results)

        # Determine gate status
        gate_status = self._determine_gate_status(validation_results, summary)

        # Build report
        report = {
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'sample_rate': sample_rate,
                'random_seed': random_seed,
                'total_corpus_size': len(self.sampler.verses),
                'sample_size': len(samples)
            },
            'samples': samples,
            'validation_results': validation_results,
            'summary': summary,
            'gate_status': gate_status
        }

        return report

    def _create_summary(self, validation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create summary statistics from validation results.

        Args:
            validation_results: List of validation results

        Returns:
            Summary dictionary with statistics
        """
        total_samples = len(validation_results)
        passed_samples = sum(1 for r in validation_results if r['overall_pass'])
        failed_samples = total_samples - passed_samples
        pass_rate = (passed_samples / total_samples) if total_samples > 0 else 0

        # Count failures by category
        failures_by_category = {
            'missing_source': 0,
            'not_executable': 0,
            'no_tradition': 0,
            'speculative': 0
        }

        for result in validation_results:
            for failure in result['failures']:
                if failure in failures_by_category:
                    failures_by_category[failure] += 1

        summary = {
            'total_samples': total_samples,
            'passed_samples': passed_samples,
            'failed_samples': failed_samples,
            'pass_rate': pass_rate,
            'failures_by_category': failures_by_category
        }

        return summary

    def _determine_gate_status(self, validation_results: List[Dict[str, Any]],
                              summary: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determine gate status and create escalations.

        Args:
            validation_results: List of validation results
            summary: Summary statistics

        Returns:
            Gate status with PASSED/FAILED and escalations
        """
        pass_rate = summary['pass_rate']

        # Gate requires 100% pass rate
        if pass_rate == 1.0:
            status = 'PASSED'
            message = f'QA Gate PASSED: All {summary["total_samples"]} samples passed 4-point validation'
            escalations = []
        else:
            status = 'FAILED'
            message = f'QA Gate FAILED: {summary["failed_samples"]} of {summary["total_samples"]} samples failed validation'

            # Create escalations for failed samples
            escalations = [
                {
                    'verse_key': result['verse_key'],
                    'failures': result['failures']
                }
                for result in validation_results
                if not result['overall_pass']
            ]

        gate_status = {
            'status': status,
            'message': message,
            'escalations': escalations
        }

        return gate_status

    def save_report(self, report: Dict[str, Any], output_file: str) -> bool:
        """
        Save report to JSON file.

        Args:
            report: Report dictionary to save
            output_file: Path to output file

        Returns:
            True if saved successfully, False otherwise
        """
        try:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Error saving report: {e}")
            return False
