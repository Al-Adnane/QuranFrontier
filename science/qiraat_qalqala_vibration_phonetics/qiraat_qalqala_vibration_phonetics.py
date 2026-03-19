#!/usr/bin/env python3
"""QiraatQalqalaVibrationPhonetics: Acoustic vibration model for qalqala consonants.

Qalqala (قلقلة) is the distinctive echo-vibration produced when articulating
the five emphatic stop consonants (ق ط ب ج د) in a sukun (vowelless) state.
Minor qalqala (sughra) occurs in the middle of a word; major qalqala (kubra)
occurs at a pause. The acoustic model assigns vibration level, approximate
resonance frequency, and duration based on letter identity and intensity.
"""
from typing import Any, Dict, List, Optional


class QiraatQalqalaVibrationPhonetics:
    """Acoustic resonance model for qalqala vibration in Quranic recitation.

    Islamic source: القلقلة في الحروف الخمسة (ق ط ب ج د) — التجويد والقراءات —
    النشر في القراءات العشر.
    Acoustic vibration of emphatic stop consonants; resonance frequency model.
    """

    model_id = "QSM-718"
    islamic_source = (
        "القلقلة في الحروف الخمسة (ق ط ب ج د) — التجويد والقراءات — "
        "النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Approximate resonance frequencies (Hz) for each qalqala letter
    # Based on place of articulation and cavity resonance
    _LETTER_FREQUENCY = {
        # Uvular stop — deepest cavity resonance
        "q": 100.0,
        "ق": 100.0,
        # Pharyngeal-emphatic dental stop
        "t_emphatic": 120.0,
        "ط": 120.0,
        # Bilabial stop — higher resonance
        "b": 150.0,
        "ب": 150.0,
        # Palato-alveolar affricate/stop
        "j": 130.0,
        "ج": 130.0,
        # Alveolar stop
        "d": 140.0,
        "د": 140.0,
    }

    # Echo quality descriptors by letter
    _ECHO_QUALITY = {
        "q": "deep uvular resonance",
        "ق": "deep uvular resonance",
        "t_emphatic": "emphatic dental echo",
        "ط": "emphatic dental echo",
        "b": "bilabial pop with resonance",
        "ب": "bilabial pop with resonance",
        "j": "palatal echo",
        "ج": "palatal echo",
        "d": "alveolar tap-echo",
        "د": "alveolar tap-echo",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Qalqala Vibration Phonetics"
        self.framework = (
            "Acoustic vibration of emphatic stop consonants; resonance frequency model"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Resonance frequency: f(letter) — Hz, varies by place of articulation",
            "Vibration level: V ∈ [0, 1]; sughra = 0.5, kubra = 1.0",
            "Duration: D in ms; sughra ≈ 20 ms, kubra ≈ 50 ms",
            "Echo quality: qualitative descriptor of acoustic character",
            "Qalqala letters: {ق, ط, ب, ج, د} — five emphatic stops",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "vibration_level = 0.5 (sughra/minor), 1.0 (kubra/major at pause)",
            "duration_ms = 20.0 (sughra), 50.0 (kubra)",
            "frequency_hz = f(qalqala_letter) from resonance table",
            "echo_quality = qualitative descriptor per letter",
            "kubra triggered by position=final_sukun + intensity=kubra",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute acoustic qalqala parameters.

        Parameters
        ----------
        inputs:
            qalqala_letter: str — one of {q/ق, ط/t_emphatic, b/ب, j/ج, d/د}.
            position      : str — "initial", "medial", or "final_sukun".
            intensity     : str — "sughra" (minor) or "kubra" (major).

        Returns
        -------
        dict with keys:
            vibration_level: float — [0, 1]; intensity of the echo.
            frequency_hz   : float — approximate resonance frequency in Hz.
            duration_ms    : float — duration of the qalqala echo in ms.
            echo_quality   : str   — qualitative description of the sound.
        """
        qalqala_letter: str = inputs.get("qalqala_letter", "q")
        position: str = inputs.get("position", "medial")
        intensity: str = inputs.get("intensity", "sughra")

        intensity = intensity.lower().strip()
        position = position.lower().strip()
        letter_key = qalqala_letter.lower().strip()

        # Determine vibration level and duration
        if intensity == "kubra" or position == "final_sukun":
            vibration_level = 1.0
            duration_ms = 50.0
        else:
            vibration_level = 0.5
            duration_ms = 20.0

        # Moderate kubra at non-final positions
        if intensity == "kubra" and position != "final_sukun":
            vibration_level = 0.75
            duration_ms = 35.0

        frequency_hz = self._LETTER_FREQUENCY.get(letter_key, 130.0)
        echo_quality = self._ECHO_QUALITY.get(letter_key, "stop consonant echo")

        return {
            "vibration_level": vibration_level,
            "frequency_hz": frequency_hz,
            "duration_ms": duration_ms,
            "echo_quality": echo_quality,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: kubra at final_sukun → vibration_level = 1.0, duration = 50 ms
        r_kubra = self.compute({"qalqala_letter": "q", "position": "final_sukun", "intensity": "kubra"})
        checks.append({
            "name": "kubra_vibration_level",
            "passed": r_kubra["vibration_level"] == 1.0 and r_kubra["duration_ms"] == 50.0,
            "detail": "Kubra qalqala yields vibration_level=1.0 and duration=50ms",
        })

        # Check 2: sughra → vibration_level = 0.5, duration = 20 ms
        r_sughra = self.compute({"qalqala_letter": "b", "position": "medial", "intensity": "sughra"})
        checks.append({
            "name": "sughra_vibration_level",
            "passed": r_sughra["vibration_level"] == 0.5 and r_sughra["duration_ms"] == 20.0,
            "detail": "Sughra qalqala yields vibration_level=0.5 and duration=20ms",
        })

        # Check 3: qaf has lower frequency than ba (uvular vs bilabial)
        r_q = self.compute({"qalqala_letter": "q", "position": "medial", "intensity": "sughra"})
        r_b = self.compute({"qalqala_letter": "b", "position": "medial", "intensity": "sughra"})
        checks.append({
            "name": "qaf_lower_freq_than_ba",
            "passed": r_q["frequency_hz"] < r_b["frequency_hz"],
            "detail": "Qaf (uvular) has lower resonance frequency than ba (bilabial)",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "القلقلة" in self.islamic_source,
            "detail": "Qalqala reference is declared",
        })

        # Check 5: vibration_level in [0, 1]
        checks.append({
            "name": "vibration_range",
            "passed": 0.0 <= r_sughra["vibration_level"] <= 1.0,
            "detail": "Vibration level is in [0, 1]",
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
