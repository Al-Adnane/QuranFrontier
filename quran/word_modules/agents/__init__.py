# -*- coding: utf-8 -*-
"""
Multi-Agent System for Quranic Word Processing.

Agents:
- MorphologicalAgent: Arabic morphology analysis
- SemanticAgent: Embedding generation and semantic analysis
- TafsirAgent: Tafsir cross-referencing
- RelationshipAgent: Co-occurrence and relationship building
- MultiAgentCoordinator: Orchestrates all agents
"""

from .coordinator import (
    MultiAgentCoordinator,
    AgentTask,
    AgentResult,
    MorphologicalAgent,
    SemanticAgent,
    TafsirAgent,
    RelationshipAgent
)

__all__ = [
    "MultiAgentCoordinator",
    "AgentTask",
    "AgentResult",
    "MorphologicalAgent",
    "SemanticAgent",
    "TafsirAgent",
    "RelationshipAgent",
]
