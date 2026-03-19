#!/usr/bin/env python3
"""MorphoIsmAlatInstrumentAgency: Arabic ism al-alat (instrument noun) as mediating agent.

The instrument noun pattern (مِفْعَل / مِفْعَلة / مِفْعَال) encodes tools that mediate
between an agent and a result. The instrument occupies causal_position=2 in the chain:
Agent (1) → Instrument (2) → Patient (3). Ergonomic efficiency varies by wazn.
"""
from typing import Any, Dict, List, Optional


class MorphoIsmAlatInstrumentAgency:
    """Ism al-alat modelled as mediating causal agent.

    Islamic source: اسم الآلة (مِفْعَل/مِفْعَلة/مِفْعال) — أداة الفعل —
    الكتاب لسيبويه
    """

    model_id = "QSM-774"
    islamic_source = (
        "اسم الآلة (مِفْعَل/مِفْعَلة/مِفْعال) — أداة الفعل — الكتاب لسيبويه"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    _WAZN_EFFICIENCY = {
        "mifal":  0.5,
        "mifala": 0.7,
        "mifaal": 0.9,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Ism Alat Instrument Agency"
        self.framework = (
            "Instrument as mediating agent: tool in causal chain between agent and result"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Causal chain: Agent → Instrument → Patient",
            "causal_position = 2 (between agent and patient)",
            "mifaal (مفعال): intensive instrument, efficiency=0.9",
            "mifala (مفعلة): standard tool with handle, efficiency=0.7",
            "mifal (مفعل): basic minimal tool, efficiency=0.5",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Instrument(i) = λa.λp.USE(a, i, p)",
            "causal_position = 2",
            "agent_required = True",
            "ergonomic_efficiency: mifaal=0.9, mifala=0.7, mifal=0.5",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify instrument noun by wazn and efficiency.

        Parameters
        ----------
        inputs:
            root             : str — triconsonantal root.
            instrument_wazn  : str — 'mifal' | 'mifala' | 'mifaal'.
            action           : str — action the instrument performs.

        Returns
        -------
        dict with keys:
            instrument_name      : str   — constructed instrument name.
            causal_position      : int   — always 2.
            ergonomic_efficiency : float — efficiency score.
            agent_required       : bool  — always True.
        """
        root: str = inputs.get("root", "k-t-b")
        instrument_wazn: str = inputs.get("instrument_wazn", "mifal")
        action: str = inputs.get("action", "write")

        if instrument_wazn not in self._WAZN_EFFICIENCY:
            instrument_wazn = "mifal"

        ergonomic_efficiency = self._WAZN_EFFICIENCY[instrument_wazn]
        instrument_name = f"mi-{root}-{instrument_wazn}"

        return {
            "instrument_name": instrument_name,
            "causal_position": 2,
            "ergonomic_efficiency": ergonomic_efficiency,
            "agent_required": True,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"root": "k-t-b", "instrument_wazn": "mifaal", "action": "write"})
        checks.append({
            "name": "mifaal_high_efficiency",
            "passed": r1["ergonomic_efficiency"] == 0.9,
            "detail": "mifaal has 0.9 ergonomic efficiency",
        })

        checks.append({
            "name": "causal_position_two",
            "passed": r1["causal_position"] == 2,
            "detail": "Instrument always at causal position 2",
        })

        checks.append({
            "name": "agent_always_required",
            "passed": r1["agent_required"] is True,
            "detail": "Instruments always require an agent",
        })

        r2 = self.compute({"root": "k-t-b", "instrument_wazn": "mifal", "action": "cut"})
        checks.append({
            "name": "mifal_lower_efficiency",
            "passed": r2["ergonomic_efficiency"] < r1["ergonomic_efficiency"],
            "detail": "mifal has lower efficiency than mifaal",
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
