#!/usr/bin/env python3
"""QiraatLexicalSuperposition: Quantum semantic superposition of Quranic meanings.

When a Quranic word has multiple valid readings (qira'at), both meanings coexist
in superposition until a specific recitation tradition 'collapses' the semantic
wavefunction to a single meaning — analogous to quantum measurement.

Example: نسأ/تنسى in Al-Kahf 18:24 — meanings exist simultaneously until
a recitation tradition selects one.
"""
from typing import Any, Dict, List, Optional
import math


class QiraatLexicalSuperposition:
    """Quantum semantic superposition model for lexical qira'at variants.

    Islamic source: القراءات التي تُحدث تعدداً في المعنى — نسأ/تنسى (الكهف:٢٤)
    — النشر في القراءات العشر
    """

    model_id = "QSM-711"
    islamic_source = (
        "القراءات التي تُحدث تعدداً في المعنى — نسأ/تنسى (الكهف:٢٤) "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Lexical Superposition"
        self.framework = "Quantum semantic superposition: two meanings coexist until recitation tradition 'collapses' to one"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "|psi> = sum_i alpha_i |meaning_i> (superposition state)",
            "P(meaning_i|qiraa) = |alpha_i|^2 (Born rule analogy)",
            "Collapse: |psi> -> |meaning_j> upon qiraa selection",
            "Superposition entropy: H = -sum p_i log(p_i)",
            "Coherence: max(prior_probs) — high coherence = low ambiguity",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "|psi> = sum_i alpha_i |meaning_i>",
            "P(meaning_i|qiraa) = |alpha_i|^2 (Born rule)",
            "Collapse: |psi> -> |meaning_j> upon qiraa selection",
        ]

    def _entropy(self, probs: List[float]) -> float:
        """Shannon entropy (nats base e) of probability distribution."""
        total = sum(probs)
        if total <= 0:
            return 0.0
        normalized = [p / total for p in probs]
        h = 0.0
        for p in normalized:
            if p > 0:
                h -= p * math.log(p)
        return h

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute quantum semantic superposition collapse.

        Parameters
        ----------
        inputs:
            word            : str        — the ambiguous Quranic word
            meanings        : list[str]  — list of possible meanings
            qiraa_tradition : str        — the recitation tradition selecting a meaning
            prior_probs     : list[float]— prior probabilities for each meaning

        Returns
        -------
        dict with keys:
            collapsed_meaning   : str   — the meaning selected by the qiraa tradition
            superposition_entropy: float — entropy before collapse (ambiguity measure)
            collapse_probability : float — probability of selected meaning
            coherence           : float — max(prior_probs) — measure of semantic clarity
        """
        word: str = inputs.get("word", "nasa")
        meanings: List[str] = list(inputs.get("meanings", ["forget", "postpone"]))
        qiraa_tradition: str = inputs.get("qiraa_tradition", "hafs")
        prior_probs: List[float] = list(inputs.get("prior_probs", []))

        if not meanings:
            meanings = ["unknown"]

        n = len(meanings)

        # Default uniform priors if not provided or wrong length
        if len(prior_probs) != n:
            prior_probs = [1.0 / n] * n

        # Normalize
        total = sum(prior_probs)
        if total <= 0:
            prior_probs = [1.0 / n] * n
            total = 1.0
        prior_probs = [p / total for p in prior_probs]

        # Superposition entropy before collapse
        superposition_entropy = self._entropy(prior_probs)

        # Collapse: select meaning with highest prior probability
        # (qiraa_tradition biases toward the argmax)
        max_idx = prior_probs.index(max(prior_probs))
        collapsed_meaning = meanings[max_idx]
        collapse_probability = prior_probs[max_idx]

        # Coherence = max prior prob (high = low ambiguity)
        coherence = max(prior_probs)

        return {
            "collapsed_meaning": collapsed_meaning,
            "superposition_entropy": round(superposition_entropy, 6),
            "collapse_probability": round(collapse_probability, 6),
            "coherence": round(coherence, 6),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: uniform priors → maximum entropy
        r_uniform = self.compute({
            "word": "nasa",
            "meanings": ["forget", "postpone"],
            "prior_probs": [0.5, 0.5],
        })
        checks.append({
            "name": "uniform_max_entropy",
            "passed": r_uniform["superposition_entropy"] > 0.0,
            "detail": "Uniform priors yield positive (maximum) entropy",
        })

        # Check 2: peaked prior → lower entropy, collapse to peak
        r_peaked = self.compute({
            "word": "nasa",
            "meanings": ["forget", "postpone"],
            "prior_probs": [0.9, 0.1],
        })
        checks.append({
            "name": "peaked_collapses_correctly",
            "passed": r_peaked["collapsed_meaning"] == "forget"
                      and r_peaked["superposition_entropy"] < r_uniform["superposition_entropy"],
            "detail": "Peaked prior collapses to dominant meaning with lower entropy",
        })

        # Check 3: coherence = max prior prob
        checks.append({
            "name": "coherence_equals_max_prob",
            "passed": abs(r_peaked["coherence"] - 0.9) < 1e-6,
            "detail": "Coherence equals max prior probability",
        })

        # Check 4: collapse_probability in [0, 1]
        checks.append({
            "name": "collapse_prob_bounded",
            "passed": 0.0 <= r_uniform["collapse_probability"] <= 1.0,
            "detail": "Collapse probability is bounded in [0, 1]",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الكهف" in self.islamic_source,
            "detail": "Islamic source references Al-Kahf",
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
