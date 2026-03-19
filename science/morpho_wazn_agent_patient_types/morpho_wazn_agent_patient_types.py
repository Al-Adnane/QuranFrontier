#!/usr/bin/env python3
"""MorphoWaznAgentPatientTypes: Arabic wazn (pattern) as type-theoretic role classifier.

Arabic nominal patterns (أوزان) encode semantic roles at the morphological level.
فاعِل (faail) = active agent; مَفْعُول (mafuul) = passive patient;
فَعّال (faaaal) = intensive agent; فَعِيل (faiil) = quality/property bearer;
فَعْل (fail) = abstract event. These are modelled as type constructors.
"""
from typing import Any, Dict, List, Optional


class MorphoWaznAgentPatientTypes:
    """Arabic nominal wazn modelled as type-theoretic role classifier.

    Islamic source: أوزان أسماء الفاعل والمفعول (فَاعِل vs مَفْعُول) —
    كتاب سيبويه — الكتاب
    """

    model_id = "QSM-769"
    islamic_source = (
        "أوزان أسماء الفاعل والمفعول (فَاعِل vs مَفْعُول) — كتاب سيبويه — الكتاب"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _WAZN_MAP = {
        "faail":  ("active_agent",    1, 0.5, "action"),
        "mafuul": ("passive_patient", 0, 0.0, "state"),
        "faaaal": ("intensive_agent", 1, 1.0, "action"),
        "faiil":  ("quality_bearer",  1, 0.7, "state"),
        "fail":   ("event_abstract",  0, 0.0, "action"),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Wazn Agent Patient Types"
        self.framework = (
            "Type-theoretic distinction: Agent :: (Entity → Prop) → Entity; "
            "Patient :: result of predication"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "faail :: Agent = (Entity → Prop) → Entity",
            "mafuul :: Patient = result_type(predication)",
            "faaaal :: IntensiveAgent = Agent with high frequency",
            "faiil :: QualityBearer = stable property holder",
            "fail :: AbstractEvent = nominalized process",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "faail: arity=1, state_vs_action='action'",
            "mafuul: arity=0, passive patient",
            "faaaal: intensity=1.0, arity=1",
            "faiil: state_vs_action='state', stable property",
            "fail: abstract event nominalization",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify Arabic nominal wazn into type-theoretic role.

        Parameters
        ----------
        inputs:
            root  : str — triconsonantal root.
            wazn  : str — 'faail' | 'mafuul' | 'faaaal' | 'faiil' | 'fail'.

        Returns
        -------
        dict with keys:
            semantic_role   : str   — role label.
            arity           : int   — argument count.
            intensity       : float — degree of intensity.
            state_vs_action : str   — 'state' | 'action'.
        """
        root: str = inputs.get("root", "k-t-b")
        wazn: str = inputs.get("wazn", "faail")

        if wazn not in self._WAZN_MAP:
            wazn = "faail"

        semantic_role, arity, intensity, state_vs_action = self._WAZN_MAP[wazn]

        return {
            "semantic_role": semantic_role,
            "arity": arity,
            "intensity": intensity,
            "state_vs_action": state_vs_action,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"root": "k-t-b", "wazn": "faail"})
        checks.append({
            "name": "faail_agent",
            "passed": r1["semantic_role"] == "active_agent" and r1["state_vs_action"] == "action",
            "detail": "faail is active agent with action type",
        })

        r2 = self.compute({"root": "k-t-b", "wazn": "mafuul"})
        checks.append({
            "name": "mafuul_patient",
            "passed": r2["semantic_role"] == "passive_patient" and r2["arity"] == 0,
            "detail": "mafuul is passive patient",
        })

        r3 = self.compute({"root": "q-t-l", "wazn": "faaaal"})
        checks.append({
            "name": "faaaal_intensive",
            "passed": r3["intensity"] == 1.0,
            "detail": "faaaal has maximum intensity",
        })

        r4 = self.compute({"root": "h-s-n", "wazn": "faiil"})
        checks.append({
            "name": "faiil_state",
            "passed": r4["state_vs_action"] == "state",
            "detail": "faiil encodes quality/state",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "سيبويه" in self.islamic_source,
            "detail": "Sibawayhi grounding declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
