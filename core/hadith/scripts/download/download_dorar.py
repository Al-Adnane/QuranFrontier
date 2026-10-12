"""
Dorar.net API Integration Module

Integrates dorar.net (الدرر السنية) hadith encyclopedia API
into the Hadith Mathematical Formalization system.

API Documentation:
- Official: https://dorar.net/dorar_api.json
- Article: https://dorar.net/article/389/

Author: QuranFrontier Team
Date: March 16, 2026
"""

import requests
import json
from typing import Dict, List, Optional, Any
from pathlib import Path
import logging
from urllib.parse import quote
import re
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DorarHadithClient:
    """
    Client for accessing dorar.net hadith database
    
    Two API options:
    1. Official API (direct from dorar.net)
    2. Enhanced Wrapper API (community-maintained with more features)
    """
    
    # Official API endpoint
    OFFICIAL_API_BASE = "https://dorar.net/dorar_api.json"
    
    # Community wrapper API endpoints (if available)
    WRAPPER_API_BASE = "https://dorar-api.onrender.com/api/v1"
    
    def __init__(self, use_wrapper: bool = False, language: str = "ar"):
        """
        Initialize Dorar API client
        
        Args:
            use_wrapper: Use community wrapper API (more features)
            language: Language preference ('ar' or 'en')
        """
        self.use_wrapper = use_wrapper
        self.language = language
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'QuranFrontier/1.0 (Hadith Mathematical Formalization)',
            'Accept': 'application/json',
            'Accept-Language': f'{language};q=1.0'
        })
        
        # Rate limiting
        self.request_count = 0
        self.max_requests_per_day = 100  # Wrapper API limit
    
    def search(
        self,
        query: str,
        page: int = 1,
        limit: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Search hadith database
        
        Args:
            query: Search term (Arabic recommended)
            page: Page number for pagination
            limit: Max results (default: 15 for official API)
        
        Returns:
            Dictionary with search results
        """
        if self.use_wrapper:
            return self._search_wrapper(query, page, limit)
        else:
            return self._search_official(query)
    
    def _search_official(self, query: str) -> Dict[str, Any]:
        """
        Search using official dorar.net API
        
        Returns 15 results per query
        """
        try:
            url = f"{self.OFFICIAL_API_BASE}?skey={quote(query)}"
            
            logger.info(f"Searching dorar.net for: {query}")
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse results
            results = self._parse_official_response(data, query)
            
            logger.info(f"Found {len(results)} hadiths")
            
            return {
                "query": query,
                "total": len(results),
                "page": 1,
                "results": results,
                "source": "dorar.net_official"
            }
            
        except Exception as e:
            logger.error(f"Error searching official API: {str(e)}")
            return {
                "query": query,
                "total": 0,
                "results": [],
                "error": str(e)
            }
    
    def _search_wrapper(
        self,
        query: str,
        page: int = 1,
        limit: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Search using community wrapper API
        
        More features: pagination, filtering, etc.
        """
        try:
            url = f"{self.WRAPPER_API_BASE}/hadith/search"
            params = {
                "value": query,
                "page": page
            }
            
            if limit:
                params["limit"] = min(limit, 30)  # Max 30 per request
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            logger.info(f"Found {data.get('count', 0)} hadiths via wrapper")
            
            return {
                "query": query,
                "total": data.get("count", 0),
                "page": page,
                "results": data.get("results", []),
                "source": "dorar.net_wrapper"
            }
            
        except Exception as e:
            logger.warning(f"Wrapper API failed, falling back to official: {str(e)}")
            return self._search_official(query)
    
    def _parse_official_response(
        self,
        data: Dict[str, Any],
        query: str
    ) -> List[Dict[str, Any]]:
        """
        Parse official API response
        
        The official API returns HTML-formatted hadiths
        """
        hadiths = []
        
        # The API returns results in various formats
        # Need to parse the JSON/HTML structure
        if isinstance(data, dict):
            results_key = None
            for key in ['results', 'data', 'hadiths', 'items']:
                if key in data:
                    results_key = key
                    break
            
            if results_key and isinstance(data[results_key], list):
                for item in data[results_key]:
                    hadith = self._parse_hadith_item(item, query)
                    if hadith:
                        hadiths.append(hadith)
        
        return hadiths
    
    def _parse_hadith_item(
        self,
        item: Any,
        query: str
    ) -> Optional[Dict[str, Any]]:
        """Parse individual hadith item"""
        try:
            if isinstance(item, str):
                # Parse HTML string
                return self._parse_hadith_html(item, query)
            elif isinstance(item, dict):
                # Already structured
                return self._structure_hadith_dict(item, query)
        except Exception as e:
            logger.warning(f"Error parsing hadith item: {str(e)}")
        
        return None
    
    def _parse_hadith_html(self, html: str, query: str) -> Dict[str, Any]:
        """
        Parse hadith from HTML format
        
        Expected structure includes:
        - Hadith text
        - Narrator
        - Authenticator
        - Source
        - Grade
        """
        soup = BeautifulSoup(html, 'html.parser')
        
        hadith = {
            "text": "",
            "narrator": "",
            "authenticator": "",
            "source": "",
            "reference": "",
            "grade": "",
            "grade_detail": ""
        }
        
        # Extract hadith text (usually in main content div)
        text_elem = soup.find('div', class_='hadith-text')
        if text_elem:
            hadith["text"] = text_elem.get_text(strip=True)
        else:
            # Fallback: use entire text
            hadith["text"] = soup.get_text(strip=True)[:500]
        
        # Extract narrator
        narrator_elem = soup.find('span', string=re.compile(r'الراوي'))
        if narrator_elem:
            hadith["narrator"] = narrator_elem.find_next_sibling().get_text(strip=True)
        
        # Extract authenticator
        auth_elem = soup.find('span', string=re.compile(r'المحدث'))
        if auth_elem:
            hadith["authenticator"] = auth_elem.find_next_sibling().get_text(strip=True)
        
        # Extract source
        source_elem = soup.find('span', string=re.compile(r'المصدر'))
        if source_elem:
            hadith["source"] = source_elem.find_next_sibling().get_text(strip=True)
        
        # Extract grade
        grade_elem = soup.find('span', string=re.compile(r'الحكم'))
        if grade_elem:
            grade_text = grade_elem.find_next_sibling().get_text(strip=True)
            hadith["grade"] = self._extract_grade(grade_text)
            hadith["grade_detail"] = grade_text
        
        # Generate ID
        hadith["id"] = f"dorar_{abs(hash(hadith['text'][:50]))}"
        
        return hadith
    
    def _extract_grade(self, grade_text: str) -> str:
        """Extract standardized grade from grade text"""
        grade_mapping = {
            "صحيح": "Sahih",
            "صحيح لغيره": "Sahih lighayrihi",
            "حسن": "Hasan",
            "حسن لغيره": "Hasan lighayrihi",
            "ضعيف": "Da'if",
            "ضعيف جداً": "Da'if jiddan",
            "منكر": "Munkar",
            "موضوع": "Mawdu'",
            "باطل": "Batil",
            "أثر": "Athar"
        }
        
        for arabic, english in grade_mapping.items():
            if arabic in grade_text:
                return english
        
        return "Unknown"
    
    def _structure_hadith_dict(
        self,
        item: Dict[str, Any],
        query: str
    ) -> Dict[str, Any]:
        """Structure already-parsed hadith dictionary"""
        return {
            "id": item.get("id", f"dorar_{abs(hash(str(item)))}"),
            "text": item.get("text", item.get("content", "")),
            "narrator": item.get("narrator", ""),
            "authenticator": item.get("authenticator", item.get("scholar", "")),
            "source": item.get("source", item.get("collection", "")),
            "reference": item.get("reference", item.get("number", "")),
            "grade": item.get("grade", item.get("authenticity", "Unknown")),
            "grade_detail": item.get("grade_detail", ""),
            "query": query
        }
    
    def get_hadith_by_id(self, hadith_id: str) -> Optional[Dict[str, Any]]:
        """
        Get specific hadith by ID
        
        Args:
            hadith_id: Hadith identifier
        
        Returns:
            Hadith dictionary or None
        """
        if self.use_wrapper:
            try:
                url = f"{self.WRAPPER_API_BASE}/hadith/{hadith_id}"
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                logger.error(f"Error getting hadith by ID: {str(e)}")
                return None
        else:
            logger.warning("get_hadith_by_id requires wrapper API")
            return None
    
    def get_similar_hadiths(self, hadith_id: str) -> List[Dict[str, Any]]:
        """
        Get hadiths similar to given hadith
        
        Args:
            hadith_id: Reference hadith ID
        
        Returns:
            List of similar hadiths
        """
        if self.use_wrapper:
            try:
                url = f"{self.WRAPPER_API_BASE}/hadith/similar/{hadith_id}"
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                return response.json().get("results", [])
            except Exception as e:
                logger.error(f"Error getting similar hadiths: {str(e)}")
                return []
        else:
            logger.warning("get_similar_hadiths requires wrapper API")
            return []
    
    def get_transmission_chains(self, hadith_id: str) -> List[Dict[str, Any]]:
        """
        Get transmission chains (usul) for hadith
        
        Args:
            hadith_id: Hadith ID
        
        Returns:
            List of transmission chains
        """
        if self.use_wrapper:
            try:
                url = f"{self.WRAPPER_API_BASE}/hadith/usul/{hadith_id}"
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                return response.json().get("chains", [])
            except Exception as e:
                logger.error(f"Error getting transmission chains: {str(e)}")
                return []
        else:
            logger.warning("get_transmission_chains requires wrapper API")
            return []
    
    def get_commentary(self, hadith_id: str) -> Optional[Dict[str, Any]]:
        """
        Get scholarly commentary/explanation for hadith
        
        Args:
            hadith_id: Hadith ID
        
        Returns:
            Commentary dictionary
        """
        if self.use_wrapper:
            try:
                url = f"{self.WRAPPER_API_BASE}/sharh/{hadith_id}"
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                logger.error(f"Error getting commentary: {str(e)}")
                return None
        else:
            logger.warning("get_commentary requires wrapper API")
            return None
    
    def download_by_topic(
        self,
        topic: str,
        max_pages: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Download all hadiths for a topic
        
        Args:
            topic: Topic to search for
            max_pages: Maximum pages to fetch
        
        Returns:
            List of all hadiths found
        """
        all_hadiths = []
        
        for page in range(1, max_pages + 1):
            logger.info(f"Fetching page {page} for topic: {topic}")
            
            results = self.search(topic, page=page)
            
            if not results.get("results"):
                logger.info(f"No more results at page {page}")
                break
            
            all_hadiths.extend(results["results"])
            
            # Stop if we got fewer results than page size
            if len(results["results"]) < 15:
                break
        
        logger.info(f"Downloaded {len(all_hadiths)} hadiths for topic: {topic}")
        
        return all_hadiths
    
    def save_to_json(
        self,
        hadiths: List[Dict[str, Any]],
        output_file: str
    ) -> Path:
        """
        Save hadiths to JSON file
        
        Args:
            hadiths: List of hadith dictionaries
            output_file: Output file path
        
        Returns:
            Path to saved file
        """
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(hadiths, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Saved {len(hadiths)} hadiths to {output_path}")
        
        return output_path


class DorarTopicDownloader:
    """
    Download hadiths by Islamic topics from dorar.net
    """
    
    def __init__(self, output_dir: str = "hadith/data/dorar"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.client = DorarHadithClient()
        
        # Common Islamic topics
        self.topics = {
            "faith": ["إيمان", "عقيدة", "توحيد"],
            "prayer": ["صلاة", "قيام", "ركوع", "سجود"],
            "fasting": ["صوم", "صيام", "رمضان"],
            "zakat": ["زكاة", "صدقة", "إنفاق"],
            "hajj": ["حج", "عمرة", "طواف", "سعي"],
            "quran": ["قرآن", "قراءة", "تلاوة"],
            "ethics": ["أخلاق", "آداب", "بر"],
            "family": ["نكاح", "زواج", "طلاق", "ولد"],
            "transactions": ["بيع", "شراء", "تجارة", "مال"],
            "jihad": ["جهاد", "قتال", "شهادة"]
        }
    
    def download_all_topics(
        self,
        max_pages_per_topic: int = 5
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Download hadiths for all predefined topics
        
        Args:
            max_pages_per_topic: Max pages to fetch per topic
        
        Returns:
            Dictionary mapping topic to hadiths
        """
        all_results = {}
        
        for topic_en, topic_ar_list in self.topics.items():
            logger.info(f"\n{'='*60}")
            logger.info(f"Downloading topic: {topic_en}")
            logger.info(f"{'='*60}")
            
            topic_hadiths = []
            
            for topic_ar in topic_ar_list:
                hadiths = self.client.download_by_topic(
                    topic_ar,
                    max_pages=max_pages_per_topic
                )
                topic_hadiths.extend(hadiths)
            
            # Remove duplicates
            seen_texts = set()
            unique_hadiths = []
            for hadith in topic_hadiths:
                text = hadith.get("text", "")[:100]
                if text not in seen_texts:
                    seen_texts.add(text)
                    unique_hadiths.append(hadith)
            
            all_results[topic_en] = unique_hadiths
            
            # Save per topic
            output_file = self.output_dir / f"dorar_{topic_en}.json"
            self.client.save_to_json(unique_hadiths, output_file)
            
            logger.info(f"✓ Saved {len(unique_hadiths)} hadiths for {topic_en}")
        
        # Save combined results
        all_hadiths = []
        for hadiths in all_results.values():
            all_hadiths.extend(hadiths)
        
        combined_file = self.output_dir / "dorar_all_topics.json"
        self.client.save_to_json(all_hadiths, combined_file)
        
        logger.info(f"\n✓ Total: {len(all_hadiths)} hadiths across {len(self.topics)} topics")
        
        return all_results


def integrate_with_dorar(
    output_dir: str = "hadith/data/dorar",
    topics: bool = True,
    custom_searches: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Main integration function for dorar.net
    
    Args:
        output_dir: Output directory
        topics: Download by topics
        custom_searches: Additional custom search queries
    
    Returns:
        Summary dictionary
    """
    logger.info("="*60)
    logger.info("Dorar.net Integration")
    logger.info("="*60)
    
    results = {
        "timestamp": datetime.now().isoformat(),
        "source": "dorar.net",
        "downloads": {}
    }
    
    # Download by topics
    if topics:
        downloader = DorarTopicDownloader(output_dir)
        topic_results = downloader.download_all_topics(max_pages_per_topic=3)
        results["downloads"]["topics"] = {
            topic: len(hadiths)
            for topic, hadiths in topic_results.items()
        }
    
    # Custom searches
    if custom_searches:
        client = DorarHadithClient()
        custom_results = []
        
        for query in custom_searches:
            logger.info(f"Custom search: {query}")
            results = client.search(query)
            custom_results.extend(results.get("results", []))
        
        # Save custom results
        if custom_results:
            custom_file = Path(output_dir) / "dorar_custom_searches.json"
            client.save_to_json(custom_results, custom_file)
            results["downloads"]["custom"] = len(custom_results)
    
    # Save summary
    summary_file = Path(output_dir) / "dorar_download_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"\n✓ Dorar.net integration complete!")
    logger.info(f"  Output directory: {output_dir}")
    
    return results


if __name__ == "__main__":
    import argparse
    from datetime import datetime
    
    parser = argparse.ArgumentParser(description="Dorar.net Hadith Integration")
    parser.add_argument(
        "--output",
        default="hadith/data/dorar",
        help="Output directory"
    )
    parser.add_argument(
        "--topics",
        action="store_true",
        help="Download by Islamic topics"
    )
    parser.add_argument(
        "--search",
        nargs="+",
        help="Custom search queries"
    )
    parser.add_argument(
        "--use-wrapper",
        action="store_true",
        help="Use community wrapper API"
    )
    
    args = parser.parse_args()
    
    if args.use_wrapper:
        client = DorarHadithClient(use_wrapper=True)
    else:
        client = DorarHadithClient()
    
    # Run integration
    if args.topics or args.search:
        integrate_with_dorar(
            output_dir=args.output,
            topics=args.topics,
            custom_searches=args.search
        )
    else:
        # Default: download topics
        integrate_with_dorar(output_dir=args.output, topics=True)
