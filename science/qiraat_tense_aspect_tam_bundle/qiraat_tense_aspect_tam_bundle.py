#!/usr/bin/env python3
"""QiraatTenseAspectTamBundle: TAM fiber bundle — base=time, fiber=aspect×mood.

Qira'at variants involving tense shifts (past/present) model the full
Tense-Aspect-Modality (TAM) system as a fiber bundle:
  - Base space: time axis (past, present, future)
  - Fiber at each time point: Aspect × Mood (product space)

This captures the full grammatical specification of verbal form variants.
"""
from typing import Any, Dict, List, Optional


class QiraatTenseAspectTamBundle:
    """TAM fiber bundle model for tense/aspect/mood qira'at variants.

    Islamic source: تبادل الماضي والمضارع في القراءات — كقوله: قَالَ vs يَقُولُ
    — النشر في القراءات العشر
    """

    model_id = "QSM-710"
    islamic_source = (
        "تبادل الماضي والمضارع في القراءات — كقوله: قَالَ vs يَقُولُ "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Encoding maps for TAM bundle coordinates
    _TENSE_CODE = {"past": 0, "present": 1, "future": 2}
    _ASPECT_CODE = {"perfective": 0, "imperfective": 1}
    _MOOD_CODE = {"indicative": 0, "subjunctive": 1, "jussive": 2}

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Tense Aspect TAM Bundle"
        self.framework = "Tense-Aspect-Modality (TAM) fiber bundle: base=time, fiber=aspect×mood"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Fiber bundle: pi: TAM_space -> Base_time",
            "Base: {past, present, future} (time axis)",
            "Fiber at t: Aspect x Mood = {perf,imperf} x {indic,subj,juss}",
            "Section: sigma(t) = (tense, aspect, mood) triple",
            "TAM vector: [tense_code, aspect_code, mood_code] as integers",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "pi: TAM_space -> Base_time (fiber bundle projection)",
            "Section: time -> TAM gives full grammatical specification",
            "TAM_fiber = Aspect x Mood (product space over each time point)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute TAM fiber bundle section.

        Parameters
        ----------
        inputs:
            tense : str — "past", "present", or "future"
            aspect: str — "perfective" or "imperfective"
            mood  : str — "indicative", "subjunctive", or "jussive"

        Returns
        -------
        dict with keys:
            semantic_content  : str        — natural language description
            temporal_location : str        — base time value
            boundedness       : bool       — True for perfective aspect
            tam_vector        : list[int]  — [tense_code, aspect_code, mood_code]
        """
        tense: str = inputs.get("tense", "past")
        aspect: str = inputs.get("aspect", "perfective")
        mood: str = inputs.get("mood", "indicative")

        # Default fallbacks
        if tense not in self._TENSE_CODE:
            tense = "past"
        if aspect not in self._ASPECT_CODE:
            aspect = "perfective"
        if mood not in self._MOOD_CODE:
            mood = "indicative"

        tense_code = self._TENSE_CODE[tense]
        aspect_code = self._ASPECT_CODE[aspect]
        mood_code = self._MOOD_CODE[mood]

        boundedness = (aspect == "perfective")

        semantic_content = f"{tense}_{aspect}_{mood}"
        temporal_location = tense

        return {
            "semantic_content": semantic_content,
            "temporal_location": temporal_location,
            "boundedness": boundedness,
            "tam_vector": [tense_code, aspect_code, mood_code],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_past_perf = self.compute({"tense": "past", "aspect": "perfective", "mood": "indicative"})
        r_pres_imp = self.compute({"tense": "present", "aspect": "imperfective", "mood": "subjunctive"})

        # Check 1: perfective → bounded
        checks.append({
            "name": "perfective_bounded",
            "passed": r_past_perf["boundedness"] is True,
            "detail": "Perfective aspect yields boundedness=True",
        })

        # Check 2: imperfective → not bounded
        checks.append({
            "name": "imperfective_unbounded",
            "passed": r_pres_imp["boundedness"] is False,
            "detail": "Imperfective aspect yields boundedness=False",
        })

        # Check 3: TAM vector has 3 integer elements
        checks.append({
            "name": "tam_vector_structure",
            "passed": len(r_past_perf["tam_vector"]) == 3
                      and all(isinstance(x, int) for x in r_past_perf["tam_vector"]),
            "detail": "TAM vector has 3 integer elements",
        })

        # Check 4: different TAM specs → different vectors
        checks.append({
            "name": "distinct_vectors",
            "passed": r_past_perf["tam_vector"] != r_pres_imp["tam_vector"],
            "detail": "Distinct TAM specs produce distinct vectors",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "القراءات" in self.islamic_source,
            "detail": "Islamic source references Qira'at",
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
