"""
Pydantic models for FastAPI extractor endpoints.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ExtractionRequest(BaseModel):
    """Request model for extractor queries.

    Parameters
    ----------
    verse : str
        The Quranic verse text to analyze.
    extractors : Optional[List[str]]
        Optional list of extractor names to run. If not provided, all extractors run.
    """
    verse: str = Field(..., description="Quranic verse text")
    extractors: Optional[List[str]] = Field(
        None,
        description="Optional list of extractor names (e.g., ['naskh', 'balagha'])"
    )


class ExtractionResult(BaseModel):
    """Individual extraction result from a single extractor.

    Parameters
    ----------
    extractor_name : str
        Name of the extractor that produced this result.
    data : Dict[str, Any]
        The extraction data (format depends on extractor).
    scholarly_tier : str
        Ansari validation tier (TIER_1_CLASSICAL, TIER_2_MODERATE, TIER_3_MODERN, TIER_4_SPECULATIVE).
    source_attribution : str
        Classical sources this extractor draws from.
    ansari_validated : bool
        Whether this extractor has been validated by Ansari framework.
    error : Optional[str]
        Error message if extraction failed.
    """
    extractor_name: str
    data: Dict[str, Any]
    scholarly_tier: str
    source_attribution: str
    ansari_validated: bool
    error: Optional[str] = None


class ExtractionResponse(BaseModel):
    """Response model for extractor queries.

    Parameters
    ----------
    verse : str
        The input verse text.
    verse_reference : Optional[str]
        Verse reference (e.g., "1:1") if available.
    extractions : List[ExtractionResult]
        List of extraction results from each extractor.
    total_extractors : int
        Total number of extractors executed.
    successful_extractions : int
        Number of successful extractions.
    """
    verse: str
    verse_reference: Optional[str] = None
    extractions: List[ExtractionResult]
    total_extractors: int
    successful_extractions: int


class ExtractorInfo(BaseModel):
    """Information about a single extractor.

    Parameters
    ----------
    name : str
        Extractor identifier (e.g., "naskh").
    scholarly_tier : str
        Ansari validation tier.
    source_attribution : str
        Classical or contemporary sources this extractor draws from.
    description : str
        Human-readable description of what this extractor does.
    """
    name: str
    scholarly_tier: str
    source_attribution: str
    description: str


class ExtractorListResponse(BaseModel):
    """Response model for list of all extractors.

    Parameters
    ----------
    total_extractors : int
        Total number of extractors available.
    extractors : List[ExtractorInfo]
        List of all available extractors with metadata.
    """
    total_extractors: int
    extractors: List[ExtractorInfo]
