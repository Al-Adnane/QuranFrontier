#!/usr/bin/env python3
"""
PUBMED API INTEGRATION - Medicine Claim Validation

Validates medicine claims from core.hadith against PubMed scientific literature.

API: NCBI E-utilities (https://www.ncbi.nlm.nih.gov/books/NBK25501/)
No API key required for basic usage (rate limited to 3 requests/second)

Usage:
    python3 docs/validate_medicine_pubmed.py --all
    python3 docs/validate_medicine_pubmed.py --substance honey
    python3 docs/validate_medicine_pubmed.py --generate-report

Author: QuranFrontier AI Research
Date: March 16, 2026
"""

import os
import sys
import json
import logging
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict, Counter
from dataclasses import dataclass, field, asdict

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# PUBMED API CLIENT
# ============================================================================

class PubMedAPIClient:
    """
    NCBI PubMed API client for literature search
    """
    
    def __init__(self, email: str = "quranfrontier@example.com"):
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
        self.email = email
        self.tool = "QuranFrontierScienceValidation"
        self.request_count = 0
    
    def search_pubmed(self, query: str, max_results: int = 20) -> Dict:
        """
        Search PubMed for scientific articles
        
        Args:
            query: Search query (MeSH terms, keywords, etc.)
            max_results: Maximum number of results to return
        
        Returns:
            Dict with search results
        """
        params = {
            'db': 'pubmed',
            'term': query,
            'retmax': max_results,
            'retmode': 'json',
            'email': self.email,
            'tool': self.tool,
        }
        
        url = f"{self.base_url}/esearch.fcgi?{urllib.parse.urlencode(params)}"
        
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                data = json.loads(response.read().decode())
            
            self.request_count += 1
            
            return {
                'success': True,
                'query': query,
                'count': int(data.get('esearchresult', {}).get('count', 0)),
                'ids': data.get('esearchresult', {}).get('idlist', []),
            }
        
        except Exception as e:
            logger.error(f"PubMed search error: {e}")
            return {
                'success': False,
                'query': query,
                'error': str(e),
                'count': 0,
                'ids': [],
            }
    
    def fetch_abstract(self, pmid: str) -> Dict:
        """
        Fetch abstract for a PubMed ID
        
        Args:
            pmid: PubMed ID
        
        Returns:
            Dict with abstract text
        """
        params = {
            'db': 'pubmed',
            'id': pmid,
            'retmode': 'json',
            'rettype': 'abstract',
            'email': self.email,
            'tool': self.tool,
        }
        
        url = f"{self.base_url}/esummary.fcgi?{urllib.parse.urlencode(params)}"
        
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                data = json.loads(response.read().decode())
            
            self.request_count += 1
            
            result = data.get('result', {})
            if pmid in result:
                return {
                    'success': True,
                    'pmid': pmid,
                    'title': result[pmid].get('title', ''),
                    'journal': result[pmid].get('fulljournalname', ''),
                    'pubdate': result[pmid].get('pubdate', ''),
                }
            
            return {'success': False, 'pmid': pmid, 'error': 'Not found'}
        
        except Exception as e:
            logger.error(f"PubMed abstract fetch error: {e}")
            return {'success': False, 'pmid': pmid, 'error': str(e)}
    
    def search_and_summarize(self, substance: str, effects: List[str]) -> Dict:
        """
        Search PubMed for substance and its effects
        
        Args:
            substance: Substance name (e.g., 'honey', 'Nigella sativa')
            effects: List of claimed effects
        
        Returns:
            Dict with validation results
        """
        results = {
            'substance': substance,
            'claimed_effects': effects,
            'validated_effects': [],
            'total_studies': 0,
            'review_articles': 0,
            'clinical_trials': 0,
            'evidence_level': 'unknown',
            'pmid_samples': [],
        }
        
        # Search for general substance
        general_query = f'"{substance}"[Title/Abstract] OR "{substance}"[MeSH Terms]'
        general_result = self.search_pubmed(general_query, max_results=5)
        
        if general_result['success']:
            results['total_studies'] = general_result['count']
            results['pmid_samples'] = general_result['ids'][:5]
        
        # Search for each claimed effect
        for effect in effects:
            effect_query = f'"{substance}" AND "{effect}"'
            effect_result = self.search_pubmed(effect_query, max_results=3)
            
            if effect_result['success'] and effect_result['count'] > 0:
                results['validated_effects'].append({
                    'effect': effect,
                    'study_count': effect_result['count'],
                    'status': 'supported' if effect_result['count'] >= 3 else 'limited_evidence',
                })
            else:
                results['validated_effects'].append({
                    'effect': effect,
                    'study_count': 0,
                    'status': 'no_direct_evidence',
                })
        
        # Search for review articles
        review_query = f'"{substance}" AND (review[Publication Type] OR systematic[Title/Abstract])'
        review_result = self.search_pubmed(review_query, max_results=3)
        
        if review_result['success']:
            results['review_articles'] = review_result['count']
        
        # Search for clinical trials
        trial_query = f'"{substance}" AND (clinical trial[Publication Type] OR randomized[Title/Abstract])'
        trial_result = self.search_pubmed(trial_query, max_results=3)
        
        if trial_result['success']:
            results['clinical_trials'] = trial_result['count']
        
        # Determine evidence level
        if results['review_articles'] >= 2 and results['clinical_trials'] >= 3:
            results['evidence_level'] = 'strong'
        elif results['review_articles'] >= 1 and results['clinical_trials'] >= 1:
            results['evidence_level'] = 'moderate'
        elif results['total_studies'] >= 10:
            results['evidence_level'] = 'limited'
        elif results['total_studies'] > 0:
            results['evidence_level'] = 'preliminary'
        else:
            results['evidence_level'] = 'no_evidence'
        
        return results


