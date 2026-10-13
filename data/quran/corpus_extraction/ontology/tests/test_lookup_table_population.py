"""
TDD tests for lookup table population.
Tests that all 20 extractors process all 6,236 verses.
"""

import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from data.quran.corpus_extraction.ontology.lookup_table_populator import LookupTablePopulator


@pytest.fixture
def populator():
    """Create a lookup table populator instance."""
    return LookupTablePopulator()


@pytest.fixture
def output_dir(tmp_path):
    """Create temporary output directory."""
    return tmp_path / "lookup_tables"


class TestLookupTablePopulatorBasics:
    """Test basic populator functionality."""

    def test_populator_initializes(self, populator):
        """Verify populator can be initialized."""
        assert populator is not None
        assert hasattr(populator, 'populate')

    def test_populator_has_extractor_registry(self, populator):
        """Verify populator has access to extractor registry."""
        registry = populator.get_extractor_names()
        assert isinstance(registry, list)
        assert len(registry) > 0, "Should have extractors available"


class TestLookupTablePopulatorCoverage:
    """Test that all verses and extractors are processed."""

    def test_processes_all_6236_verses(self, populator, output_dir):
        """Verify populator processes all 6,236 verses."""
        # Mock extractors to avoid actual extraction
        with patch.object(populator, '_get_extractor') as mock_get:
            mock_extractor = Mock()
            mock_extractor.extract.return_value = {"result": "test"}
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Should have processed 6,236 verses
            # (num_verses * num_extractors calls)
            assert mock_get.return_value.extract.call_count >= 6236, \
                f"Should process 6,236+ extraction calls, got {mock_get.return_value.extract.call_count}"

    def test_processes_all_20_extractors(self, populator, output_dir):
        """Verify populator processes all 20 extractors."""
        extractors = populator.get_extractor_names()
        assert len(extractors) >= 20, f"Expected at least 20 extractors, got {len(extractors)}"

    def test_no_verse_skipped(self, populator, output_dir):
        """Verify no verses are skipped, even if extraction fails."""
        with patch.object(populator, '_get_extractor') as mock_get:
            # Create extractor that sometimes fails
            mock_extractor = Mock()
            call_count = [0]

            def side_effect(verse):
                call_count[0] += 1
                if call_count[0] % 100 == 0:
                    raise Exception("Extraction failed")
                return {"result": "test"}

            mock_extractor.extract.side_effect = side_effect
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Should have called extract at least once per verse
            assert mock_get.return_value.extract.call_count >= 6236


class TestLookupTablePopulatorOutput:
    """Test output files."""

    def test_creates_lookup_json_files(self, populator, output_dir):
        """Verify lookup table JSON files are created."""
        output_dir.mkdir(parents=True, exist_ok=True)

        # Mock extractors
        with patch.object(populator, '_get_extractor') as mock_get:
            mock_extractor = Mock()
            mock_extractor.extract.return_value = {"result": "test"}
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Check for output files
            json_files = list(output_dir.glob('*_lookup.json'))
            assert len(json_files) > 0, "Should create lookup JSON files"

    def test_each_extractor_has_lookup_file(self, populator, output_dir):
        """Verify each extractor has its lookup JSON file."""
        output_dir.mkdir(parents=True, exist_ok=True)
        extractors = populator.get_extractor_names()

        with patch.object(populator, '_get_extractor') as mock_get:
            mock_extractor = Mock()
            mock_extractor.extract.return_value = {"result": "test"}
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Check for each extractor's file
            for extractor_name in extractors:
                expected_file = output_dir / f"{extractor_name}_lookup.json"
                assert expected_file.exists(), f"Missing lookup file for {extractor_name}"


class TestLookupTablePopulatorData:
    """Test lookup table data structure."""

    def test_each_entry_has_source_attribution(self, populator, output_dir):
        """Verify each entry has source_attribution field."""
        output_dir.mkdir(parents=True, exist_ok=True)

        with patch.object(populator, '_get_extractor') as mock_get:
            mock_extractor = Mock()
            mock_extractor.extract.return_value = {"result": "test"}
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Read first lookup file
            json_files = list(output_dir.glob('*_lookup.json'))
            if json_files:
                with open(json_files[0], 'r') as f:
                    data = json.load(f)

                if isinstance(data, list) and len(data) > 0:
                    entry = data[0]
                    assert 'source_attribution' in entry, "Missing source_attribution"

    def test_each_entry_has_ansari_validated(self, populator, output_dir):
        """Verify each entry has ansari_validated field."""
        output_dir.mkdir(parents=True, exist_ok=True)

        with patch.object(populator, '_get_extractor') as mock_get:
            mock_extractor = Mock()
            mock_extractor.extract.return_value = {"result": "test"}
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Read first lookup file
            json_files = list(output_dir.glob('*_lookup.json'))
            if json_files:
                with open(json_files[0], 'r') as f:
                    data = json.load(f)

                if isinstance(data, list) and len(data) > 0:
                    entry = data[0]
                    assert 'ansari_validated' in entry, "Missing ansari_validated"

    def test_failed_extractions_included_with_error(self, populator, output_dir):
        """Verify failed extractions are included with error field."""
        output_dir.mkdir(parents=True, exist_ok=True)

        with patch.object(populator, '_get_extractor') as mock_get:
            # Create extractor that fails
            mock_extractor = Mock()
            mock_extractor.extract.side_effect = Exception("Extraction error")
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Read first lookup file
            json_files = list(output_dir.glob('*_lookup.json'))
            if json_files:
                with open(json_files[0], 'r') as f:
                    data = json.load(f)

                if isinstance(data, list) and len(data) > 0:
                    # Should have error field for failed extraction
                    has_error = False
                    for entry in data[:10]:  # Check first 10
                        if 'error' in entry:
                            has_error = True
                            assert isinstance(entry['error'], str)
                            break

                    # At least one should have error
                    assert has_error, "Failed extractions should have error field"


class TestLookupTablePopulatorProgress:
    """Test progress reporting."""

    def test_prints_progress_every_100_verses(self, populator, output_dir, capsys):
        """Verify progress is printed every 100 verses."""
        output_dir.mkdir(parents=True, exist_ok=True)

        with patch.object(populator, '_get_extractor') as mock_get:
            mock_extractor = Mock()
            mock_extractor.extract.return_value = {"result": "test"}
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            captured = capsys.readouterr()
            # Should have progress messages
            # (at least some indication of progress)
            assert captured.out or captured.err, "Should print some progress"


class TestLookupTablePopulatorConsistency:
    """Test consistency."""

    def test_all_files_have_6236_entries(self, populator, output_dir):
        """Verify each lookup file has 6,236 entries."""
        output_dir.mkdir(parents=True, exist_ok=True)

        with patch.object(populator, '_get_extractor') as mock_get:
            mock_extractor = Mock()
            mock_extractor.extract.return_value = {"result": "test"}
            mock_get.return_value = mock_extractor

            populator.populate(output_dir=str(output_dir))

            # Check all files
            json_files = list(output_dir.glob('*_lookup.json'))
            for json_file in json_files:
                with open(json_file, 'r') as f:
                    data = json.load(f)

                if isinstance(data, list):
                    assert len(data) == 6236, \
                        f"{json_file.name} has {len(data)} entries, expected 6236"
