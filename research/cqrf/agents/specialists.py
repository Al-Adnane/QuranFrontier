"""Specialist agents — L1/L2 feeders + descriptive L4+ tools. Never issue aḥkām."""

from __future__ import annotations

import asyncio
from typing import List

from .state import AgenticState, EpistemicLevel, EvidenceKind, EvidenceNode


class TextAgent:
    """L1 — load Uthmani text for requested verses."""
    level = EpistemicLevel.L1_TEXTUAL

    async def execute(self, state: AgenticState) -> EvidenceNode:
        from research.cqrf.core.mcp_bridge import QuranMCPLoader
        loader = QuranMCPLoader(use_mcp=False)
        parts: List[str] = []
        keys = state.verse_keys or []
        for key in keys[:5]:
            try:
                rec = loader.load_verse(key, "Medinan" if key.startswith("2:") else "Makkan",
                                       fetch_tafsir=False, fetch_morph=False)
                parts.append(f"{key}: {rec.text_uthmani}")
            except Exception as e:
                parts.append(f"{key}: [unavailable: {e}]")
        content = " | ".join(parts) if parts else "No verse_keys provided for L1 fetch."
        await asyncio.sleep(0)
        return EvidenceNode(
            level=self.level,
            kind=EvidenceKind.TEXT,
            content=content,
            source_id="L1_Uthmani_Loader",
            compute_confidence=1.0 if parts else 0.0,
            payload={"verse_keys": keys},
        )


class ExegesisAgent:
    """L2 — citation-oriented tafsīr/asbāb slots (not generated tafsīr)."""
    level = EpistemicLevel.L2_EXEGESIS

    async def execute(self, state: AgenticState) -> EvidenceNode:
        from research.cqrf.core.mcp_bridge import QuranMCPLoader
        loader = QuranMCPLoader(use_mcp=True)
        notes: List[str] = []
        for key in (state.verse_keys or [])[:3]:
            try:
                rec = loader.load_verse(key, "Medinan" if key.startswith("2:") else "Makkan",
                                       fetch_tafsir=True, fetch_morph=False)
                for t in rec.classical_tafsir[:1]:
                    notes.append(f"{key} · {t.scholar_name}: {(t.summary or '')[:240]}")
            except Exception as e:
                notes.append(f"{key}: tafsīr fetch limited ({e})")
        content = " || ".join(notes) if notes else (
            "No L2 citations loaded; classical works must be consulted directly."
        )
        return EvidenceNode(
            level=self.level,
            kind=EvidenceKind.CITATION,
            content=content,
            source_id="L2_Citation_Feeder",
            compute_confidence=0.8 if notes else 0.2,
        )


class MetricsAgent:
    """L4 — structural metrics only (S_letter, w)."""
    level = EpistemicLevel.L4_METRICS

    async def execute(self, state: AgenticState) -> EvidenceNode:
        from research.cqrf.core.mcp_bridge import QuranMCPLoader
        from research.cqrf.core.arabic_to_math import translate_arabic_to_math
        loader = QuranMCPLoader(use_mcp=False)
        lines: List[str] = []
        payload = {}
        for key in (state.verse_keys or [])[:5]:
            try:
                rec = loader.load_verse(key, "Medinan" if key.startswith("2:") else "Makkan",
                                       fetch_tafsir=False, fetch_morph=False)
                m = translate_arabic_to_math(key, rec.text_uthmani)
                lines.append(f"{key}: S_letter=(ℓ={m.ell}, α={m.alpha}), w={m.w}")
                payload[key] = {"ell": m.ell, "alpha": m.alpha, "w": m.w}
            except Exception as e:
                lines.append(f"{key}: metric error {e}")
        return EvidenceNode(
            level=self.level,
            kind=EvidenceKind.METRIC,
            content="; ".join(lines) if lines else "No metrics.",
            source_id="L4_ArabicToMath",
            compute_confidence=1.0,
            payload=payload,
        )


class TopologyAgent:
    """L18 — descriptive geometry placeholder (no theological readout)."""
    level = EpistemicLevel.L18_TDA

    async def execute(self, state: AgenticState) -> EvidenceNode:
        await asyncio.sleep(0)
        # Symbolic *descriptor* only — raw-ish payload for future TDA numbers
        betti_placeholder = {"b0": None, "b1": None, "note": "not computed in this build"}
        return EvidenceNode(
            level=self.level,
            kind=EvidenceKind.HYPOTHESIS,
            content=(
                "L18 TDA slot: topological descriptors would be reported here as numeric "
                "payload only; interpretation remains outside the agent."
            ),
            source_id="L18_TDA_Descriptor",
            compute_confidence=0.0,
            payload={"betti": betti_placeholder, "symbolic_bridge": "pending"},
        )


class UsulIndexAgent:
    """L19 — indexes classical usūl *labels*; NEVER derives rulings."""
    level = EpistemicLevel.L19_USUL

    async def execute(self, state: AgenticState) -> EvidenceNode:
        await asyncio.sleep(0)
        return EvidenceNode(
            level=self.level,
            kind=EvidenceKind.INDEX,
            content=(
                "L19 usūl index: may list classical category labels (ʿāmm/khāṣṣ, etc.) "
                "when sourced from cited works. Does not derive or issue aḥkām."
            ),
            source_id="L19_Usul_Index_Only",
            compute_confidence=1.0,
            payload={"generates_ahkam": False},
        )
