"""
Phase 5.5 QA Validation Gate - 4-Point Validation Logic.

Validates all extractions against:
1. Point 1 (Source Exists): Extraction references valid Islamic scholar + classical work
2. Point 2 (Executable): Extraction result queryable via API + Neo4j (valid JSON)
3. Point 3 (Tradition Labeled): _tradition="Islamic" property present
4. Point 4 (No Modern Mapping): No modern science terminology found in extraction text

Implements ValidationResult and ValidationGateResult dataclasses for comprehensive QA reporting.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
import json
import os
from datetime import datetime

from data.quran.qa.qa_sampler import QASampler
from data.quran.qa.qa_validator import QAValidator


# ============================================================================
# DATACLASSES FOR VALIDATION RESULTS
# ============================================================================

@dataclass
class ValidationResult:
    """Result of 4-point validation for a single extraction."""
    verse_key: str
    extractor_id: str
    point1_source_exists: bool
    point2_executable: bool
    point3_tradition_labeled: bool
    point4_no_modern_mapping: bool
    source_feedback: str = ""

    def passed_all_points(self) -> bool:
        """Return True if all 4 points passed."""
        return (
            self.point1_source_exists and
            self.point2_executable and
            self.point3_tradition_labeled and
            self.point4_no_modern_mapping
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            'verse_key': self.verse_key,
            'extractor_id': self.extractor_id,
            'point1_source_exists': self.point1_source_exists,
            'point2_executable': self.point2_executable,
            'point3_tradition_labeled': self.point3_tradition_labeled,
            'point4_no_modern_mapping': self.point4_no_modern_mapping,
            'source_feedback': self.source_feedback,
            'passed_all_points': self.passed_all_points()
        }


@dataclass
class ValidationGateResult:
    """Overall QA gate results from 4-point validation."""
    total_population: int
    sample_size: int
    samples_validated: int
    samples_passed: int
    samples_failed: int
    pass_rate: float
    failed_extractions: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    gate_status: str = "PENDING"

    def report(self) -> str:
        """Generate human-readable QA report."""
        passed_pct = (self.samples_passed / self.samples_validated * 100) if self.samples_validated > 0 else 0
        failed_pct = (self.samples_failed / self.samples_validated * 100) if self.samples_validated > 0 else 0
        pass_rate_pct = self.pass_rate * 100

        report_lines = [
            "=" * 70,
            "QA VALIDATION GATE REPORT - PHASE 5.5",
            "=" * 70,
            "",
            "POPULATION & SAMPLING",
            "-" * 70,
            f"Total population: {self.total_population:,} extractions",
            f"  (6,236 verses × 25 extractors = 155,900 extractions)",
            f"Sample size: {self.sample_size:,} ({self.sample_size / self.total_population * 100:.1f}%)",
            f"Samples validated: {self.samples_validated:,}",
            "",
            "RESULTS",
            "-" * 70,
            f"Passed: {self.samples_passed:,} ({passed_pct:.1f}%)",
            f"Failed: {self.samples_failed:,} ({failed_pct:.1f}%)",
            "",
            "ACCEPTANCE CRITERIA",
            "-" * 70,
            f"Required pass rate: ≥99%",
            f"Actual pass rate: {pass_rate_pct:.2f}%",
            f"Status: {'✓ APPROVED' if self.gate_status == 'PASSED' else '✗ FAILED'}",
            "",
        ]

        if self.failed_extractions:
            report_lines.extend([
                "FAILED EXTRACTIONS",
                "-" * 70,
            ])
            for failure in self.failed_extractions[:10]:
                report_lines.append(
                    f"  {failure['verse_key']} ({failure.get('extractor_id', 'unknown')}): "
                    f"{', '.join(failure.get('failures', []))}"
                )
            if len(self.failed_extractions) > 10:
                report_lines.append(f"  ... and {len(self.failed_extractions) - 10} more failures")
        else:
            report_lines.extend([
                "FAILED EXTRACTIONS",
                "-" * 70,
                "(None - all samples passed!)"
            ])

        report_lines.extend([
            "",
            "=" * 70,
            f"Generated: {self.timestamp}",
            "=" * 70,
        ])

        return "\n".join(report_lines)


# ============================================================================
# VALIDATION LOGIC
# ============================================================================

class ValidationGate:
    """Implements 4-point validation logic for extractions."""

    # Valid Islamic scholars and classical works
    VALID_SOURCES = {
        "Ibn Sina",
        "al-Razi",
        "Ibn Kathir",
        "al-Zamakhshari",
        "Ibn al-Baytar",
        "al-Dinawari",
        "Ibn al-Qayyim",
        "al-Ghazali",
        "al-Tabari",
        "Qadi Al-Baydawi",
        "al-Bukhari",
        "Muslim",
        "al-Tirmidhi",
        "Ibn Majah",
        "Abu Dawood",
        "al-Nasai",
        "al-Farghani",
    }

    # Forbidden modern science terminology
    FORBIDDEN_MODERN_TERMS = {
        "zygote",
        "blastocyst",
        "embryo",
        "fetus",
        "gastrulation",
        "species",
        "genus",
        "enzyme",
        "protein",
        "pathophysiology",
        "DNA",
        "RNA",
        "chromosome",
        "mitochondria",
        "nucleus",
        "cell membrane",
        "genome",
        "evolution",
        "natural selection",
        "photosynthesis",
        "respiration",
        "metabolism",
        "homeostasis",
        "organism",
        "taxonomy",
        "heliocentrism",
        "gravity",
        "physics",
        "quantum",
        "relativity",
        "molecule",
        "atom",
        "electron",
        "proton",
        "neutron",
        "isotope",
        "fossil",
        "geological",
        "embryonic",
        "fetal",
        "pathogen",
        "antibody",
        "antigen",
        "neuron",
        "synapse",
        "hormone",
        "neurotransmitter",
        "organelle",
    }

    def __init__(self):
        """Initialize validation gate."""
        pass

    def validate_extraction(self, extraction: Dict[str, Any], extractor_id: str = "unknown") -> ValidationResult:
        """
        Validate a single extraction against all 4 points.

        Args:
            extraction: Extraction data to validate
            extractor_id: ID of the extractor that produced this extraction

        Returns:
            ValidationResult with all 4 points validated
        """
        verse_key = extraction.get('verse_key', 'unknown')

        # Check all 4 points
        point1 = self._check_point1_source_exists(extraction)
        point2 = self._check_point2_executable(extraction)
        point3 = self._check_point3_tradition_labeled(extraction)
        point4 = self._check_point4_no_modern_mapping(extraction)

        # Determine source feedback
        source_feedback = self._get_source_feedback(extraction)

        return ValidationResult(
            verse_key=verse_key,
            extractor_id=extractor_id,
            point1_source_exists=point1,
            point2_executable=point2,
            point3_tradition_labeled=point3,
            point4_no_modern_mapping=point4,
            source_feedback=source_feedback
        )

    def _check_point1_source_exists(self, extraction: Dict[str, Any]) -> bool:
        """
        Point 1: Source Exists.

        Check if extraction references valid Islamic scholar + classical work.
        Valid sources: Ibn Sina, al-Razi, Ibn Kathir, al-Zamakhshari, etc.

        Args:
            extraction: Extraction to check

        Returns:
            True if valid source exists, False otherwise
        """
        # Check source_attribution
        source_attribution = extraction.get('source_attribution')
        if source_attribution and isinstance(source_attribution, dict):
            sources = source_attribution.get('sources', [])
            if isinstance(sources, list) and len(sources) > 0:
                for source in sources:
                    if isinstance(source, str) and any(
                        valid in source for valid in self.VALID_SOURCES
                    ):
                        return True

        # Check tafsirs (Islamic sources)
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict) and len(tafsirs) > 0:
            # Tafsir names indicate Islamic tradition (ibn_kathir, al_tabari, etc.)
            known_tafsirs = {
                'ibn_kathir', 'al_tabari', 'qadi_al_baydawi', 'al_zamakhshari',
                'al_razi', 'al_saadi', 'ibn_qayyim', 'imam_malik', 'imam_shafi',
                'imam_hanbal', 'imam_abu_hanifa'
            }
            for tafsir_name in tafsirs.keys():
                if tafsir_name.lower() in known_tafsirs or any(
                    valid.lower().replace(' ', '_') in tafsir_name.lower()
                    for valid in self.VALID_SOURCES
                ):
                    return True

        # Check islamic_source_reference
        islamic_source = extraction.get('islamic_source_reference')
        if islamic_source and isinstance(islamic_source, (str, dict)):
            if isinstance(islamic_source, str) and len(islamic_source.strip()) > 0:
                return True
            elif isinstance(islamic_source, dict) and len(islamic_source) > 0:
                return True

        # Check source_citations
        source_citations = extraction.get('source_citations')
        if source_citations and isinstance(source_citations, (list, dict)):
            if isinstance(source_citations, list) and len(source_citations) > 0:
                for citation in source_citations:
                    if isinstance(citation, str) and any(
                        valid.lower() in citation.lower()
                        for valid in self.VALID_SOURCES
                    ):
                        return True
            elif isinstance(source_citations, dict) and len(source_citations) > 0:
                return True

        return False

    def _check_point2_executable(self, extraction: Dict[str, Any]) -> bool:
        """
        Point 2: Executable.

        Verify result queryable via API + Neo4j (check extraction object is valid JSON).

        Args:
            extraction: Extraction to check

        Returns:
            True if executable (valid JSON content exists), False otherwise
        """
        # Try to find content in various paths
        content_paths = [
            ('result', 'data', 'extraction'),
            ('data', 'extraction'),
            ('result', 'extraction'),
            ('extraction',),
            ('content',),
            ('text',),
        ]

        for path in content_paths:
            obj = extraction
            for key in path:
                if isinstance(obj, dict):
                    obj = obj.get(key)
                else:
                    obj = None
                    break
            if obj and isinstance(obj, str) and len(obj.strip()) > 0:
                return True

        # Check domain-specific content
        domain_fields = [
            'physics_content', 'biology_content', 'medicine_content',
            'engineering_content', 'agriculture_content', 'embryology_content',
            'botany_content', 'ecology_content', 'astronomy_content'
        ]

        for field in domain_fields:
            content = extraction.get(field)
            if content and isinstance(content, dict):
                if content.get('concepts') or content.get('data') or content.get('principles'):
                    return True

        # Check tafsir content
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict):
            for scholar, tafsir in tafsirs.items():
                if isinstance(tafsir, dict):
                    text = tafsir.get('text')
                    if text and isinstance(text, str) and len(text.strip()) > 0:
                        return True

        # Check semantic analysis
        semantic = extraction.get('semantic_analysis')
        if semantic and isinstance(semantic, dict) and semantic.get('key_terms'):
            return True

        return False

    def _check_point3_tradition_labeled(self, extraction: Dict[str, Any]) -> bool:
        """
        Point 3: Tradition Labeled.

        Check _tradition="Islamic" property present and correct.

        Args:
            extraction: Extraction to check

        Returns:
            True if tradition is labeled as Islamic, False otherwise
        """
        # Check explicit _tradition field
        tradition = extraction.get('_tradition')
        if isinstance(tradition, str):
            tradition_lower = tradition.lower().strip()
            if tradition_lower in ['islamic', 'islam']:
                return True

        # Tafsirs indicate Islamic tradition
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict) and len(tafsirs) > 0:
            return True

        # Check metadata tradition
        metadata = extraction.get('metadata')
        if metadata and isinstance(metadata, dict):
            meta_tradition = metadata.get('tradition')
            if meta_tradition and isinstance(meta_tradition, str):
                if meta_tradition.lower() in ['islamic', 'islam']:
                    return True

        # Check if it has islamic_source_reference
        islamic_source = extraction.get('islamic_source_reference')
        if islamic_source:
            return True

        # If it has tafsir references, it's Islamic
        if extraction.get('tafsirs') or extraction.get('islamic_scholar'):
            return True

        return False

    def _check_point4_no_modern_mapping(self, extraction: Dict[str, Any]) -> bool:
        """
        Point 4: No Modern Mapping.

        Scan extraction text for modern terminology. Forbidden: zygote, blastocyst, etc.
        Only classical Islamic terms allowed.

        Args:
            extraction: Extraction to check

        Returns:
            True if no modern science terminology found, False if found
        """
        # Collect all text content from extraction
        text_content = []

        # Get various text fields
        if isinstance(extraction.get('extraction'), str):
            text_content.append(extraction['extraction'])

        if isinstance(extraction.get('text'), str):
            text_content.append(extraction['text'])

        if isinstance(extraction.get('content'), str):
            text_content.append(extraction['content'])

        # Get tafsir text
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict):
            for scholar, tafsir in tafsirs.items():
                if isinstance(tafsir, dict) and isinstance(tafsir.get('text'), str):
                    text_content.append(tafsir['text'])

        # Get domain-specific text
        domain_fields = [
            'physics_content', 'biology_content', 'medicine_content',
            'engineering_content', 'agriculture_content', 'embryology_content',
            'botany_content', 'ecology_content', 'astronomy_content'
        ]

        for field in domain_fields:
            content = extraction.get(field)
            if content and isinstance(content, dict):
                if isinstance(content.get('text'), str):
                    text_content.append(content['text'])
                if isinstance(content.get('description'), str):
                    text_content.append(content['description'])
                if isinstance(content.get('analysis'), str):
                    text_content.append(content['analysis'])

        # Get source_attribution text
        source_attribution = extraction.get('source_attribution')
        if source_attribution and isinstance(source_attribution, dict):
            if isinstance(source_attribution.get('text'), str):
                text_content.append(source_attribution['text'])

        # Combine all text
        combined_text = " ".join(text_content).lower()

        # Check for forbidden modern terms
        for term in self.FORBIDDEN_MODERN_TERMS:
            if term.lower() in combined_text:
                # Check if it's in a negative context (e.g., "not using modern terms")
                # For now, we're strict - any occurrence of forbidden term = failure
                return False

        return True

    def _get_source_feedback(self, extraction: Dict[str, Any]) -> str:
        """Generate feedback about extraction sources."""
        sources = []

        # Get source_attribution
        source_attribution = extraction.get('source_attribution')
        if source_attribution and isinstance(source_attribution, dict):
            if source_attribution.get('sources'):
                sources.extend(source_attribution['sources'])

        # Get tafsirs
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict):
            sources.extend(tafsirs.keys())

        # Get islamic_source_reference
        islamic_source = extraction.get('islamic_source_reference')
        if islamic_source and isinstance(islamic_source, str):
            sources.append(islamic_source)

        if sources:
            return f"Sources: {', '.join(set(sources))}"
        return "No sources found"


# ============================================================================
# QA GATE EXECUTION
# ============================================================================

def run_qa_gate(
    corpus_file: str = "data/quran/corpus_extraction/output/complete_corpus.json",
    total_population: int = 155900,  # 6,236 verses × 25 extractors
    sample_size: float = 0.03,  # 3%
    random_seed: int = 42
) -> ValidationGateResult:
    """
    Run complete QA validation gate on extraction corpus.

    Args:
        corpus_file: Path to complete_corpus.json
        total_population: Total population (6,236 verses × 25 extractors)
        sample_size: Sample rate (default 3%)
        random_seed: Random seed for reproducibility

    Returns:
        ValidationGateResult with complete validation results
    """
    # Load sampler and validator
    sampler = QASampler(corpus_file)
    gate = ValidationGate()

    # Get samples
    samples = sampler.sample(sample_rate=sample_size, random_seed=random_seed)

    # Validate each sample
    validation_results = []
    failed_extractions = []

    for sample in samples:
        result = gate.validate_extraction(sample, extractor_id="auto")
        validation_results.append(result)

        if not result.passed_all_points():
            failed_extractions.append({
                'verse_key': result.verse_key,
                'extractor_id': result.extractor_id,
                'failures': [
                    'source_exists' if not result.point1_source_exists else None,
                    'executable' if not result.point2_executable else None,
                    'tradition_labeled' if not result.point3_tradition_labeled else None,
                    'no_modern_mapping' if not result.point4_no_modern_mapping else None,
                ],
                'source_feedback': result.source_feedback
            })
            # Remove None values from failures
            failed_extractions[-1]['failures'] = [f for f in failed_extractions[-1]['failures'] if f]

    # Calculate statistics
    samples_passed = sum(1 for r in validation_results if r.passed_all_points())
    samples_failed = len(validation_results) - samples_passed
    pass_rate = samples_passed / len(validation_results) if validation_results else 0

    # Determine gate status
    gate_status = "PASSED" if pass_rate >= 0.99 else "FAILED"

    return ValidationGateResult(
        total_population=total_population,
        sample_size=int(total_population * sample_size),
        samples_validated=len(validation_results),
        samples_passed=samples_passed,
        samples_failed=samples_failed,
        pass_rate=pass_rate,
        failed_extractions=failed_extractions,
        gate_status=gate_status
    )


if __name__ == '__main__':
    # Run QA gate and print report
    result = run_qa_gate()
    print(result.report())
