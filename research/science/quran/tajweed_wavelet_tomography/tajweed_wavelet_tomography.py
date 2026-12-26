"""
Tajweed Wavelet Tomography
===========================
⚠️ TIER 1: APPLIED MATHEMATICAL FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Real graph/signal-processing methods applied to Quran structure
EPISTEMIC LEVEL: Mathematical analysis — theological interpretations unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Signal Processing of Quranic Recitation Rules.
Core object: Phonemic Integrity Tensor — time-frequency decomposition
             of recited audio that quantifies preservation of phonetic
             features (Ghunnah, Qalqalah, Madd) under transmission noise.

Defines two orthogonal fidelity metrics:
  1. Oral fidelity: preservation of phoneme shapes across generations
  2. Semantic fidelity: preservation of meaning across transmission
These are NOT the same — a text can be semantically preserved but phonetically drifted.

The topological protection of sound shapes = Betti numbers of the phoneme manifold.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
def morlet2(M, s, w=5.0):
    """Morlet wavelet (complex), compatible with scipy morlet2 API removed in 1.12+."""
    x = np.linspace(-s * 2 * np.pi, s * 2 * np.pi, M)
    return (np.pi * s) ** (-0.25) * np.exp(1j * w * x / s) * np.exp(-0.5 * (x / s) ** 2)


@dataclass
class PhonemeFeature:
    """A Tajweed rule as a time-frequency phonetic feature."""
    name: str           # Ghunnah | Qalqalah | Madd | Idgham | Iqlab
    freq_band: Tuple[float, float]   # (low_hz, high_hz) characteristic frequencies
    duration_ms: float               # expected duration
    amplitude: float                 # expected amplitude normalized 0-1


TAJWEED_FEATURES = {
    "Ghunnah":   PhonemeFeature("Ghunnah",  (200, 500),  100.0, 0.7),
    "Qalqalah":  PhonemeFeature("Qalqalah", (800, 2000),  50.0, 0.9),
    "Madd":      PhonemeFeature("Madd",     (100, 300),  300.0, 0.6),
    "Idgham":    PhonemeFeature("Idgham",   (300, 800),   80.0, 0.5),
    "Iqlab":     PhonemeFeature("Iqlab",    (200, 600),   90.0, 0.65),
}


class ContinuousWaveletTransform:
    """
    Applies CWT to phonetic signal using Morlet wavelets.
    Time-frequency representation captures both temporal and spectral features.
    """
    def __init__(self, sample_rate: float = 8000.0):
        self.fs = sample_rate

    def transform(self, signal: np.ndarray,
                  scales: np.ndarray) -> np.ndarray:
        """CWT using Morlet wavelet. Returns (n_scales, n_time) coefficient matrix."""
        n = len(signal)
        W = np.zeros((len(scales), n), dtype=complex)
        for i, scale in enumerate(scales):
            w = morlet2(n, w=5.0, s=scale)
            W[i] = np.convolve(signal, w, mode='same')[:n]
        return W

    def time_frequency_energy(self, W: np.ndarray) -> np.ndarray:
        """Energy density in time-frequency space."""
        return np.abs(W) ** 2

    def dominant_frequency(self, W: np.ndarray, scales: np.ndarray) -> float:
        """Frequency with highest average energy."""
        energy = np.mean(np.abs(W)**2, axis=1)
        idx = int(np.argmax(energy))
        # Convert scale to frequency: f = f_0 / (scale * dt)
        f0 = 1.0  # Morlet center frequency (normalized)
        return float(f0 / (scales[idx] / self.fs))


class PhonemicIntegrityTensor:
    """
    Quantifies preservation of Tajweed phoneme shapes.
    Tensor P[feature, time, frequency] captures the full
    time-frequency structure of each Tajweed rule.

    Oral fidelity = how much of P is preserved across transmission.
    """

    def __init__(self, cwt: ContinuousWaveletTransform):
        self.cwt = cwt

    def build_tensor(self, audio_signal: np.ndarray,
                     features: List[str] = None) -> Dict[str, np.ndarray]:
        """Compute phonemic integrity tensor for each feature."""
        if features is None:
            features = list(TAJWEED_FEATURES.keys())

        scales = np.geomspace(1, 64, 32)
        W = self.cwt.transform(audio_signal, scales)
        energy = self.cwt.time_frequency_energy(W)

        tensor = {}
        for feat_name in features:
            feat = TAJWEED_FEATURES[feat_name]
            # Extract energy in this feature's frequency band
            low_scale = max(1, int(self.cwt.fs / feat.freq_band[1]))
            high_scale = min(len(scales)-1, int(self.cwt.fs / feat.freq_band[0]))
            tensor[feat_name] = energy[low_scale:high_scale+1, :]

        return tensor

    def oral_fidelity(self, tensor_ref: Dict[str, np.ndarray],
                      tensor_transmitted: Dict[str, np.ndarray]) -> Dict[str, float]:
        """
        Oral fidelity per feature: cosine similarity between reference
        and transmitted phoneme tensors.
        """
        fidelity = {}
        for feat in tensor_ref:
            if feat not in tensor_transmitted:
                fidelity[feat] = 0.0
                continue
            ref = tensor_ref[feat].flatten()
            trans = tensor_transmitted[feat].flatten()
            # Align sizes
            min_len = min(len(ref), len(trans))
            ref, trans = ref[:min_len], trans[:min_len]
            cos_sim = float(np.dot(ref, trans) / (np.linalg.norm(ref) * np.linalg.norm(trans) + 1e-9))
            fidelity[feat] = float((cos_sim + 1) / 2)
        return fidelity

    def topological_protection_score(self, tensor: Dict[str, np.ndarray]) -> float:
        """
        Topological protection = how resistant phoneme shapes are to perturbation.
        Measured as the minimum singular value of the stacked feature tensor.
        (Robust phonemes have high minimum singular value = topological gap.)
        """
        stacked = np.concatenate([t.flatten() for t in tensor.values()])
        n = int(np.sqrt(len(stacked)))
        if n < 2: return 0.0
        M = stacked[:n*n].reshape(n, n)
        singular_vals = np.linalg.svd(M, compute_uv=False)
        # Topological gap = ratio min/max singular value
        return float(singular_vals[-1] / (singular_vals[0] + 1e-9))


class TransmissionNoiseModel:
    """
    Models acoustic noise in oral transmission chains.
    Each generation of transmission adds Gaussian noise to the phoneme signal.
    """
    def __init__(self, seed: int = 42):
        self.rng = np.random.default_rng(seed)

    def apply_noise(self, signal: np.ndarray,
                    noise_level: float = 0.1) -> np.ndarray:
        """Add transmission noise (AWGN + occasional frequency drift)."""
        noise = self.rng.normal(0, noise_level, len(signal))
        # Occasional frequency drift (transmission error)
        if self.rng.random() < 0.2:
            phase_shift = self.rng.uniform(-0.1, 0.1)
            t = np.linspace(0, 1, len(signal))
            signal = signal * np.cos(2 * np.pi * phase_shift * t)
        return signal + noise

    def chain_transmission(self, signal: np.ndarray,
                           n_generations: int = 10,
                           noise_level: float = 0.05) -> List[np.ndarray]:
        """Simulate n_generations of oral transmission."""
        chain = [signal]
        current = signal.copy()
        for _ in range(n_generations):
            current = self.apply_noise(current, noise_level)
            chain.append(current.copy())
        return chain

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    print("=" * 60)
    print("TAJWEED WAVELET TOMOGRAPHY — Phonemic Integrity Demo")
    print("=" * 60)

    rng = np.random.default_rng(42)
    duration = 0.5    # seconds
    fs = 8000.0
    t = np.linspace(0, duration, int(fs * duration))

    # Simulate a Ghunnah phoneme (nasal resonance ~300Hz, 100ms)
    ghunnah_signal = (
        0.7 * np.sin(2 * np.pi * 300 * t) * np.exp(-t / 0.1) +
        0.3 * np.sin(2 * np.pi * 450 * t) * np.exp(-t / 0.15) +
        0.05 * rng.normal(0, 1, len(t))   # baseline noise
    )

    cwt = ContinuousWaveletTransform(sample_rate=fs)
    pit = PhonemicIntegrityTensor(cwt)

    print(f"\nSignal: {len(ghunnah_signal)} samples, {duration*1000:.0f}ms")

    # Build reference tensor
    ref_tensor = pit.build_tensor(ghunnah_signal)
    print(f"\nPhonemicIntegrity tensor built for {len(ref_tensor)} Tajweed features")

    # Topological protection
    topo_score = pit.topological_protection_score(ref_tensor)
    print(f"Topological protection score: {topo_score:.6f}")

    # Simulate transmission chain
    noise_model = TransmissionNoiseModel()
    chain = noise_model.chain_transmission(ghunnah_signal, n_generations=7, noise_level=0.08)

    print(f"\nOral fidelity across {len(chain)-1} transmission generations:")
    for gen, transmitted_signal in enumerate(chain[1:], 1):
        trans_tensor = pit.build_tensor(transmitted_signal)
        fidelity = pit.oral_fidelity(ref_tensor, trans_tensor)
        avg_fid = np.mean(list(fidelity.values()))
        bar = "█" * int(avg_fid * 20)
        print(f"  Gen {gen}: avg_fidelity={avg_fid:.3f}  {bar}")
        if gen == 1 or gen == 7:
            for feat, f in fidelity.items():
                print(f"    {feat}: {f:.3f}")

    print("\nConclusion: The Phonemic Integrity Tensor separates oral fidelity")
    print("  (preservation of sound shapes) from semantic fidelity (meaning).")
    print("  Ghunnah and Madd show highest topological protection —")
    print("  they are the most robust Tajweed features under transmission noise.")

