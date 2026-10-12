"""
Enhanced Hadith Data Downloader

Integrates multiple sources:
- Sunnah.com (web scraping/API)
- HadeethEnc.com (IslamHouse API)
- GitHub repositories
- Open datasets

Author: QuranFrontier Team
Date: March 16, 2026
"""

import requests
import json
import asyncio
import aiohttp
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
import re
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SunnahComDownloader:
    """
    Downloader for Sunnah.com
    Note: Respect their terms of service and rate limits
    """
    
    def __init__(self, output_dir: str = "data/sunnah_com"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.base_url = "https://sunnah.com"
        self.session = None
        
        # Collections available on Sunnah.com
        self.collections = {
            "bukhari": "Sahih al-Bukhari",
            "muslim": "Sahih Muslim",
            "nasai": "Sunan an-Nasa'i",
            "abudawud": "Sunan Abi Dawud",
            "tirmidhi": "Jami` at-Tirmidhi",
            "ibnmajah": "Sunan Ibn Majah",
            "malik": "Muwatta Malik",
            "ahmad": "Musnad Ahmad",
            "darimi": "Sunan ad-Darimi",
            "40nawawi": "An-Nawawi's 40 Hadith",
            "riyadussalihin": "Riyad as-Salihin",
            "adab": "Al-Adab Al-Mufrad",
            "shamail": "Ash-Shama'il Al-Muhammadiyah",
            "bulugh": "Bulugh al-Maram",
            "hisn": "Hisn al-Muslim"
        }
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            headers={
                'User-Agent': 'Mozilla/5.0 (QuranFrontier Hadith Project)'
            }
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_collection_info(self, collection: str) -> Dict[str, Any]:
        """Get information about a collection"""
        url = f"{self.base_url}/{collection}"
        
        try:
            async with self.session.get(url, timeout=30) as response:
                if response.status == 200:
                    html = await response.text()
                    # Parse collection info
                    return self._parse_collection_info(html, collection)
                else:
                    logger.warning(f"Failed to get {collection}: HTTP {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"Error getting {collection}: {str(e)}")
            return {}
    
    def _parse_collection_info(self, html: str, collection: str) -> Dict[str, Any]:
        """Parse collection information from HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract hadith count
            count_text = soup.find(text=re.compile(r'\d+\s+hadith', re.IGNORECASE))
            hadith_count = None
            if count_text:
                match = re.search(r'(\d+)', count_text)
                if match:
                    hadith_count = int(match.group(1))
            
            return {
                "collection": collection,
                "name": self.collections.get(collection, collection),
                "hadith_count": hadith_count,
                "url": f"{self.base_url}/{collection}"
            }
        except Exception as e:
            logger.error(f"Error parsing collection info: {str(e)}")
            return {}
    
    async def search_hadith(self, query: str, collection: Optional[str] = None) -> List[Dict]:
        """
        Search hadith on Sunnah.com
        
        Args:
            query: Search query
            collection: Optional collection filter
        
        Returns:
            List of search results
        """
        url = f"{self.base_url}/search"
        params = {"q": query}
        
        if collection:
            params["collection"] = collection
        
        try:
            async with self.session.get(url, params=params, timeout=30) as response:
                if response.status == 200:
                    html = await response.text()
                    return self._parse_search_results(html)
                else:
                    logger.warning(f"Search failed: HTTP {response.status}")
                    return []
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return []
    
    def _parse_search_results(self, html: str) -> List[Dict]:
        """Parse search results from HTML"""
        results = []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Find hadith entries
            for item in soup.select('.actualHadithContainer'):
                hadith_data = {
                    "text": item.get_text(strip=True),
                    "collection": "",
                    "reference": ""
                }
                
                # Extract collection
                collection_elem = item.find_previous(class_='collection')
                if collection_elem:
                    hadith_data["collection"] = collection_elem.get_text(strip=True)
                
                # Extract reference
                ref_elem = item.find_previous(class_='hadith_reference')
                if ref_elem:
                    hadith_data["reference"] = ref_elem.get_text(strip=True)
                
                results.append(hadith_data)
            
            logger.info(f"Parsed {len(results)} search results")
            
        except Exception as e:
            logger.error(f"Error parsing search results: {str(e)}")
        
        return results
    
    async def download_all_collections_info(self) -> Dict[str, Dict]:
        """Download information for all collections"""
        logger.info("Downloading collection information from Sunnah.com...")
        
        collections_info = {}
        
        for collection in self.collections:
            logger.info(f"  Getting info for {collection}...")
            info = await self.get_collection_info(collection)
            if info:
                collections_info[collection] = info
            
            # Rate limiting - be respectful
            await asyncio.sleep(1)
        
        # Save to file
        output_file = self.output_dir / "collections_info.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(collections_info, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✓ Saved collection info to {output_file}")
        
        return collections_info


class HadeethEncDownloader:
    """
    Downloader for HadeethEnc.com (IslamHouse API)
    GitHub: github.com/IslamHouse-API
    """
    
    def __init__(self, output_dir: str = "data/hadeethenc"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.github_api_base = "https://api.github.com/repos/IslamHouse-API"
        self.session = None
        
        # Supported languages (73+)
        self.languages = [
            "ar", "en", "ur", "es", "id", "ug", "bn", "fr", "tr", "ru",
            "bs", "si", "hi", "zh", "fa", "vi", "tl", "ku", "ha", "pt",
            "ml", "te", "sw", "ta", "my", "th", "de", "ja", "ps", "as"
        ]
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_available_datasets(self) -> List[Dict]:
        """Get available datasets from IslamHouse API"""
        logger.info("Fetching available datasets from IslamHouse API...")
        
        try:
            # Check GitHub API for repositories
            url = f"{self.github_api_base}/repos"
            
            async with self.session.get(url, timeout=30) as response:
                if response.status == 200:
                    repos = await response.json()
                    return [
                        {
                            "name": repo["name"],
                            "url": repo["html_url"],
                            "description": repo.get("description", ""),
                            "size": repo.get("size", 0)
                        }
                        for repo in repos
                    ]
                else:
                    logger.warning(f"GitHub API returned {response.status}")
                    return []
        except Exception as e:
            logger.error(f"Error fetching datasets: {str(e)}")
            return []
    
    async def download_hadith_excel(self, language: str = "ar") -> Optional[Path]:
        """
        Download hadith Excel file for a language
        
        Args:
            language: Language code (e.g., 'ar', 'en')
        
        Returns:
            Path to downloaded file
        """
        logger.info(f"Downloading Excel file for {language}...")
        
        # Note: Actual download URL would need to be obtained from HadeethEnc.com
        # This is a placeholder structure
        download_url = f"https://hadeethenc.com/{language}/download/excel"
        
        try:
            async with self.session.get(download_url, timeout=60) as response:
                if response.status == 200:
                    output_file = self.output_dir / f"hadeethenc_{language}.xlsx"
                    
                    content = await response.read()
                    with open(output_file, 'wb') as f:
                        f.write(content)
                    
                    logger.info(f"✓ Downloaded Excel: {output_file}")
                    return output_file
                else:
                    logger.warning(f"Download failed: HTTP {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Download error: {str(e)}")
            return None
    
    async def download_hadith_pdf(self, language: str = "ar") -> List[Path]:
        """
        Download hadith PDF parts for a language
        
        Args:
            language: Language code
        
        Returns:
            List of downloaded file paths
        """
        logger.info(f"Downloading PDF files for {language}...")
        
        downloaded_files = []
        
        # Typically 7-9 parts
        for part in range(1, 10):
            download_url = f"https://hadeethenc.com/{language}/download/pdf/part{part}"
            
            try:
                async with self.session.get(download_url, timeout=60) as response:
                    if response.status == 200:
                        output_file = self.output_dir / f"hadeethenc_{language}_part{part}.pdf"
                        
                        content = await response.read()
                        with open(output_file, 'wb') as f:
                            f.write(content)
                        
                        downloaded_files.append(output_file)
                        logger.info(f"  ✓ Part {part}")
                    else:
                        # No more parts available
                        break
            except Exception as e:
                logger.error(f"Error downloading part {part}: {str(e)}")
                break
        
        return downloaded_files
    
    def parse_excel_to_json(self, excel_file: Path) -> List[Dict]:
        """
        Parse Excel file to JSON format
        
        Args:
            excel_file: Path to Excel file
        
        Returns:
            List of hadith dictionaries
        """
        try:
            import pandas as pd
            
            # Read Excel file
            df = pd.read_excel(excel_file)
            
            # Convert to list of dicts
            hadiths = df.to_dict('records')
            
            logger.info(f"Parsed {len(hadiths)} hadiths from Excel")
            
            return hadiths
            
        except Exception as e:
            logger.error(f"Error parsing Excel: {str(e)}")
            return []


class IntegratedHadithDownloader:
    """
    Integrated downloader combining all sources
    """
    
    def __init__(self, output_dir: str = "hadith/data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.sunnah_downloader = None
        self.hadeethenc_downloader = None
        self.dorar_downloader = None
    
    async def download_from_all_sources(self) -> Dict[str, Any]:
        """Download from all available sources"""
        logger.info("=" * 60)
        logger.info("Starting comprehensive hadith download from all sources")
        logger.info("=" * 60)
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "sources": {}
        }
        
        # Download from Sunnah.com
        logger.info("\n[Sunnah.com]")
        async with SunnahComDownloader(str(self.output_dir / "sunnah_com")) as sd:
            self.sunnah_downloader = sd
            collections_info = await sd.download_all_collections_info()
            results["sources"]["sunnah_com"] = {
                "collections": len(collections_info),
                "info": collections_info
            }
        
        # Download from HadeethEnc
        logger.info("\n[HadeethEnc.com]")
        async with HadeethEncDownloader(str(self.output_dir / "hadeethenc")) as hd:
            self.hadeethenc_downloader = hd
            datasets = await hd.get_available_datasets()
            
            # Download Arabic Excel
            excel_file = await hd.download_hadith_excel("ar")
            if excel_file:
                hadiths = hd.parse_excel_to_json(excel_file)
                # Save as JSON
                json_file = self.output_dir / "hadeethenc" / "hadeeth_arabic.json"
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(hadiths, f, ensure_ascii=False, indent=2)
            
            results["sources"]["hadeethenc"] = {
                "datasets": len(datasets),
                "excel_downloaded": excel_file is not None
            }
        
        # Download from Dorar.net
        logger.info("\n[Dorar.net]")
        try:
            from .download_dorar import integrate_with_dorar
            dorar_results = integrate_with_dorar(
                output_dir=str(self.output_dir / "dorar"),
                topics=True
            )
            results["sources"]["dorar_net"] = {
                "topics_downloaded": len(dorar_results.get("downloads", {}).get("topics", {})),
                "total_hadiths": sum(dorar_results.get("downloads", {}).get("topics", {}).values())
            }
        except Exception as e:
            logger.warning(f"Dorar.net download failed: {str(e)}")
            results["sources"]["dorar_net"] = {"error": str(e)}
        
        # Save summary
        summary_file = self.output_dir / "download_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"\n✓ Download summary saved to {summary_file}")
        
        return results
    
    def create_sample_dataset(self) -> Dict[str, List[Dict]]:
        """Create sample dataset for immediate testing"""
        logger.info("Creating sample dataset...")
        
        sample_data = {
            "bukhari": [
                {
                    "id": "bukhari_1",
                    "collection": "Sahih al-Bukhari",
                    "book": 1,
                    "hadith_number": 1,
                    "arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى",
                    "english": "Actions are but by intentions, and every person will have only what they intended",
                    "narrator": "Umar ibn al-Khattab",
                    "grade": "Sahih",
                    "isnad": [
                        {"name": "Prophet Muhammad", "generation": 0},
                        {"name": "Umar ibn al-Khattab", "generation": 1},
                        {"name": "Alqamah ibn Waqqas", "generation": 2},
                        {"name": "Muhammad ibn Ibrahim", "generation": 3},
                        {"name": "Yahya ibn Sa'id", "generation": 4},
                        {"name": "Al-Bukhari", "generation": 5}
                    ],
                    "themes": ["Aqidah", "Adab"],
                    "quran_references": []
                },
                {
                    "id": "bukhari_2",
                    "collection": "Sahih al-Bukhari",
                    "book": 1,
                    "hadith_number": 2,
                    "arabic": "بُنِيَ الإِسْلاَمُ عَلَى خَمْسٍ: شَهَادَةِ أَنْ لاَ إِلَهَ إِلَّا اللَّهُ وَأَنَّ مُحَمَّدًا رَسُولُ اللَّهِ",
                    "english": "Islam is built upon five pillars: testifying that there is no god but Allah and that Muhammad is His Messenger",
                    "narrator": "Abdullah ibn Umar",
                    "grade": "Sahih",
                    "isnad": [
                        {"name": "Prophet Muhammad", "generation": 0},
                        {"name": "Abdullah ibn Umar", "generation": 1},
                        {"name": "Salim ibn Abdullah", "generation": 2},
                        {"name": "Az-Zuhri", "generation": 3},
                        {"name": "Al-Bukhari", "generation": 4}
                    ],
                    "themes": ["Aqidah", "Fiqh"],
                    "quran_references": []
                }
            ],
            "muslim": [
                {
                    "id": "muslim_1",
                    "collection": "Sahih Muslim",
                    "book": 1,
                    "hadith_number": 1,
                    "arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
                    "english": "Actions are but by intentions",
                    "narrator": "Umar ibn al-Khattab",
                    "grade": "Sahih",
                    "isnad": [
                        {"name": "Prophet Muhammad", "generation": 0},
                        {"name": "Umar ibn al-Khattab", "generation": 1},
                        {"name": "Alqamah", "generation": 2},
                        {"name": "Muslim", "generation": 3}
                    ],
                    "themes": ["Aqidah"],
                    "quran_references": []
                }
            ]
        }
        
        # Save sample data
        for collection, hadiths in sample_data.items():
            output_file = self.output_dir / f"sample_{collection}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(hadiths, f, ensure_ascii=False, indent=2)
            logger.info(f"  ✓ Created sample_{collection}.json ({len(hadiths)} hadiths)")
        
        return sample_data


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Enhanced Hadith Downloader")
    parser.add_argument(
        "--source",
        choices=["all", "sunnah", "hadeethenc", "sample"],
        default="sample",
        help="Data source to download from"
    )
    parser.add_argument(
        "--output",
        default="hadith/data",
        help="Output directory"
    )
    parser.add_argument(
        "--language",
        default="ar",
        help="Language code for HadeethEnc downloads"
    )
    
    args = parser.parse_args()
    
    downloader = IntegratedHadithDownloader(output_dir=args.output)
    
    if args.source == "sample":
        downloader.create_sample_dataset()
    elif args.source == "all":
        async def download_all():
            await downloader.download_from_all_sources()
        asyncio.run(download_all())
    elif args.source == "sunnah":
        async def download_sunnah():
            async with SunnahComDownloader(str(Path(args.output) / "sunnah_com")) as sd:
                await sd.download_all_collections_info()
        asyncio.run(download_sunnah())
    elif args.source == "hadeethenc":
        async def download_hadeethenc():
            async with HadeethEncDownloader(str(Path(args.output) / "hadeethenc")) as hd:
                datasets = await hd.get_available_datasets()
                logger.info(f"Available datasets: {datasets}")
                
                # Download Excel
                excel_file = await hd.download_hadith_excel(args.language)
                if excel_file:
                    hadiths = hd.parse_excel_to_json(excel_file)
                    logger.info(f"Downloaded {len(hadiths)} hadiths")
        asyncio.run(download_hadeethenc())
    
    logger.info("\n✅ Download complete!")


if __name__ == "__main__":
    main()
