#!/usr/bin/env python3
"""
Run QA Validation Gate - Phase 5.5

Execute complete QA validation with 3% sampling and 4-point verification.

Usage:
    python3 -m quran.qa.run_qa_gate [--sample-rate 0.03] [--seed 42] [--output report.json]

Example:
    python3 -m quran.qa.run_qa_gate
    python3 -m quran.qa.run_qa_gate --sample-rate 0.05 --seed 123
"""

import argparse
import json
import os
import sys
from datetime import datetime

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from data.quran.qa.qa_report import QAReport


def main():
    """Run QA gate with specified parameters"""
    parser = argparse.ArgumentParser(
        description='Run QA Validation Gate for Quranic Corpus'
    )
    parser.add_argument(
        '--sample-rate',
        type=float,
        default=0.03,
        help='Sample rate (0.03 equals 3 percent, default: 0.03)'
    )
    parser.add_argument(
        '--seed',
        type=int,
        default=42,
        help='Random seed for reproducibility (default: 42)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='quran/qa/qa_gate_report.json',
        help='Output file for report (default: quran/qa/qa_gate_report.json)'
    )
    parser.add_argument(
        '--corpus',
        type=str,
        default='data/quran/corpus_extraction/output/complete_corpus.json',
        help='Corpus file path (default: quran/corpus_extraction/output/complete_corpus.json)'
    )

    args = parser.parse_args()

    # Validate arguments
    if not 0 < args.sample_rate <= 1:
        print(f"Error: sample-rate must be between 0 and 1, got {args.sample_rate}")
        return 1

    # Check corpus exists
    if not os.path.exists(args.corpus):
        print(f"Error: Corpus file not found: {args.corpus}")
        return 1

    print("=" * 70)
    print("QA VALIDATION GATE - PHASE 5.5")
    print("=" * 70)

    try:
        # Generate report
        print(f"\nGenerating QA report...")
        print(f"  Corpus: {args.corpus}")
        sample_rate_pct = args.sample_rate*100
        print(f"  Sample rate: {sample_rate_pct:.1f} percent")
        print(f"  Random seed: {args.seed}")

        report = QAReport(args.corpus)
        qa_report = report.generate_report(
            sample_rate=args.sample_rate,
            random_seed=args.seed
        )

        # Print summary
        summary = qa_report['summary']
        gate_status = qa_report['gate_status']

        print(f"\nValidation Results:")
        print(f"  Total samples: {summary['total_samples']}")
        print(f"  Passed: {summary['passed_samples']}")
        print(f"  Failed: {summary['failed_samples']}")
        pass_rate_pct = summary['pass_rate']*100
        print(f"  Pass rate: {pass_rate_pct:.2f} percent")

        if summary['failures_by_category']:
            print(f"\nFailure Categories:")
            for cat, count in summary['failures_by_category'].items():
                if count > 0:
                    print(f"  {cat}: {count}")

        print(f"\nGate Status: {gate_status['status']}")
        print(f"  {gate_status['message']}")

        if gate_status['escalations']:
            print(f"\nEscalations ({len(gate_status['escalations'])}):")
            for esc in gate_status['escalations'][:5]:
                print(f"  {esc['verse_key']}: {', '.join(esc['failures'])}")
            if len(gate_status['escalations']) > 5:
                print(f"  ... and {len(gate_status['escalations'])-5} more")

        # Save report
        print(f"\nSaving report to {args.output}...")
        success = report.save_report(qa_report, args.output)

        if success:
            print(f"✓ Report saved successfully")
        else:
            print(f"✗ Failed to save report")
            return 1

        print("\n" + "=" * 70)

        # Return appropriate exit code
        if gate_status['status'] == 'PASSED':
            print("✓ QA GATE PASSED")
            return 0
        else:
            print("✗ QA GATE FAILED")
            return 1

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
