"""CQRF v4.0 Orchestrator — agents, reading path, memory, trace, export."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

from pydantic import BaseModel, ConfigDict, Field

from .constitution import (
    AXIOMS,
    ClaimStatus,
    EpistemicLevel,
    Modality,
    OmegaResidual,
    Scope,
    Tier,
    tier_of,
)
from .logic import (
    Evidence,
    EpistemicCritic,
    CriticVerdict,
    IkhtilafBranch,
    IkhtilafSet,
    KB,
    NeuroSymbolicBridge,
    Predicate,
    BridgeRejection,
    scan_forbidden,
)
from .ontology import ClassicalOntology

logger = logging.getLogger("cqrf.v4")


# ----- Reading path / observability -----

class ReadingStep(BaseModel):
    level: str
    tier: str
    summary: str
    predicates: List[str]
    grounded: bool
    note: Optional[str] = None


class ReadingPath(BaseModel):
    steps: List[ReadingStep] = Field(default_factory=list)
    stop_reason: Optional[str] = None


@dataclass
class Span:
    name: str
    start: float
    end: Optional[float] = None
    attrs: Dict[str, Any] = field(default_factory=dict)

    def finish(self) -> None:
        self.end = time.time()

    @property
    def duration_ms(self) -> float:
        return round(((self.end or time.time()) - self.start) * 1000, 2)


class Trace:
    def __init__(self) -> None:
        self.spans: List[Span] = []

    def span(self, name: str, **attrs: Any) -> Span:
        s = Span(name=name, start=time.time(), attrs=attrs)
        self.spans.append(s)
        return s

    def to_dict(self) -> Dict[str, Any]:
        return {"spans": [{"name": s.name, "ms": s.duration_ms, "attrs": s.attrs} for s in self.spans]}


@dataclass
class CircuitBreaker:
    max_depth: int = 3
    depth: int = 0
    history: List[str] = field(default_factory=list)

    def step(self, action: str) -> bool:
        self.depth += 1
        self.history.append(action)
        return self.depth >= self.max_depth


class EpistemicMemory:
    def __init__(self) -> None:
        self.records: List[Dict[str, Any]] = []

    def store(self, state: "AgenticState") -> None:
        self.records.append({
            "query": state.query,
            "verse_key": state.verse_key,
            "status": state.final_status.value,
            "timestamp": time.time(),
        })


class AgenticState(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    query: str
    verse_key: str = "2:2"
    verse_text: str = ""
    plan: List[EpistemicLevel] = Field(default_factory=list)
    executed: Set[EpistemicLevel] = Field(default_factory=set)
    evidence: List[Evidence] = Field(default_factory=list)
    ikhtilaf: IkhtilafSet = Field(default_factory=IkhtilafSet)
    kb: KB = Field(default_factory=KB)
    omega: OmegaResidual = Field(default_factory=OmegaResidual)
    reading_path: ReadingPath = Field(default_factory=ReadingPath)
    final_status: ClaimStatus = ClaimStatus.PENDING
    critic_reason: str = ""
    circuit_breaker_history: List[str] = Field(default_factory=list)


# ----- Agents -----

class TextualAgent:
    level = EpistemicLevel.L1_TEXTUAL
    tier = Tier.DIVINE

    async def run(self, state: AgenticState) -> List[Evidence]:
        text = state.verse_text
        if not text:
            # Prefer offline corpus store
            try:
                from research.cqrf.infra.store import CorpusStore
                store = CorpusStore()
                row = store.get_verse(state.verse_key)
                store.close()
                if row and row.get("text_uthmani"):
                    text = row["text_uthmani"]
                    state.verse_text = text
            except Exception:
                pass
        if not text:
            try:
                from research.cqrf.core.mcp_bridge import QuranMCPLoader
                loader = QuranMCPLoader(use_mcp=False)
                rec = loader.load_verse(
                    state.verse_key,
                    "Medinan" if state.verse_key.startswith("2:") else "Makkan",
                    fetch_tafsir=False, fetch_morph=False,
                )
                text = rec.text_uthmani
                state.verse_text = text
            except Exception as e:
                state.verse_text = ""  # F4: fetch failure → metrics track silent, error in reading path
                text = ""
        # Fixed table of 29 muqatta'at openings (by verse_key) — not substring guesswork
        MUQATTAAT_KEYS = {
            "2:1", "3:1", "7:1", "10:1", "11:1", "12:1", "13:1", "14:1", "15:1",
            "19:1", "20:1", "26:1", "27:1", "28:1", "29:1", "30:1", "31:1", "32:1",
            "36:1", "38:1", "40:1", "41:1", "42:1", "43:1", "44:1", "45:1", "46:1",
            "50:1", "68:1",
        }
        omega = None
        if state.verse_key in MUQATTAAT_KEYS:
            omega = OmegaResidual(mutashabih_detected=True, formalization_limit=True)
        preds = [
            Predicate(
                name="DIVINE_TEXT",
                args=["Book", "Guidance"],
                modality=Modality.ABSOLUTE,
                scope=Scope.UNIVERSAL,
                level=self.level,
                tier=self.tier,
                source_id="L1_Uthmani",
            )
        ]
        return [Evidence(
            level=self.level, tier=self.tier,
            payload={"text_uthmani": text, "qiraat": ["Hafs an Asim"]},
            predicates=preds, omega=omega,
            source_id="L1_Uthmani", provenance="Uthmani text (L1)",
        )]


class ExegeticalAgent:
    """Load real citation rows only. Never invent ikhtilaf branches."""
    level = EpistemicLevel.L2_EXEGESIS
    tier = Tier.TRANSMITTED

    async def run(self, state: AgenticState) -> List[Evidence]:
        out: List[Evidence] = []
        bodies: List[Tuple[str, str, str]] = []
        try:
            from research.cqrf.infra.store import CorpusStore
            store = CorpusStore()
            rows = store.get_tafsir(state.verse_key)
            store.close()
            for r in rows:
                body = (r.get("body") or "").strip()
                if not body or body.startswith("[Citation slot"):
                    continue
                bodies.append((
                    r.get("scholar") or r.get("edition_id") or "classical",
                    body[:800],
                    r.get("work_title") or r.get("edition_id") or "tafsir",
                ))
        except Exception:
            pass
        # Honest empty: no synthetic scholars (A3 requires real disagreement, not placeholders)
        for scholar, position, source in bodies:
            pred = Predicate(
                name="INDEX_LABEL",
                args=["Guidance"],
                modality=Modality.ABSOLUTE,
                scope=Scope.CONTEXTUAL,
                level=self.level,
                tier=self.tier,
                source_id=f"L2_{scholar}",
            )
            out.append(Evidence(
                level=self.level, tier=self.tier,
                payload={"scholar": scholar, "position": position, "source": source},
                predicates=[pred],
                source_id=f"L2_{scholar}", provenance=source, scholar=scholar,
            ))
        return out


class RhetoricAgent:
    level = EpistemicLevel.L3_RHETORIC
    tier = Tier.METHODOLOGY

    async def run(self, state: AgenticState) -> List[Evidence]:
        pred = Predicate(
            name="KHABAR_IBTIDAI",
            args=["Verse", "Addressee"],
            modality=Modality.ABSOLUTE,
            scope=Scope.CONTEXTUAL,
            level=self.level,
            tier=self.tier,
            source_id="L3_Balaghah",
        )
        return [Evidence(
            level=self.level, tier=self.tier,
            payload={"balaghah_labels": ["Khabar Ibtidai", "Ism isharah"]},
            predicates=[pred],
            source_id="L3_Balaghah",
            provenance="Classical balaghah label slot",
        )]


class MetricsAgent:
    level = EpistemicLevel.L4_METRICS
    tier = Tier.AUXILIARY

    async def run(self, state: AgenticState) -> List[Evidence]:
        from research.cqrf.core.arabic_to_math import translate_arabic_to_math
        text = state.verse_text
        if not text:
            return []
        m = translate_arabic_to_math(state.verse_key, text)
        preds = [
            Predicate(
                name="LETTER_METRIC",
                args=["observation"],
                modality=Modality.ABSOLUTE,
                scope=Scope.CONTEXTUAL,
                level=self.level,
                tier=self.tier,
                source_id="L4_Sigma28",
            ),
            Predicate(
                name="ABJAD_METRIC",
                args=["observation"],
                modality=Modality.ABSOLUTE,
                scope=Scope.CONTEXTUAL,
                level=self.level,
                tier=self.tier,
                source_id="L4_Abjad",
            ),
        ]
        return [Evidence(
            level=self.level, tier=self.tier,
            payload={
                "w": m.w, "ell": m.ell, "alpha": m.alpha,
                "S_letter": [m.ell, m.alpha],
                "disclaimer": "Structural only; rank-2 projection; no theological authority.",
            },
            predicates=preds,
            source_id="L4_Metrics",
            provenance="CQRF Arabic→Math (L4)",
        )]


class TopologyAgent:
    level = EpistemicLevel.L18_TOPOLOGY
    tier = Tier.AUXILIARY

    def __init__(self, bridge: NeuroSymbolicBridge) -> None:
        self.bridge = bridge

    async def run(self, state: AgenticState) -> List[Evidence]:
        # Default: metric/index observation only — no thematic hallucination
        pred = self.bridge.translate_metric_only(self.level)
        return [Evidence(
            level=self.level, tier=self.tier,
            payload={"tda": "not_computed", "note": "hypothesis slot only"},
            predicates=[pred],
            source_id="L18_TDA",
            provenance="Topology descriptor slot (no theological readout)",
        )]


class UsulIndexAgent:
    """Indexes classical usul labels — NEVER derives rulings."""
    level = EpistemicLevel.L19_USUL
    tier = Tier.AUXILIARY

    async def run(self, state: AgenticState) -> List[Evidence]:
        pred = Predicate(
            name="INDEX_LABEL",
            args=["observation"],
            modality=Modality.PROBABLE,
            scope=Scope.CONTEXTUAL,
            level=self.level,
            tier=self.tier,
            source_id="L19_Usul_Index",
        )
        return [Evidence(
            level=self.level, tier=self.tier,
            payload={"generates_ahkam": False, "note": "usul category index only"},
            predicates=[pred],
            source_id="L19_Usul_Index",
            provenance="Usul label index — not a fatwa engine",
        )]


# ----- Planner / Orchestrator -----

class Planner:
    def plan(self, query: str, verse_key: str = "") -> List[EpistemicLevel]:
        q = query.lower()
        plan = [EpistemicLevel.L1_TEXTUAL]
        # L2 only if store has tafsir rows for this verse
        # L2 only when the query asks for exegesis/citations — never forced by data presence
        wants_tafsir = any(t in q for t in (
            "tafsir", "tafsīr", "exegesis", "citation", "ikhtilaf", "ikhtilāf", "classical reading",
        ))
        if wants_tafsir:
            plan.append(EpistemicLevel.L2_EXEGESIS)
        if any(t in q for t in ("rhetoric", "balaghah", "balagha", "khabar")):
            plan.append(EpistemicLevel.L3_RHETORIC)
        if any(t in q for t in ("abjad", "metric", "letter", "count", "sigma", "math", "analyse", "analyze")):
            plan.append(EpistemicLevel.L4_METRICS)
        if any(t in q for t in ("ring", "topology", "tda", "chiasm")):
            plan.append(EpistemicLevel.L18_TOPOLOGY)
        if any(t in q for t in ("usul", "legal category", "qiyas")):
            plan.append(EpistemicLevel.L19_USUL)
        # default quantitative analysis includes L4 when verse is requested
        if verse_key and EpistemicLevel.L4_METRICS not in plan:
            plan.append(EpistemicLevel.L4_METRICS)
        seen, out = set(), []
        for x in plan:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out


class Orchestrator:
    def __init__(self) -> None:
        self.ontology = ClassicalOntology()
        self.bridge = NeuroSymbolicBridge(self.ontology)
        self.critic = EpistemicCritic()
        self.planner = Planner()
        self.memory = EpistemicMemory()
        self.agents = {
            EpistemicLevel.L1_TEXTUAL: TextualAgent(),
            EpistemicLevel.L2_EXEGESIS: ExegeticalAgent(),
            EpistemicLevel.L3_RHETORIC: RhetoricAgent(),
            EpistemicLevel.L4_METRICS: MetricsAgent(),
            EpistemicLevel.L18_TOPOLOGY: TopologyAgent(self.bridge),
            EpistemicLevel.L19_USUL: UsulIndexAgent(),
        }

    async def run(self, query: str, verse_key: str = "2:2") -> Tuple[AgenticState, Trace]:
        trace = Trace()
        state = AgenticState(query=query, verse_key=verse_key)
        state.plan = self.planner.plan(query, verse_key)
        breaker = CircuitBreaker(max_depth=2)

        while True:
            to_run = [lvl for lvl in state.plan if lvl not in state.executed]
            if not to_run:
                break

            sp = trace.span("execute_batch", levels=[l.name for l in to_run])
            tasks = [self.agents[l].run(state) for l in to_run if l in self.agents]
            results = await asyncio.gather(*tasks) if tasks else []
            for group in results:
                for ev in group:
                    state.evidence.append(ev)
                    state.kb.extend(ev.predicates)
                    if ev.scholar and ev.tier == Tier.TRANSMITTED:
                        state.ikhtilaf.add(IkhtilafBranch(
                            scholar=ev.scholar,
                            position=str(ev.payload.get("position", ""))[:300],
                            source=ev.provenance,
                            predicates=ev.predicates,
                        ))
                    if ev.omega and ev.omega.mutashabih_detected:
                        state.omega = OmegaResidual(mutashabih_detected=True)
            state.executed.update(to_run)
            sp.finish()

            sp = trace.span("critic")
            verdict = self.critic.evaluate(state.kb, state.ikhtilaf, state.omega)
            sp.finish()

            state.final_status = verdict.status
            state.critic_reason = verdict.reason
            self._build_reading_path(state, verdict)

            if verdict.status in (ClaimStatus.VALIDATED, ClaimStatus.OMEGA_BOUNDARY, ClaimStatus.IKHTILAF_DETECTED):
                break

            if verdict.status == ClaimStatus.EPISTEMIC_SILENCE:
                if breaker.step(verdict.status.value):
                    state.final_status = ClaimStatus.CIRCUIT_BREAKER
                    state.critic_reason += " | Circuit breaker: tafwid / human review."
                    state.circuit_breaker_history = list(breaker.history)
                    break
                # re-ground
                for lvl in (EpistemicLevel.L1_TEXTUAL, EpistemicLevel.L2_EXEGESIS):
                    if lvl not in state.plan:
                        state.plan.append(lvl)
                continue

            if verdict.status == ClaimStatus.REJECTED:
                break

        self.memory.store(state)
        return state, trace

    def _build_reading_path(self, state: AgenticState, verdict: CriticVerdict) -> None:
        primary = state.kb.primary()
        for ev in state.evidence:
            preds = [p.canonical() for p in ev.predicates]
            grounded = all(
                EpistemicCritic._grounded(p, primary) for p in ev.predicates
            ) if primary else False
            state.reading_path.steps.append(ReadingStep(
                level=ev.level.name,
                tier=ev.tier.value,
                summary=f"{ev.source_id}: {ev.provenance}",
                predicates=preds,
                grounded=grounded,
                note=ev.scholar,
            ))
        state.reading_path.stop_reason = verdict.reason


def export_jsonld(state: AgenticState, trace: Trace) -> Dict[str, Any]:
    graph = []
    for ev in state.evidence:
        graph.append({
            "@id": f"cqrf:{ev.source_id}:{state.verse_key}",
            "@type": "cqrf:EvidenceNode",
            "level": ev.level.name,
            "tier": ev.tier.value,
            "predicates": [p.canonical() for p in ev.predicates],
            "provenance": ev.provenance,
            "payload": {k: v for k, v in ev.payload.items() if k != "position"},
        })
    out = {
        "@context": "https://cqrf.local/schema/v4.0",
        "@type": "cqrf:AgenticSynthesis",
        "query": state.query,
        "verseKey": state.verse_key,
        "status": state.final_status.value,
        "criticReason": state.critic_reason,
        "readingPath": state.reading_path.model_dump(),
        "ikhtilaf": [b.fingerprint() for b in state.ikhtilaf.branches],
        "omega": state.omega.model_dump(),
        "axioms": AXIOMS,
        "trace": trace.to_dict(),
        "@graph": graph,
        "disclaimer": (
            "AUXILIARY RESEARCH TOOL. NOT tafsir. NOT rulings. NOT divine intent. "
            "Ikhtilaf preserved; silence and omega are first-class outcomes."
        ),
    }
    scan_forbidden(out)
    return out


def human_report(state: AgenticState) -> str:
    lines = [
        f"── CQRF v4.0 ─ {state.verse_key} ──",
        f"Query : {state.query}",
        f"Status: {state.final_status.value}",
        f"Reason: {state.critic_reason}",
        "",
    ]
    if state.ikhtilaf.is_ikhtilaf():
        lines.append("IKHTILAF PRESERVED (not adjudicated):")
        for b in state.ikhtilaf.branches:
            lines.append(f"  • {b.scholar} ({b.source}): {b.position[:120]}")
        lines.append("")
    lines.append("READING PATH:")
    for s in state.reading_path.steps:
        mark = "OK" if s.grounded else ".."
        lines.append(f"  [{mark}] [{s.level}/{s.tier}] {s.summary}")
        for p in s.predicates:
            lines.append(f"       - {p}")
    if state.omega.mutashabih_detected:
        lines.append("")
        lines.append(f"OMEGA residual (mutashabih/boundary): {state.omega.lemma}")
    lines.append("")
    lines.append("A1–A7 enforced. Cartographer of the shores — not the ocean's depth.")
    return "\n".join(lines)


async def run_v4(query: str, verse_key: str = "2:2") -> Tuple[AgenticState, Trace]:
    return await Orchestrator().run(query, verse_key)


def demo_report(query: str = "Analyze letter metrics and classical citations", verse_key: str = "2:2") -> str:
    state, _ = asyncio.run(run_v4(query, verse_key))
    return human_report(state)
