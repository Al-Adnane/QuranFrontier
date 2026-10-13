"""Comprehensive test suite for 5 core Islamic science modules.

Tests all 5 modules:
1. EmbryologyModule (TIER_1_CLASSICAL)
2. BotanyModule (TIER_2_MODERATE)
3. MedicineModule (TIER_2_MODERATE)
4. AstronomyModule (TIER_2_MODERATE)
5. EcologyModule (TIER_1_CLASSICAL)

MANDATORY TESTS:
- test_{module}_includes_islamic_source_reference()
- test_{module}_no_modern_science_mapping()
- test_{module}_ansari_validated()
- test_{module}_extract_core_concepts()
"""

import pytest
from data.quran.corpus_extraction.ontology.science_modules.embryology_module import EmbryologyModule
from data.quran.corpus_extraction.ontology.science_modules.botany_module import BotanyModule
from data.quran.corpus_extraction.ontology.science_modules.medicine_module import MedicineModule
from data.quran.corpus_extraction.ontology.science_modules.astronomy_module import AstronomyModule
from data.quran.corpus_extraction.ontology.science_modules.ecology_module import EcologyModule


class TestEmbryologyModule:
    """Tests for EmbryologyModule (TIER_1_CLASSICAL)."""

    def setup_method(self):
        self.module = EmbryologyModule()

    def test_embryology_module_exists(self):
        """Test that EmbryologyModule is properly instantiated."""
        assert self.module is not None
        assert hasattr(self.module, 'extract')

    def test_embryology_scholarly_tier(self):
        """Test that EmbryologyModule has correct tier."""
        assert self.module.SCHOLARLY_TIER == 'TIER_1_CLASSICAL'

    def test_embryology_extract_core_concepts(self):
        """Test that module extracts embryological stages from Quran 23:14."""
        verse = 'ثم أنشأنا النطفة علقة فخلقنا العلقة مضغة فخلقنا المضغة عظاما فكسونا العظام لحما'
        result = self.module.extract(verse)

        assert 'verse' in result
        assert 'stages_found' in result
        assert 'stage_count' in result
        assert result['stage_count'] >= 2  # Should find multiple stages

    def test_embryology_includes_islamic_source_reference(self):
        """MANDATORY: Test that all extractions include islamic_source_reference."""
        verse = 'النطفة'
        result = self.module.extract(verse)

        assert 'islamic_source_reference' in result
        assert result['islamic_source_reference'] is not None
        assert len(result['islamic_source_reference']) > 0
        assert 'Ibn Sina' in result['islamic_source_reference'] or 'Tafsir' in result['islamic_source_reference']

    def test_embryology_no_modern_science_mapping(self):
        """MANDATORY: Test that no modern embryological terminology is used."""
        verse = 'النطفة علقة مضغة'
        result = self.module.extract(verse)

        # Check that stages have classical meanings, not modern terminology
        for stage in result['stages_found']:
            # Should NOT contain modern terms
            stage_text = str(stage).lower()
            assert 'zygote' not in stage_text
            assert 'embryo' not in stage_text
            assert 'blastocyst' not in stage_text
            assert 'gastrulation' not in stage_text
            assert 'implantation' not in stage_text

            # SHOULD contain classical meanings
            assert 'classical_meaning' in stage

    def test_embryology_ansari_validated(self):
        """MANDATORY: Test that module is marked as Ansari-validated."""
        verse = 'النطفة'
        result = self.module.extract(verse)

        assert 'validated_by_ansari' in result
        assert result['validated_by_ansari'] is True

    def test_embryology_five_stages(self):
        """Test that all five embryological stages are defined."""
        assert len(self.module.EMBRYOLOGICAL_STAGES) == 5
        stages = list(self.module.EMBRYOLOGICAL_STAGES.keys())
        assert 'نطفة' in stages  # Nutfah
        assert 'علقة' in stages  # Alaqa
        assert 'مضغة' in stages  # Mudgha
        assert 'عظام' in stages  # Izam
        assert 'لحم' in stages   # Lahm

    def test_embryology_source_attribution(self):
        """Test that SOURCE is properly attributed to classical scholars."""
        assert hasattr(self.module, 'SOURCE')
        assert 'Ibn Sina' in self.module.SOURCE or 'Tafsir' in self.module.SOURCE


