import pytest
from core.nomos.core.autonomous_engine import AutonomousEngine


class TestAutonomousEngine:
    def setup_method(self):
        self.engine = AutonomousEngine()
        self.engine.initialize_system()

    def test_engine_initialization(self):
        assert self.engine.status == 'operational'
        assert self.engine.index is not None
        assert self.engine.router is not None

    def test_process_query(self):
        result = self.engine.process_query("What is life?")
        assert 'query' in result
        assert result['status'] == 'processed'

    def test_process_query_with_domain(self):
        result = self.engine.process_query("Tell me about physics", "physics")
        assert result['query'] == "Tell me about physics"

    def test_setup_reasoning_pipeline(self):
        success = self.engine.setup_reasoning_pipeline(
            'test_pipeline',
            [lambda x: x]
        )
        assert success is True

    def test_execute_reasoning(self):
        result = self.engine.execute_reasoning("What is knowledge?")
        assert 'routing' in result
        assert 'synthesis' in result

    def test_get_engine_status(self):
        status = self.engine.get_engine_status()
        assert status['status'] == 'operational'
        assert 'modules_available' in status

    def test_shutdown(self):
        success = self.engine.shutdown()
        assert success is True
        assert self.engine.status == 'shutdown'
