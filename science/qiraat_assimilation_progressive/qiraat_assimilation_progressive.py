#!/usr/bin/env python3
"""QiraatAssimilationProgressive: Phonological assimilation in Quranic reading variants.

The great (kabir) and small (saghir) assimilation (idgham) in the readings of
Abu Amr and Ibn al-Jazari represent systematic autosegmental feature spreading.
In total assimilation, the first segment acquires all features of the second,
effectively becoming identical — output_form is the second segment doubled.
Phonological distance measures how far apart the two segments are in feature space.
"""
from typing import Any, Dict, List, Optional


class QiraatAssimilationProgressive:
    """Autosegmental assimilation model for Quranic reading variants.

    Islamic source: الإدغام الكبير والصغير في القراءات — أبو عمرو وابن الجزري —
    النشر في القراءات العشر.
    Phonological assimilation is modelled as autosegmental spreading; feature
    propagation across a segment boundary.
    """

    model_id = "QSM-713"
    islamic_source = (
        "الإدغام الكبير والصغير في القراءات — أبو عمرو وابن الجزري — "
        "النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Phonological place/manner distance table (simplified)
    _PLACE_GROUPS = {
        "labial": {"b", "p", "m", "f", "w"},
        "dental": {"t", "d", "n", "s", "z", "th", "dh"},
        "palatal": {"j", "ch", "sh", "y"},
        "velar": {"k", "g", "kh", "gh"},
        "uvular": {"q"},
        "pharyngeal": {"h", "ayn"},
        "glottal": {"hamza", "h2"},
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Assimilation Progressive"
        self.framework = (
            "Phonological assimilation as autosegmental spreading; "
            "feature propagation across segment boundary"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Autosegmental tier: featural node F spreads rightward/leftward",
            "Feature sharing: F(seg1) → F(seg2) under assimilation",
            "Total assimilation: seg1 → seg2 (output = seg2 + seg2 = geminate)",
            "Phonological distance: d(s1,s2) ∈ {0, 1, 2}",
            "Distance 0: identical; 1: adjacent place; 2: distant place",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "total_assimilation: output_form = segment_2 + segment_2",
            "partial_assimilation: output_form = modified(segment_1) + segment_2",
            "phonological_distance = 0 if seg1 == seg2",
            "phonological_distance = 1 if same_place_group(seg1, seg2)",
            "phonological_distance = 2 if different_place_group(seg1, seg2)",
        ]

    def _get_place_group(self, segment: str) -> Optional[str]:
        seg = segment.lower().strip()
        for group, members in self._PLACE_GROUPS.items():
            if seg in members:
                return group
        return None

    def _phonological_distance(self, seg1: str, seg2: str) -> float:
        s1 = seg1.lower().strip()
        s2 = seg2.lower().strip()
        if s1 == s2:
            return 0.0
        g1 = self._get_place_group(s1)
        g2 = self._get_place_group(s2)
        if g1 is not None and g1 == g2:
            return 1.0
        return 2.0

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute assimilation output for two adjacent segments.

        Parameters
        ----------
        inputs:
            segment_1        : str — first segment (trigger or target).
            segment_2        : str — second segment.
            assimilation_type: str — "kabir", "saghir", "total", or "partial".

        Returns
        -------
        dict with keys:
            output_form           : str — resulting phonological form.
            feature_shared        : str — description of shared feature.
            assimilation_direction: str — "progressive" or "regressive".
            phonological_distance : float — 0 (identical), 1 (adjacent), 2 (distant).
        """
        segment_1: str = inputs.get("segment_1", "t")
        segment_2: str = inputs.get("segment_2", "t")
        assimilation_type: str = inputs.get("assimilation_type", "total")

        assimilation_type = assimilation_type.lower().strip()

        distance = self._phonological_distance(segment_1, segment_2)

        if assimilation_type in ("total", "kabir"):
            output_form = segment_2 + segment_2
            feature_shared = "all features (place, manner, voicing)"
            assimilation_direction = "regressive (anticipatory)"
        elif assimilation_type in ("partial", "saghir"):
            output_form = segment_2[0].upper() + segment_2[1:] if segment_2 else segment_2
            output_form = segment_1 + "\u0302" + segment_2  # diacritic notation for partial
            feature_shared = "place of articulation only"
            assimilation_direction = "regressive (partial)"
        else:
            output_form = segment_1 + segment_2
            feature_shared = "none"
            assimilation_direction = "none"

        return {
            "output_form": output_form,
            "feature_shared": feature_shared,
            "assimilation_direction": assimilation_direction,
            "phonological_distance": distance,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: total assimilation doubles segment_2
        r = self.compute({"segment_1": "t", "segment_2": "d", "assimilation_type": "total"})
        checks.append({
            "name": "total_assimilation_geminate",
            "passed": r["output_form"] == "dd",
            "detail": "Total assimilation produces geminate of segment_2",
        })

        # Check 2: identical segments have distance 0
        r2 = self.compute({"segment_1": "s", "segment_2": "s", "assimilation_type": "total"})
        checks.append({
            "name": "identical_distance_zero",
            "passed": r2["phonological_distance"] == 0.0,
            "detail": "Identical segments have phonological distance 0",
        })

        # Check 3: distant segments have distance 2
        r3 = self.compute({"segment_1": "b", "segment_2": "q", "assimilation_type": "partial"})
        checks.append({
            "name": "distant_segments",
            "passed": r3["phonological_distance"] == 2.0,
            "detail": "Labial and uvular segments are maximally distant",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإدغام" in self.islamic_source,
            "detail": "Idgham reference is declared",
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
