#!/usr/bin/env python3
"""
Archive.org Hadith Books Downloader

Searches and downloads all available hadith scholarship books from Archive.org
Uses the official Archive.org API

Author: QuranFrontier Team
Date: March 16, 2026
"""

import requests
import json
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ArchiveOrgDownloader:
    """Downloader for Archive.org books"""
    
    def __init__(self, output_dir: str = "hadith/data/books"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Archive.org API endpoints
        self.search_api = "https://archive.org/advancedsearch.php"
        self.metadata_api = "https://archive.org/metadata/{identifier}"
        self.download_base = "https://archive.org/download/{identifier}"
        
        # Search queries for hadith books
        self.search_queries = [
            "hadith studies",
            "hadith methodology",
            "isnad",
            "sunnah",
            "bukhari",
            "muslim",
            "ibn hajar",
            "al-dhahabi",
            "ibn al-salah",
            "mustafa azami",
            "jonathan brown hadith",
            "islamic hadith",
            "prophetic traditions",
            "hadith criticism",
            "ulum al-hadith",
            "mustalah al-hadith",
            "rijal al-hadith",
            "jarh wa tadil",
            "sahih hadith",
            "weak hadith",
        ]
        
        # Session for requests
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'QuranFrontier/1.0 (Hadith Book Archive)',
            'Accept': 'application/json',
        })
    
    def search_books(
        self,
        query: str,
        rows: int = 100,
        page: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Search Archive.org for books
        
        Args:
            query: Search query
            rows: Number of results per page
            page: Page number
        
        Returns:
            List of book metadata
        """
        params = {
            'q': query,
            'fl[]': ['title', 'creator', 'year', 'identifier', 'mediatype', 
                    'publicdate', 'language', 'publisher', 'subject'],
            'rows': rows,
            'page': page,
            'output': 'json',
        }
        
        try:
            response = self.session.get(self.search_api, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if 'response' in data and 'docs' in data['response']:
                books = data['response']['docs']
                logger.info(f"Found {len(books)} results for '{query}'")
                
                return books
            else:
                logger.warning(f"No results for '{query}'")
                return []
                
        except Exception as e:
            logger.error(f"Search failed for '{query}': {str(e)}")
            return []
    
    def get_book_metadata(self, identifier: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed metadata for a book
        
        Args:
            identifier: Archive.org identifier
        
        Returns:
            Book metadata dictionary
        """
        try:
            url = self.metadata_api.format(identifier=identifier)
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data.get('metadata', {})
            
        except Exception as e:
            logger.error(f"Failed to get metadata for {identifier}: {str(e)}")
            return None
    
    def get_download_links(self, identifier: str) -> List[Dict[str, str]]:
        """
        Get available download links for a book
        
        Args:
            identifier: Archive.org identifier
        
        Returns:
            List of download links with formats
        """
        try:
            # Use the metadata API which includes files info
            metadata = self.get_book_metadata(identifier)
            if not metadata:
                return []
            
            # Files are in metadata['files']
            files = metadata.get('files', [])
            if not files or not isinstance(files, list):
                return []
            
            download_links = []
            
            # Look for PDF, EPUB, MOBI, DJVU formats
            preferred_formats = ['pdf', 'epub', 'mobi', 'djvu', 'txt']
            
            for file_info in files:
                if not isinstance(file_info, dict):
                    continue
                    
                name = file_info.get('name', '')
                
                # Check if it's a book format
                for fmt in preferred_formats:
                    if name.lower().endswith(f'.{fmt}'):
                        download_url = f"{self.download_base}/{identifier}/{name}"
                        download_links.append({
                            'format': fmt,
                            'filename': name,
                            'url': download_url,
                            'size': file_info.get('size', 0)
                        })
                        break
            
            return download_links
            
        except Exception as e:
            logger.error(f"Failed to get download links for {identifier}: {str(e)}")
            return []
    
    def download_file(
        self,
        url: str,
        output_path: Path,
        max_retries: int = 3
    ) -> bool:
        """
        Download a file from URL
        
        Args:
            url: Download URL
            output_path: Output file path
            max_retries: Maximum retry attempts
        
        Returns:
            True if successful
        """
        for attempt in range(max_retries):
            try:
                logger.info(f"Downloading: {url}")
                logger.info(f"  Attempt {attempt + 1}/{max_retries}")
                
                response = self.session.get(url, stream=True, timeout=60)
                response.raise_for_status()
                
                # Get total size
                total_size = int(response.headers.get('content-length', 0))
                
                # Download with progress
                downloaded = 0
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            
                            # Progress indicator
                            if total_size > 0:
                                progress = (downloaded / total_size) * 100
                                if downloaded % (8192 * 100) == 0:  # Every ~800KB
                                    logger.info(f"  Progress: {progress:.1f}%")
                
                logger.info(f"✓ Downloaded: {output_path.name}")
                return True
                
            except Exception as e:
                logger.warning(f"Download failed (attempt {attempt + 1}): {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(5)  # Wait before retry
                else:
                    logger.error(f"Download failed after {max_retries} attempts")
                    return False
        
        return False
    
    def is_already_downloaded(self, identifier: str) -> bool:
        """Check if book is already downloaded"""
        # Check if any file with this identifier exists
        for file in self.output_dir.glob(f"*{identifier}*"):
            return True
        return False
    
    def search_and_download_all(
        self,
        max_results_per_query: int = 50,
        skip_existing: bool = True,
        rate_limit_delay: float = 2.0
    ) -> Dict[str, Any]:
        """
        Search and download all hadith books
        
        Args:
            max_results_per_query: Max results per search query
            skip_existing: Skip already downloaded books
            rate_limit_delay: Delay between requests (seconds)
        
        Returns:
            Summary of downloads
        """
        logger.info("="*60)
        logger.info("Archive.org Hadith Books Downloader")
        logger.info("="*60)
        
        all_books = {}
        downloaded = []
        failed = []
        skipped = []
        
        # Search for all queries
        for i, query in enumerate(self.search_queries, 1):
            logger.info(f"\n[{i}/{len(self.search_queries)}] Searching: {query}")
            
            books = self.search_books(query, rows=max_results_per_query)
            
            for book in books:
                identifier = book.get('identifier', '')
                title = book.get('title', 'Unknown Title')
                creator = book.get('creator', 'Unknown Author')
                year = book.get('year', 'Unknown Year')
                language = book.get('language', 'Unknown')
                
                # Skip if already downloaded
                if skip_existing and self.is_already_downloaded(identifier):
                    logger.info(f"  ⏭ Skipping (already downloaded): {title}")
                    skipped.append({
                        'identifier': identifier,
                        'title': title,
                        'reason': 'already_downloaded'
                    })
                    continue
                
                # Check if it's a text item (book)
                mediatype = book.get('mediatype', '')
                if mediatype not in ['texts', 'collection']:
                    continue
                
                # Get download links
                logger.info(f"  📖 Found: {title} by {creator} ({year})")
                download_links = self.get_download_links(identifier)
                
                if not download_links:
                    logger.warning(f"  ⚠ No downloadable formats found")
                    failed.append({
                        'identifier': identifier,
                        'title': title,
                        'reason': 'no_download_links'
                    })
                    continue
                
                # Download best format (prefer PDF)
                best_link = None
                for link in download_links:
                    if link['format'] == 'pdf':
                        best_link = link
                        break
                
                if not best_link and download_links:
                    best_link = download_links[0]  # Use first available
                
                if best_link:
                    # Create safe filename
                    safe_title = "".join(c for c in title[:50] if c.isalnum() or c in ' -_')
                    safe_creator = "".join(c for c in creator[:30] if c.isalnum() or c in ' -_')
                    filename = f"{safe_creator}_{safe_title}.{best_link['format']}"
                    output_path = self.output_dir / filename
                    
                    # Download
                    success = self.download_file(best_link['url'], output_path)
                    
                    if success:
                        downloaded.append({
                            'identifier': identifier,
                            'title': title,
                            'creator': creator,
                            'year': year,
                            'language': language,
                            'format': best_link['format'],
                            'filename': output_path.name,
                            'size': best_link['size']
                        })
                        logger.info(f"  ✓ Downloaded: {output_path.name}")
                    else:
                        failed.append({
                            'identifier': identifier,
                            'title': title,
                            'reason': 'download_failed'
                        })
                
                # Rate limiting
                time.sleep(rate_limit_delay)
            
            # Longer delay between queries
            if i < len(self.search_queries):
                logger.info(f"  Waiting {rate_limit_delay * 3} seconds before next query...")
                time.sleep(rate_limit_delay * 3)
        
        # Save summary
        summary = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'total_queries': len(self.search_queries),
            'total_downloaded': len(downloaded),
            'total_failed': len(failed),
            'total_skipped': len(skipped),
            'downloaded': downloaded,
            'failed': failed,
            'skipped': skipped
        }
        
        summary_file = self.output_dir / "download_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info("\n" + "="*60)
        logger.info("Download Summary")
        logger.info("="*60)
        logger.info(f"Total Queries: {len(self.search_queries)}")
        logger.info(f"Downloaded: {len(downloaded)} books")
        logger.info(f"Failed: {len(failed)} books")
        logger.info(f"Skipped: {len(skipped)} books")
        logger.info(f"\nOutput Directory: {self.output_dir}")
        logger.info(f"Summary saved to: {summary_file}")
        
        return summary


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Download Hadith Books from Archive.org')
    parser.add_argument(
        '--output',
        default='hadith/data/books',
        help='Output directory'
    )
    parser.add_argument(
        '--max-results',
        type=int,
        default=50,
        help='Maximum results per query'
    )
    parser.add_argument(
        '--skip-existing',
        action='store_true',
        default=True,
        help='Skip already downloaded books'
    )
    parser.add_argument(
        '--rate-limit',
        type=float,
        default=2.0,
        help='Rate limit delay in seconds'
    )
    parser.add_argument(
        '--query',
        nargs='+',
        help='Custom search queries'
    )
    
    args = parser.parse_args()
    
    downloader = ArchiveOrgDownloader(output_dir=args.output)
    
    # Use custom queries if provided
    if args.query:
        downloader.search_queries = args.query
    
    # Run download
    summary = downloader.search_and_download_all(
        max_results_per_query=args.max_results,
        skip_existing=args.skip_existing,
        rate_limit_delay=args.rate_limit
    )
    
    # Print summary
    print("\n" + "="*60)
    print("DOWNLOAD COMPLETE")
    print("="*60)
    print(f"Downloaded: {summary['total_downloaded']} books")
    print(f"Failed: {summary['total_failed']} books")
    print(f"Skipped: {summary['total_skipped']} books")
    print(f"\nCheck {args.output}/download_summary.json for details")


if __name__ == "__main__":
    main()
