from typing import Dict, List, Any, Optional
from datetime import datetime
from core.nomos.core.module_index import ModuleIndex
from core.nomos.core.query_router import QueryRouter
from core.nomos.core.pipeline_scheduler import PipelineScheduler
from core.nomos.core.traditions_adapter import TraditionsAdapter


class AutonomousEngine:
    """Main autonomous reasoning engine for QuranFrontier."""

    def __init__(self):
        """Initialize engine with all core components."""
        self.index = ModuleIndex()
        self.router = QueryRouter()
        self.scheduler = PipelineScheduler()
        self.traditions = TraditionsAdapter()
        self.reasoning_history = []
        self.status = 'initialized'

    def process_query(self, query: str, domain: Optional[str] = None) -> Dict[str, Any]:
        """Process a user query through the engine.

        Args:
            query: User question
            domain: Optional domain restriction

        Returns:
            Comprehensive reasoning result
        """
        # Route query
        routed = self.router.route_query(query, domain)

        # Perform synthesis
        if not domain:
            synthesis = self.traditions.synthesis_query(query)
        else:
            synthesis = {'domain': domain, 'query': query}

        result = {
            'query': query,
            'routing': routed,
            'synthesis': synthesis,
            'status': 'processed',
            'timestamp': str(datetime.now())
        }

        # Save to history
        self.reasoning_history.append(result)

        return result

    def setup_reasoning_pipeline(self, name: str, stages: List[callable]) -> bool:
        """Setup a custom reasoning pipeline.

        Args:
            name: Pipeline name
            stages: List of reasoning stages

        Returns:
            True if setup successful
        """
        return self.scheduler.register_pipeline(name, stages)

    def execute_reasoning(self, query: str) -> Dict[str, Any]:
        """Execute complete reasoning process.

        Args:
            query: Input query

        Returns:
            Reasoning output
        """
        # Process through router
        routing = self.router.route_query(query)

        # Synthesis across traditions
        synthesis = self.traditions.synthesis_query(query)

        # Execute pipeline
        pipeline_result = self.scheduler.execute_pipeline(
            'default_reasoning',
            {'query': query, 'routing': routing, 'synthesis': synthesis}
        ) if 'default_reasoning' in self.scheduler.pipelines else {'status': 'skipped'}

        return {
            'query': query,
            'routing': routing,
            'synthesis': synthesis,
            'pipeline': pipeline_result,
            'status': 'reasoned'
        }

    def get_engine_status(self) -> Dict:
        """Get complete engine status."""
        return {
            'status': self.status,
            'modules_available': self.index.get_statistics()['total_modules'],
            'registered_pipelines': len(self.scheduler.pipelines),
            'registered_traditions': len(self.traditions.get_all_traditions()),
            'reasoning_history_size': len(self.reasoning_history),
            'timestamp': str(datetime.now())
        }

    def initialize_system(self) -> bool:
        """Initialize all system components.

        Returns:
            True if all components initialized successfully
        """
        try:
            # Register core traditions
            quran_modules = self.index.search_by_domain('quranic_studies')
            self.traditions.register_tradition('Quran', quran_modules)

            # Register science tradition with all science domain modules
            science_modules = self.index.search_by_domain('science')
            if not science_modules:
                # Fallback to searching for all modules if science domain not found
                science_modules = list(self.index.metadata.keys())
            self.traditions.register_tradition('Science', science_modules)

            # Register default pipeline
            self.scheduler.register_pipeline('default_reasoning', [
                lambda x: self.router.route_query(x.get('query', '')),
                lambda x: self.traditions.synthesis_query(x.get('query', ''))
            ])

            self.status = 'operational'
            return True
        except Exception as e:
            self.status = f'failed: {str(e)}'
            return False

    def shutdown(self) -> bool:
        """Graceful shutdown of engine."""
        self.status = 'shutdown'
        return True
