"""
Tafsir Text Fetcher Pipeline
Fetches classical tafsir text from data.quran.com API v4 for scientifically significant verses.
"""

import re
import json
import time
import signal
import logging
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

import requests

logger = logging.getLogger(__name__)


@dataclass
class TafsirExcerpt:
    verse_id: str       # e.g. "2:255"
    scholar: str        # e.g. "ibn_kathir"
    language: str       # "ar" or "en"
    text: str           # actual tafsir text
    source_id: int      # quran.com tafsir ID


def strip_html(text: str) -> str:
    """Remove HTML tags and normalize whitespace.

    Block-level and void tags (br, p, div, etc.) are replaced with a space
    so that words from adjacent elements don't merge together.
    """
    # Replace block/void tags with a space to preserve word boundaries
    text = re.sub(r'<(br|p|div|li|tr|td|th|h[1-6]|blockquote)(\s[^>]*)?/?>',
                  ' ', text, flags=re.IGNORECASE)
    text = re.sub(r'</(p|div|li|tr|td|th|h[1-6]|blockquote)>',
                  ' ', text, flags=re.IGNORECASE)
    # Strip all remaining tags
    text = re.sub(r'<[^>]+>', '', text)
    # Collapse whitespace
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


class TafsirTextFetcher:
    QURAN_COM_API = "https://api.quran.com/api/v4"

    # Map scholar names to quran.com tafsir IDs
    SCHOLAR_IDS = {
        "ibn_kathir": 169,   # English
        "al_tabari": 15,     # Arabic
        "al_qurtubi": 90,    # Arabic
        "al_suyuti": 74,     # Arabic (Jalalayn)
        "maududi": 168,      # English (modern)
    }

    # Scientifically significant verses for the top-50 DB
    PRIORITY_VERSES = [
        "23:12", "23:13", "23:14",   # Embryology
        "21:30",                       # Big Bang / water
        "51:47",                       # Expanding universe
        "55:19", "55:20",             # Halocline
        "24:40",                       # Deep ocean darkness
        "41:11",                       # Cosmology
        "36:40",                       # Solar motion
        "21:33",                       # Celestial motion
        "2:164",                       # Meteorology
        "15:22",                       # Wind pollination
        "16:68", "16:69",             # Bees
        "39:21",                       # Groundwater
        "23:18",                       # Water cycle
        "31:10",                       # Mountains
        "78:6", "78:7",               # Mountain roots
        "4:11", "4:12",              # Mathematical fractions (inheritance)
        "13:17",                       # Metallurgy
        "57:25",                       # Iron
        "1:1", "1:2", "1:3", "1:4", "1:5", "1:6", "1:7",   # Al-Fatiha
        "2:255",                       # Ayat al-Kursi
        "112:1", "112:2", "112:3", "112:4",  # Al-Ikhlas
    ]

    def __init__(self, output_path: str, rate_limit_seconds: float = 1.0):
        self.output_path = Path(output_path)
        self.rate_limit = rate_limit_seconds
        self.cache: Dict[str, Dict[str, dict]] = {}
        self._interrupted = False

        # Register SIGINT handler for partial-save safety
        signal.signal(signal.SIGINT, self._handle_interrupt)

    def _handle_interrupt(self, signum, frame):
        logger.warning("Interrupted — saving partial results...")
        self._interrupted = True

    def fetch_tafsir(self, verse_id: str, scholar: str) -> Optional[TafsirExcerpt]:
        """Fetch tafsir for a specific verse from data.quran.com API."""
        tafsir_id = self.SCHOLAR_IDS.get(scholar)
        if not tafsir_id:
            logger.warning("Unknown scholar: %s", scholar)
            return None

        url = f"{self.QURAN_COM_API}/tafsirs/{tafsir_id}/by_ayah/{verse_id}"

        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                raw_text = data.get('tafsir', {}).get('text', '')
                text = strip_html(raw_text)
                if not text:
                    logger.warning(
                        "Empty text returned for verse %s, scholar %s — skipping.",
                        verse_id, scholar,
                    )
                    return None
                language = 'en' if tafsir_id in [169, 168] else 'ar'
                return TafsirExcerpt(
                    verse_id=verse_id,
                    scholar=scholar,
                    language=language,
                    text=text,
                    source_id=tafsir_id,
                )
            else:
                logger.warning(
                    "API returned %s for verse %s, scholar %s",
                    response.status_code, verse_id, scholar,
                )
        except requests.exceptions.RequestException as exc:
            logger.error("Request failed for %s/%s: %s", verse_id, scholar, exc)
        except Exception as exc:  # noqa: BLE001
            logger.error("Unexpected error for %s/%s: %s", verse_id, scholar, exc)

        return None

    def fetch_batch(
        self,
        verse_ids: List[str],
        scholars: List[str],
    ) -> Dict[str, Dict[str, dict]]:
        """Fetch tafsir for multiple verses and scholars with rate limiting."""
        results: Dict[str, Dict[str, dict]] = {}

        for verse_id in verse_ids:
            if self._interrupted:
                logger.info("Stopping batch fetch due to interrupt.")
                break

            results[verse_id] = {}
            for scholar in scholars:
                if self._interrupted:
                    break

                time.sleep(self.rate_limit)
                excerpt = self.fetch_tafsir(verse_id, scholar)
                if excerpt:
                    results[verse_id][scholar] = {
                        "text": excerpt.text,
                        "language": excerpt.language,
                        "source_id": excerpt.source_id,
                    }

        return results

    def build_top_50_db(self) -> Dict[str, Dict[str, dict]]:
        """Build tafsir DB for scientifically significant verses, resuming if possible."""
        existing = self.load()
        scholars = list(self.SCHOLAR_IDS.keys())

        # Build a mapping of verse → only the scholars still missing for that verse
        pending: Dict[str, List[str]] = {}
        for verse_id in self.PRIORITY_VERSES:
            verse_data = existing.get(verse_id, {})
            missing_scholars = [s for s in scholars if s not in verse_data]
            if missing_scholars:
                pending[verse_id] = missing_scholars

        if not pending:
            logger.info("All verses already fetched — nothing to do.")
            return existing

        total_requests = sum(len(s) for s in pending.values())
        logger.info(
            "Fetching tafsir for %d verse(s), %d total requests (resume-aware)...",
            len(pending),
            total_requests,
        )

        for verse_id, missing_scholars in pending.items():
            if self._interrupted:
                logger.info("Stopping build due to interrupt.")
                break

            fetched = self.fetch_batch([verse_id], missing_scholars)

            # Merge only the newly fetched scholars into existing data
            if verse_id not in existing:
                existing[verse_id] = {}
            existing[verse_id].update(fetched.get(verse_id, {}))

            # Partial save after each verse for interrupt safety
            self.save(existing)

        return existing

    def save(self, data: Dict) -> None:
        """Save tafsir DB to JSON (atomic write via temp file)."""
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.output_path.with_suffix('.tmp.json')
        with open(tmp_path, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        tmp_path.replace(self.output_path)
        logger.debug("Saved tafsir DB to %s", self.output_path)

    def load(self) -> Dict:
        """Load existing tafsir DB, returning empty dict if file absent or invalid."""
        if not self.output_path.exists():
            return {}
        try:
            with open(self.output_path, encoding='utf-8') as fh:
                content = fh.read().strip()
                if not content:
                    return {}
                return json.loads(content)
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Could not load existing DB (%s) — starting fresh.", exc)
            return {}


def main():
    """CLI entry point: build the top-50 tafsir DB."""
    import argparse

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(message)s',
    )

    parser = argparse.ArgumentParser(description="Fetch tafsir text from data.quran.com")
    parser.add_argument(
        '--output',
        default='data/quran/corpus_extraction/tafsir/tafsir_text_db.json',
        help='Path to output JSON file',
    )
    parser.add_argument(
        '--rate-limit',
        type=float,
        default=1.0,
        help='Seconds to wait between API requests',
    )
    args = parser.parse_args()

    fetcher = TafsirTextFetcher(args.output, rate_limit_seconds=args.rate_limit)
    db = fetcher.build_top_50_db()
    fetcher.save(db)

    verse_count = len(db)
    excerpt_count = sum(len(v) for v in db.values())
    print(f"Done. {verse_count} verses, {excerpt_count} tafsir excerpts saved to {args.output}")


if __name__ == '__main__':
    main()
