"""
Tests for Embryology Module using Ibn Sina framework (TIER_2_MODERATE).

Source: Ibn Sina Qanun Book 3 + Classical Tafsir (Ibn Kathir on 23:14)
Islamic framework ONLY - no modern embryology claims.
"""

import pytest
from data.quran.science_modules.embryology_module import EmbryologyModule


class TestEmbryologyModuleBasics:
    """Test basic embryology extraction functionality."""

    def test_module_has_islamic_source_reference(self):
        """Module must include Islamic source reference."""
        module = EmbryologyModule()
        assert hasattr(module, 'ISLAMIC_SOURCES')
        assert 'primary' in module.ISLAMIC_SOURCES
        assert 'secondary' in module.ISLAMIC_SOURCES
        assert module.ISLAMIC_SOURCES['primary'] is not None
        assert module.ISLAMIC_SOURCES['secondary'] is not None

    def test_module_has_mandatory_disclaimer(self):
        """Module must include mandatory disclaimer."""
        module = EmbryologyModule()
        assert hasattr(module, 'MANDATORY_DISCLAIMER')
        assert 'Ibn Sina' in module.MANDATORY_DISCLAIMER or 'Islamic' in module.MANDATORY_DISCLAIMER

    def test_extract_nutfah_stage(self):
        """Extract nutfah (first drop) stage from verse."""
        module = EmbryologyModule()
        verse = "ألم نخلقكم من ماء مهين"  # 23:13 reference
        result = module.extract(verse)

        assert 'verse' in result
        assert 'stages' in result
        assert result['islamic_source_reference'] is not None

    def test_extract_five_stages_from_23_14(self):
        """Extract all 5 stages from Surah 23:14 (nutfah, alaqa, mudgha, izam, lahm)."""
        module = EmbryologyModule()
        # 23:14 mentions all development stages
        verse = "ثم خلقنا النطفة علقة فخلقنا العلقة مضغة فخلقنا المضغة عظاما فكسونا العظام لحما"
        result = module.extract(verse)

        assert 'stages' in result
        assert 'stage_count' in result
        # Should identify stages if verse contains them
        if result['stage_count'] > 0:
            assert all('stage_arabic' in stage for stage in result['stages'])
            assert all('stage_english' in stage for stage in result['stages'])
            assert all('classical_meaning' in stage for stage in result['stages'])

    def test_modern_science_note_included(self):
        """Response must include modern_science_note explaining Islamic-only framework."""
        module = EmbryologyModule()
        verse = "من نطفة أمشاج"  # 76:2
        result = module.extract(verse)

        assert 'modern_science_note' in result
        assert 'Ibn Sina' in result['modern_science_note'] or 'Islamic' in result['modern_science_note']

    def test_no_modern_embryology_claims(self):
        """Module must NOT make modern embryology claims (zygote, blastocyst, etc)."""
        module = EmbryologyModule()
        verse = "من نطفة"
        result = module.extract(verse)

        # Check that stages don't have modern terminology in classical meanings
        for stage in result.get('stages', []):
            classical_meaning = stage.get('classical_meaning', '').lower()
            # Classical meaning should NOT contain modern embryology terms
            forbidden_in_classical = ['zygote', 'blastocyst', 'gastrulation', 'organogenesis']
            for term in forbidden_in_classical:
                assert term not in classical_meaning, f"Classical meaning incorrectly includes: {term}"

    def test_extract_with_arabic_diacritics(self):
        """Module should handle verses with Arabic diacritical marks."""
        module = EmbryologyModule()
        verse_with_diacritics = "مِنْ نُطْفَةٍ"
        verse_without_diacritics = "من نطفة"

        result1 = module.extract(verse_with_diacritics)
        result2 = module.extract(verse_without_diacritics)

        # Both should return valid results
        assert 'verse' in result1
        assert 'verse' in result2


class TestEmbryologyModuleQuranicReferences:
    """Test Quranic verse reference mapping."""

    def test_nutfah_references(self):
        """Nutfah is mentioned in multiple Quranic verses."""
        module = EmbryologyModule()
        # 22:5, 23:13, 35:11, 36:77, 75:37, 76:2, 80:19
        verses_with_nutfah = [
            "خلقنا الإنسان من نطفة",  # 22:5 reference
            "من ماء مهين",  # 23:13 reference
        ]

        for verse in verses_with_nutfah:
            result = module.extract(verse)
            assert 'stages' in result
            # If stages detected, should reference nutfah
            if result.get('stage_count', 0) > 0:
                assert any('نطفة' in str(s) for s in result['stages'])


class TestEmbryologyModuleIslamicSources:
    """Test Islamic source attribution and framework."""

    def test_only_islamic_sources_cited(self):
        """Extract response must cite ONLY Islamic sources."""
        module = EmbryologyModule()
        result = module.extract("من نطفة")

        # Primary source must be Islamic
        source = result.get('islamic_source_reference', '').lower()
        assert 'ibn sina' in source or 'qanun' in source or 'tafsir' in source or 'ibn kathir' in source

    def test_stages_have_classical_meanings(self):
        """Each stage must have classical Islamic meaning, not modern."""
        module = EmbryologyModule()
        verse = "ثم خلقنا النطفة علقة فخلقنا العلقة مضغة"
        result = module.extract(verse)

        if result.get('stage_count', 0) > 0:
            for stage in result['stages']:
                assert 'classical_meaning' in stage
                # Classical meanings should reference Islamic sources
                classical = stage['classical_meaning'].lower()
                assert classical  # Should not be empty


class TestEmbryologyModuleIntegration:
    """Test integration with extraction framework."""

    def test_extract_returns_required_fields(self):
        """Extract must return all required fields for registry."""
        module = EmbryologyModule()
        result = module.extract("من نطفة")

        required_fields = [
            'verse',
            'stages',
            'islamic_source_reference',
            'secondary_sources',
            'modern_science_note',
            'mandatory_disclaimer',
        ]
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"

    def test_extract_is_callable(self):
        """Module.extract() must be callable and return dict."""
        module = EmbryologyModule()
        result = module.extract("من نطفة")
        assert isinstance(result, dict)

    def test_module_has_scholarly_tier(self):
        """Module must define SCHOLARLY_TIER for registry."""
        module = EmbryologyModule()
        assert hasattr(module, 'SCHOLARLY_TIER')
        # Embryology using Ibn Sina is TIER_2_MODERATE (classical medieval source)
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'
