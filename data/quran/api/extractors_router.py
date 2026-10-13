"""
FastAPI router for Quranic corpus extractor endpoints.

Exposes all 20 extractors via REST API with source attribution and Ansari validation.
"""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from data.quran.api.models import (
    ExtractionResponse,
    ExtractionResult,
    ExtractorInfo,
    ExtractorListResponse,
)
from data.quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry

# Global registry instance
registry = ExtractorRegistry()

# Create router
router = APIRouter(tags=["extractors"])


@router.get("/extractors/extract", response_model=ExtractionResponse)
async def extract_verse(
    verse: str = Query(..., description="Quranic verse text to analyze"),
    extractors: Optional[str] = Query(
        None,
        description="Optional comma-separated list of extractor names (e.g., 'naskh,balagha,qiraat')"
    ),
) -> ExtractionResponse:
    """
    Extract annotations from a Quranic verse using all 20 corpus extractors.

    This endpoint runs specified extractors (or all 20 if none specified) against the
    provided verse text and returns structured extraction results with source attribution
    and Ansari scholarly tier validation status.

    Parameters
    ----------
    verse : str
        The Quranic verse text to analyze (required).
    extractors : str, optional
        Comma-separated list of extractor names to run. If not provided, all 20 extractors
        will be executed. Valid names include:
        - TIER_1_CLASSICAL: naskh, asbab, balagha, qiraat, cross_reference, asmaul_husna
        - TIER_2_MODERATE: maqasid, addressee, emotional_valence, geographic, qawaid, botany
        - TIER_3_MODERN: ring_composition, ecological_ethics, character_network, pedagogical,
                         biblical_intertextuality, translation_variance
        - TIER_4_SPECULATIVE: embryology, phonosemantics

    Returns
    -------
    ExtractionResponse
        Response containing all extraction results, each with:
        - extractor_name: Name of the extractor
        - data: Extraction results (varies by extractor)
        - scholarly_tier: Ansari validation tier
        - source_attribution: Classical sources (if applicable)
        - ansari_validated: Boolean indicating Ansari validation status
        - error: Error message if extraction failed

    Raises
    ------
    400
        If invalid extractor names are provided.
    """
    # Parse extractor filter
    requested_extractors = None
    if extractors:
        requested_extractors = [e.strip() for e in extractors.split(",")]

    # Get all extractors to iterate over
    all_extractors = registry.all_extractors()
    available_names = set(all_extractors.keys())

    # Validate requested extractors if provided
    if requested_extractors:
        invalid = set(requested_extractors) - available_names
        if invalid:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid extractor names: {', '.join(sorted(invalid))}. "
                        f"Available: {', '.join(sorted(available_names))}"
            )
        extractors_to_run = {name: all_extractors[name] for name in requested_extractors}
    else:
        extractors_to_run = all_extractors

    # Run extractions
    extraction_results: List[ExtractionResult] = []
    successful_count = 0

    for name, extractor in extractors_to_run.items():
        try:
            # Try various method names (different extractors have different interfaces)
            extraction_data = None
            if hasattr(extractor, 'extract'):
                extraction_data = extractor.extract(verse)
            elif hasattr(extractor, 'analyze'):
                extraction_data = extractor.analyze(verse)
            elif hasattr(extractor, 'classify'):
                extraction_data = extractor.classify(verse)
            elif hasattr(extractor, 'map_to_maqasid'):
                extraction_data = extractor.map_to_maqasid(verse)
            elif hasattr(extractor, 'extract_maxims'):
                extraction_data = extractor.extract_maxims(verse)
            elif hasattr(extractor, 'tag'):
                extraction_data = extractor.tag(verse)
            else:
                extraction_data = {"skipped": True, "reason": "no text-based method"}

            # Get extractor metadata
            scholarly_tier = getattr(extractor, 'SCHOLARLY_TIER', 'UNKNOWN')
            source_attribution = getattr(extractor, 'SOURCE', 'Unknown source')

            # Determine if Ansari validated (all registered extractors are)
            ansari_validated = scholarly_tier in [
                "TIER_1_CLASSICAL",
                "TIER_2_MODERATE",
                "TIER_3_MODERN",
                "TIER_4_SPECULATIVE"
            ]

            result = ExtractionResult(
                extractor_name=name,
                data=extraction_data if extraction_data else {},
                scholarly_tier=scholarly_tier,
                source_attribution=source_attribution,
                ansari_validated=ansari_validated,
                error=None
            )
            extraction_results.append(result)
            successful_count += 1

        except Exception as e:
            # Capture error but continue with other extractors
            result = ExtractionResult(
                extractor_name=name,
                data={},
                scholarly_tier=getattr(extractor, 'SCHOLARLY_TIER', 'UNKNOWN'),
                source_attribution=getattr(extractor, 'SOURCE', 'Unknown source'),
                ansari_validated=False,
                error=str(e)
            )
            extraction_results.append(result)

    # Return response
    return ExtractionResponse(
        verse=verse,
        verse_reference=None,  # Would need additional parsing to extract this from text
        extractions=extraction_results,
        total_extractors=len(extractors_to_run),
        successful_extractions=successful_count
    )


