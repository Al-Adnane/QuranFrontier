"""
Tests for Medicine Module using Al-Razi + Ibn Sina + al-Zahrawi (TIER_2_MODERATE).

Source: Al-Razi Kitab al-Hawi (Comprehensive Medicine)
        Ibn Sina Qanun fi al-Tibb (Canon of Medicine)
        al-Zahrawi Al-Tasrif (Comprehensive Medical Handbook)

Islamic framework ONLY - no modern pathophysiology.
"""

import pytest
from data.quran.science_modules.medicine_module import MedicineModule


class TestMedicineModuleBasics:
    """Test basic medicine extraction functionality."""

    def test_module_has_islamic_source_reference(self):
        """Module must include Islamic source reference."""
        module = MedicineModule()
        assert hasattr(module, 'ISLAMIC_SOURCES')
        assert 'primary' in module.ISLAMIC_SOURCES
        assert 'secondary' in module.ISLAMIC_SOURCES

    def test_module_has_mandatory_disclaimer(self):
        """Module must include mandatory disclaimer."""
        module = MedicineModule()
        assert hasattr(module, 'MANDATORY_DISCLAIMER')
        assert 'Islamic' in module.MANDATORY_DISCLAIMER or 'classical' in module.MANDATORY_DISCLAIMER.lower()

    def test_extract_healing_reference(self):
        """Extract healing (shifa) references from verse."""
        module = MedicineModule()
        verse = "وننزل من القرآن ما هو شفاء ورحمة"  # 17:82
        result = module.extract(verse)

        assert 'verse' in result
        assert 'medical_concepts' in result
        assert result['islamic_source_reference'] is not None

    def test_extract_honey_reference(self):
        """Extract honey (asal) medical reference from verse."""
        module = MedicineModule()
        verse = "يخرج من بطونها شراب فيه شفاء للناس"  # 16:69
        result = module.extract(verse)

        assert 'verse' in result
        assert 'medical_concepts' in result

    def test_extract_disease_reference(self):
        """Extract disease references from verse."""
        module = MedicineModule()
        verse = "في قلوبهم مرض"  # 2:10
        result = module.extract(verse)

        assert 'verse' in result
        assert 'medical_concepts' in result

    def test_modern_science_note_included(self):
        """Response must include modern_science_note."""
        module = MedicineModule()
        verse = "شفاء"
        result = module.extract(verse)

        assert 'modern_science_note' in result
        # Should NOT claim modern pathophysiology
        assert 'pathophysiology' not in result['modern_science_note'].lower() or 'not' in result['modern_science_note'].lower()

    def test_no_modern_medicine_claims(self):
        """Module must NOT make modern medicine claims (germ theory, antibiotics, etc)."""
        module = MedicineModule()
        verse = "شفاء"
        result = module.extract(verse)

        for concept in result.get('medical_concepts', []):
            concept_str = str(concept).lower()
            # Should not contain modern medicine terminology without disclaimer
            forbidden = ['pathogen', 'antibiotic', 'cytokine', 'immune response']
            for term in forbidden:
                assert term not in concept_str, f"Module claims modern medicine: {term}"

    def test_extract_with_arabic_diacritics(self):
        """Module should handle verses with diacritical marks."""
        module = MedicineModule()
        verse_with_diacritics = "شِفَاءٌ"
        verse_without = "شفاء"

        result1 = module.extract(verse_with_diacritics)
        result2 = module.extract(verse_without)

        assert 'verse' in result1
        assert 'verse' in result2


class TestMedicineModuleQuranicReferences:
    """Test Quranic medical references."""

    def test_healing_verses(self):
        """Shifa (healing) appears in Quranic verses."""
        module = MedicineModule()
        verses = [
            "شفاء",  # 17:82, 26:80
        ]

        for verse in verses:
            result = module.extract(verse)
            assert 'medical_concepts' in result


class TestMedicineModuleIslamicSources:
    """Test Islamic source attribution."""

    def test_only_islamic_sources_cited(self):
        """Extract must cite ONLY Islamic sources."""
        module = MedicineModule()
        result = module.extract("شفاء")

        source = result.get('islamic_source_reference', '').lower()
        assert 'razi' in source or 'ibn sina' in source or 'zahrawi' in source or 'qanun' in source or 'hawi' in source

    def test_medical_concepts_have_islamic_properties(self):
        """Each medical concept must have Islamic/classical properties."""
        module = MedicineModule()
        verse = "شفاء"
        result = module.extract(verse)

        if result.get('concept_count', 0) > 0:
            for concept in result['medical_concepts']:
                assert 'concept_name_arabic' in concept
                assert 'concept_name_english' in concept


class TestMedicineModuleIntegration:
    """Test integration with extraction framework."""

    def test_extract_returns_required_fields(self):
        """Extract must return all required fields."""
        module = MedicineModule()
        result = module.extract("شفاء")

        required_fields = [
            'verse',
            'medical_concepts',
            'islamic_source_reference',
            'secondary_sources',
            'modern_science_note',
            'mandatory_disclaimer',
        ]
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"

    def test_extract_is_callable(self):
        """Module.extract() must be callable and return dict."""
        module = MedicineModule()
        result = module.extract("شفاء")
        assert isinstance(result, dict)

    def test_module_has_scholarly_tier(self):
        """Module must define SCHOLARLY_TIER."""
        module = MedicineModule()
        assert hasattr(module, 'SCHOLARLY_TIER')
        # Medicine using Al-Razi/Ibn Sina is TIER_2_MODERATE
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'
