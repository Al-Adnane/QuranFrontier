"""Orchestrator: plan → concurrent specialists → critic → replan or humility."""

from __future__ import annotations

import asyncio
import logging
from typing import Dict, List

from .state import AgenticState, ClaimStatus, EpistemicLevel, EvidenceNode
from .critic import EpistemicCritic
from .specialists import (
    TextAgent,
    ExegesisAgent,
    MetricsAgent,
    TopologyAgent,
    UsulIndexAgent,
)

logger = logging.getLogger("cqrf.agents")


class OrchestratorAgent:
    def __init__(self) -> None:
        self.agents: Dict[EpistemicLevel, object] = {
            EpistemicLevel.L1_TEXTUAL: TextAgent(),
            EpistemicLevel.L2_EXEGESIS: ExegesisAgent(),
            EpistemicLevel.L4_METRICS: MetricsAgent(),
            EpistemicLevel.L18_TDA: TopologyAgent(),
            EpistemicLevel.L19_USUL: UsulIndexAgent(),
        }
        self.critic = EpistemicCritic()
        self.max_iterations = 3

    def plan(self, query: str, verse_keys: List[str]) -> List[EpistemicLevel]:
        """
        Deterministic planner (safe default): always ground with L1 (+ L2 if exegetical),
        add L4 metrics when quantitative terms appear; L18/L19 only as index/hypothesis.
        """
        q = query.lower()
        plan: List[EpistemicLevel] = [EpistemicLevel.L1_TEXTUAL]
        if any(w in q for w in ("tafsir", "tafsīr", "asbab", "exegesis", "meaning", "interpret")):
            plan.append(EpistemicLevel.L2_EXEGESIS)
        if any(w in q for w in ("abjad", "letter", "count", "metric", "sigma", "math")):
            plan.append(EpistemicLevel.L4_METRICS)
        if "topology" in q or "tda" in q or "homology" in q:
            plan.append(EpistemicLevel.L18_TDA)
        if "usul" in q or "uṣūl" in q or "legal category" in q:
            plan.append(EpistemicLevel.L19_USUL)
        # Default research pack for verse queries
        if verse_keys and EpistemicLevel.L4_METRICS not in plan:
            plan.append(EpistemicLevel.L4_METRICS)
        if verse_keys and EpistemicLevel.L2_EXEGESIS not in plan:
            plan.append(EpistemicLevel.L2_EXEGESIS)
        # de-dup preserve order
        seen = set()
        out = []
        for x in plan:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out

    async def run(self, query: str, verse_keys: List[str] | None = None) -> AgenticState:
        state = AgenticState(query=query, verse_keys=list(verse_keys or []))
        state.execution_plan = self.plan(query, state.verse_keys)

        for iteration in range(self.max_iterations):
            state.iteration = iteration + 1
            logger.info("Iteration %s plan=%s", state.iteration, [x.name for x in state.execution_plan])

            tasks = []
            for level in state.execution_plan:
                agent = self.agents.get(level)
                if agent is None:
                    continue
                tasks.append(agent.execute(state))
            if tasks:
                results: List[EvidenceNode] = list(await asyncio.gather(*tasks))
                state.gathered_evidence.extend(results)

            # Synthesis: descriptive only
            bits = [f"[L{e.level.value}/{e.kind.value}] {e.content[:200]}" for e in state.gathered_evidence[-6:]]
            state.current_synthesis = (
                f"Research index for query={query!r} verses={state.verse_keys}. "
                + " || ".join(bits)
            )

            status, feedback = self.critic.evaluate(state)
            state.final_status = status
            state.critic_feedback = feedback

            if status in (ClaimStatus.VALIDATED, ClaimStatus.HUMILITY_SILENCE):
                break

            # Re-plan: force primary grounding
            logger.warning("Critic rejected: %s — forcing L1+L2", feedback)
            state.execution_plan = [EpistemicLevel.L1_TEXTUAL, EpistemicLevel.L2_EXEGESIS]
            # keep prior evidence; add grounding rather than wipe (safer audit trail)

        return state


async def run_query(query: str, verse_keys: List[str] | None = None) -> AgenticState:
    return await OrchestratorAgent().run(query, verse_keys)
