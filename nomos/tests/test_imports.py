"""Regression test for frontierqu imports.

This test verifies that all nomos/tests modules can import from frontierqu
without ImportError or ModuleNotFoundError exceptions. It serves as a
blocking dependency check before running the full test suite.

Task 1.1-1.2: Fix 136 frontierqu import failures in nomos/tests
"""

import sys
import importlib
from pathlib import Path


class TestImports:
    """Verify all test modules can import frontierqu modules."""

    def test_frontierqu_module_exists(self):
        """frontierqu module is registered in sys.modules."""
        assert 'frontierqu' in sys.modules, "frontierqu not found in sys.modules"

    def test_frontierqu_has_path(self):
        """frontierqu module has __path__ attribute pointing to src."""
        fm = sys.modules['frontierqu']
        assert hasattr(fm, '__path__'), "frontierqu missing __path__"
        assert fm.__path__, "frontierqu.__path__ is empty"

    def test_frontierqu_data_module_importable(self):
        """from frontierqu.data import quran_metadata works."""
        from frontierqu.data import quran_metadata as qm
        assert hasattr(qm, 'SURAH_METADATA')
        assert hasattr(qm, 'TOTAL_SURAHS')

    def test_frontierqu_core_tensor_importable(self):
        """from frontierqu.core.tensor import QuranicTensor works."""
        from frontierqu.core.tensor import QuranicTensor
        assert QuranicTensor is not None

    def test_frontierqu_core_simplicial_importable(self):
        """from frontierqu.core.simplicial import QuranicComplex works."""
        from frontierqu.core.simplicial import QuranicComplex
        assert QuranicComplex is not None

    def test_frontierqu_core_qiraat_importable(self):
        """from frontierqu.core.qiraat import various reading classes works."""
        from frontierqu.core.qiraat import (
            QiraatFiberBundle,
            Qari,
            Reading,
            CANONICAL_QURRA,
            get_readings_for_verse,
        )
        assert QiraatFiberBundle is not None
        assert Qari is not None
        assert Reading is not None
        assert len(CANONICAL_QURRA) == 10

    def test_frontierqu_data_quran_text_importable(self):
        """from frontierqu.data.quran_text import load_quran_corpus works."""
        from frontierqu.data.quran_text import load_quran_corpus
        assert callable(load_quran_corpus)

    def test_frontierqu_data_cross_references_importable(self):
        """from frontierqu.data.cross_references import CROSS_REFERENCES works."""
        from frontierqu.data.cross_references import CROSS_REFERENCES, THEMATIC_GROUPS
        assert isinstance(CROSS_REFERENCES, (list, tuple))
        assert isinstance(THEMATIC_GROUPS, dict)

    def test_frontierqu_agentic_agent_importable(self):
        """from frontierqu.agentic.agent import QuranicResearchAgent works."""
        from frontierqu.agentic.agent import QuranicResearchAgent, AgentResponse
        assert QuranicResearchAgent is not None
        assert AgentResponse is not None

    def test_frontierqu_agentic_tafsir_agent_importable(self):
        """from frontierqu.agentic.tafsir_agent import TafsirAgent works."""
        from frontierqu.agentic.tafsir_agent import TafsirAgent, TafsirEntry
        assert TafsirAgent is not None
        assert TafsirEntry is not None

    def test_frontierqu_agentic_tools_importable(self):
        """from frontierqu.agentic.tools import FRONTIERQU_TOOLS, execute_tool works."""
        from frontierqu.agentic.tools import FRONTIERQU_TOOLS, execute_tool
        assert FRONTIERQU_TOOLS is not None
        assert callable(execute_tool)

    def test_frontierqu_api_server_importable(self):
        """from frontierqu.api.server import app works."""
        from frontierqu.api.server import app
        assert app is not None

    def test_frontierqu_linguistic_sarf_importable(self):
        """from frontierqu.linguistic.sarf import analyze_word, ROOT_LEXICON works."""
        from frontierqu.linguistic.sarf import analyze_word, ROOT_LEXICON
        assert callable(analyze_word)
        assert isinstance(ROOT_LEXICON, dict)

    def test_frontierqu_linguistic_balaghah_importable(self):
        """from frontierqu.linguistic.balaghah import rhetorical_density works."""
        from frontierqu.linguistic.balaghah import rhetorical_density
        assert callable(rhetorical_density)

    def test_frontierqu_search_embedding_store_importable(self):
        """from frontierqu.search.embedding_store import EmbeddingStore works."""
        from frontierqu.search.embedding_store import EmbeddingStore
        assert EmbeddingStore is not None

    def test_all_agentic_tests_importable(self):
        """All agentic test modules can be imported."""
        test_dir = Path(__file__).parent / "agentic"
        test_files = list(test_dir.glob("test_*.py"))
        assert len(test_files) > 0, "No agentic test files found"

        for test_file in test_files:
            try:
                spec = importlib.util.spec_from_file_location(
                    test_file.stem, test_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            except (ImportError, ModuleNotFoundError) as e:
                raise AssertionError(
                    f"Failed to import {test_file.name}: {e}"
                ) from e

    def test_all_core_tests_importable(self):
        """All core test modules can be imported."""
        test_dir = Path(__file__).parent / "core"
        test_files = list(test_dir.glob("test_*.py"))
        assert len(test_files) > 0, "No core test files found"

        for test_file in test_files:
            try:
                spec = importlib.util.spec_from_file_location(
                    test_file.stem, test_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            except (ImportError, ModuleNotFoundError) as e:
                raise AssertionError(
                    f"Failed to import {test_file.name}: {e}"
                ) from e

    def test_all_api_tests_importable(self):
        """All api test modules can be imported."""
        test_dir = Path(__file__).parent / "api"
        test_files = list(test_dir.glob("test_*.py"))
        assert len(test_files) > 0, "No api test files found"

        for test_file in test_files:
            try:
                spec = importlib.util.spec_from_file_location(
                    test_file.stem, test_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            except (ImportError, ModuleNotFoundError) as e:
                raise AssertionError(
                    f"Failed to import {test_file.name}: {e}"
                ) from e

    def test_all_data_tests_importable(self):
        """All data test modules can be imported."""
        test_dir = Path(__file__).parent / "data"
        test_files = list(test_dir.glob("test_*.py"))
        assert len(test_files) > 0, "No data test files found"

        for test_file in test_files:
            try:
                spec = importlib.util.spec_from_file_location(
                    test_file.stem, test_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            except (ImportError, ModuleNotFoundError) as e:
                raise AssertionError(
                    f"Failed to import {test_file.name}: {e}"
                ) from e

    def test_all_geometry_tests_importable(self):
        """All geometry test modules can be imported."""
        test_dir = Path(__file__).parent / "geometry"
        test_files = list(test_dir.glob("test_*.py"))
        assert len(test_files) > 0, "No geometry test files found"

        for test_file in test_files:
            try:
                spec = importlib.util.spec_from_file_location(
                    test_file.stem, test_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            except (ImportError, ModuleNotFoundError) as e:
                raise AssertionError(
                    f"Failed to import {test_file.name}: {e}"
                ) from e
