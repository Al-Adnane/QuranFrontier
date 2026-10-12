from typing import Dict, List, Any, Callable
import queue
import threading
from datetime import datetime


class PipelineScheduler:
    """Schedule and execute module execution pipelines."""

    def __init__(self, max_workers: int = 4):
        """Initialize scheduler.

        Args:
            max_workers: Maximum concurrent pipeline workers
        """
        self.max_workers = max_workers
        self.task_queue = queue.Queue()
        self.results = {}
        self.pipelines = {}
        self.workers = []

    def register_pipeline(self, name: str, stages: List[Callable]) -> bool:
        """Register a pipeline with named stages.

        Args:
            name: Pipeline name
            stages: List of callable stages to execute in order

        Returns:
            True if registered successfully
        """
        if name in self.pipelines:
            return False

        self.pipelines[name] = {
            'name': name,
            'stages': stages,
            'created': datetime.now(),
            'status': 'registered'
        }
        return True

    def schedule_pipeline(self, pipeline_name: str, input_data: Any, task_id: str) -> bool:
        """Schedule a pipeline for execution.

        Args:
            pipeline_name: Name of registered pipeline
            input_data: Data to pass through pipeline
            task_id: Unique task identifier

        Returns:
            True if scheduled successfully
        """
        if pipeline_name not in self.pipelines:
            return False

        task = {
            'task_id': task_id,
            'pipeline': pipeline_name,
            'input': input_data,
            'status': 'queued',
            'created': datetime.now()
        }

        self.task_queue.put(task)
        return True

    def execute_pipeline(self, pipeline_name: str, input_data: Any) -> Dict[str, Any]:
        """Execute pipeline synchronously.

        Args:
            pipeline_name: Name of pipeline to execute
            input_data: Input data for pipeline

        Returns:
            Dict with stage results
        """
        if pipeline_name not in self.pipelines:
            return {'error': f'Pipeline not found: {pipeline_name}'}

        pipeline = self.pipelines[pipeline_name]
        result = input_data
        stage_results = {}

        for i, stage in enumerate(pipeline['stages']):
            try:
                stage_name = stage.__name__ if hasattr(stage, '__name__') else f'stage_{i}'
                result = stage(result)
                stage_results[stage_name] = result
            except Exception as e:
                return {
                    'error': f'Stage {i} failed: {e}',
                    'stage_results': stage_results
                }

        return {
            'pipeline': pipeline_name,
            'result': result,
            'stage_results': stage_results,
            'status': 'completed'
        }

    def get_pipeline_status(self, pipeline_name: str) -> Dict:
        """Get status of a pipeline.

        Args:
            pipeline_name: Name of pipeline

        Returns:
            Pipeline status info
        """
        if pipeline_name not in self.pipelines:
            return {'error': f'Pipeline not found: {pipeline_name}'}

        pipeline = self.pipelines[pipeline_name]
        return {
            'name': pipeline['name'],
            'stages': len(pipeline['stages']),
            'created': str(pipeline['created']),
            'status': pipeline['status']
        }

    def get_queue_status(self) -> Dict:
        """Get status of task queue.

        Returns:
            Queue statistics
        """
        return {
            'queued_tasks': self.task_queue.qsize(),
            'max_workers': self.max_workers,
            'registered_pipelines': len(self.pipelines),
            'completed_results': len(self.results)
        }
