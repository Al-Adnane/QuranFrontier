"""
Hadith Data Downloader

Downloads hadith collections from multiple sources:
- sunnah.com API
- GitHub hadith repositories
- Open hadith datasets

Author: QuranFrontier Team
Date: March 16, 2026
"""

import requests
import json
import sqlite3
import asyncio
import aiohttp
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class HadithMetadata:
    """Metadata for a hadith collection"""
    name: str
    arabic_name: str
    total_hadith: int
    language: str
    source: str
    format: str
    download_url: str
    license: str


class HadithDownloader:
    """Main downloader class for hadith collections"""
    
    def __init__(self, output_dir: str = "data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.session = None
        
        # Collection metadata
        self.collections = {
            "sunnah_com": HadithMetadata(
                name="Sunnah.com Collections",
                arabic_name="موقع السنة",
                total_hadith=60000,
                language="multi",
                source="sunnah.com",
                format="api",
                download_url="https://api.sunnah.com",
                license="open"
            ),
            "hadith_json": HadithMetadata(
                name="Hadith JSON (17 books)",
                arabic_name="مجموعة الحديث JSON",
                total_hadith=50884,
                language="arabic",
                source="github.com/ahmedbaset/hadith-json",
                format="json",
                download_url="https://raw.githubusercontent.com/ahmedbaset/hadith-json/main/data",
                license="open"
            ),
            "open_hadith_data": HadithMetadata(
                name="Open Hadith Data (SQLite)",
                arabic_name="بيانات الحديث المفتوحة",
                total_hadith=45000,
                language="arabic",
                source="github.com/mhashim6/open-hadith-data",
                format="sqlite",
                download_url="https://github.com/mhashim6/open-hadith-data/raw/main",
                license="MIT"
            ),
            "hadith_api_info": HadithMetadata(
                name="Hadith API Info",
                arabic_name="معلومات API الحديث",
                total_hadith=40000,
                language="multi",
                source="github.com/fawazahmed0/hadith-api",
                format="api",
                download_url="https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@master",
                license="open"
            )
        }
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def download_from_sunnah_com(self) -> Dict[str, Any]:
        """
        Download hadith data from sunnah.com
        Note: This requires API access - using documented endpoints
        """
        logger.info("Downloading from Sunnah.com...")
        
        collections_data = {}
        
        # Major collections on sunnah.com
        sunnah_collections = [
            "bukhari", "muslim", "nasai", "abudawud",
            "tirmidhi", "ibnmajah", "malik", "ahmad", "darimi"
        ]
        
        for collection in sunnah_collections:
            try:
                # API endpoint pattern (based on sunnah.com API structure)
                url = f"https://api.sunnah.com/v1/hadith/{collection}"
                
                async with self.session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        collections_data[collection] = data
                        
                        # Save to file
                        output_file = self.output_dir / f"sunnah_com_{collection}.json"
                        with open(output_file, 'w', encoding='utf-8') as f:
                            json.dump(data, f, ensure_ascii=False, indent=2)
                        
                        logger.info(f"✓ Downloaded {collection}: {len(data)} hadiths")
                    else:
                        logger.warning(f"Failed to download {collection}: HTTP {response.status}")
                        
            except Exception as e:
                logger.error(f"Error downloading {collection}: {str(e)}")
        
        return collections_data
    
    async def download_from_github_hadith_json(self) -> Dict[str, Any]:
        """
        Download from github.com/ahmedbaset/hadith-json
        This repository contains 17 hadith books in JSON format
        """
        logger.info("Downloading from hadith-json repository...")
        
        base_url = "https://raw.githubusercontent.com/ahmedbaset/hadith-json/main/data"
        
        # 17 books available in this repository
        books = [
            "bukhari", "muslim", "bukhari_adab", "abu_dawud",
            "tirmidhi", "nasai", "nasai_kubra", "ibn_majah",
            "muwatta", "ahmad", "ahmad_shakir", "darimi",
            "tabarani_awsat", "tabarani_kabir", "saghir",
            "bayhaqi_kubra", "bayhaqi_shuab"
        ]
        
        collections_data = {}
        
        for book in books:
            try:
                url = f"{base_url}/{book}.json"
                
                async with self.session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        collections_data[book] = data
                        
                        output_file = self.output_dir / f"hadith_json_{book}.json"
                        with open(output_file, 'w', encoding='utf-8') as f:
                            json.dump(data, f, ensure_ascii=False, indent=2)
                        
                        logger.info(f"✓ Downloaded {book}: {len(data)} hadiths")
                    else:
                        logger.warning(f"Failed to download {book}: HTTP {response.status}")
                        
            except Exception as e:
                logger.error(f"Error downloading {book}: {str(e)}")
        
        return collections_data
    
    async def download_from_open_hadith_data(self) -> Dict[str, Any]:
        """
        Download SQLite database from open-hadith-data
        """
        logger.info("Downloading Open Hadith Data (SQLite)...")
        
        db_url = "https://github.com/mhashim6/open-hadith-data/raw/main/hadith.db"
        output_file = self.output_dir / "open_hadith_data.db"
        
        try:
            async with self.session.get(db_url) as response:
                if response.status == 200:
                    db_content = await response.read()
                    
                    with open(output_file, 'wb') as f:
                        f.write(db_content)
                    
                    logger.info(f"✓ Downloaded SQLite database: {output_file}")
                    
                    # Read and convert to JSON as well
                    json_data = self._sqlite_to_json(output_file)
                    
                    json_output = self.output_dir / "open_hadith_data.json"
                    with open(json_output, 'w', encoding='utf-8') as f:
                        json.dump(json_data, f, ensure_ascii=False, indent=2)
                    
                    return json_data
                else:
                    logger.warning(f"Failed to download SQLite: HTTP {response.status}")
                    
        except Exception as e:
            logger.error(f"Error downloading SQLite database: {str(e)}")
        
        return {}
    
    def _sqlite_to_json(self, db_path: Path) -> Dict[str, Any]:
        """Convert SQLite database to JSON"""
        try:
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            
            data = {}
            for table in tables:
                cursor.execute(f"SELECT * FROM {table}")
                rows = cursor.fetchall()
                data[table] = [dict(row) for row in rows]
            
            conn.close()
            return data
            
        except Exception as e:
            logger.error(f"Error converting SQLite to JSON: {str(e)}")
            return {}
    
    async def download_from_hadith_api_info(self) -> Dict[str, Any]:
        """
        Download from fawazahmed0/hadith-api
        This provides multilingual hadith data
        """
        logger.info("Downloading from hadith-api-info...")
        
        base_url = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@master"
        
        # Available endpoints
        endpoints = [
            "hadith/arabic/bukhari.json",
            "hadith/arabic/muslim.json",
            "hadith/english/bukhari.json",
            "hadith/english/muslim.json",
        ]
        
        collections_data = {}
        
        for endpoint in endpoints:
            try:
                url = f"{base_url}/{endpoint}"
                
                async with self.session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        collections_data[endpoint] = data
                        
                        # Extract filename
                        filename = endpoint.replace("/", "_")
                        output_file = self.output_dir / f"hadith_api_{filename}"
                        
                        with open(output_file, 'w', encoding='utf-8') as f:
                            json.dump(data, f, ensure_ascii=False, indent=2)
                        
                        logger.info(f"✓ Downloaded {endpoint}")
                    else:
                        logger.warning(f"Failed to download {endpoint}: HTTP {response.status}")
                        
            except Exception as e:
                logger.error(f"Error downloading {endpoint}: {str(e)}")
        
        return collections_data
    
    async def download_all(self) -> Dict[str, Dict]:
        """Download from all sources"""
        logger.info("Starting comprehensive hadith download...")
        
        results = {
            "sunnah_com": await self.download_from_sunnah_com(),
            "hadith_json": await self.download_from_github_hadith_json(),
            "open_hadith_data": await self.download_from_open_hadith_data(),
            "hadith_api_info": await self.download_from_hadith_api_info()
        }
        
        # Save download summary
        summary = {
            "download_date": datetime.now().isoformat(),
            "sources": list(self.collections.keys()),
            "collections_downloaded": {
                k: len(v) if isinstance(v, dict) else 1
                for k, v in results.items()
            }
        }
        
        summary_file = self.output_dir / "download_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"✓ Download complete. Summary saved to {summary_file}")
        
        return results
    
    def download_synchronous(self) -> Dict[str, Dict]:
        """Synchronous wrapper for download_all"""
        async def _download():
            async with self:
                return await self.download_all()
        
        return asyncio.run(_download())


def download_sample_data():
    """
    Download sample hadith data for immediate use
    This creates a minimal working dataset
    """
    logger.info("Creating sample hadith dataset...")
    
    # Sample hadith data structure (from public domain sources)
    sample_hadith = {
        "bukhari": [
            {
                "id": "bukhari_1",
                "collection": "Sahih al-Bukhari",
                "book": 1,
                "hadith_number": 1,
                "arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
                "english": "Actions are but by intentions",
                "narrator": "Umar ibn al-Khattab",
                "grade": "Sahih",
                "isnad": [
                    {"name": "Umar ibn al-Khattab", "generation": 1},
                    {"name": "Alqamah ibn Waqqas", "generation": 2},
                    {"name": "Muhammad ibn Ibrahim", "generation": 3},
                    {"name": "Yahya ibn Sa'id", "generation": 4},
                    {"name": "Al-Bukhari", "generation": 5}
                ]
            },
            {
                "id": "bukhari_2",
                "collection": "Sahih al-Bukhari",
                "book": 1,
                "hadith_number": 2,
                "arabic": "بُنِيَ الإِسْلاَمُ عَلَى خَمْسٍ",
                "english": "Islam is built upon five pillars",
                "narrator": "Abdullah ibn Umar",
                "grade": "Sahih",
                "isnad": [
                    {"name": "Abdullah ibn Umar", "generation": 1},
                    {"name": "Salim ibn Abdullah", "generation": 2},
                    {"name": "Az-Zuhri", "generation": 3},
                    {"name": "Al-Bukhari", "generation": 4}
                ]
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
                    {"name": "Umar ibn al-Khattab", "generation": 1},
                    {"name": "Alqamah", "generation": 2},
                    {"name": "Muslim", "generation": 3}
                ]
            }
        ]
    }
    
    output_dir = Path("hadith/data")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save sample data
    for collection, hadiths in sample_hadith.items():
        output_file = output_dir / f"sample_{collection}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(hadiths, f, ensure_ascii=False, indent=2)
        
        logger.info(f"✓ Created sample {collection}: {len(hadiths)} hadiths")
    
    return sample_hadith


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Download Hadith Collections")
    parser.add_argument(
        "--source",
        choices=["all", "sunnah_com", "hadith_json", "open_hadith", "sample"],
        default="sample",
        help="Data source to download from"
    )
    parser.add_argument(
        "--output",
        default="hadith/data",
        help="Output directory"
    )
    
    args = parser.parse_args()
    
    if args.source == "sample":
        download_sample_data()
    else:
        downloader = HadithDownloader(output_dir=args.output)
        
        if args.source == "all":
            downloader.download_synchronous()
        elif args.source == "sunnah_com":
            async def download():
                async with downloader:
                    await downloader.download_from_sunnah_com()
            asyncio.run(download())
        elif args.source == "hadith_json":
            async def download():
                async with downloader:
                    await downloader.download_from_github_hadith_json()
            asyncio.run(download())
        elif args.source == "open_hadith":
            async def download():
                async with downloader:
                    await downloader.download_from_open_hadith_data()
            asyncio.run(download())
    
    logger.info("Download complete!")
