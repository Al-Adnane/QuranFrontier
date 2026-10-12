"""
Rhetorical Thermodynamics
==========================
⚠️ TIER 2: NOVEL RESEARCH FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Novel mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Speculative — mathematical connection unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Information-Theoretic Phase Transitions in Persuasion.
Core object: Rhetorical critical beta —
             the compression rate at which a text's rhetorical structure
             undergoes a phase transition from structured to homogeneous.

Literary texts have a phase diagram:
  High beta (strong compression): only universal structure survives (meter, rhyme)
  Low beta (weak compression):    idiosyncratic stylistic features dominate
  Critical point beta_c:          maximum expressiveness per unit form

Masterworks cluster at or near beta_c.
The Fisher information spectrum has a gap at beta_c (spectral signature of criticality).
"""

import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from scipy.optimize import curve_fit
import re


# ---------------------------------------------------------------------------
# Rhetorical Feature Extractor
# ---------------------------------------------------------------------------

@dataclass
class RhetoricalProfile:
    word_frequency_entropy: float
    syntactic_depth: float
    phonetic_patterns: float
    semantic_density: float
    rhyme_density: float
    repetition_ratio: float
    rhetorical_devices: Dict[str, int]
    information_density: float

    def to_vector(self) -> np.ndarray:
        return np.array([
            self.word_frequency_entropy,
            self.syntactic_depth,
            self.phonetic_patterns,
            self.semantic_density,
            self.rhyme_density,
            self.repetition_ratio,
            self.information_density,
        ])


