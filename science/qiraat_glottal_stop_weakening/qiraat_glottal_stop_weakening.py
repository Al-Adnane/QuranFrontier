#!/usr/bin/env python3
"""QiraatGlottalStopWeakening: Hamza weakening chain in Quranic reading variants.

The softening (takhfif) of hamza (ء) is a well-documented phonological process
in the readings of Warsh and Abu Amr. The weakening chain /ʔ/ → [ʔ] → [j/w] → ∅
models gradual segment deletion. The likelihood of deletion depends on phonological
environment: intervocalic positions with identical adjacent vowels maximise deletion
probability; word-final positions show lower deletion rates.
"""
from typing import Any, Dict, List, Optional


class QiraatGlottalStopWeakening:
    """Hamza weakening chain model for Quranic reading variants.

    Islamic source: تخفيف الهمزة في القراءات — ورش وأبو عمرو —
    النشر في القراءات العشر.
    Models the hamza weakening chain: /ʔ/ → [ʔ] → [j/w] → ∅; gradual segment deletion.
    """

    model_id = "QSM-715"
    islamic_source = (
        "تخفيف الهمزة في القراءات — ورش وأبو عمرو — "
        "النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Environment-based deletion probability priors
    _DELETION_PRIORS = {
        "intervocalic": 0.75,
        "prevocalic": 0.40,
        "word_final": 0.25,
    }

    # Glide quality by preceding vowel
    _GLIDE_BY_VOWEL = {
        "a": "j",
        "i": "j",
        "u": "w",
        "aa": "j",
        "ii": "j",
        "uu": "w",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Glottal Stop Weakening"
        self.framework = (
            "Hamza weakening chain: /ʔ/ → [ʔ] → [j/w] → ∅; gradual segment deletion"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Weakening chain: /ʔ/ → [ʔ] → glide [j/w] → ∅",
            "Deletion probability: P(∅ | env) ∈ [0, 1]",
            "Intervocalic: P(∅) = 0.75 (high deletion)",
            "Prevocalic: P(∅) = 0.40 (medium deletion)",
            "Word-final: P(∅) = 0.25 (lower deletion)",
            "Opacity: output ≠ surface-predictable from input alone",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "deletion_probability = base_prior(environment)",
            "glide_quality = 'j' if preceding_vowel ∈ {a,i,aa,ii} else 'w'",
            "output_segment = '∅' if deletion, glide_quality if weakened, 'ʔ' if retained",
            "opacity = True when environment-output mapping is non-transparent",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute hamza weakening output for a given phonological environment.

        Parameters
        ----------
        inputs:
            environment    : str — "prevocalic", "intervocalic", or "word_final".
            preceding_vowel: str — vowel quality before the hamza (e.g. "a", "u").
            qiraa          : str — name of the reading tradition.

        Returns
        -------
        dict with keys:
            output_segment      : str   — phonological output of hamza.
            deletion_probability: float — probability of full deletion.
            glide_quality       : str   — "j", "w", or "none".
            opacity             : bool  — True when output is not surface-predictable.
        """
        environment: str = inputs.get("environment", "intervocalic")
        preceding_vowel: str = inputs.get("preceding_vowel", "a")
        qiraa: str = inputs.get("qiraa", "warsh")

        environment = environment.lower().strip()
        preceding_vowel = preceding_vowel.lower().strip()
        qiraa = qiraa.lower().strip()

        deletion_probability = self._DELETION_PRIORS.get(environment, 0.30)

        # Warsh and Abu Amr have higher deletion rates
        if qiraa in ("warsh", "abu_amr", "abu amr"):
            deletion_probability = min(1.0, deletion_probability * 1.2)

        glide_quality = self._GLIDE_BY_VOWEL.get(preceding_vowel, "j")

        # Determine output segment
        if deletion_probability >= 0.70:
            output_segment = "\u2205"  # ∅ = deleted
        elif deletion_probability >= 0.40:
            output_segment = glide_quality
        else:
            output_segment = "\u02d0\u0294"  # weakened hamza

        # Opacity: intervocalic deletion is opaque when vowel quality changes output
        opacity = environment == "intervocalic" and preceding_vowel in ("u", "uu")

        return {
            "output_segment": output_segment,
            "deletion_probability": deletion_probability,
            "glide_quality": glide_quality,
            "opacity": opacity,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: intervocalic has higher deletion than word_final
        r_iv = self.compute({"environment": "intervocalic", "preceding_vowel": "a", "qiraa": "warsh"})
        r_wf = self.compute({"environment": "word_final", "preceding_vowel": "a", "qiraa": "warsh"})
        checks.append({
            "name": "intervocalic_higher_deletion",
            "passed": r_iv["deletion_probability"] > r_wf["deletion_probability"],
            "detail": "Intervocalic environment has higher deletion probability than word-final",
        })

        # Check 2: u-vowel produces w glide
        r_u = self.compute({"environment": "prevocalic", "preceding_vowel": "u", "qiraa": "hafs"})
        checks.append({
            "name": "u_vowel_w_glide",
            "passed": r_u["glide_quality"] == "w",
            "detail": "Preceding /u/ vowel produces /w/ glide",
        })

        # Check 3: a-vowel produces j glide
        r_a = self.compute({"environment": "prevocalic", "preceding_vowel": "a", "qiraa": "hafs"})
        checks.append({
            "name": "a_vowel_j_glide",
            "passed": r_a["glide_quality"] == "j",
            "detail": "Preceding /a/ vowel produces /j/ glide",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "تخفيف" in self.islamic_source,
            "detail": "Takhfif (softening) reference is declared",
        })

        # Check 5: deletion_probability in [0, 1]
        checks.append({
            "name": "deletion_probability_range",
            "passed": 0.0 <= r_iv["deletion_probability"] <= 1.0,
            "detail": "Deletion probability is in valid range [0, 1]",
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
