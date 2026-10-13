"""
Tests for Botany Module using Al-Dinawari and Ibn al-Baytar (TIER_2_MODERATE).

Source: Al-Dinawari Kitab al-Nabat (Book of Plants) + Ibn al-Baytar Materia Medica
Islamic framework ONLY - no modern Linnaean taxonomy.
"""

import pytest
from data.quran.science_modules.botany_module import BotanyModule


class TestBotanyModuleBasics:
    """Test basic botany extraction functionality."""

    def test_module_has_islamic_source_reference(self):
        """Module must include Islamic source reference."""
        module = BotanyModule()
        assert hasattr(module, 'ISLAMIC_SOURCES')
        assert 'primary' in module.ISLAMIC_SOURCES
        assert 'secondary' in module.ISLAMIC_SOURCES

    def test_module_has_mandatory_disclaimer(self):
        """Module must include mandatory disclaimer."""
        module = BotanyModule()
        assert hasattr(module, 'MANDATORY_DISCLAIMER')
        assert 'Islamic' in module.MANDATORY_DISCLAIMER or 'classical' in module.MANDATORY_DISCLAIMER.lower()

    def test_extract_olive_plant(self):
        """Extract olive (olive tree) from verse."""
        module = BotanyModule()
        verse = "والزيتون وطور سينين"  # 95:1 reference
        result = module.extract(verse)

        assert 'verse' in result
        assert 'plants' in result
        assert result['islamic_source_reference'] is not None

    def test_extract_date_palm(self):
        """Extract date palm from verse."""
        module = BotanyModule()
        verse = "وجنى الأطلاع"  # Reference to date palm clusters
        result = module.extract(verse)

        assert 'verse' in result
        assert 'plants' in result

    def test_extract_fig_plant(self):
        """Extract fig from verse."""
        module = BotanyModule()
        verse = "والتين والزيتون"  # 95:1
        result = module.extract(verse)

        assert 'verse' in result
        assert 'plants' in result

    def test_modern_science_note_included(self):
        """Response must include modern_science_note."""
        module = BotanyModule()
        verse = "والزيتون"
        result = module.extract(verse)

        assert 'modern_science_note' in result
        # Should explicitly state that Linnaean taxonomy is NOT used
        assert 'does not use' in result['modern_science_note'].lower()

    def test_no_linnaean_taxonomy_used(self):
        """Module must NOT use modern Linnaean taxonomy (genus/species)."""
        module = BotanyModule()
        verse = "والزيتون"
        result = module.extract(verse)

        for plant in result.get('plants', []):
            plant_str = str(plant).lower()
            # Should not contain modern scientific names
            forbidden = ['olea europaea', 'genus', 'species', 'family']
            for term in forbidden:
                assert term not in plant_str, f"Module uses modern taxonomy: {term}"

    def test_extract_with_arabic_diacritics(self):
        """Module should handle verses with diacritical marks."""
        module = BotanyModule()
        verse_with_diacritics = "وَالزَّيْتُونَ"
        verse_without = "والزيتون"

        result1 = module.extract(verse_with_diacritics)
        result2 = module.extract(verse_without)

        assert 'verse' in result1
        assert 'verse' in result2


class TestBotanyModuleQuranicPlants:
    """Test extraction of Quranic plants."""

    def test_olive_in_multiple_verses(self):
        """Olive (zaytoona) appears in multiple Quranic verses."""
        module = BotanyModule()
        # Appears in 23:20, 24:35, 32:27, 80:29, 95:1
        verses = [
            "والزيتون",  # 95:1
            "زيت يضيء",  # 24:35 reference
        ]

        for verse in verses:
            result = module.extract(verse)
            assert 'plants' in result

    def test_date_palm_references(self):
        """Date palm (nakhla) appears in Quranic verses."""
        module = BotanyModule()
        verses = [
            "أو كالنخلة",  # Reference to date palm
        ]

        for verse in verses:
            result = module.extract(verse)
            assert 'plants' in result


class TestBotanyModuleIslamicSources:
    """Test Islamic source attribution."""

    def test_only_islamic_sources_cited(self):
        """Extract must cite ONLY Islamic sources."""
        module = BotanyModule()
        result = module.extract("والزيتون")

        source = result.get('islamic_source_reference', '').lower()
        assert 'dinawari' in source or 'ibn al-baytar' in source or 'classical' in source.lower()

    def test_plants_have_islamic_properties(self):
        """Each plant must have Islamic/classical properties, not modern botany."""
        module = BotanyModule()
        verse = "والزيتون"
        result = module.extract(verse)

        if result.get('plant_count', 0) > 0:
            for plant in result['plants']:
                # Should have classical/Islamic properties
                assert 'plant_name_arabic' in plant
                assert 'plant_name_english' in plant
                # Should have Islamic references (medicinal/religious value)


class TestBotanyModuleIntegration:
    """Test integration with extraction framework."""

    def test_extract_returns_required_fields(self):
        """Extract must return all required fields."""
        module = BotanyModule()
        result = module.extract("والزيتون")

        required_fields = [
            'verse',
            'plants',
            'islamic_source_reference',
            'secondary_sources',
            'modern_science_note',
            'mandatory_disclaimer',
        ]
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"

    def test_extract_is_callable(self):
        """Module.extract() must be callable and return dict."""
        module = BotanyModule()
        result = module.extract("والزيتون")
        assert isinstance(result, dict)

    def test_module_has_scholarly_tier(self):
        """Module must define SCHOLARLY_TIER."""
        module = BotanyModule()
        assert hasattr(module, 'SCHOLARLY_TIER')
        # Botany using Al-Dinawari is TIER_2_MODERATE (medieval Islamic source)
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'