# ============================================================================
# MEDICINE VALIDATION
# ============================================================================

class MedicineClaimValidator:
    """
    Validate medicine claims against PubMed literature
    """
    
    def __init__(self, data_dir: str = 'hadith/data'):
        self.data_dir = Path(data_dir)
        self.pubmed_client = PubMedAPIClient()
        self.validation_results = []
        
        # Medicine substances to validate with claimed effects
        self.substances = {
            'honey': [
                'antibacterial',
                'wound healing',
                'antioxidant',
                'anti-inflammatory',
                'antimicrobial',
                'cough suppression',
            ],
            'Nigella sativa': [
                'immunomodulation',
                'anti-inflammatory',
                'antioxidant',
                'antimicrobial',
                'antidiabetic',
                'cardiovascular',
            ],
            'black seed': [
                'immunomodulation',
                'anti-inflammatory',
                'antioxidant',
            ],
            'olive oil': [
                'cardiovascular',
                'anti-inflammatory',
                'antioxidant',
                'metabolic',
                'Mediterranean diet',
            ],
            'dates': [
                'nutritional',
                'antioxidant',
                'prebiotic',
                'labor',
                'delivery',
            ],
            'cupping': [
                'pain relief',
                'blood flow',
                'traditional medicine',
            ],
            'hijama': [
                'pain relief',
                'traditional medicine',
            ],
            'ginger': [
                'anti-nausea',
                'anti-inflammatory',
                'digestive',
            ],
            'pomegranate': [
                'antioxidant',
                'cardiovascular',
                'anti-inflammatory',
            ],
            'fig': [
                'nutritional',
                'antioxidant',
                'digestive',
            ],
        }
    
    def validate_all_substances(self) -> List[Dict]:
        """Validate all medicine substances against PubMed"""
        logger.info("\n" + "="*60)
        logger.info("PUBMED MEDICINE VALIDATION")
        logger.info("="*60)
        
        results = []
        
        for substance, effects in self.substances.items():
            logger.info(f"\nValidating: {substance}")
            logger.info(f"  Claimed effects: {len(effects)}")
            
            # Search PubMed
            result = self.pubmed_client.search_and_summarize(substance, effects)
            
            # Add timestamp
            result['timestamp'] = datetime.now().isoformat()
            
            results.append(result)
            
            # Log summary
            logger.info(f"  Total studies: {result['total_studies']}")
            logger.info(f"  Review articles: {result['review_articles']}")
            logger.info(f"  Clinical trials: {result['clinical_trials']}")
            logger.info(f"  Evidence level: {result['evidence_level']}")
            logger.info(f"  Validated effects: {sum(1 for e in result['validated_effects'] if e['status'] == 'supported')}")
            
            # Rate limiting (PubMed allows 3 requests/second)
            import time
            time.sleep(0.5)
        
        self.validation_results = results
        return results
    
    def save_results(self, output_dir: str = 'hadith/data/pubmed_validation'):
        """Save validation results"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save raw results
        with open(output_path / 'pubmed_validation_results.json', 'w', encoding='utf-8') as f:
            json.dump(self.validation_results, f, indent=2, ensure_ascii=False)
        
        # Save summary report
        self._generate_summary_report(output_path)
        
        logger.info(f"Results saved to {output_path}")
    
    def _generate_summary_report(self, output_path: Path):
        """Generate summary report"""
        report_lines = [
            "# PubMed Medicine Validation Report",
            "",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**API Requests Made:** {self.pubmed_client.request_count}",
            "",
            "## Summary",
            "",
        ]
        
        # Count evidence levels
        evidence_counts = Counter(r['evidence_level'] for r in self.validation_results)
        
        report_lines.extend([
            f"- **Substances Validated:** {len(self.validation_results)}",
            f"- **Strong Evidence:** {evidence_counts.get('strong', 0)}",
            f"- **Moderate Evidence:** {evidence_counts.get('moderate', 0)}",
            f"- **Limited Evidence:** {evidence_counts.get('limited', 0)}",
            f"- **Preliminary Evidence:** {evidence_counts.get('preliminary', 0)}",
            f"- **No Evidence:** {evidence_counts.get('no_evidence', 0)}",
            "",
            "## Detailed Results by Substance",
            "",
        ])
        
        for result in self.validation_results:
            report_lines.extend([
                f"### {result['substance'].title()}",
                "",
                f"**Evidence Level:** {result['evidence_level'].upper()}",
                "",
                f"- Total PubMed studies: {result['total_studies']}",
                f"- Review articles: {result['review_articles']}",
                f"- Clinical trials: {result['clinical_trials']}",
                "",
                "**Claimed Effects Validation:**",
                "",
            ])
            
            for effect in result['validated_effects']:
                status_icon = {
                    'supported': '✅',
                    'limited_evidence': '⚠️',
                    'no_direct_evidence': '❓',
                }.get(effect['status'], '❓')
                
                report_lines.append(
                    f"- {status_icon} {effect['effect']}: {effect['study_count']} studies ({effect['status']})"
                )
            
            if result['pmid_samples']:
                report_lines.extend([
                    "",
                    f"**Sample PubMed IDs:** {', '.join(result['pmid_samples'][:5])}",
                    "",
                    f"Search these PMIDs at: https://pubmed.ncbi.nlm.nih.gov/",
                    "",
                ])
            
            report_lines.append("")
        
        with open(output_path / 'pubmed_validation_report.md', 'w', encoding='utf-8') as f:
            f.writelines('\n'.join(report_lines))


def main():
    parser = argparse.ArgumentParser(description='PubMed Medicine Validation')
    parser.add_argument('--all', action='store_true', help='Validate all substances')
    parser.add_argument('--substance', type=str, help='Validate specific substance')
    parser.add_argument('--output', type=str, default='hadith/data/pubmed_validation', help='Output directory')
    
    args = parser.parse_args()
    
    # Initialize validator
    validator = MedicineClaimValidator()
    
    if args.all or not args.substance:
        # Validate all substances
        validator.validate_all_substances()
    else:
        # Validate specific substance
        if args.substance in validator.substances:
            effects = validator.substances[args.substance]
            result = validator.pubmed_client.search_and_summarize(args.substance, effects)
            validator.validation_results = [result]
            logger.info(f"Validated {args.substance}: {result['evidence_level']} evidence")
        else:
            logger.error(f"Unknown substance: {args.substance}")
            return
    
    # Save results
    validator.save_results(args.output)
    
    # Print summary
    logger.info("\n" + "="*60)
    logger.info("PUBMED VALIDATION COMPLETE")
    logger.info("="*60)
    logger.info(f"Substances validated: {len(validator.validation_results)}")
    logger.info(f"API requests made: {validator.pubmed_client.request_count}")
    
    evidence_counts = Counter(r['evidence_level'] for r in validator.validation_results)
    for level, count in evidence_counts.items():
        logger.info(f"  {level.title()}: {count}")
    
    logger.info(f"\nResults saved to: {args.output}")


if __name__ == '__main__':
    import argparse
    import time
    main()
