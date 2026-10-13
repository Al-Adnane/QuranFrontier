import pytest
from core.nomos.core.pipeline_scheduler import PipelineScheduler


class TestPipelineScheduler:
    def setup_method(self):
        self.scheduler = PipelineScheduler(max_workers=2)
        # Register test pipelines
        self.scheduler.register_pipeline(
            'simple_pipeline',
            [
                lambda x: x * 2,
                lambda x: x + 1,
            ]
        )

    def test_scheduler_initialization(self):
        assert self.scheduler.max_workers == 2
        assert len(self.scheduler.pipelines) == 1

    def test_register_pipeline(self):
        success = self.scheduler.register_pipeline(
            'test_pipeline',
            [lambda x: x]
        )
        assert success is True

    def test_schedule_pipeline(self):
        success = self.scheduler.schedule_pipeline(
            'simple_pipeline',
            5,
            'task_1'
        )
        assert success is True

    def test_execute_pipeline(self):
        result = self.scheduler.execute_pipeline('simple_pipeline', 5)
        assert result['status'] == 'completed'
        assert result['result'] == 11  # (5 * 2) + 1

    def test_get_pipeline_status(self):
        status = self.scheduler.get_pipeline_status('simple_pipeline')
        assert status['stages'] == 2
        assert status['status'] == 'registered'

    def test_get_queue_status(self):
        self.scheduler.schedule_pipeline('simple_pipeline', 5, 'task_1')
        queue_status = self.scheduler.get_queue_status()
        assert queue_status['queued_tasks'] >= 0
