"""
Validate source chains using Ansari API.

Provides source validation for Quranic extractions:
- Validates Islamic sources (hadith, tafsir, etc.)
- Confirms confidence levels
- Handles timeouts with exponential backoff retry logic

Configuration:
- Timeout: 30 seconds
- Max retries: 3
- Base delay: 2 seconds (exponential backoff)
"""

import time
from typing import Dict, Any, Optional


class AnsariValidator:
    """Validates source chains via Ansari API."""

    def __init__(self, timeout_seconds: int = 30, max_retries: int = 3, base_delay: int = 2):
        """
        Initialize validator with retry configuration.

        Args:
            timeout_seconds: Timeout for each API call (default: 30)
            max_retries: Maximum retry attempts (default: 3)
            base_delay: Base delay for exponential backoff in seconds (default: 2)
        """
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.base_delay_seconds = base_delay

    def get_retry_config(self) -> Dict[str, int]:
        """Get retry configuration."""
        return {
            'timeout_seconds': self.timeout_seconds,
            'max_retries': self.max_retries,
            'base_delay_seconds': self.base_delay_seconds,
        }

    def validate_source_chain(self, source_chain: str) -> Dict[str, Any]:
        """
        Validate a source chain via Ansari API.

        Args:
            source_chain: The source to validate (e.g., "Sahih Bukhari 123:456")

        Returns:
            {
                'valid': bool,                 # Is source valid?
                'confidence': float (0-1),     # Confidence in validation
                'ansari_response': str,        # API response or error
            }
        """
        for attempt in range(self.max_retries + 1):
            try:
                result = self._call_ansari_api(source_chain)
                return result

            except TimeoutError as e:
                if attempt < self.max_retries:
                    delay = self.base_delay_seconds * (2 ** attempt)
                    time.sleep(delay)
                    continue
                else:
                    return {
                        'valid': False,
                        'confidence': 0.0,
                        'ansari_response': f"Timeout after {self.max_retries} retries: {str(e)}",
                    }

            except Exception as e:
                if attempt < self.max_retries:
                    delay = self.base_delay_seconds * (2 ** attempt)
                    time.sleep(delay)
                    continue
                else:
                    return {
                        'valid': False,
                        'confidence': 0.0,
                        'ansari_response': f"Validation failed after {self.max_retries} retries: {str(e)}",
                    }

        # Should not reach here, but return error if we do
        return {
            'valid': False,
            'confidence': 0.0,
            'ansari_response': "Unexpected error in validation",
        }

    def _call_ansari_api(self, source_chain: str) -> Dict[str, Any]:
        """
        Call Ansari API for source validation.

        This is a placeholder implementation that validates basic source format.
        In production, this would call the actual Ansari API.

        Args:
            source_chain: Source to validate

        Returns:
            Validation result dict
        """
        # Known valid Islamic source prefixes
        valid_prefixes = [
            'Sahih Bukhari',
            'Sahih Muslim',
            'Jami al-Tirmidhi',
            'Sunan Abu Dawud',
            'Sunan an-Nasa\'i',
            'Sunan Ibn Majah',
            'Muwatta Malik',
            'Musnad Ahmad',
            'Tafsir Ibn Kathir',
            'Tafsir at-Tabari',
            'Tafsir al-Zamakhshari',
            'Jalaalayn',
            'Fiqh al-Sunnah',
            'Bidayat al-Mujtahid',
            'Al-Muwaffaq',
        ]

        source_lower = source_chain.lower()

        # Check if source matches known valid sources
        is_valid = False
        confidence = 0.0

        for prefix in valid_prefixes:
            if source_lower.startswith(prefix.lower()):
                is_valid = True
                confidence = 0.9
                break

        # If not recognized, return lower confidence
        if not is_valid:
            # Check if it contains numbers (book:hadith format)
            if ':' in source_chain or any(c.isdigit() for c in source_chain):
                confidence = 0.3  # Possibly valid but not confirmed
                is_valid = False
            else:
                confidence = 0.0
                is_valid = False

        return {
            'valid': is_valid,
            'confidence': confidence,
            'ansari_response': (
                f"Source validation: {source_chain} - "
                f"{'VALID' if is_valid else 'UNVERIFIED'} "
                f"(confidence: {confidence:.2f})"
            ),
        }
