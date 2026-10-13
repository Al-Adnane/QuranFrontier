"""
Typed Asynchronous Multi-Agent State Graph (production blueprint).
- SymbolicPredicate + closed ontology
- EPISTEMIC_SILENCE + TAFWID_TERMINAL circuit breaker
- Modality-aware critic
"""

from __future__ import annotations

import asyncio
import logging
from typing import Dict, List, Optional, Tuple

from .predicates import (
    AgenticState,
    ClaimStatus,
    CLASSICAL_ONTOLOGY,
    EpistemicLevel,
    NeuroSymbolicTranslator,
    PredicateModality,
    ScholarlyReviewPacket,
    SymbolicPredicate,
    TDAFeatures,
    TypedEvidenceNode,
)

logger = logging.getLogger("cqrf.typed_engine")


class EpistemicCriticV2:
    MODALITY_RANK = {
        PredicateModality.ABSOLUTE: 3,
        PredicateModality.CONTEXTUAL: 2,
        PredicateModality.PROBABLE: 1,
        PredicateModality.HYPOTHESIS: 0,
        PredicateModality.ABROGATED_SLOT: 2,
    }

    def evaluate(self, state: AgenticState) -> Tuple[ClaimStatus, str]:
        if not state.gathered_evidence:
            return ClaimStatus.REJECTED, "No evidence gathered."

        primary = state.primary_nodes()
        auxiliary = state.auxiliary_nodes()

        if auxiliary and not primary:
            return ClaimStatus.EPISTEMIC_SILENCE, (
                "EPISTEMIC_SILENCE: L4–20 patterns without L1–3 grounding."
            )

        prim_preds = [p for n in primary for p in n.symbolic_predicates]
        aux_preds = [p for n in auxiliary for p in n.symbolic_predicates]

        conflict, reason = self._detect_conflict(prim_preds, aux_preds)
        if conflict:
            # Absolute primary overrides probable aux without full rejection of packet
            if reason and reason.startswith("DEFER:"):
                return ClaimStatus.VALIDATED, reason
            return ClaimStatus.REJECTED, f"Epistemic violation: {reason}"

        return ClaimStatus.VALIDATED, (
            "Conforms to hierarchy: primary present; auxiliaries descriptive/hypothesis only. "
            "NOT a religious ruling."
        )

    def _detect_conflict(
        self,
        primary: List[SymbolicPredicate],
        auxiliary: List[SymbolicPredicate],
    ) -> Tuple[bool, Optional[str]]:
        for aux in auxiliary:
            for prim in primary:
                if sorted(aux.terms) != sorted(prim.terms):
                    continue
                # explicit NOT_
                if aux.predicate_name == f"NOT_{prim.predicate_name}" or prim.predicate_name == f"NOT_{aux.predicate_name}":
                    if self.MODALITY_RANK.get(prim.modality, 0) >= self.MODALITY_RANK.get(aux.modality, 0):
                        return True, (
                            f"DEFER: primary {prim.modality.value} overrides auxiliary "
                            f"{aux.modality.value} on {aux.terms}"
                        )
                    return True, f"Hard conflict on {aux.terms}"
        return False, None


class TextAgentV2:
    level = EpistemicLevel.L1_TEXTUAL

    async def execute(self, state: AgenticState) -> TypedEvidenceNode:
        from research.cqrf.core.mcp_bridge import QuranMCPLoader
        loader = QuranMCPLoader(use_mcp=False)
        payload = {}
        preds = []
        for key in (state.verse_keys or [])[:3]:
            try:
                rec = loader.load_verse(
                    key,
                    "Medinan" if key.startswith("2:") else "Makkan",
                    fetch_tafsir=False,
                    fetch_morph=False,
                )
                payload[key] = rec.text_uthmani
                preds.append(
                    SymbolicPredicate(
                        predicate_name="INDEX_LABEL",
                        terms=["Book"] if "2:" in key else ["Guidance"],
                        epistemic_origin=self.level,
                        modality=PredicateModality.ABSOLUTE,
                    )
                )
            except Exception as e:
                payload[key] = str(e)
        await asyncio.sleep(0)
        return TypedEvidenceNode(
            level=self.level,
            raw_payload=payload,
            symbolic_predicates=preds,
            source_id="L1_Text",
            kind="text",
        )


class ExegesisAgentV2:
    level = EpistemicLevel.L2_EXEGESIS

    async def execute(self, state: AgenticState) -> TypedEvidenceNode:
        # Citation index — does not assert new STRUCTURAL_RELATION as absolute truth
        preds = [
            SymbolicPredicate(
                predicate_name="INDEX_LABEL",
                terms=["Guidance"],
                epistemic_origin=self.level,
                modality=PredicateModality.CONTEXTUAL,
            )
        ]
        await asyncio.sleep(0)
        return TypedEvidenceNode(
            level=self.level,
            raw_payload={"note": "Citation feeder; consult classical works"},
            symbolic_predicates=preds,
            source_id="L2_Citation",
            kind="citation",
        )


