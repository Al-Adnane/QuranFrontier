"""Integration tests for Phase 5 Science Modules with ExtractorRegistry.

Task 5.2: Verify that all 5 science modules are:
1. Registered in ExtractorRegistry
2. Accessible via extract() method
3. Return mandatory islamic_source_reference field
4. Callable via API endpoints
"""

import pytest
from data.quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry


class TestScienceModulesRegistration:
    """Test that all 5 science modules are registered."""

    def setup_method(self):
        self.registry = ExtractorRegistry()

    def test_science_modules_registered(self):
        """Test that all 5 Phase 5 science modules are registered."""
        module_names = [
            'embryology_module',
            'botany_module',
            'medicine_module',
            'astronomy_module',
            'ecology_module',
        ]

        registered_extractors = self.registry.list_extractors()

        for module_name in module_names:
            assert module_name in registered_extractors, f"{module_name} not registered"

    def test_science_modules_count(self):
        """Test that registry has correct number of extractors (25 total: 20 + 5 new)."""
        all_extractors = self.registry.all_extractors()
        # Should have old extractors + 5 new science modules
        assert len(all_extractors) == 25

    def test_embryology_module_registered(self):
        """Test that EmbryologyModule is registered."""
        module = self.registry.get_extractor('embryology_module')
        assert module is not None
        assert hasattr(module, 'extract')

    def test_botany_module_registered(self):
        """Test that BotanyModule is registered."""
        module = self.registry.get_extractor('botany_module')
        assert module is not None
        assert hasattr(module, 'extract')

    def test_medicine_module_registered(self):
        """Test that MedicineModule is registered."""
        module = self.registry.get_extractor('medicine_module')
        assert module is not None
        assert hasattr(module, 'extract')

    def test_astronomy_module_registered(self):
        """Test that AstronomyModule is registered."""
        module = self.registry.get_extractor('astronomy_module')
        assert module is not None
        assert hasattr(module, 'extract')

    def test_ecology_module_registered(self):
        """Test that EcologyModule is registered."""
        module = self.registry.get_extractor('ecology_module')
        assert module is not None
        assert hasattr(module, 'extract')


class TestScienceModulesExtraction:
    """Test that science modules can extract from verses."""

    def setup_method(self):
        self.registry = ExtractorRegistry()

    def test_embryology_module_extract_works(self):
        """Test that EmbryologyModule.extract() works via registry."""
        module = self.registry.get_extractor('embryology_module')
        verse = 'النطفة علقة مضغة'
        result = module.extract(verse)

        assert 'verse' in result
        assert 'stages_found' in result
        assert isinstance(result['stages_found'], list)

    def test_botany_module_extract_works(self):
        """Test that BotanyModule.extract() works via registry."""
        module = self.registry.get_extractor('botany_module')
        verse = 'الزيتون والنخل'
        result = module.extract(verse)

        assert 'verse' in result
        assert 'plants_found' in result
        assert isinstance(result['plants_found'], list)

    def test_medicine_module_extract_works(self):
        """Test that MedicineModule.extract() works via registry."""
        module = self.registry.get_extractor('medicine_module')
        verse = 'الشفاء والدواء'
        result = module.extract(verse)

        assert 'verse' in result
        # Should have at least one of: humours, remedies, or concepts
        assert (len(result.get('humours_found', [])) > 0 or
                len(result.get('remedies_found', [])) > 0 or
                len(result.get('medical_concepts_found', [])) > 0)

    def test_astronomy_module_extract_works(self):
        """Test that AstronomyModule.extract() works via registry."""
        module = self.registry.get_extractor('astronomy_module')
        verse = 'الشمس والقمر والنجوم'
        result = module.extract(verse)

        assert 'verse' in result
        assert 'celestial_bodies' in result
        assert isinstance(result['celestial_bodies'], list)

    def test_ecology_module_extract_works(self):
        """Test that EcologyModule.extract() works via registry."""
        module = self.registry.get_extractor('ecology_module')
        verse = 'خليفة في الأرض'
        result = module.extract(verse)

        assert 'verse' in result
        assert 'principles_found' in result
        assert isinstance(result['principles_found'], list)


