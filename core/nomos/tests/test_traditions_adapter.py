import pytest
from core.nomos.core.traditions_adapter import TraditionsAdapter


class TestTraditionsAdapter:
    def setup_method(self):
        self.adapter = TraditionsAdapter()
        self.adapter.register_tradition('Quran', ['research/science/quran/quranic_studies/'])
        self.adapter.register_tradition('Science', ['research/science/physics/', 'research/science/biology/'])

    def test_adapter_initialization(self):
        assert self.adapter is not None
        assert len(self.adapter.tradition_cache) == 2

    def test_register_tradition(self):
        success = self.adapter.register_tradition('Hadith', ['hadith/'])
        assert success is True

    def test_synthesis_query(self):
        result = self.adapter.synthesis_query("What is life?")
        assert result['status'] == 'synthesized'
        assert 'quranic' in result
        assert 'scientific' in result

    def test_validate_compatibility(self):
        result = self.adapter.validate_compatibility('Quran', 'Science', 'life')
        assert result['compatible'] is True
        assert 'confidence' in result

    def test_get_all_traditions(self):
        traditions = self.adapter.get_all_traditions()
        assert 'Quran' in traditions
        assert 'Science' in traditions

    def test_get_adapter_status(self):
        status = self.adapter.get_adapter_status()
        assert 'traditions' in status
        assert status['status'] == 'operational'