class TopologyAgentV2:
    level = EpistemicLevel.L18_TOPOLOGY

    async def execute(self, state: AgenticState) -> TypedEvidenceNode:
        await asyncio.sleep(0)
        features = TDAFeatures(betti_0=None, betti_1=None, computed=False)
        # Default: no thematic hallucination from uncomputed TDA
        preds = NeuroSymbolicTranslator.from_tda(
            features, candidate_terms=None, allow_relation=False
        )
        return TypedEvidenceNode(
            level=self.level,
            raw_payload=features.model_dump(),
            symbolic_predicates=preds,
            source_id="L18_TDA",
            kind="hypothesis",
        )


class MetricsAgentV2:
    level = EpistemicLevel.L4_METRICS

    async def execute(self, state: AgenticState) -> TypedEvidenceNode:
        from research.cqrf.core.mcp_bridge import QuranMCPLoader
        from research.cqrf.core.arabic_to_math import translate_arabic_to_math
        loader = QuranMCPLoader(use_mcp=False)
        payload = {}
        for key in (state.verse_keys or [])[:5]:
            try:
                rec = loader.load_verse(
                    key,
                    "Medinan" if key.startswith("2:") else "Makkan",
                    fetch_tafsir=False,
                    fetch_morph=False,
                )
                m = translate_arabic_to_math(key, rec.text_uthmani)
                payload[key] = {"ell": m.ell, "alpha": m.alpha, "w": m.w}
            except Exception as e:
                payload[key] = {"error": str(e)}
        preds = [
            SymbolicPredicate(
                predicate_name="METRIC_OBSERVATION",
                terms=["Letter_Metric", "Abjad_Metric"],
                epistemic_origin=self.level,
                modality=PredicateModality.ABSOLUTE,
            )
        ]
        return TypedEvidenceNode(
            level=self.level,
            raw_payload=payload,
            symbolic_predicates=preds,
            source_id="L4_Metrics",
            kind="metric",
        )


class StateGraphOrchestrator:
    def __init__(self) -> None:
        self.agents = {
            EpistemicLevel.L1_TEXTUAL: TextAgentV2(),
            EpistemicLevel.L2_EXEGESIS: ExegesisAgentV2(),
            EpistemicLevel.L4_METRICS: MetricsAgentV2(),
            EpistemicLevel.L18_TOPOLOGY: TopologyAgentV2(),
        }
        self.critic = EpistemicCriticV2()

    def plan(self, query: str, verse_keys: List[str]) -> List[EpistemicLevel]:
        plan = [EpistemicLevel.L1_TEXTUAL]
        q = query.lower()
        if verse_keys or "tafsir" in q or "exegesis" in q:
            plan.append(EpistemicLevel.L2_EXEGESIS)
        if verse_keys or "metric" in q or "abjad" in q or "letter" in q:
            plan.append(EpistemicLevel.L4_METRICS)
        if "topology" in q or "tda" in q:
            plan.append(EpistemicLevel.L18_TOPOLOGY)
        # unique
        seen, out = set(), []
        for x in plan:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out

    async def run(self, query: str, verse_keys: Optional[List[str]] = None) -> AgenticState:
        state = AgenticState(query=query, verse_keys=list(verse_keys or []))
        state.execution_plan = self.plan(query, state.verse_keys)

        while state.epistemic_search_depth <= state.max_epistemic_search_depth:
            state.epistemic_search_depth += 1
            tasks = [
                self.agents[lvl].execute(state)
                for lvl in state.execution_plan
                if lvl in self.agents
            ]
            if tasks:
                state.gathered_evidence.extend(await asyncio.gather(*tasks))

            status, feedback = self.critic.evaluate(state)
            state.final_status = status
            state.critic_feedback = feedback

            if status == ClaimStatus.VALIDATED:
                state.current_synthesis = (
                    f"Validated research index ({len(state.gathered_evidence)} nodes). "
                    "Not a ruling."
                )
                break

            if status == ClaimStatus.EPISTEMIC_SILENCE:
                if state.epistemic_search_depth >= state.max_epistemic_search_depth:
                    # Circuit breaker → Tafwīḍ terminal + scholarly review packet
                    aux_preds = [
                        p for n in state.auxiliary_nodes() for p in n.symbolic_predicates
                    ]
                    state.final_status = ClaimStatus.TAFWID_TERMINAL
                    state.critic_feedback = (
                        "Circuit breaker: no primary grounding after max depth. "
                        "Terminate with tafwīḍ / human review."
                    )
                    state.review_packet = ScholarlyReviewPacket(
                        status=ClaimStatus.TAFWID_TERMINAL,
                        hypothesis_for_review=(
                            "Auxiliary computational pattern observed without L1–L3 warrant."
                        ),
                        auxiliary_predicates=aux_preds,
                    )
                    state.current_synthesis = state.review_packet.disposition
                    break
                # re-route once toward primary
                logger.warning("Silence → append L1/L2")
                for lvl in (EpistemicLevel.L1_TEXTUAL, EpistemicLevel.L2_EXEGESIS):
                    if lvl not in state.execution_plan:
                        state.execution_plan.append(lvl)
                continue

            if status == ClaimStatus.REJECTED:
                break

        return state


async def run_typed_query(query: str, verse_keys: Optional[List[str]] = None) -> AgenticState:
    return await StateGraphOrchestrator().run(query, verse_keys)
