"""Classical retrieval agent (Level 2) — retrieval only, never generation.

Hard constraints (from CQRF v1.1.1):
  - never generates tafsir, rulings, or theological positions
  - never scores spiritual states or divine attributes
  - every answer is a structured citation bundle with a mandatory disclaimer
  - the guardrail runs on every output; compliance is marked only after it passes
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .classical_sources import (
    AsbabReference, list_qiraat_readers, list_tafsir_engines,
)
from .concordance import CQRFCorpus
from .guardrails import assert_epistemologically_safe

DISCLAIMER = ("Auxiliary research tool. NOT tafsir, NOT a religious authority, and it "
              "does NOT formalize divine meaning. Consult the cited classical works.")


@dataclass
class ClassicalBundle:
    """A structured citation bundle. Citations only — no generated content."""
    verse_key: str
    text_uthmani: Optional[str] = None
    tafsir_citations: List[Dict[str, Any]] = field(default_factory=list)
    asbab_citations: List[Dict[str, Any]] = field(default_factory=list)
    qiraat_info: List[Dict[str, Any]] = field(default_factory=list)
    lexicon_citations: List[Dict[str, Any]] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        payload = {
            "verseKey": self.verse_key,
            "textUthmani": self.text_uthmani,
            "level2_tafsirCitations": self.tafsir_citations,
            "level2_asbabCitations": self.asbab_citations,
            "level2_lexiconCitations": self.lexicon_citations,
            "level1_qiraatInfo": self.qiraat_info,
            "notes": self.notes,
            "disclaimer": DISCLAIMER,
        }
        assert_epistemologically_safe(payload)      # guardrail on every output
        payload["epistemologicalCompliance"] = "VERIFIED_DYNAMIC"
        return payload


class ClassicalRetrievalAgent:
    """Query interface over a corpus + the classical source registry."""

    def __init__(self, corpus: Optional[CQRFCorpus] = None) -> None:
        self.corpus = corpus or CQRFCorpus()
        self._asbab: Dict[str, List[AsbabReference]] = {}

    def register_asbab(self, verse_key: str, refs: List[AsbabReference]) -> None:
        self._asbab[verse_key] = refs

    def list_engines(self) -> Dict[str, Any]:
        payload = {"tafsirEngines": list_tafsir_engines(),
                   "qiraatReaders": list_qiraat_readers(),
                   "note": "Registry of classical citation sources only.",
                   "disclaimer": DISCLAIMER}
        assert_epistemologically_safe(payload)
        payload["epistemologicalCompliance"] = "VERIFIED_DYNAMIC"
        return payload

    def retrieve(self, verse_key: str) -> ClassicalBundle:
        rec = self.corpus.get(verse_key)
        b = ClassicalBundle(verse_key=verse_key)
        if rec is None:
            b.notes.append(f"No indexed record for {verse_key}; registry only.")
            return b
        b.text_uthmani = rec.text_uthmani
        b.tafsir_citations = [t.to_dict() for t in rec.classical_tafsir]
        b.qiraat_info = [v.to_dict() for v in rec.canonical_readings] or list_qiraat_readers()
        try:
            from . import lexicon
            if lexicon.available():
                b.lexicon_citations = lexicon.as_citations(list(rec.morphological_roots))
        except Exception:
            pass
        if verse_key in self._asbab:
            b.asbab_citations = [a.to_dict() for a in self._asbab[verse_key]]
        else:
            b.notes.append("No asbab al-nuzul entries registered for this verse.")
        b.notes.append("Consult the cited classical works directly; CQRF does not adjudicate ikhtilaf.")
        return b

    def retrieve_dict(self, verse_key: str) -> Dict[str, Any]:
        return self.retrieve(verse_key).to_dict()