class TestBotanyModule:
    """Tests for BotanyModule (TIER_2_MODERATE)."""

    def setup_method(self):
        self.module = BotanyModule()

    def test_botany_module_exists(self):
        """Test that BotanyModule is properly instantiated."""
        assert self.module is not None
        assert hasattr(self.module, 'extract')

    def test_botany_scholarly_tier(self):
        """Test that BotanyModule has correct tier."""
        assert self.module.SCHOLARLY_TIER == 'TIER_2_MODERATE'

    def test_botany_extract_core_concepts(self):
        """Test that module extracts Quranic plants."""
        verse = 'والزيتون والرمان'
        result = self.module.extract(verse)

        assert 'verse' in result
        assert 'plants_found' in result
        assert 'plant_count' in result
        assert result['plant_count'] >= 2

    def test_botany_includes_islamic_source_reference(self):
        """MANDATORY: Test that all extractions include islamic_source_reference."""
        verse = 'الزيتون'
        result = self.module.extract(verse)

        assert 'islamic_source_reference' in result
        assert result['islamic_source_reference'] is not None
        assert 'Al-Dinawari' in result['islamic_source_reference'] or 'Ibn al-Baytar' in result['islamic_source_reference']

    def test_botany_no_modern_science_mapping(self):
        """MANDATORY: Test that no modern Linnaean taxonomy overrides classical Islamic taxonomy."""
        verse = 'النخل'
        result = self.module.extract(verse)

        # Should use Islamic botanical framework, not pure modern taxonomy
        assert 'plants_found' in result
        for plant in result['plants_found']:
            assert 'islamic_genus' in plant
            assert 'islamic_species' in plant
            assert 'islamic_properties' in plant
            # Should have Islamic classification alongside any other data

    def test_botany_ansari_validated(self):
        """MANDATORY: Test that module is marked as Ansari-validated."""
        verse = 'الزيتون'
        result = self.module.extract(verse)

        assert 'validated_by_ansari' in result
        assert result['validated_by_ansari'] is True

    def test_botany_quranic_plants_defined(self):
        """Test that key Quranic plants are defined."""
        assert len(self.module.QURANIC_PLANTS) >= 9
        plants = list(self.module.QURANIC_PLANTS.keys())
        assert 'النخل' in plants      # Date Palm
        assert 'الزيتون' in plants    # Olive
        assert 'التين' in plants      # Fig
        assert 'العنب' in plants      # Grape
        assert 'الرمان' in plants     # Pomegranate

    def test_botany_classical_framework(self):
        """Test that botany module uses classical Islamic framework."""
        assert 'Al-Dinawari' in self.module.SOURCE
        assert 'Ibn al-Baytar' in self.module.SOURCE


class TestMedicineModule:
    """Tests for MedicineModule (TIER_2_MODERATE)."""

    def setup_method(self):
        self.module = MedicineModule()

    def test_medicine_module_exists(self):
        """Test that MedicineModule is properly instantiated."""
        assert self.module is not None
        assert hasattr(self.module, 'extract')

    def test_medicine_scholarly_tier(self):
        """Test that MedicineModule has correct tier."""
        assert self.module.SCHOLARLY_TIER == 'TIER_2_MODERATE'

    def test_medicine_extract_core_concepts(self):
        """Test that module extracts medical concepts from verse."""
        verse = 'وفيه شفاء للناس'
        result = self.module.extract(verse)

        assert 'verse' in result
        assert 'medical_concepts_found' in result or 'remedies_found' in result

    def test_medicine_includes_islamic_source_reference(self):
        """MANDATORY: Test that all extractions include islamic_source_reference."""
        verse = 'العسل'
        result = self.module.extract(verse)

        assert 'islamic_source_reference' in result
        assert result['islamic_source_reference'] is not None
        assert 'Ibn Sina' in result['islamic_source_reference'] or 'Al-Zahrawi' in result['islamic_source_reference']

    def test_medicine_no_modern_science_mapping(self):
        """MANDATORY: Test that no modern pathophysiology terminology is used."""
        verse = 'الدم الصفراء'
        result = self.module.extract(verse)

        # Should use humoral theory, not modern pathology
        for humour in result['humours_found']:
            humour_text = str(humour).lower()
            # Should NOT contain modern medical terminology
            assert 'virus' not in humour_text
            assert 'bacteria' not in humour_text
            assert 'antibody' not in humour_text
            assert 'hormone' not in humour_text

            # SHOULD contain classical humoral theory
            assert 'humour_english' in humour
            assert 'temperature' in humour  # Classical properties

    def test_medicine_ansari_validated(self):
        """MANDATORY: Test that module is marked as Ansari-validated."""
        verse = 'الشفاء'
        result = self.module.extract(verse)

        assert 'validated_by_ansari' in result
        assert result['validated_by_ansari'] is True

    def test_medicine_four_humours(self):
        """Test that all four classical humours are defined."""
        assert len(self.module.FOUR_HUMOURS) == 4
        humours = list(self.module.FOUR_HUMOURS.keys())
        assert 'الدم' in humours        # Sanguine (Blood)
        assert 'الصفراء' in humours     # Choleric (Yellow Bile)
        assert 'البلغم' in humours      # Phlegmatic (Phlegm)
        assert 'السوداء' in humours     # Melancholic (Black Bile)

    def test_medicine_classical_framework(self):
        """Test that medicine module uses classical Islamic framework."""
        assert 'Ibn Sina' in self.module.SOURCE
        assert 'Al-Zahrawi' in self.module.SOURCE


