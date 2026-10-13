"""
Tests for Ecology/Ethics Module using Ibn al-Qayyim (TIER_2_MODERATE).

Source: Ibn al-Qayyim Al-Jawziyya Madarij al-Salikin (Ranks of the Divine Seekers)
        Classical Islamic environmental ethics

Islamic framework ONLY - no modern environmental science.
"""

import pytest
from data.quran.science_modules.ecology_module import EcologyModule


class TestEcologyModuleBasics:
    """Test basic ecology extraction functionality."""

    def test_module_has_islamic_source_reference(self):
        """Module must include Islamic source reference."""
        module = EcologyModule()
        assert hasattr(module, 'ISLAMIC_SOURCES')
        assert 'primary' in module.ISLAMIC_SOURCES
        assert 'secondary' in module.ISLAMIC_SOURCES

    def test_module_has_mandatory_disclaimer(self):
        """Module must include mandatory disclaimer."""
        module = EcologyModule()
        assert hasattr(module, 'MANDATORY_DISCLAIMER')

    def test_extract_khalifah_stewardship(self):
        """Extract khalifah (stewardship) concept from verse."""
        module = EcologyModule()
        verse = "وإذ قال ربك للملائكة إني جاعل في الأرض خليفة"  # 2:30
        result = module.extract(verse)

        assert 'verse' in result
        assert 'ethical_principles' in result
        assert result['islamic_source_reference'] is not None

    def test_extract_mizan_balance(self):
        """Extract mizan (balance) concept from verse."""
        module = EcologyModule()
        verse = "والسماء رفعها ووضع الميزان"  # 55:7
        result = module.extract(verse)

        assert 'verse' in result
        assert 'ethical_principles' in result

    def test_extract_israf_excess(self):
        """Extract israf (excess/waste) concept from verse."""
        module = EcologyModule()
        verse = "ولا تسرفوا إنه لا يحب المسرفين"  # 6:141
        result = module.extract(verse)

        assert 'verse' in result
        assert 'ethical_principles' in result

    def test_modern_science_note_included(self):
        """Response must include modern_science_note."""
        module = EcologyModule()
        verse = "خليفة"
        result = module.extract(verse)

        assert 'modern_science_note' in result

    def test_no_modern_ecology_science(self):
        """Module must NOT claim modern ecology science (ecosystem, biodiversity, etc)."""
        module = EcologyModule()
        verse = "الأرض"
        result = module.extract(verse)

        for principle in result.get('ethical_principles', []):
            principle_str = str(principle).lower()
            # Should not make modern ecology claims
            forbidden = ['ecosystem', 'biodiversity', 'carrying capacity', 'trophic level']
            for term in forbidden:
                assert term not in principle_str, f"Module claims modern ecology: {term}"

    def test_extract_with_arabic_diacritics(self):
        """Module should handle verses with diacritical marks."""
        module = EcologyModule()
        verse_with_diacritics = "خَلِيفَةٌ"
        verse_without = "خليفة"

        result1 = module.extract(verse_with_diacritics)
        result2 = module.extract(verse_without)

        assert 'verse' in result1
        assert 'verse' in result2


class TestEcologyModuleQuranicReferences:
    """Test Quranic environmental references."""

    def test_khalifah_verses(self):
        """Khalifah (stewardship) appears in Quranic verses."""
        module = EcologyModule()
        verses = [
            "خليفة",  # 2:30
        ]

        for verse in verses:
            result = module.extract(verse)
            assert 'ethical_principles' in result

    def test_mizan_verses(self):
        """Mizan (balance) appears in Quranic verses."""
        module = EcologyModule()
        verses = [
            "الميزان",  # 55:7
        ]

        for verse in verses:
            result = module.extract(verse)
            assert 'ethical_principles' in result


class TestEcologyModuleIslamicSources:
    """Test Islamic source attribution."""

    def test_only_islamic_sources_cited(self):
        """Extract must cite ONLY Islamic sources."""
        module = EcologyModule()
        result = module.extract("خليفة")

        source = result.get('islamic_source_reference', '').lower()
        assert 'qayyim' in source or 'ibn al-qayyim' in source or 'madarij' in source or 'classical' in source.lower()

    def test_principles_have_islamic_properties(self):
        """Each principle must have Islamic/classical properties."""
        module = EcologyModule()
        verse = "خليفة"
        result = module.extract(verse)

        if result.get('principle_count', 0) > 0:
            for principle in result['ethical_principles']:
                assert 'principle_name_arabic' in principle
                assert 'principle_name_english' in principle


class TestEcologyModuleIntegration:
    """Test integration with extraction framework."""

    def test_extract_returns_required_fields(self):
        """Extract must return all required fields."""
        module = EcologyModule()
        result = module.extract("خليفة")

        required_fields = [
            'verse',
            'ethical_principles',
            'islamic_source_reference',
            'secondary_sources',
            'modern_science_note',
            'mandatory_disclaimer',
        ]
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"

    def test_extract_is_callable(self):
        """Module.extract() must be callable and return dict."""
        module = EcologyModule()
        result = module.extract("خليفة")
        assert isinstance(result, dict)

    def test_module_has_scholarly_tier(self):
        """Module must define SCHOLARLY_TIER."""
        module = EcologyModule()
        assert hasattr(module, 'SCHOLARLY_TIER')
        # Ecology/ethics using Ibn al-Qayyim is TIER_2_MODERATE
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'
