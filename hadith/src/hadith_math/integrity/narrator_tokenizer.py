"""
Narrator Token Validator

Filters out OCR extraction garbage (single letters, punctuation, fragments).
Must run BEFORE any token is added to narrator_graph.
"""

import re
from typing import List, Optional


class NarratorTokenValidator:
    """Validate and filter narrator tokens from OCR extraction."""

    MIN_ARABIC_CHARS = 4  # Minimum valid narrator name length
    ARTIFACT_PATTERNS = {
        r'^[:\.\?!،؛\(\)\[\]]+$',  # Punctuation-only
        r'^[ا-ي]$',                 # Single Arabic letter
        r'^[0-9]+$',                # Numbers only
        r'^[A-Za-z]$',              # Single Latin letter
    }

    @classmethod
    def is_valid_narrator_token(cls, token: str) -> bool:
        """
        Check if token is a valid narrator name.

        Returns False for:
        - Single letters or punctuation
        - Fragments with < 4 Arabic characters
        - Known OCR artifacts

        Args:
            token: Raw token from OCR extraction

        Returns:
            True if token is likely a real narrator name
        """
        if not token or not token.strip():
            return False

        token = token.strip()

        # Check for artifact patterns
        for pattern in cls.ARTIFACT_PATTERNS:
            if re.match(pattern, token):
                return False

        # Count Arabic characters
        arabic_chars = len(re.findall(r'[ا-ي]', token))
        if arabic_chars < cls.MIN_ARABIC_CHARS:
            return False

        return True

    @classmethod
    def filter_tokens(cls, tokens: List[str]) -> List[str]:
        """Remove invalid tokens from a list."""
        return [t for t in tokens if cls.is_valid_narrator_token(t)]

    @classmethod
    def deduplicate_consecutive(cls, tokens: List[str]) -> List[str]:
        """Remove consecutive duplicate tokens (OCR splitting artifacts)."""
        if not tokens:
            return []
        result = [tokens[0]]
        for token in tokens[1:]:
            if token != result[-1]:
                result.append(token)
        return result

    @classmethod
    def validate_and_clean(cls, tokens: List[str]) -> tuple:
        """
        Clean token list: filter invalid, deduplicate, and return removed tokens.

        Returns:
            (clean_tokens, removed_tokens)
        """
        removed = []
        clean = cls.filter_tokens(tokens)

        # Track what was removed
        for t in tokens:
            if t not in clean:
                removed.append(t)

        # Deduplicate consecutive
        deduplicated = cls.deduplicate_consecutive(clean)
        if len(deduplicated) < len(clean):
            removed.extend([t for t in clean if t not in deduplicated])

        return deduplicated, removed