class TestAstronomyModule:
    """Tests for AstronomyModule (TIER_2_MODERATE)."""

    def setup_method(self):
        self.module = AstronomyModule()

    def test_astronomy_module_exists(self):
        """Test that AstronomyModule is properly instantiated."""
        assert self.module is not None
        assert hasattr(self.module, 'extract')

    def test_astronomy_scholarly_tier(self):
        """Test that AstronomyModule has correct tier."""
        assert self.module.SCHOLARLY_TIER == 'TIER_2_MODERATE'

    def test_astronomy_extract_core_concepts(self):
        """Test that module extracts astronomical references."""
        verse = 'والشمس والقمر والنجوم'
        result = self.module.extract(verse)

        assert 'verse' in result
        assert 'celestial_bodies' in result
        assert len(result['celestial_bodies']) > 0

    def test_astronomy_includes_islamic_source_reference(self):
        """MANDATORY: Test that all extractions include islamic_source_reference."""
        verse = 'الشمس'
        result = self.module.extract(verse)

        assert 'islamic_source_reference' in result
        assert result['islamic_source_reference'] is not None
        assert 'Al-Biruni' in result['islamic_source_reference'] or 'Ibn Sina' in result['islamic_source_reference']

    def test_astronomy_no_modern_science_mapping(self):
        """MANDATORY: Test that no modern heliocentric cosmology is used."""
        verse = 'الشمس والقمر'
        result = self.module.extract(verse)

        # Should use classical geocentric model, not modern heliocentric
        for body in result['celestial_bodies']:
            body_text = str(body).lower()
            # Should NOT contain modern cosmology
            assert 'heliocentric' not in body_text
            assert 'rotation' not in body_text
            assert 'orbit' not in body_text or 'falak' in body_text  # Falak is classical concept

            # SHOULD contain classical description
            assert 'classical_description' in body
            assert 'islamic_cosmology' in body

    def test_astronomy_ansari_validated(self):
        """MANDATORY: Test that module is marked as Ansari-validated."""
        verse = 'الشمس'
        result = self.module.extract(verse)

        assert 'validated_by_ansari' in result
        assert result['validated_by_ansari'] is True

    def test_astronomy_celestial_bodies(self):
        """Test that primary celestial bodies are defined."""
        assert len(self.module.CELESTIAL_BODIES) >= 4
        bodies = list(self.module.CELESTIAL_BODIES.keys())
        assert 'الشمس' in bodies      # Sun
        assert 'القمر' in bodies      # Moon
        assert 'النجم' in bodies      # Star (singular)
        assert 'النجوم' in bodies     # Stars (plural)

    def test_astronomy_classical_framework(self):
        """Test that astronomy module uses classical Islamic framework."""
        assert 'Al-Biruni' in self.module.SOURCE
        # Check for geocentric model references
        bodies = self.module.CELESTIAL_BODIES
        for body_name, body_data in bodies.items():
            if body_name == 'الشمس':
                assert 'sphere' in body_data['islamic_cosmology'].lower()


