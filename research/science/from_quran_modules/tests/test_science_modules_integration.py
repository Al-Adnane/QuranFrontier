"""
Integration test suite for Phase 5 Islamic Science Modules (Batch 1).

Tests that all 5 core modules follow the "Islamic Sources Only" principle:
1. Embryology (Ibn Sina)
2. Botany (Al-Dinawari + Ibn al-Baytar)
3. Astronomy (Al-Farghani + al-Biruni)
4. Medicine (Al-Razi + Ibn Sina + al-Zahrawi)
5. Ecology/Ethics (Ibn al-Qayyim)

Ensures:
- All modules have islamic_source_reference
- All modules have mandatory_disclaimer
- All modules have modern_science_note
- No module claims Quran is science textbook
- All modules are executable via extract() method
- All modules properly classified as TIER_2_MODERATE
"""

import pytest
from data.quran.science_modules.embryology_module import EmbryologyModule
from data.quran.science_modules.botany_module import BotanyModule
from data.quran.science_modules.astronomy_module import AstronomyModule
from data.quran.science_modules.medicine_module import MedicineModule
from data.quran.science_modules.ecology_module import EcologyModule


class TestAllModulesPresent:
    """Test that all 5 modules can be imported and instantiated."""

    def test_embryology_module_importable(self):
        """Embryology module can be imported and instantiated."""
        module = EmbryologyModule()
        assert module is not None

    def test_botany_module_importable(self):
        """Botany module can be imported and instantiated."""
        module = BotanyModule()
        assert module is not None

    def test_astronomy_module_importable(self):
        """Astronomy module can be imported and instantiated."""
        module = AstronomyModule()
        assert module is not None

    def test_medicine_module_importable(self):
        """Medicine module can be imported and instantiated."""
        module = MedicineModule()
        assert module is not None

    def test_ecology_module_importable(self):
        """Ecology module can be imported and instantiated."""
        module = EcologyModule()
        assert module is not None


class TestAllModulesHaveIslamicSources:
    """Test all modules have Islamic source attribution."""

    @pytest.mark.parametrize("module_class,expected_sources", [
        (EmbryologyModule, ['ibn sina', 'qanun']),
        (BotanyModule, ['dinawari', 'ibn al-baytar']),
        (AstronomyModule, ['farghani', 'al-biruni']),
        (MedicineModule, ['razi', 'ibn sina', 'zahrawi']),
        (EcologyModule, ['qayyim', 'madarij']),
    ])
    def test_module_has_islamic_sources(self, module_class, expected_sources):
        """Each module must cite specific Islamic sources."""
        module = module_class()
        verse = "الحمد لله"  # Neutral test verse

        result = module.extract(verse)
        assert 'islamic_source_reference' in result

        source_lower = result['islamic_source_reference'].lower()
        # At least one of the expected sources should be mentioned
        assert any(s in source_lower for s in expected_sources), \
            f"{module_class.__name__} missing expected sources: {expected_sources}"


class TestAllModulesHaveMandatoryDisclaimers:
    """Test all modules have mandatory disclaimers."""

    @pytest.mark.parametrize("module_class", [
        EmbryologyModule,
        BotanyModule,
        AstronomyModule,
        MedicineModule,
        EcologyModule,
    ])
    def test_module_has_mandatory_disclaimer(self, module_class):
        """Each module must have a mandatory disclaimer."""
        module = module_class()
        assert hasattr(module, 'MANDATORY_DISCLAIMER')
        assert len(module.MANDATORY_DISCLAIMER) > 0
        assert 'Islamic' in module.MANDATORY_DISCLAIMER or 'ISLAMIC' in module.MANDATORY_DISCLAIMER


class TestAllModulesHaveModernScienceNotes:
    """Test all modules explain why they DON'T use modern science."""

    @pytest.mark.parametrize("module_class", [
        EmbryologyModule,
        BotanyModule,
        AstronomyModule,
        MedicineModule,
        EcologyModule,
    ])
    def test_extract_includes_modern_science_note(self, module_class):
        """Each extraction must include modern_science_note."""
        module = module_class()
        verse = "الحمد لله"
        result = module.extract(verse)

        assert 'modern_science_note' in result
        assert len(result['modern_science_note']) > 0


class TestNoModernScienceBackwardMapping:
    """Test that modules explicitly avoid modern science claims."""

    def test_embryology_no_zygote_claims(self):
        """Embryology must not claim to describe zygote/blastocyst."""
        module = EmbryologyModule()
        result = module.extract("من نطفة")

        # Check that stages use classical meanings only
        for stage in result.get('stages', []):
            classical = stage.get('classical_meaning', '').lower()
            assert 'zygote' not in classical
            assert 'blastocyst' not in classical

    def test_botany_no_linnean_taxonomy(self):
        """Botany must not use Linnaean taxonomy."""
        module = BotanyModule()
        result = module.extract("والزيتون")

        # Should explicitly state Linnaean is NOT used
        note = result.get('modern_science_note', '').lower()
        assert 'linnaean' not in note or 'does not use' in note

    def test_astronomy_no_heliocentrism(self):
        """Astronomy must not claim heliocentric model."""
        module = AstronomyModule()
        result = module.extract("الشمس")

        # Should describe geocentric framework as medieval
        note = result.get('modern_science_note', '').lower()
        assert 'geocentric' not in note or 'medieval' in note

    def test_medicine_no_pathophysiology(self):
        """Medicine must not claim modern pathophysiology."""
        module = MedicineModule()
        result = module.extract("شفاء")

        note = result.get('modern_science_note', '').lower()
        # Either doesn't mention pathophysiology, or says it's not used
        if 'pathophysiology' in note:
            assert 'not' in note

    def test_ecology_no_ecosystem_science(self):
        """Ecology must not claim modern ecosystem science."""
        module = EcologyModule()
        result = module.extract("خليفة")

        note = result.get('modern_science_note', '').lower()
        # Either doesn't mention ecosystem, or says it's not used
        if 'ecosystem' in note:
            assert 'not' in note or 'are NOT' in result['modern_science_note']


