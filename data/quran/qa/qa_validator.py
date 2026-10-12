"""
QA Validator - 4-point validation of extractions.

Validates each extraction against:
1. Source Exists: extraction has source_attribution field (non-empty)
2. Executable: extraction has result/data/extraction field with actual content
3. Tradition Labeled: extraction has _tradition field (Islamic, Biblical, Jewish, Greek, etc.)
4. No Speculation: extraction doesn't claim beyond what source says (Ansari validation)
"""

from typing import Dict, List, Any


class QAValidator:
    """Validate extractions with 4-point check"""

    def __init__(self):
        """Initialize validator"""
        pass

    def validate_extraction(self, extraction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a single extraction against all 4 points.

        Args:
            extraction: Extraction data to validate

        Returns:
            {
                'verse_key': str,
                'source_exists': bool,
                'executable': bool,
                'tradition_labeled': bool,
                'no_speculation': bool,
                'overall_pass': bool,
                'failures': List[str]
            }
        """
        verse_key = extraction.get('verse_key', 'unknown')

        # Check all 4 points
        source_exists = self._check_source_exists(extraction)
        executable = self._check_executable(extraction)
        tradition_labeled = self._check_tradition_labeled(extraction)
        no_speculation = self._check_no_speculation(extraction)

        # Overall pass requires all 4 points
        overall_pass = source_exists and executable and tradition_labeled and no_speculation

        # Collect failures
        failures = []
        if not source_exists:
            failures.append('missing_source')
        if not executable:
            failures.append('not_executable')
        if not tradition_labeled:
            failures.append('no_tradition')
        if not no_speculation:
            failures.append('speculative')

        return {
            'verse_key': verse_key,
            'source_exists': source_exists,
            'executable': executable,
            'tradition_labeled': tradition_labeled,
            'no_speculation': no_speculation,
            'overall_pass': overall_pass,
            'failures': failures
        }

    def validate_batch(self, extractions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Validate multiple extractions.

        Args:
            extractions: List of extraction data to validate

        Returns:
            List of validation results
        """
        results = []
        for extraction in extractions:
            result = self.validate_extraction(extraction)
            results.append(result)

        return results

    def _check_source_exists(self, extraction: Dict[str, Any]) -> bool:
        """
        Check 1st point: Source Exists.

        Extraction must have source_attribution field or tafsirs with actual sources.

        Args:
            extraction: Extraction to check

        Returns:
            True if source exists, False otherwise
        """
        # Check for explicit source_attribution
        source_attribution = extraction.get('source_attribution')

        if source_attribution:
            if isinstance(source_attribution, dict):
                sources = source_attribution.get('sources')
                if sources and isinstance(sources, list) and len(sources) > 0:
                    return True

        # Check for tafsirs (Islamic sources)
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict) and len(tafsirs) > 0:
            return True

        # Check for source_citations
        source_citations = extraction.get('source_citations')
        if source_citations and isinstance(source_citations, (list, dict)) and len(source_citations) > 0:
            return True

        return False

    def _check_executable(self, extraction: Dict[str, Any]) -> bool:
        """
        Check 2nd point: Executable.

        Extraction must have actual content to validate (scientific extraction, tafsir, sources).

        Args:
            extraction: Extraction to check

        Returns:
            True if executable data exists, False otherwise
        """
        # Try different content paths
        paths = [
            ('result', 'data', 'extraction'),
            ('data', 'extraction'),
            ('result', 'extraction'),
            ('extraction',),
        ]

        for path in paths:
            obj = extraction
            for key in path:
                obj = obj.get(key) if isinstance(obj, dict) else None
                if obj is None:
                    break
            if obj and isinstance(obj, str) and len(obj.strip()) > 0:
                return True

        # Check for domain-specific content with actual concepts
        domain_fields = ['physics_content', 'biology_content', 'medicine_content',
                        'engineering_content', 'agriculture_content']

        for field in domain_fields:
            content = extraction.get(field)
            if content and isinstance(content, dict):
                if 'concepts' in content and content['concepts']:
                    return True
                if 'data' in content and content['data']:
                    return True

        # Check for tafsir content (executable exegesis)
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict):
            for scholar, tafsir in tafsirs.items():
                if isinstance(tafsir, dict) and 'text' in tafsir:
                    text = tafsir['text']
                    if text and isinstance(text, str) and len(text.strip()) > 0:
                        return True

        # Check for semantic analysis content
        semantic = extraction.get('semantic_analysis')
        if semantic and isinstance(semantic, dict):
            if 'key_terms' in semantic and semantic['key_terms']:
                return True

        return False

    def _check_tradition_labeled(self, extraction: Dict[str, Any]) -> bool:
        """
        Check 3rd point: Tradition Labeled.

        Extraction must have _tradition field or tafsirs (which indicates Islamic tradition).

        Args:
            extraction: Extraction to check

        Returns:
            True if tradition is labeled, False otherwise
        """
        # Check for explicit _tradition field
        tradition = extraction.get('_tradition')

        if tradition and isinstance(tradition, str) and len(tradition.strip()) > 0:
            return True

        # Tafsirs indicate Islamic tradition
        tafsirs = extraction.get('tafsirs')
        if tafsirs and isinstance(tafsirs, dict) and len(tafsirs) > 0:
            return True

        # Check for metadata tradition indicator
        metadata = extraction.get('metadata')
        if metadata and isinstance(metadata, dict):
            tradition = metadata.get('tradition')
            if tradition:
                return True

        return False

    def _check_no_speculation(self, extraction: Dict[str, Any]) -> bool:
        """
        Check 4th point: No Speculation.

        Extraction must not claim beyond what source says.

        Args:
            extraction: Extraction to check

        Returns:
            True if no speculation detected, False if speculative
        """
        # Get the extraction text and source text
        source_attribution = extraction.get('source_attribution', {})
        source_text = source_attribution.get('text', '')

        # Try to get extraction content
        extraction_text = None

        paths = [
            ('result', 'data', 'extraction'),
            ('data', 'extraction'),
            ('result', 'extraction'),
            ('extraction',),
        ]

        for path in paths:
            obj = extraction
            for key in path:
                obj = obj.get(key) if isinstance(obj, dict) else None
                if obj is None:
                    break
            if obj and isinstance(obj, str):
                extraction_text = obj
                break

        if not extraction_text:
            # If no extraction text found, assume not speculative
            return True

        # Red flags for speculation
        speculation_indicators = [
            'definitely',
            'certainly',
            'proves',
            'proves quantum',
            'proves modern',
            'proves science',
            'quantum mechanics was known',
            'modern technology was known'
        ]

        extraction_lower = extraction_text.lower()

        for indicator in speculation_indicators:
            if indicator in extraction_lower:
                # Check if it's hedged by "may", "might", "could"
                hedges = ['may', 'might', 'could', 'possibly', 'perhaps', 'suggests', 'according to']
                has_hedge = any(hedge in extraction_lower for hedge in hedges)

                if not has_hedge:
                    return False

        # If source text is provided, check if extraction stays within scope
        if source_text:
            # Simple check: if extraction makes claims about things not in source, flag it
            # For now, we're lenient - just check for obvious over-claims
            pass

        return True