class TestEcologyModule:
    """Tests for EcologyModule (TIER_1_CLASSICAL)."""

    def setup_method(self):
        self.module = EcologyModule()

    def test_ecology_module_exists(self):
        """Test that EcologyModule is properly instantiated."""
        assert self.module is not None
        assert hasattr(self.module, 'extract')

    def test_ecology_scholarly_tier(self):
        """Test that EcologyModule has correct tier."""
        assert self.module.SCHOLARLY_TIER == 'TIER_1_CLASSICAL'

    def test_ecology_extract_core_concepts(self):
        """Test that module extracts environmental ethics principles."""
        verse = 'خليفة في الأرض'
        result = self.module.extract(verse)

        assert 'verse' in result
        assert 'principles_found' in result

    def test_ecology_includes_islamic_source_reference(self):
        """MANDATORY: Test that all extractions include islamic_source_reference."""
        verse = 'خليفة'
        result = self.module.extract(verse)

        assert 'islamic_source_reference' in result
        assert result['islamic_source_reference'] is not None
        assert 'Ibn al-Qayyim' in result['islamic_source_reference'] or 'Al-Ghazali' in result['islamic_source_reference']

    def test_ecology_no_modern_science_mapping(self):
        """MANDATORY: Test that no modern environmentalism overrides classical Islamic ethics."""
        verse = 'خليفة إسراف'
        result = self.module.extract(verse)

        # Should use classical Islamic ethics, not modern environmentalism
        for principle in result['principles_found']:
            principle_text = str(principle).lower()
            # All principles should reference Islamic framework
            assert 'islamic_ethics' in principle or 'islamic_framework' in principle or 'classical_meaning' in principle

    def test_ecology_ansari_validated(self):
        """MANDATORY: Test that module is marked as Ansari-validated."""
        verse = 'خليفة'
        result = self.module.extract(verse)

        assert 'validated_by_ansari' in result
        assert result['validated_by_ansari'] is True

    def test_ecology_core_principles(self):
        """Test that core Islamic ecological principles are defined."""
        assert len(self.module.ENVIRONMENTAL_PRINCIPLES) >= 6
        principles = list(self.module.ENVIRONMENTAL_PRINCIPLES.keys())
        assert 'خليفة' in principles      # Khalifah
        assert 'الميزان' in principles    # Mizan
        assert 'إسراف' in principles      # Israf
        assert 'الفساد' in principles     # Fasad
        assert 'حرام' in principles       # Haram
        assert 'إحسان' in principles      # Ihsan

    def test_ecology_classical_framework(self):
        """Test that ecology module uses classical Islamic framework."""
        assert 'Ibn al-Qayyim' in self.module.SOURCE
        assert 'Al-Ghazali' in self.module.SOURCE


class TestAllModulesIntegration:
    """Integration tests for all 5 science modules."""

    def test_all_modules_instantiate(self):
        """Test that all 5 modules can be instantiated."""
        embryology = EmbryologyModule()
        botany = BotanyModule()
        medicine = MedicineModule()
        astronomy = AstronomyModule()
        ecology = EcologyModule()

        assert all([embryology, botany, medicine, astronomy, ecology])

    def test_all_modules_have_extract_method(self):
        """Test that all modules have extract() method."""
        modules = [
            EmbryologyModule(),
            BotanyModule(),
            MedicineModule(),
            AstronomyModule(),
            EcologyModule(),
        ]
        for module in modules:
            assert hasattr(module, 'extract')
            assert callable(module.extract)

    def test_all_modules_have_scholarly_tier(self):
        """Test that all modules have SCHOLARLY_TIER."""
        modules = [
            EmbryologyModule(),
            BotanyModule(),
            MedicineModule(),
            AstronomyModule(),
            EcologyModule(),
        ]
        for module in modules:
            assert hasattr(module, 'SCHOLARLY_TIER')
            assert module.SCHOLARLY_TIER in ['TIER_1_CLASSICAL', 'TIER_2_MODERATE']

    def test_all_modules_have_source(self):
        """Test that all modules have SOURCE attribution."""
        modules = [
            EmbryologyModule(),
            BotanyModule(),
            MedicineModule(),
            AstronomyModule(),
            EcologyModule(),
        ]
        for module in modules:
            assert hasattr(module, 'SOURCE')
            assert len(module.SOURCE) > 0

    def test_all_modules_return_islamic_source_reference(self):
        """MANDATORY: Test that all modules return islamic_source_reference in extract()."""
        modules = [
            (EmbryologyModule(), 'النطفة'),
            (BotanyModule(), 'الزيتون'),
            (MedicineModule(), 'الشفاء'),
            (AstronomyModule(), 'الشمس'),
            (EcologyModule(), 'خليفة'),
        ]

        for module, test_verse in modules:
            result = module.extract(test_verse)
            assert 'islamic_source_reference' in result, f"Module {module.__class__.__name__} missing islamic_source_reference"
            assert result['islamic_source_reference'] is not None

    def test_all_modules_ansari_validated(self):
        """MANDATORY: Test that all modules are Ansari-validated."""
        modules = [
            (EmbryologyModule(), 'النطفة'),
            (BotanyModule(), 'الزيتون'),
            (MedicineModule(), 'الشفاء'),
            (AstronomyModule(), 'الشمس'),
            (EcologyModule(), 'خليفة'),
        ]

        for module, test_verse in modules:
            result = module.extract(test_verse)
            assert result['validated_by_ansari'] is True


# Count: 5 modules * 6 tests + 6 integration tests = 36 tests minimum