@router.get("/extractors/list", response_model=ExtractorListResponse)
async def list_extractors() -> ExtractorListResponse:
    """
    List all available Quranic corpus extractors with metadata.

    Returns
    -------
    ExtractorListResponse
        Response containing information about all 20 extractors, including:
        - name: Extractor identifier
        - scholarly_tier: Ansari validation tier
        - source_attribution: Classical sources or frameworks
        - description: Human-readable description
    """
    # Get all extractors
    all_extractors = registry.all_extractors()

    # Extractor descriptions for all 20 extractors
    descriptions = {
        # TIER_1_CLASSICAL
        'naskh': 'Detects abrogated (mansukh) and abrogating (nasikh) verses',
        'asbab': 'Provides occasions of revelation (asbab al-nuzul) context',
        'balagha': 'Analyzes rhetorical devices and stylistic features',
        'qiraat': 'Documents Quranic recitation variants and readings',
        'cross_reference': 'Identifies internal cross-references within the Quran',
        'asmaul_husna': 'Maps divine attributes (Asma al-Husna) in context',
        # TIER_2_MODERATE
        'maqasid': 'Maps maqasid al-Shariah (objectives of Islamic law)',
        'addressee': 'Identifies and categorizes address targets in verses',
        'emotional_valence': 'Analyzes emotional tone and sentiment',
        'geographic': 'Tags geographical locations and place names',
        'qawaid': 'Applies fiqh maxims (qawa\'id) to verses',
        'botany': 'Extracts botanical and agricultural references',
        # TIER_3_MODERN
        'ring_composition': 'Detects ring composition and chiastic structures',
        'ecological_ethics': 'Analyzes environmental ethics and conservation themes',
        'character_network': 'Builds relationship networks of Quranic characters',
        'pedagogical': 'Assesses pedagogical complexity and learning level',
        'biblical_intertextuality': 'Identifies parallels with Biblical narratives',
        'translation_variance': 'Documents translation differences across versions',
        # TIER_4_SPECULATIVE
        'embryology': 'Analyzes references to fetal development stages',
        'phonosemantics': 'Studies sound-meaning associations in Arabic',
    }

    # Build extractor info list
    extractor_infos = []
    for name, extractor in all_extractors.items():
        info = ExtractorInfo(
            name=name,
            scholarly_tier=getattr(extractor, 'SCHOLARLY_TIER', 'UNKNOWN'),
            source_attribution=getattr(extractor, 'SOURCE', 'Unknown source'),
            description=descriptions.get(name, f'Extractor: {name}')
        )
        extractor_infos.append(info)

    # Sort by name for consistent ordering
    extractor_infos.sort(key=lambda x: x.name)

    return ExtractorListResponse(
        total_extractors=len(extractor_infos),
        extractors=extractor_infos
    )