class TestAllModulesExecutable:
    """Test that all modules can execute extract() method."""

    @pytest.mark.parametrize("module_class,test_verse", [
        (EmbryologyModule, "من نطفة"),
        (BotanyModule, "والزيتون"),
        (AstronomyModule, "الشمس"),
        (MedicineModule, "شفاء"),
        (EcologyModule, "خليفة"),
    ])
    def test_module_extract_is_executable(self, module_class, test_verse):
        """Module.extract() must execute successfully."""
        module = module_class()
        result = module.extract(test_verse)

        # Result should be dict with required fields
        assert isinstance(result, dict)
        assert 'verse' in result
        assert 'islamic_source_reference' in result
        assert 'modern_science_note' in result


class TestAllModulesCorrectlyTiered:
    """Test that all modules are classified as TIER_2_MODERATE."""

    @pytest.mark.parametrize("module_class", [
        EmbryologyModule,
        BotanyModule,
        AstronomyModule,
        MedicineModule,
        EcologyModule,
    ])
    def test_module_is_tier_2_moderate(self, module_class):
        """All Batch 1 modules must be TIER_2_MODERATE."""
        module = module_class()
        assert hasattr(module, 'SCHOLARLY_TIER')
        assert module.SCHOLARLY_TIER == 'TIER_2_MODERATE'


class TestNoQuranAsScienceTextbookClaim:
    """Test that modules explicitly state Quran is not a science textbook."""

    @pytest.mark.parametrize("module_class", [
        EmbryologyModule,
        BotanyModule,
        AstronomyModule,
        MedicineModule,
        EcologyModule,
    ])
    def test_disclaimer_mentions_not_science_textbook(self, module_class):
        """Each module's disclaimer must clarify Quran is not a science textbook."""
        module = module_class()
        disclaimer = module.MANDATORY_DISCLAIMER.lower()

        # Should explicitly state Quran is not science textbook
        assert 'not' in disclaimer and ('science' in disclaimer or 'textbook' in disclaimer)


class TestIslamicSourcesOnlyCompliance:
    """Test "Islamic Sources Only" principle compliance."""

    def test_embryology_uses_ibn_sina_only(self):
        """Embryology cites Ibn Sina, not modern embryology."""
        module = EmbryologyModule()
        result = module.extract("نطفة")

        # Find stages if any
        for stage in result.get('stages', []):
            assert 'ibn_sina_reference' in stage or 'classical_meaning' in stage

    def test_botany_uses_al_dinawari_only(self):
        """Botany cites Al-Dinawari, not modern taxonomy."""
        module = BotanyModule()
        result = module.extract("زيتون")

        # Find plants if any
        for plant in result.get('plants', []):
            assert 'al_dinawari_reference' in plant

    def test_astronomy_uses_al_farghani_only(self):
        """Astronomy cites Al-Farghani, not modern astronomy."""
        module = AstronomyModule()
        result = module.extract("شمس")

        # Find bodies if any
        for body in result.get('celestial_bodies', []):
            assert 'al_farghani_reference' in body

    def test_medicine_uses_al_razi_ibn_sina_only(self):
        """Medicine cites classical Islamic sources, not modern medicine."""
        module = MedicineModule()
        result = module.extract("شفاء")

        # Find concepts if any
        for concept in result.get('medical_concepts', []):
            assert 'al_razi_reference' in concept or 'ibn_sina_reference' in concept

    def test_ecology_uses_ibn_al_qayyim_only(self):
        """Ecology cites Ibn al-Qayyim, not modern environmental science."""
        module = EcologyModule()
        result = module.extract("خليفة")

        # Find principles if any
        for principle in result.get('ethical_principles', []):
            assert 'ibn_al_qayyim_reference' in principle


class TestAllModulesReturnConsistentStructure:
    """Test that all modules return consistent response structure."""

    @pytest.mark.parametrize("module_class,test_verse", [
        (EmbryologyModule, "من نطفة"),
        (BotanyModule, "والزيتون"),
        (AstronomyModule, "الشمس"),
        (MedicineModule, "شفاء"),
        (EcologyModule, "خليفة"),
    ])
    def test_extract_returns_standard_fields(self, module_class, test_verse):
        """All extracts must return standard fields."""
        module = module_class()
        result = module.extract(test_verse)

        required_fields = [
            'verse',
            'islamic_source_reference',
            'secondary_sources',
            'modern_science_note',
            'mandatory_disclaimer',
            'scholarly_tier',
        ]

        for field in required_fields:
            assert field in result, f"{module_class.__name__} missing field: {field}"
            assert result[field] is not None, f"{module_class.__name__} has None for {field}"