class TestMandatoryScienceModuleFields:
    """MANDATORY: Test that all science modules return islamic_source_reference."""

    def setup_method(self):
        self.registry = ExtractorRegistry()
        self.test_verses = {
            'embryology_module': 'النطفة',
            'botany_module': 'الزيتون',
            'medicine_module': 'الشفاء',
            'astronomy_module': 'الشمس',
            'ecology_module': 'خليفة',
        }

    def test_all_science_modules_return_islamic_source_reference(self):
        """MANDATORY: All science modules MUST return islamic_source_reference."""
        for module_name, test_verse in self.test_verses.items():
            module = self.registry.get_extractor(module_name)
            result = module.extract(test_verse)

            assert 'islamic_source_reference' in result, \
                f"{module_name} missing mandatory islamic_source_reference field"
            assert result['islamic_source_reference'] is not None
            assert len(result['islamic_source_reference']) > 0

    def test_embryology_module_includes_source_reference(self):
        """Test EmbryologyModule includes mandatory source reference."""
        module = self.registry.get_extractor('embryology_module')
        result = module.extract('النطفة')

        assert 'islamic_source_reference' in result
        assert 'Ibn Sina' in result['islamic_source_reference'] or 'Tafsir' in result['islamic_source_reference']

    def test_botany_module_includes_source_reference(self):
        """Test BotanyModule includes mandatory source reference."""
        module = self.registry.get_extractor('botany_module')
        result = module.extract('الزيتون')

        assert 'islamic_source_reference' in result
        assert 'Al-Dinawari' in result['islamic_source_reference'] or 'Ibn al-Baytar' in result['islamic_source_reference']

    def test_medicine_module_includes_source_reference(self):
        """Test MedicineModule includes mandatory source reference."""
        module = self.registry.get_extractor('medicine_module')
        result = module.extract('الشفاء')

        assert 'islamic_source_reference' in result
        assert 'Ibn Sina' in result['islamic_source_reference'] or 'Al-Zahrawi' in result['islamic_source_reference']

    def test_astronomy_module_includes_source_reference(self):
        """Test AstronomyModule includes mandatory source reference."""
        module = self.registry.get_extractor('astronomy_module')
        result = module.extract('الشمس')

        assert 'islamic_source_reference' in result
        assert 'Al-Biruni' in result['islamic_source_reference'] or 'Ibn Sina' in result['islamic_source_reference']

    def test_ecology_module_includes_source_reference(self):
        """Test EcologyModule includes mandatory source reference."""
        module = self.registry.get_extractor('ecology_module')
        result = module.extract('خليفة')

        assert 'islamic_source_reference' in result
        assert 'Ibn al-Qayyim' in result['islamic_source_reference'] or 'Al-Ghazali' in result['islamic_source_reference']


class TestScienceModulesTiers:
    """Test that science modules have correct scholarly tiers."""

    def setup_method(self):
        self.registry = ExtractorRegistry()

    def test_embryology_module_tier_1_classical(self):
        """Test EmbryologyModule is TIER_1_CLASSICAL."""
        module = self.registry.get_extractor('embryology_module')
        assert module.SCHOLARLY_TIER == 'TIER_1_CLASSICAL'

    def test_botany_module_tier_2_moderate(self):
        """Test BotanyModule is TIER_2_MODERATE."""
        module = self.registry.get_extractor('botany_module')
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'

    def test_medicine_module_tier_2_moderate(self):
        """Test MedicineModule is TIER_2_MODERATE."""
        module = self.registry.get_extractor('medicine_module')
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'

    def test_astronomy_module_tier_2_moderate(self):
        """Test AstronomyModule is TIER_2_MODERATE."""
        module = self.registry.get_extractor('astronomy_module')
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'

    def test_ecology_module_tier_1_classical(self):
        """Test EcologyModule is TIER_1_CLASSICAL."""
        module = self.registry.get_extractor('ecology_module')
        assert module.SCHOLARLY_TIER == 'TIER_1_CLASSICAL'

    def test_registry_tier_1_includes_new_modules(self):
        """Test that TIER_1_CLASSICAL now includes the 2 new science modules."""
        tier1 = self.registry.by_tier('TIER_1_CLASSICAL')
        # Should have: naskh, asbab, balagha, qiraat, cross_reference, asmaul_husna, embryology_module, ecology_module = 8
        assert len(tier1) == 8
        assert 'embryology_module' in tier1
        assert 'ecology_module' in tier1

    def test_registry_tier_2_includes_new_modules(self):
        """Test that TIER_2_MODERATE now includes the 3 new science modules."""
        tier2 = self.registry.by_tier('TIER_2_MODERATE')
        # Should have old + botany_module, medicine_module, astronomy_module = 9
        assert len(tier2) == 9
        assert 'botany_module' in tier2
        assert 'medicine_module' in tier2
        assert 'astronomy_module' in tier2
