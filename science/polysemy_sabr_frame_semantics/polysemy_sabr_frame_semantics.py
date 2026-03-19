#!/usr/bin/env python3
"""PolysemySabrFrameSemantics: Frame semantics with profiling for Quranic sabr.

Sabr (صبر) in Lisan al-Arab carries: self-restraint (حبس النفس), binding (القيد),
aloe plant (الصبر — bitter plant), and legal obligation (الإلزام). Frame semantics
profiles different aspects of the ENDURANCE/RESTRAINT/BITTERNESS frame depending
on the focal element (agent+hardship vs agent+result vs physical domain).
"""
from typing import Any, Dict, List, Optional


class PolysemySabrFrameSemantics:
    """Frame semantics model for sabr using FrameNet-style role profiling.

    Islamic source: وَاصْبِرْ وَمَا صَبْرُكَ إِلَّا بِاللَّهِ (النحل:١٢٧) — لسان العرب: صبر: حبس النفس، القيد، الصبر، الإلزام
    """

    model_id = "QSM-729"
    islamic_source = "وَاصْبِرْ وَمَا صَبْرُكَ إِلَّا بِاللَّهِ (النحل:١٢٧) — لسان العرب: صبر: حبس النفس، القيد، الصبر، الإلزام"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Frame element focus + context domain → (profiled_meaning, background_frame, scalar_value, bitter_index)
    FRAME_MAP = {
        ("agent,hardship", "spiritual"):   ("endurance",        "ENDURANCE",  0.9, 0.1),
        ("agent,hardship", "social"):      ("endurance",        "ENDURANCE",  0.8, 0.15),
        ("agent,hardship", "default"):     ("endurance",        "ENDURANCE",  0.75, 0.2),
        ("agent,result",   "spiritual"):   ("patience_reward",  "ENDURANCE",  0.95, 0.05),
        ("agent,result",   "social"):      ("patience_reward",  "ENDURANCE",  0.8, 0.1),
        ("agent,result",   "default"):     ("patience_reward",  "ENDURANCE",  0.7, 0.1),
        ("physical",       "botanical"):   ("bitter_plant",     "BITTERNESS", 0.2, 1.0),
        ("physical",       "default"):     ("binding",          "RESTRAINT",  0.3, 0.5),
        ("legal",          "default"):     ("obligation",       "RESTRAINT",  0.5, 0.3),
        ("agent",          "default"):     ("self_restraint",   "RESTRAINT",  0.6, 0.2),
    }

    DEFAULT_FRAME = ("endurance", "ENDURANCE", 0.5, 0.3)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Sabr Frame Semantics"
        self.framework = "Frame semantics with profiling; FrameNet-style roles ENDURANCE/RESTRAINT/BITTERNESS"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Semantic frame: F = <frame_name, frame_elements, lexical_units>",
            "Profiling: profile(FE) selects which frame element is in focus",
            "Background frame: elements not in focus but activated",
            "Scalar value: perseverance level ∈ [0,1]",
            "Bitter index: physical bitterness activation ∈ [0,1]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "profiled_meaning = FRAME_MAP[(focus, domain)].meaning",
            "background_frame = activated but unfocused frame name",
            "scalar_value ∈ [0,1]: 0=lowest endurance, 1=highest perseverance",
            "bitter_index ∈ [0,1]: 1.0 = physical aloe/bitterness fully profiled",
            "frame_elements: AGENT, HARDSHIP, RESULT, OBSTACLE, DURATION",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute frame semantic analysis for sabr.

        Parameters
        ----------
        inputs:
            frame_element_focus : str — focal frame element(s) (e.g., 'agent,hardship').
            context_domain      : str — semantic domain (spiritual/social/physical/botanical/legal).

        Returns
        -------
        dict with keys:
            profiled_meaning : str   — meaning in focus.
            background_frame : str   — activated background frame name.
            scalar_value     : float — perseverance level [0,1].
            bitter_index     : float — physical bitterness activation [0,1].
        """
        frame_element_focus: str = inputs.get("frame_element_focus", "agent,hardship")
        context_domain: str = inputs.get("context_domain", "default")

        # Try exact match first
        key = (frame_element_focus, context_domain)
        if key in self.FRAME_MAP:
            profiled_meaning, background_frame, scalar_value, bitter_index = self.FRAME_MAP[key]
        else:
            # Try with default domain
            key2 = (frame_element_focus, "default")
            if key2 in self.FRAME_MAP:
                profiled_meaning, background_frame, scalar_value, bitter_index = self.FRAME_MAP[key2]
            else:
                profiled_meaning, background_frame, scalar_value, bitter_index = self.DEFAULT_FRAME

        return {
            "profiled_meaning": profiled_meaning,
            "background_frame": background_frame,
            "scalar_value": scalar_value,
            "bitter_index": bitter_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: agent+hardship → endurance
        r = self.compute({"frame_element_focus": "agent,hardship", "context_domain": "spiritual"})
        checks.append({
            "name": "agent_hardship_yields_endurance",
            "passed": r["profiled_meaning"] == "endurance",
            "detail": "Agent+hardship focus should yield endurance meaning",
        })

        # Check 2: physical+botanical → bitter_plant with bitter_index=1.0
        r2 = self.compute({"frame_element_focus": "physical", "context_domain": "botanical"})
        checks.append({
            "name": "botanical_yields_bitter_plant",
            "passed": r2["profiled_meaning"] == "bitter_plant" and r2["bitter_index"] == 1.0,
            "detail": "Physical botanical domain should yield bitter_plant with bitter_index=1.0",
        })

        # Check 3: agent+result → patience_reward
        r3 = self.compute({"frame_element_focus": "agent,result", "context_domain": "spiritual"})
        checks.append({
            "name": "result_yields_patience_reward",
            "passed": r3["profiled_meaning"] == "patience_reward",
            "detail": "Agent+result focus in spiritual domain should yield patience_reward",
        })

        # Check 4: scalar_value in [0,1]
        checks.append({
            "name": "scalar_range",
            "passed": 0.0 <= r["scalar_value"] <= 1.0,
            "detail": "Scalar value must be in [0,1]",
        })

        # Check 5: bitter_index in [0,1]
        checks.append({
            "name": "bitter_index_range",
            "passed": 0.0 <= r["bitter_index"] <= 1.0,
            "detail": "Bitter index must be in [0,1]",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "النحل" in self.islamic_source,
            "detail": "Surah Al-Nahl reference is declared",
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
            src = getattr(self, 'islamic_source', '')
            root = getattr(self, 'root_trilateral', getattr(self, 'root_code', ''))
            results = cc.search_arabic(root) if root else cc.search_arabic(src[:10])
            return {'search_results': results, 'root': root}
        except Exception:
            return {}