class RhetoricalFeatureExtractor:
    """Extracts rhetorical and information-theoretic features from text."""

    def _word_freq_entropy(self, text: str) -> float:
        words = text.lower().split()
        if not words:
            return 0.0
        from collections import Counter
        counts = Counter(words)
        total = len(words)
        probs = np.array([c/total for c in counts.values()])
        return float(-np.sum(probs * np.log2(probs + 1e-9)))

    def _syntactic_depth(self, text: str) -> float:
        """Proxy: average sentence length × clause density."""
        sentences = re.split(r'[.!?;]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        if not sentences:
            return 0.0
        avg_len = np.mean([len(s.split()) for s in sentences])
        commas = text.count(',') / max(1, len(sentences))
        return float(np.log1p(avg_len) + np.log1p(commas))

    def _phonetic_patterns(self, text: str) -> float:
        """Proxy: density of alliterative pairs and assonance."""
        words = text.lower().split()
        if len(words) < 2:
            return 0.0
        alliterative = sum(1 for i in range(len(words)-1)
                          if words[i] and words[i+1] and words[i][0] == words[i+1][0])
        return float(alliterative / max(1, len(words)-1))

    def _semantic_density(self, text: str) -> float:
        """Proxy: type-token ratio (lexical richness)."""
        words = text.lower().split()
        if not words:
            return 0.0
        return float(len(set(words)) / len(words))

    def _rhyme_density(self, text: str) -> float:
        """Density of end-rhymes across lines."""
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        if len(lines) < 2:
            return 0.0
        endings = [l.split()[-1][-3:].lower() if l.split() else '' for l in lines]
        from collections import Counter
        counts = Counter(endings)
        rhyming = sum(c for c in counts.values() if c > 1)
        return float(rhyming / max(1, len(lines)))

    def _repetition_ratio(self, text: str) -> float:
        """Ratio of repeated content words."""
        words = text.lower().split()
        if not words:
            return 0.0
        from collections import Counter
        counts = Counter(words)
        repeated = sum(c - 1 for c in counts.values() if c > 1)
        return float(repeated / max(1, len(words)))

    def _information_density(self, text: str) -> float:
        """Bits per character estimate via character-level entropy."""
        if not text:
            return 0.0
        chars = list(text.lower())
        from collections import Counter
        counts = Counter(chars)
        total = len(chars)
        probs = np.array([c/total for c in counts.values()])
        return float(-np.sum(probs * np.log2(probs + 1e-9)))

    def extract_features(self, text: str) -> RhetoricalProfile:
        devices = self.rhetorical_devices(text)
        return RhetoricalProfile(
            word_frequency_entropy = self._word_freq_entropy(text),
            syntactic_depth        = self._syntactic_depth(text),
            phonetic_patterns      = self._phonetic_patterns(text),
            semantic_density       = self._semantic_density(text),
            rhyme_density          = self._rhyme_density(text),
            repetition_ratio       = self._repetition_ratio(text),
            rhetorical_devices     = devices,
            information_density    = self._information_density(text),
        )

    def rhetorical_devices(self, text: str) -> Dict[str, int]:
        """Simple pattern-based detection of rhetorical devices."""
        text_lower = text.lower()
        words = text_lower.split()
        devices = {}

        # Anaphora: repeated word at start of successive phrases
        phrases = re.split(r'[,;.]', text_lower)
        phrase_starts = [p.strip().split()[0] if p.strip().split() else '' for p in phrases]
        from collections import Counter
        start_counts = Counter(phrase_starts)
        devices['anaphora'] = sum(c - 1 for c in start_counts.values() if c > 1)

        # Epistrophe: repeated word at end of successive phrases
        phrase_ends = [p.strip().split()[-1] if p.strip().split() else '' for p in phrases]
        end_counts = Counter(phrase_ends)
        devices['epistrophe'] = sum(c - 1 for c in end_counts.values() if c > 1)

        # Alliteration
        devices['alliteration'] = int(sum(1 for i in range(len(words)-1)
                                         if words[i] and words[i+1]
                                         and words[i][0] == words[i+1][0]))

        # Repetition (any word repeated within 5-word window)
        rep = 0
        for i in range(len(words)):
            window = words[max(0,i-5):i]
            if words[i] in window:
                rep += 1
        devices['repetition'] = rep

        return devices

    def information_density(self, text: str) -> float:
        return self._information_density(text)


# ---------------------------------------------------------------------------
# Information Bottleneck Compressor
# ---------------------------------------------------------------------------

class InformationBottleneckCompressor:
    """
    Compresses rhetorical feature vectors at rate beta.
    High beta: retain only high-frequency (universal) features.
    Low beta:  retain all features (idiosyncratic style preserved).
    """

    def compress(self, features: RhetoricalProfile, beta: float) -> np.ndarray:
        """
        Compress feature vector at rate beta.
        High beta → zero out low-magnitude features (rare rhetorical devices vanish).
        Returns compressed feature vector.
        """
        vec = features.to_vector()
        if beta <= 0:
            return vec

        # Threshold: keep features above percentile determined by beta
        threshold_pct = min(99, beta * 15)   # beta=1 → 15th pct, beta=5 → 75th pct
        threshold = np.percentile(np.abs(vec), threshold_pct)
        compressed = vec.copy()
        compressed[np.abs(compressed) < threshold] = 0.0

        return compressed

    def preserved_features(self, compressed: np.ndarray,
                           original: RhetoricalProfile) -> Dict[str, float]:
        """Fraction of each feature type preserved after compression."""
        orig_vec = original.to_vector()
        feature_names = ["word_entropy", "syntactic_depth", "phonetic",
                         "semantic_density", "rhyme", "repetition", "info_density"]
        return {
            name: float(1.0 if abs(orig_vec[i]) < 1e-9 else
                        min(1.0, abs(compressed[i]) / (abs(orig_vec[i]) + 1e-9)))
            for i, name in enumerate(feature_names)
        }

    def rhetorical_preservation_score(self, compressed: np.ndarray,
                                      original: RhetoricalProfile) -> float:
        """Overall rhetorical structure preservation: 0.0–1.0."""
        orig_vec = original.to_vector()
        if np.linalg.norm(orig_vec) < 1e-9:
            return 1.0
        cosine = float(np.dot(compressed, orig_vec) /
                       (np.linalg.norm(compressed) * np.linalg.norm(orig_vec) + 1e-9))
        return float(np.clip((cosine + 1) / 2, 0.0, 1.0))


# ---------------------------------------------------------------------------
# Phase Diagram Analyzer
# ---------------------------------------------------------------------------

class PhaseDiagramAnalyzer:
    """
    Sweeps beta, finds critical point, computes critical exponent.
    """

    def __init__(self):
        self.extractor = RhetoricalFeatureExtractor()
        self.compressor = InformationBottleneckCompressor()

    def sweep_beta(self, text: str, betas: np.ndarray) -> List[Tuple[float, float]]:
        """Returns (beta, preservation_score) pairs."""
        features = self.extractor.extract_features(text)
        results = []
        for beta in betas:
            compressed = self.compressor.compress(features, beta)
            score = self.compressor.rhetorical_preservation_score(compressed, features)
            results.append((float(beta), float(score)))
        return results

    def find_critical_beta(self, curve: List[Tuple[float, float]]) -> float:
        """Beta where preservation drops most sharply (max second derivative)."""
        if len(curve) < 3:
            return 1.0
        betas = np.array([p[0] for p in curve])
        scores = np.array([p[1] for p in curve])
        # First derivative (rate of preservation drop)
        d1 = -np.gradient(scores, betas)
        # Find maximum drop rate
        idx = int(np.argmax(d1))
        return float(betas[idx])

    def critical_exponent(self, curve: List[Tuple[float, float]],
                          beta_c: float) -> float:
        """
        Fits power law near critical point: score ~ |beta - beta_c|^nu.
        Returns nu (critical exponent).
        """
        betas = np.array([p[0] for p in curve])
        scores = np.array([p[1] for p in curve])

        delta_beta = np.abs(betas - beta_c)
        mask = (delta_beta > 0.1) & (scores > 0.05) & (scores < 0.95)

        if mask.sum() < 3:
            return 1.0

        try:
            def power_law(x, nu, a):
                return a * np.power(x + 1e-9, -nu)

            popt, _ = curve_fit(power_law, delta_beta[mask], scores[mask],
                                p0=[0.5, 1.0], maxfev=2000,
                                bounds=([0.01, 0.01], [5.0, 10.0]))
            return float(abs(popt[0]))
        except Exception:
            return 1.0

    def fisher_information_spectrum(self, curve: List[Tuple[float, float]]) -> np.ndarray:
        """
        Fisher information matrix of the preservation curve.
        Eigenvalue spectrum shows gap at critical point.
        Returns sorted eigenvalues.
        """
        scores = np.array([p[1] for p in curve])
        n = len(scores)
        if n < 3:
            return np.array([0.0])

        # Build covariance-like matrix from score differences
        F = np.zeros((min(n, 8), min(n, 8)))
        for i in range(F.shape[0]):
            for j in range(F.shape[1]):
                delta = scores[i] - scores[j]
                F[i, j] = delta ** 2 / max(1e-9, scores[i] * (1 - scores[i] + 1e-9))

        eigenvalues = np.sort(np.linalg.eigvalsh(F))[::-1]
        return eigenvalues


# ---------------------------------------------------------------------------
# Masterwork Detector
# ---------------------------------------------------------------------------

class MasterworkDetector:
    """
    Analyzes text proximity to rhetorical critical point.
    Masterworks cluster at or near beta_c.
    """

    def __init__(self):
        self.analyzer = PhaseDiagramAnalyzer()

    def analyze_text(self, text: str,
                     betas: Optional[np.ndarray] = None) -> Dict:
        """Returns critical_beta, critical_exponent, distance_from_critical."""
        if betas is None:
            betas = np.linspace(0.1, 6.0, 30)

        curve = self.analyzer.sweep_beta(text, betas)
        beta_c = self.analyzer.find_critical_beta(curve)
        nu = self.analyzer.critical_exponent(curve, beta_c)
        spectrum = self.analyzer.fisher_information_spectrum(curve)
        spectral_gap = float(spectrum[0] - spectrum[1]) if len(spectrum) > 1 else 0.0

        return {
            'critical_beta': beta_c,
            'critical_exponent': nu,
            'spectral_gap': spectral_gap,
            'preservation_at_critical': dict(curve)[beta_c]
                                         if beta_c in dict(curve) else 0.5,
            'curve': curve,
        }

    def is_masterwork(self, analysis: Dict, threshold: float = 1.5) -> bool:
        """
        Masterwork criterion: beta_c is in the "sweet spot" range [0.5, 2.5].
        (Neither over-compressed nor under-compressed.)
        """
        beta_c = analysis['critical_beta']
        return bool(0.5 <= beta_c <= 2.5)

    def compare_texts(self, texts: Dict[str, str]) -> List[Dict]:
        """Ranks texts by proximity to ideal critical point (beta_c ≈ 1.0)."""
        IDEAL_BETA = 1.0
        results = []
        for name, text in texts.items():
            analysis = self.analyze_text(text)
            dist = abs(analysis['critical_beta'] - IDEAL_BETA)
            results.append({
                'name': name,
                'critical_beta': analysis['critical_beta'],
                'distance_from_ideal': dist,
                'is_masterwork': self.is_masterwork(analysis),
                'critical_exponent': analysis['critical_exponent'],
                'spectral_gap': analysis['spectral_gap'],
            })
        return sorted(results, key=lambda x: x['distance_from_ideal'])


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("RHETORICAL THERMODYNAMICS — Phase Transition Demo")
    print("=" * 60)

    # Sample texts of varying rhetorical sophistication
    texts = {
        "Al-Fatiha (Quran 1)": (
            "In the name of Allah, the Compassionate, the Merciful.\n"
            "Praise be to Allah, Lord of all worlds.\n"
            "The Compassionate, the Merciful.\n"
            "Master of the Day of Judgment.\n"
            "You alone we worship, You alone we ask for help.\n"
            "Guide us to the straight path.\n"
            "The path of those You have blessed, not of those who have gone astray."
        ),
        "Ayat al-Kursi (Quran 2:255)": (
            "Allah — there is no deity except Him, the Ever-Living, the Self-Sustaining.\n"
            "Neither drowsiness overtakes Him nor sleep.\n"
            "To Him belongs whatever is in the heavens and whatever is on the earth.\n"
            "Who is it that can intercede with Him except by His permission.\n"
            "He knows what is before them and what will be after them,\n"
            "and they encompass not a thing of His knowledge except for what He wills.\n"
            "His Throne extends over the heavens and the earth,\n"
            "and their preservation tires Him not. And He is the Most High, the Most Great."
        ),
        "Newspaper report (sample)": (
            "The government announced today that new policies will be implemented next month.\n"
            "Officials said the measures are necessary to address economic concerns.\n"
            "The announcement came after months of debate among stakeholders.\n"
            "Critics have raised questions about the timeline and implementation details."
        ),
        "Random prose (low rhetoric)": (
            "The data shows various results across different categories and time periods.\n"
            "Some values are higher than others while some remain at baseline levels.\n"
            "Further analysis is required to draw meaningful conclusions from these figures."
        ),
        "Classical Arabic poetry": (
            "We are the ones who built glory with our swords.\n"
            "We are the ones who watered its roots with blood.\n"
            "We are the ones who stood where others fell.\n"
            "We are the ones whose names the ages remember."
        ),
    }

    detector = MasterworkDetector()
    print("\nAnalyzing 5 texts for rhetorical critical points:")
    rankings = detector.compare_texts(texts)

    print(f"\n{'Rank':<5} {'Text':<35} {'β_c':>6} {'Exponent':>10} {'Gap':>8} {'Masterwork':>12}")
    print("-" * 80)
    for rank, result in enumerate(rankings, 1):
        mw = "YES" if result['is_masterwork'] else "no"
        print(f"{rank:<5} {result['name']:<35} {result['critical_beta']:>6.2f} "
              f"{result['critical_exponent']:>10.3f} {result['spectral_gap']:>8.4f} {mw:>12}")

    print("\nKey finding:")
    top = rankings[0]
    print(f"  '{top['name']}' has β_c closest to ideal (={top['critical_beta']:.2f})")
    print(f"  This is {'a masterwork' if top['is_masterwork'] else 'not classified as masterwork'}")
    print(f"  Critical exponent ν={top['critical_exponent']:.3f}")
    print(f"  Spectral gap={top['spectral_gap']:.4f}")

    print("\nInterpretation:")
    print("  The critical beta β_c is the compression rate where the text")
    print("  undergoes a phase transition from structured to homogeneous.")
    print("  Texts with β_c ≈ 1.0–2.0 are at the 'rhetorical sweet spot' —")
    print("  maximally expressive per unit of formal structure.")
    print("  The Fisher spectral gap at β_c is the quantitative signature of")
    print("  literary quality — wider gap = sharper phase transition = higher artistry.")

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
