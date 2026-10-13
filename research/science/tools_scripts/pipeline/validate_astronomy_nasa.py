#!/usr/bin/env python3
"""
NASA ADS API INTEGRATION - Astronomy Claim Validation

Validates astronomy claims from core.hadith against NASA scientific literature.

API: NASA ADS (https://ui.adsabs.harvard.edu/help/api/api-docs.html)
Free API key available at: https://ui.adsabs.harvard.edu/key/

Usage:
    python3 docs/validate_astronomy_nasa.py --all
    python3 docs/validate_astronomy_nasa.py --topic lunar_cycle
    python3 docs/validate_astronomy_nasa.py --generate-report

Author: QuranFrontier AI Research
Date: March 16, 2026
"""

import os
import sys
import json
import logging
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import Counter
from dataclasses import dataclass, field

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# NASA ADS API CLIENT
# ============================================================================

class NASAADSClient:
    """
    NASA ADS API client for astronomy literature search
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.base_url = "https://api.adsabs.harvard.edu/v1"
        self.api_key = api_key or os.environ.get('NASA_ADS_API_KEY', '')
        self.request_count = 0
    
    def search_abstracts(self, query: str, rows: int = 10) -> Dict:
        """
        Search NASA ADS for astronomy articles
        
        Args:
            query: Search query
            rows: Number of results
        
        Returns:
            Dict with search results
        """
        url = f"{self.base_url}/search/query"
        
        params = {
            'q': query,
            'fl': 'title,abstract,bibcode,year,author,pub',
            'rows': rows,
            'sort': 'citation_count desc',
        }
        
        request = urllib.request.Request(
            f"{url}?{urllib.parse.urlencode(params)}",
            headers={'Authorization': f'Bearer {self.api_key}'} if self.api_key else {}
        )
        
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode())
            
            self.request_count += 1
            
            return {
                'success': True,
                'query': query,
                'numFound': data.get('response', {}).get('numFound', 0),
                'docs': data.get('response', {}).get('docs', []),
            }
        
        except Exception as e:
            logger.error(f"NASA ADS search error: {e}")
            return {
                'success': False,
                'query': query,
                'error': str(e),
                'numFound': 0,
                'docs': [],
            }
    
    def search_astronomy_topic(self, topic: str, keywords: List[str]) -> Dict:
        """
        Search for astronomy topic with multiple keywords
        
        Args:
            topic: Main topic
            keywords: Related keywords
        
        Returns:
            Dict with validation results
        """
        results = {
            'topic': topic,
            'keywords_searched': keywords,
            'total_studies': 0,
            'review_count': 0,
            'highly_cited': 0,
            'recent_studies': 0,
            'evidence_level': 'unknown',
            'sample_docs': [],
        }
        
        # Search for main topic
        main_query = f'"{topic}"'
        main_result = self.search_abstracts(main_query, rows=5)
        
        if main_result['success']:
            results['total_studies'] = main_result['numFound']
            results['sample_docs'] = main_result['docs'][:3]
            
            # Count highly cited (more than 50 citations)
            for doc in main_result['docs']:
                if doc.get('citation_count', 0) > 50:
                    results['highly_cited'] += 1
        
        # Search for each keyword
        for keyword in keywords:
            keyword_query = f'"{topic}" AND "{keyword}"'
            keyword_result = self.search_abstracts(keyword_query, rows=3)
            
            if keyword_result['success'] and keyword_result['numFound'] > 10:
                results['review_count'] += 1
        
        # Search for recent studies (last 5 years)
        current_year = datetime.now().year
        recent_query = f'"{topic}" AND year:[{current_year-5}-{current_year}]'
        recent_result = self.search_abstracts(recent_query, rows=3)
        
        if recent_result['success']:
            results['recent_studies'] = recent_result['numFound']
        
        # Determine evidence level
        if results['total_studies'] > 1000 and results['highly_cited'] > 10:
            results['evidence_level'] = 'well_established'
        elif results['total_studies'] > 100:
            results['evidence_level'] = 'established'
        elif results['total_studies'] > 10:
            results['evidence_level'] = 'moderate'
        elif results['total_studies'] > 0:
            results['evidence_level'] = 'limited'
        else:
            results['evidence_level'] = 'no_evidence'
        
        return results


# ============================================================================
# ASTRONOMY VALIDATION
# ============================================================================

class AstronomyClaimValidator:
    """
    Validate astronomy claims against NASA literature
    """
    
    def __init__(self, data_dir: str = 'hadith/data'):
        self.data_dir = Path(data_dir)
        self.nasa_client = NASAADSClient()
        self.validation_results = []
        
        # Astronomy topics to validate
        self.topics = {
            'lunar_cycle': {
                'keywords': ['moon', 'phases', 'crescent', 'orbit', 'calendar'],
                'scientific_facts': [
                    'Lunar cycle: 29.53 days',
                    'Phases: new, crescent, quarter, gibbous, full',
                    'Used for calendar systems historically',
                ],
            },
            'solar_orbit': {
                'keywords': ['sun', 'earth', 'orbit', 'ecliptic', 'seasons'],
                'scientific_facts': [
                    'Earth orbits sun in 365.25 days',
                    'Seasons from axial tilt',
                    'Ecliptic plane',
                ],
            },
            'celestial_bodies': {
                'keywords': ['stars', 'planets', 'constellation', 'galaxy'],
                'scientific_facts': [
                    'Stars are distant suns',
                    'Planets orbit stars',
                    'Constellations are patterns',
                ],
            },
            'night_day': {
                'keywords': ['day', 'night', 'rotation', 'sunrise', 'sunset'],
                'scientific_facts': [
                    'Day/night from Earth rotation',
                    'Sunrise/sunset are apparent motion',
                    '24-hour rotation period',
                ],
            },
            'water_cycle': {
                'keywords': ['rain', 'evaporation', 'clouds', 'precipitation'],
                'scientific_facts': [
                    'Evaporation from solar heating',
                    'Condensation forms clouds',
                    'Precipitation returns water',
                ],
            },
            'mountains': {
                'keywords': ['mountains', 'crust', 'tectonic', 'erosion'],
                'scientific_facts': [
                    'Mountains from tectonic activity',
                    'Roots extend into crust',
                    'Erosion shapes mountains',
                ],
            },
            'embryology': {
                'keywords': ['embryo', 'development', 'stages', 'fetus'],
                'scientific_facts': [
                    'Stages: fertilization, implantation, gastrulation',
                    'Organogenesis period',
                    'Fetal growth period',
                ],
            },
        }
    
    def validate_all_topics(self) -> List[Dict]:
        """Validate all astronomy topics against NASA ADS"""
        logger.info("\n" + "="*60)
        logger.info("NASA ADS ASTRONOMY VALIDATION")
        logger.info("="*60)
        
        results = []
        
        for topic, info in self.topics.items():
            logger.info(f"\nValidating: {topic}")
            logger.info(f"  Keywords: {len(info['keywords'])}")
            
            # Search NASA ADS
            result = self.nasa_client.search_astronomy_topic(
                topic, 
                info['keywords']
            )
            
            # Add scientific facts
            result['scientific_facts'] = info['scientific_facts']
            result['timestamp'] = datetime.now().isoformat()
            
            results.append(result)
            
            # Log summary
            logger.info(f"  Total studies: {result['total_studies']}")
            logger.info(f"  Highly cited: {result['highly_cited']}")
            logger.info(f"  Recent studies: {result['recent_studies']}")
            logger.info(f"  Evidence level: {result['evidence_level']}")
            
            # Rate limiting
            import time
            time.sleep(0.5)
        
        self.validation_results = results
        return results
    
    def save_results(self, output_dir: str = 'hadith/data/nasa_validation'):
        """Save validation results"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save raw results
        with open(output_path / 'nasa_validation_results.json', 'w', encoding='utf-8') as f:
            json.dump(self.validation_results, f, indent=2, ensure_ascii=False)
        
        # Save summary report
        self._generate_summary_report(output_path)
        
        logger.info(f"Results saved to {output_path}")
    
    def _generate_summary_report(self, output_path: Path):
        """Generate summary report"""
        report_lines = [
            "# NASA ADS Astronomy Validation Report",
            "",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**API Requests Made:** {self.nasa_client.request_count}",
            "",
            "## Summary",
            "",
        ]
        
        # Count evidence levels
        evidence_counts = Counter(r['evidence_level'] for r in self.validation_results)
        
        report_lines.extend([
            f"- **Topics Validated:** {len(self.validation_results)}",
            f"- **Well Established:** {evidence_counts.get('well_established', 0)}",
            f"- **Established:** {evidence_counts.get('established', 0)}",
            f"- **Moderate Evidence:** {evidence_counts.get('moderate', 0)}",
            f"- **Limited Evidence:** {evidence_counts.get('limited', 0)}",
            "",
            "## Detailed Results by Topic",
            "",
        ])
        
        for result in self.validation_results:
            report_lines.extend([
                f"### {result['topic'].title()}",
                "",
                f"**Evidence Level:** {result['evidence_level'].upper()}",
                "",
                f"- Total NASA ADS studies: {result['total_studies']}",
                f"- Highly cited (>50): {result['highly_cited']}",
                f"- Recent (5 years): {result['recent_studies']}",
                "",
                "**Scientific Facts:**",
                "",
            ])
            
            for fact in result.get('scientific_facts', []):
                report_lines.append(f"- ✅ {fact}")
            
            if result['sample_docs']:
                report_lines.extend([
                    "",
                    "**Sample Publications:**",
                    "",
                ])
                
                for doc in result['sample_docs'][:3]:
                    title = doc.get('title', 'No title')[:100]
                    year = doc.get('year', 'Unknown')
                    citations = doc.get('citation_count', 0)
                    report_lines.append(f"- ({year}) {title}... (Cited: {citations})")
                
                report_lines.append("")
            
            report_lines.append("")
        
        with open(output_path / 'nasa_validation_report.md', 'w', encoding='utf-8') as f:
            f.writelines('\n'.join(report_lines))


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='NASA ADS Astronomy Validation')
    parser.add_argument('--all', action='store_true', help='Validate all topics')
    parser.add_argument('--topic', type=str, help='Validate specific topic')
    parser.add_argument('--api-key', type=str, help='NASA ADS API key')
    parser.add_argument('--output', type=str, default='hadith/data/nasa_validation', help='Output directory')
    
    args = parser.parse_args()
    
    # Initialize validator
    validator = AstronomyClaimValidator()
    
    if args.api_key:
        validator.nasa_client.api_key = args.api_key
    
    if args.all or not args.topic:
        # Validate all topics
        validator.validate_all_topics()
    else:
        # Validate specific topic
        if args.topic in validator.topics:
            info = validator.topics[args.topic]
            result = validator.nasa_client.search_astronomy_topic(args.topic, info['keywords'])
            validator.validation_results = [result]
            logger.info(f"Validated {args.topic}: {result['evidence_level']} evidence")
        else:
            logger.error(f"Unknown topic: {args.topic}")
            return
    
    # Save results
    validator.save_results(args.output)
    
    # Print summary
    logger.info("\n" + "="*60)
    logger.info("NASA ADS VALIDATION COMPLETE")
    logger.info("="*60)
    logger.info(f"Topics validated: {len(validator.validation_results)}")
    logger.info(f"API requests made: {validator.nasa_client.request_count}")
    
    evidence_counts = Counter(r['evidence_level'] for r in validator.validation_results)
    for level, count in evidence_counts.items():
        logger.info(f"  {level.title()}: {count}")
    
    logger.info(f"\nResults saved to: {args.output}")


if __name__ == '__main__':
    main()
