#!/usr/bin/env python3
"""QiraatLahabaLiyahabaMaryam: Deictic person shift in speech act theory.

Surah Maryam 19:19 has two canonical readings:
  - lahaba (لِأَهَبَ): 1st person — Jibreel speaks as direct agent ("I shall bestow")
  - liyahaba (لِيَهَبَ): 3rd person — Allah acts through Jibreel as intermediary ("that He may bestow")

The shift in grammatical person fundamentally changes the speech act structure
and the degree of directness/mediation in divine agency.
"""
from typing import Any, Dict, List, Optional


class QiraatLahabaLiyahabaMaryam:
    """Deictic person-shift model for lahaba/liyahaba in Surah Maryam 19:19.

    Islamic source: سورة مريم:١٩ — لِأَهَبَ لَكِ (أنا جبريل أهب) vs لِيَهَبَ لَكِ (الله يهب بواسطتي)
    — النشر في القراءات العشر
    """

    model_id = "QSM-703"
    islamic_source = (
        "سورة مريم:١٩ — لِأَهَبَ لَكِ (أنا جبريل أهب) vs لِيَهَبَ لَكِ (الله يهب بواسطتي) "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Lahaba Liyahaba Maryam"
        self.framework = "Deictic person shift: 1st person vs 3rd person agent in speech act theory"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Speech act deictic anchor: Person_1 = proximal speaker agency",
            "Speech act mediation: Person_3 = distal principal agency",
            "Directness: 1/hop_count where hop=1 (lahaba) or 2 (liyahaba)",
            "Intermediary flag: bool — False for 1st person, True for 3rd person",
            "Speech act type: commissive (1st) vs declarative (3rd)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Person_1 => Direct_speech_act",
            "Person_3 => Mediated_speech_act",
            "directness = 1/hop_count where hop_count=1 (lahaba) or 2 (liyahaba)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute deictic person-shift properties.

        Parameters
        ----------
        inputs:
            reading: str — "lahaba" or "liyahaba"
            speaker: str — identity of the speaker (e.g. "jibreel")

        Returns
        -------
        dict with keys:
            agent           : str   — primary acting agent
            intermediary    : bool  — is there an intermediary?
            speech_act      : str   — type of speech act
            directness_score: float — measure of direct agency [0, 1]
        """
        reading: str = inputs.get("reading", "lahaba")
        speaker: str = inputs.get("speaker", "jibreel")

        if reading == "lahaba":
            agent = speaker
            intermediary = False
            speech_act = "commissive_direct"
            directness_score = 1.0  # hop_count = 1
        else:  # liyahaba
            agent = "Allah"
            intermediary = True
            speech_act = "declarative_mediated"
            directness_score = 0.5  # hop_count = 2

        return {
            "agent": agent,
            "intermediary": intermediary,
            "speech_act": speech_act,
            "directness_score": directness_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_la = self.compute({"reading": "lahaba", "speaker": "jibreel"})
        r_li = self.compute({"reading": "liyahaba", "speaker": "jibreel"})

        # Check 1: lahaba → no intermediary
        checks.append({
            "name": "lahaba_direct",
            "passed": r_la["intermediary"] is False and r_la["directness_score"] == 1.0,
            "detail": "Lahaba (1st person) is direct — no intermediary, score=1.0",
        })

        # Check 2: liyahaba → intermediary
        checks.append({
            "name": "liyahaba_mediated",
            "passed": r_li["intermediary"] is True and r_li["directness_score"] == 0.5,
            "detail": "Liyahaba (3rd person) is mediated — intermediary=True, score=0.5",
        })

        # Check 3: directness_score in (0, 1]
        checks.append({
            "name": "directness_bounded",
            "passed": 0.0 < r_la["directness_score"] <= 1.0 and 0.0 < r_li["directness_score"] <= 1.0,
            "detail": "Directness scores are in (0, 1]",
        })

        # Check 4: lahaba directness > liyahaba directness
        checks.append({
            "name": "lahaba_more_direct",
            "passed": r_la["directness_score"] > r_li["directness_score"],
            "detail": "First person reading is more direct than third person",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "مريم" in self.islamic_source,
            "detail": "Islamic source references Surah Maryam",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}
