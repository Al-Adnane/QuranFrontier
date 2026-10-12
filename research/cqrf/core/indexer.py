"""Verse indexer: builds a guardrail-checked CQRFVerseRecord from raw inputs."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .abjad import calculate_abjad
from .classical_sources import QIRAAT_READERS
from .models import (
    ClassicalTafsirReference, CQRFVerseRecord, QiraatVariant, RhetoricalAnalysis,
)
from .normalizer import count_chars_uthmani, count_letters_sigma28, word_count


class CQRFVerseIndexer:
    """Builds one record; Level-4 metrics are computed, never accepted from the caller."""

    def __init__(self, verse_key: str, text_uthmani: str, revelation_type: str,
                 classical_tafsir: List[ClassicalTafsirReference], *,
                 canonical_readings: Optional[List[QiraatVariant]] = None,
                 rhetorical_analysis: Optional[RhetoricalAnalysis] = None,
                 speech_act: Optional[Dict[str, Any]] = None,
                 logic_smt2: Optional[str] = None,
                 residual_omega: Optional[Dict[str, str]] = None,
                 ontological_category: Optional[str] = None,
                 study_quran: Optional[Dict[str, Any]] = None,
                 morphological_roots: Optional[List[str]] = None,
                 vector_embedding: Optional[Dict[str, Any]] = None,
                 asbab_citations: Optional[List[Dict[str, Any]]] = None,
                 dalalah_claims: Optional[List[Dict[str, Any]]] = None,
                 reception: Optional[Dict[str, Any]] = None,
                 null_baselines: Optional[Dict[str, Any]] = None,
                 word_profile: Optional[Dict[str, Any]] = None,
                 quantum_profile: Optional[Dict[str, Any]] = None,
                 root_profile: Optional[Dict[str, Any]] = None) -> None:
        self.kw = dict(verse_key=verse_key, text_uthmani=text_uthmani,
                       revelation_type=revelation_type, classical_tafsir=classical_tafsir,
                       asbab_citations=asbab_citations or [],
                       reception=reception, null_baselines=null_baselines,
                       word_profile=word_profile,
                       quantum_profile=quantum_profile,
                       root_profile=root_profile,
                       dalalah_claims=dalalah_claims or [],
                       canonical_readings=canonical_readings or [],
                       rhetorical_analysis=rhetorical_analysis, speech_act=speech_act,
                       logic_smt2=logic_smt2, residual_omega=residual_omega or {},
                       ontological_category=ontological_category, study_quran=study_quran,
                       morphological_roots=morphological_roots or [],
                       vector_embedding=vector_embedding)

    @staticmethod
    def full_canonical_readings(differing: Optional[List[QiraatVariant]] = None,
                                agreed: Optional[List[QiraatVariant]] = None) -> List[QiraatVariant]:
        """The TWENTY riwayat (ten readers x two transmissions), tri-state.

        A reader is ``differs`` or ``agrees`` ONLY when a source establishes it;
        with no evidence it is ``unverified``. The previous behaviour — "no entry
        means agrees" — asserted uniformity the qirāʾāt do not have, and is gone.
        ``differing``/``agreed`` entries match by (reader, transmission) when a
        transmission is given, else by reader.
        """
        def index(items):
            by_key = {(v.reader, v.transmission): v for v in items if v.transmission}
            by_reader = {v.reader: v for v in items if not v.transmission}
            return by_key, by_reader

        dk, dr = index(differing or [])
        ak, ar = index(agreed or [])
        out: List[QiraatVariant] = []
        for reader, transmissions in QIRAAT_READERS.items():
            for tr in transmissions:
                v = (dk.get((reader, tr)) or dr.get(reader)
                     or ak.get((reader, tr)) or ar.get(reader))
                out.append(v if v is not None
                           else QiraatVariant(reader=reader, transmission=tr,
                                              status="unverified"))
        return out

    @staticmethod
    def qiraat_summary(readings: List[QiraatVariant]) -> Dict[str, int]:
        """How many riwayat differ, agree, or are unverified — an honest tally."""
        return {
            "differs": sum(1 for v in readings if v.status == "differs"),
            "agrees": sum(1 for v in readings if v.status == "agrees"),
            "unverified": sum(1 for v in readings if v.status == "unverified"),
            "total": len(readings),
        }

    def build(self) -> CQRFVerseRecord:
        txt = self.kw["text_uthmani"]
        total, breakdown = calculate_abjad(txt)
        rec = CQRFVerseRecord(
            verse_key=self.kw["verse_key"], text_uthmani=txt,
            revelation_type=self.kw["revelation_type"],
            classical_tafsir=self.kw["classical_tafsir"],
            asbab_citations=self.kw["asbab_citations"],
            reception=self.kw["reception"],
            null_baselines=self.kw["null_baselines"],
            word_profile=self.kw["word_profile"],
            quantum_profile=self.kw["quantum_profile"],
            root_profile=self.kw["root_profile"],
            dalalah_claims=self.kw["dalalah_claims"],
            canonical_readings=self.kw["canonical_readings"] or self.full_canonical_readings(),
            rhetorical_analysis=self.kw["rhetorical_analysis"],
            speech_act=self.kw["speech_act"], logic_smt2=self.kw["logic_smt2"],
            residual_omega=self.kw["residual_omega"],
            ontological_category=self.kw["ontological_category"],
            study_quran=self.kw["study_quran"],
            word_count=word_count(txt),
            letter_count_sigma28=count_letters_sigma28(txt),
            char_count_uthmani=count_chars_uthmani(txt),
            abjad_total=total, abjad_breakdown=breakdown,
            morphological_roots=self.kw["morphological_roots"],
            vector_embedding=self.kw["vector_embedding"],
        )
        return rec
