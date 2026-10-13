"""
Tests for Astronomy Module using Al-Farghani + al-Biruni (TIER_2_MODERATE).

Source: Al-Farghani Elements of Astronomy + al-Biruni astronomical works
Islamic framework ONLY - no modern astronomy claims.
"""

import pytest
from data.quran.science_modules.astronomy_module import AstronomyModule


class TestAstronomyModuleBasics:
    """Test basic astronomy extraction functionality."""

    def test_module_has_islamic_source_reference(self):
        """Module must include Islamic source reference."""
        module = AstronomyModule()
        assert hasattr(module, 'ISLAMIC_SOURCES')
        assert 'primary' in module.ISLAMIC_SOURCES
        assert 'secondary' in module.ISLAMIC_SOURCES

    def test_module_has_mandatory_disclaimer(self):
        """Module must include mandatory disclaimer."""
        module = AstronomyModule()
        assert hasattr(module, 'MANDATORY_DISCLAIMER')

    def test_extract_sun_reference(self):
        """Extract sun references from verse."""
        module = AstronomyModule()
        verse = "الشمس وضحاها"  # 91:1
        result = module.extract(verse)

        assert 'verse' in result
        assert 'celestial_bodies' in result
        assert result['islamic_source_reference'] is not None

    def test_extract_moon_reference(self):
        """Extract moon references from verse."""
        module = AstronomyModule()
        verse = "والقمر إذا تلاها"  # 91:2
        result = module.extract(verse)

        assert 'verse' in result
        assert 'celestial_bodies' in result

    def test_extract_stars_reference(self):
        """Extract star references from verse."""
        module = AstronomyModule()
        verse = "والنجم إذا هوى"  # 53:1
        result = module.extract(verse)

        assert 'verse' in result
        assert 'celestial_bodies' in result

    def test_modern_science_note_included(self):
        """Response must include modern_science_note."""
        module = AstronomyModule()
        verse = "الشمس"
        result = module.extract(verse)

        assert 'modern_science_note' in result

    def test_no_modern_astronomy_claims(self):
        """Module must NOT make modern astronomy claims."""
        module = AstronomyModule()
        verse = "الشمس"
        result = module.extract(verse)

        for body in result.get('celestial_bodies', []):
            body_str = str(body).lower()
            # Should not contain modern astronomy concepts
            forbidden = ['heliocentrism', 'light-year', 'parsec', 'spectral class']
            for term in forbidden:
                assert term not in body_str, f"Module claims modern astronomy: {term}"

    def test_extract_with_arabic_diacritics(self):
        """Module should handle verses with diacritical marks."""
        module = AstronomyModule()
        verse_with_diacritics = "الشَّمْسُ"
        verse_without = "الشمس"

        result1 = module.extract(verse_with_diacritics)
        result2 = module.extract(verse_without)

        assert 'verse' in result1
        assert 'verse' in result2


class TestAstronomyModuleQuranicReferences:
    """Test Quranic celestial references."""

    def test_sun_references(self):
        """Sun (shams) appears in multiple Quranic verses."""
        module = AstronomyModule()
        verses = [
            "الشمس",  # 91:1
        ]

        for verse in verses:
            result = module.extract(verse)
            assert 'celestial_bodies' in result

    def test_moon_references(self):
        """Moon (qamar) appears in Quranic verses."""
        module = AstronomyModule()
        verses = [
            "والقمر",  # 91:2
        ]

        for verse in verses:
            result = module.extract(verse)
            assert 'celestial_bodies' in result


class TestAstronomyModuleIslamicSources:
    """Test Islamic source attribution."""

    def test_only_islamic_sources_cited(self):
        """Extract must cite ONLY Islamic sources."""
        module = AstronomyModule()
        result = module.extract("الشمس")

        source = result.get('islamic_source_reference', '').lower()
        assert 'farghani' in source or 'al-biruni' in source or 'classical' in source.lower()

    def test_celestial_bodies_have_islamic_properties(self):
        """Each celestial body must have Islamic properties."""
        module = AstronomyModule()
        verse = "الشمس والقمر"
        result = module.extract(verse)

        if result.get('body_count', 0) > 0:
            for body in result['celestial_bodies']:
                assert 'body_name_arabic' in body
                assert 'body_name_english' in body


class TestAstronomyModuleIntegration:
    """Test integration with extraction framework."""

    def test_extract_returns_required_fields(self):
        """Extract must return all required fields."""
        module = AstronomyModule()
        result = module.extract("الشمس")

        required_fields = [
            'verse',
            'celestial_bodies',
            'islamic_source_reference',
            'secondary_sources',
            'modern_science_note',
            'mandatory_disclaimer',
        ]
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"

    def test_extract_is_callable(self):
        """Module.extract() must be callable and return dict."""
        module = AstronomyModule()
        result = module.extract("الشمس")
        assert isinstance(result, dict)

    def test_module_has_scholarly_tier(self):
        """Module must define SCHOLARLY_TIER."""
        module = AstronomyModule()
        assert hasattr(module, 'SCHOLARLY_TIER')
        # Astronomy using Al-Farghani is TIER_2_MODERATE
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'
