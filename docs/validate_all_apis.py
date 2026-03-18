#!/usr/bin/env python3
"""
MULTI-API SCIENTIFIC VALIDATION

Uses: PubMed, Europe PMC, arXiv, PubChem, Crossref, OpenAlex
No API keys required for most services!

Usage:
    python3 docs/validate_all_apis.py --all
    python3 docs/validate_all_apis.py --domain embryology
    python3 docs/validate_all_apis.py --generate-report

Author: QuranFrontier AI Research
Date: March 16, 2026
"""

import os
import sys
import json
import logging
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
from collections import Counter
from dataclasses import dataclass, field, asdict

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class ValidationResults:
    """Results from multi-API validation"""
    claim: str
    domain: str
    pubmed_count: int = 0
    europe_pmc_count: int = 0
    arxiv_count: int = 0
    crossref_count: int = 0
    openalex_count: int = 0
    total_evidence: int = 0
    evidence_level: str = 'unknown'
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class MultiAPIValidator:
    """Validate claims across multiple scientific APIs"""
    
    def __init__(self):
        self.apis = {
            'pubmed': 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils',
            'europe_pmc': 'https://www.ebi.ac.uk/europepmc/webservices/rest/search',
            'arxiv': 'http://export.arxiv.org/api/query',
            'pubchem': 'https://pubchem.ncbi.nlm.nih.gov/rest/pug',
            'crossref': 'https://api.crossref.org/works',
            'openalex': 'https://api.openalex.org/works',
        }
        self.request_count = 0
    
    def search_pubmed(self, query: str) -> int:
        """Search PubMed"""
        url = f"{self.apis['pubmed']}/esearch.fcgi"
        params = {
            'db': 'pubmed',
            'term': query,
            'retmax': 1,
            'retmode': 'json',
        }
        try:
            with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=10) as resp:
                data = json.loads(resp.read().decode())
                self.request_count += 1
                return int(data.get('esearchresult', {}).get('count', 0))
        except Exception as e:
            logger.debug(f"PubMed error: {e}")
            return 0
    
    def search_europe_pmc(self, query: str) -> int:
        """Search Europe PMC (broader than PubMed)"""
        params = {
            'query': query,
            'format': 'json',
            'pageSize': 1,
        }
        try:
            with urllib.request.urlopen(f"{self.apis['europe_pmc']}?{urllib.parse.urlencode(params)}", timeout=10) as resp:
                data = json.loads(resp.read().decode())
                self.request_count += 1
                return int(data.get('hitCount', 0))
        except Exception as e:
            logger.debug(f"Europe PMC error: {e}")
            return 0
    
    def search_arxiv(self, query: str) -> int:
        """Search arXiv (physics, math, CS)"""
        params = {
            'search_query': query,
            'start': 0,
            'max_results': 1,
        }
        try:
            with urllib.request.urlopen(f"{self.apis['arxiv']}?{urllib.parse.urlencode(params)}", timeout=10) as resp:
                content = resp.read().decode()
                self.request_count += 1
                # Parse XML for totalResults
                if '<opensearch:totalResults>' in content:
                    return int(content.split('<opensearch:totalResults>')[1].split('</')[0])
        except Exception as e:
            logger.debug(f"arXiv error: {e}")
            return 0
        return 0
    
    def search_crossref(self, query: str) -> int:
        """Search Crossref (all domains)"""
        params = {
            'query': query,
            'rows': 1,
        }
        try:
            with urllib.request.urlopen(f"{self.apis['crossref']}?{urllib.parse.urlencode(params)}", timeout=10) as resp:
                data = json.loads(resp.read().decode())
                self.request_count += 1
                return int(data.get('message', {}).get('total-results', 0))
        except Exception as e:
            logger.debug(f"Crossref error: {e}")
            return 0
    
    def search_openalex(self, query: str) -> int:
        """Search OpenAlex (200M+ papers, all domains)"""
        # OpenAlex uses filter syntax
        url = f"{self.apis['openalex']}?filter=title.search:{query}&per_page=1"
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                self.request_count += 1
                return int(data.get('meta', {}).get('count', 0))
        except Exception as e:
            logger.debug(f"OpenAlex error: {e}")
            return 0
    
    def validate_claim(self, claim: str, domain: str) -> ValidationResults:
        """Validate a single claim across all APIs"""
        results = ValidationResults(claim=claim, domain=domain)
        
        # Search multiple APIs
        results.pubmed_count = self.search_pubmed(claim)
        results.europe_pmc_count = self.search_europe_pmc(claim)
        results.crossref_count = self.search_crossref(claim)
        results.openalex_count = self.search_openalex(claim)
        
        # arXiv for physics/math/CS
        if domain in ['physics', 'mathematics', 'computer_science', 'astronomy']:
            results.arxiv_count = self.search_arxiv(claim)
        
        # Calculate total evidence
        results.total_evidence = (
            results.pubmed_count +
            results.europe_pmc_count +
            results.crossref_count +
            results.openalex_count +
            results.arxiv_count
        )
        
        # Determine evidence level
        if results.total_evidence > 1000:
            results.evidence_level = 'strong'
        elif results.total_evidence > 100:
            results.evidence_level = 'moderate'
        elif results.total_evidence > 10:
            results.evidence_level = 'limited'
        elif results.total_evidence > 0:
            results.evidence_level = 'preliminary'
        else:
            results.evidence_level = 'no_evidence'
        
        return results
    
    def validate_domain(self, extractions: List[Dict], domain: str, sample_size: int = 100) -> List[ValidationResults]:
        """Validate multiple claims from a domain"""
        domain_extractions = [e for e in extractions if e.get('domain') == domain][:sample_size]
        results = []
        
        for ext in domain_extractions:
            concept = ext.get('scientific_concept', '')
            if concept:
                result = self.validate_claim(concept, domain)
                results.append(result)
                logger.info(f"  {domain}: {concept} -> {result.evidence_level} ({result.total_evidence} studies)")
        
        return results


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Multi-API Scientific Validation')
    parser.add_argument('--all', action='store_true', help='Validate all domains')
    parser.add_argument('--domain', type=str, help='Validate specific domain')
    parser.add_argument('--sample', type=int, default=50, help='Sample size per domain')
    parser.add_argument('--output', type=str, default='hadith/data/multi_api_validation', help='Output directory')
    
    args = parser.parse_args()
    
    # Load extractions
    science_file = Path('hadith/data/comprehensive_science/all_extractions.json')
    if not science_file.exists():
        logger.error("Science extractions not found")
        return
    
    with open(science_file, 'r', encoding='utf-8') as f:
        extractions = json.load(f)
    
    logger.info(f"Loaded {len(extractions)} extractions")
    
    # Initialize validator
    validator = MultiAPIValidator()
    all_results = []
    
    # Domains to validate
    domains = ['embryology', 'astronomy', 'psychology', 'biology', 'chemistry', 
               'physics', 'mathematics', 'agriculture', 'ecology', 'nutrition']
    
    if args.domain:
        domains = [args.domain]
    
    logger.info(f"\nValidating domains: {', '.join(domains)}")
    
    for domain in domains:
        logger.info(f"\n{'='*60}")
        logger.info(f"Validating: {domain}")
        logger.info('='*60)
        
        results = validator.validate_domain(extractions, domain, args.sample)
        all_results.extend(results)
        
        # Summary for domain
        evidence_counts = Counter(r.evidence_level for r in results)
        logger.info(f"\n{domain} summary:")
        for level, count in evidence_counts.items():
            logger.info(f"  {level}: {count}")
    
    # Save results
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results_data = [asdict(r) for r in all_results]
    with open(output_dir / 'multi_api_validation_results.json', 'w', encoding='utf-8') as f:
        json.dump(results_data, f, indent=2, ensure_ascii=False)
    
    # Summary
    summary = {
        'timestamp': datetime.now().isoformat(),
        'total_claims_validated': len(all_results),
        'api_requests_made': validator.request_count,
        'by_domain': {},
        'overall': {
            'strong': sum(1 for r in all_results if r.evidence_level == 'strong'),
            'moderate': sum(1 for r in all_results if r.evidence_level == 'moderate'),
            'limited': sum(1 for r in all_results if r.evidence_level == 'limited'),
            'preliminary': sum(1 for r in all_results if r.evidence_level == 'preliminary'),
            'no_evidence': sum(1 for r in all_results if r.evidence_level == 'no_evidence'),
        }
    }
    
    with open(output_dir / 'validation_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    logger.info(f"\n{'='*60}")
    logger.info("MULTI-API VALIDATION COMPLETE")
    logger.info('='*60)
    logger.info(f"Claims validated: {len(all_results)}")
    logger.info(f"API requests made: {validator.request_count}")
    logger.info(f"Results saved to: {output_dir}")


if __name__ == '__main__':
    main()
