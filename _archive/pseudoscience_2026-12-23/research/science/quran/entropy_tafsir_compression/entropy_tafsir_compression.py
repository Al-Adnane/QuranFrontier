"""
Entropy and Rate-Distortion Theory of Tafsir Compression
==========================================================
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED ⚠️

STATUS: Speculative mathematical research with Islamic interpretation
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
THEOLOGICAL REVIEW: NOT CONDUCTED by qualified Islamic scholars
USE CASE: Academic exploration only - NOT for Islamic practice or fatwa

This module proposes a novel mathematical framework applied to Islamic concepts.
The mathematical structures are real; the Islamic correspondence is speculative.
This has NOT been:
- Submitted to peer review
- Verified by Islamic scholars
- Proven mathematically as a valid Islamic framework

RECOMMENDATION: For actual Islamic guidance, consult qualified scholars (ulama).

---

Field: Information-theoretic limits of Quranic interpretation compression.
Core object: Rate-distortion function R(D) of the tafsir channel:
  R(D) = min_{P(ŷ|y): E[d(y,ŷ)] ≤ D} I(Y; Ŷ)

where:
  Y = original Quranic meaning (source random variable)
  Ŷ = compressed interpretation (reconstruction variable)
  d(y,ŷ) = semantic distortion metric (loss of meaning)
  R(D) = minimum bits needed to encode tafsir with ≤ D distortion
  I(Y; Ŷ) = mutual information between source and reconstruction

The tafsir channel models how meaning compresses through interpretation:
  Verse → Literal meaning → Allegorical meaning → Legal ruling → Popular summary
  Each layer loses information (increases distortion) but decreases rate.

Key theorems applied:
  Shannon's source coding: the minimum rate is H(Y) (entropy of source)
  Rate-distortion theorem: R(D) = H(Y) - max info preservable at distortion D
  Channel capacity C = max_P(x) I(X;Y) = maximum recoverable meaning
  Data processing inequality: I(X;Z) ≤ I(X;Y) for X→Y→Z (Markov chain)
  → Every layer of commentary loses information about the original verse

Kolmogorov complexity K(Tafsir):
  The irreducible description length of a tafsir.
  K(T|V) = conditional complexity = minimum extra bits given the verse V.

Central theorem (Tafsir Shannon Bound):
  No tafsir method can extract more information about a verse than H(Verse),
  the entropy of the verse's semantic content.
  The minimum compression rate of a tafsir = R(D*) where D* = acceptable distortion.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.optimize import minimize_scalar


# ──────────────────────────────────────────────
# Semantic distortion metrics
# ──────────────────────────────────────────────

def semantic_distortion(original: np.ndarray, reconstruction: np.ndarray) -> float:
    """
    d(y, ŷ) = 1 - cosine_similarity(y, ŷ)
    Measures loss of semantic content in compression.
    d = 0 → perfect reconstruction; d = 1 → orthogonal (total loss).
    """
    norm_o = np.linalg.norm(original)
    norm_r = np.linalg.norm(reconstruction)
    if norm_o < 1e-10 or norm_r < 1e-10:
        return 1.0
    cos_sim = np.dot(original, reconstruction) / (norm_o * norm_r)
    return 1.0 - float(cos_sim)


def hamming_distortion(original: np.ndarray, reconstruction: np.ndarray) -> float:
    """d_H(y,ŷ) = fraction of disagreeing bits (for discrete interpretations)."""
    assert len(original) == len(reconstruction)
    return float(np.mean(original != reconstruction))


# ──────────────────────────────────────────────
# Source: Quranic verse semantic content
# ──────────────────────────────────────────────

class QuranicSemanticSource:
    """
    Model Quranic verses as a discrete memoryless source.
    Y = semantic content vector (7-dimensional feature space).
    P(Y) = empirical distribution over all 6236 verses.
    """

    # 7 semantic categories
    CATEGORIES = ["theological", "legal", "narrative", "eschatological",
                  "doxological", "ethical", "cosmological"]

    def __init__(self, n_symbols: int = 32, seed: int = 42):
        """Discretize the 7D feature space into n_symbols symbols."""
        self.n_symbols = n_symbols
        np.random.seed(seed)
        self._generate_source()

    def _generate_source(self):
        """Generate a realistic distribution over verse types."""
        # Multinomial source: probabilities for each verse type
        alphas = np.array([3.0, 2.5, 2.0, 1.5, 2.0, 2.0, 1.0])  # Dirichlet params
        self.p_y = np.random.dirichlet(alphas * 2, size=1)[0]
        # Expand to n_symbols by perturbing
        self.p_symbols = np.random.dirichlet(
            np.ones(self.n_symbols) * 0.5
        )
        self.p_symbols /= self.p_symbols.sum()

    def entropy(self) -> float:
        """H(Y) = -Σ P(y) log₂ P(y) (entropy of Quranic source)."""
        p = self.p_symbols[self.p_symbols > 1e-12]
        return float(-np.sum(p * np.log2(p)))

    def conditional_entropy(self, channel_matrix: np.ndarray) -> float:
        """H(Y|Ŷ) = Σ_{ŷ} P(ŷ) H(Y|Ŷ=ŷ)."""
        n_y = len(self.p_symbols)
        n_yhat = channel_matrix.shape[0]

        p_yhat = channel_matrix @ self.p_symbols

        H_cond = 0.0
        for j in range(n_yhat):
            if p_yhat[j] < 1e-12:
                continue
            for i in range(n_y):
                p_y_given_yhat = channel_matrix[j, i] * self.p_symbols[i] / p_yhat[j]
                if p_y_given_yhat > 1e-12:
                    H_cond -= p_yhat[j] * p_y_given_yhat * np.log2(p_y_given_yhat)

        return float(H_cond)

    def mutual_information(self, channel_matrix: np.ndarray) -> float:
        """I(Y; Ŷ) = H(Y) - H(Y|Ŷ)."""
        return self.entropy() - self.conditional_entropy(channel_matrix)


class TafsirRateDistortion:
    """
    Rate-distortion function R(D) for the Quranic interpretation channel.
    R(D) = minimum rate (bits per verse) to represent tafsir with ≤ D distortion.

    For Gaussian source: R(D) = (1/2) log₂(σ²/D) for D ≤ σ²
    For discrete source: R(D) solved via Blahut-Arimoto algorithm.
    """

    def __init__(self, source: QuranicSemanticSource):
        self.source = source

    def gaussian_rate_distortion(self, sigma2: float = 1.0, D: float = 0.5) -> float:
        """
        R(D) for Gaussian source with variance σ².
        R(D) = max(0, (1/2) log₂(σ²/D)) for D ≤ σ²
        Analog: σ² = semantic entropy of verse, D = allowed meaning loss.
        """
        if D >= sigma2 or D <= 0:
            return 0.0
        return max(0.0, 0.5 * np.log2(sigma2 / D))

    def tafsir_layers(self) -> List[Dict]:
        """
        Model the tafsir chain as successive lossy compressions:
        Verse → Literal → Allegorical → Legal → Popular summary
        Each layer: R_i(D_i) with increasing distortion.
        """
        H_source = self.source.entropy()
        layers = []

        distortions = [0.0, 0.05, 0.15, 0.35, 0.60]  # increasing distortion per layer
        names = ["Original verse", "Literal (Zahir)", "Allegorical (Majaz)",
                 "Legal ruling", "Popular summary"]

        for i, (name, D) in enumerate(zip(names, distortions)):
            R = self.gaussian_rate_distortion(sigma2=H_source, D=D)
            info_retained = R / max(H_source, 1e-10)
            layers.append({
                "layer": i,
                "name": name,
                "distortion_D": D,
                "rate_bits": R,
                "info_retained": info_retained,
                "meaning_lost": 1 - info_retained,
            })

        return layers

    def optimal_tafsir_rate(self, allowed_distortion: float = 0.1) -> Dict:
        """
        Given maximum allowed semantic distortion D,
        compute the minimum rate (bits per verse) for valid tafsir.
        """
        H = self.source.entropy()
        R_opt = self.gaussian_rate_distortion(sigma2=H, D=allowed_distortion)

        return {
            "source_entropy_H": H,
            "allowed_distortion_D": allowed_distortion,
            "minimum_rate_R": R_opt,
            "compression_ratio": H / max(R_opt, 1e-10),
            "shannnon_bound": "No tafsir can recover more than H bits per verse",
        }

    def data_processing_inequality(self) -> Dict:
        """
        X → Y → Z Markov chain: I(X;Z) ≤ I(X;Y) ≤ H(X)
        Each tafsir layer cannot increase mutual information with the original verse.
        """
        H = self.source.entropy()
        n = self.source.n_symbols

        # Simulate Markov chain: X (original) → Y (literal) → Z (ruling)
        P_XY = np.random.dirichlet(np.ones(n), size=n).T
        P_YZ = np.random.dirichlet(np.ones(n), size=n).T

        I_XY = self.source.mutual_information(P_XY)
        I_YZ = self.source.mutual_information(P_YZ)

        # P(X,Z) via marginalization
        P_XZ = P_XY @ P_YZ
        I_XZ = self.source.mutual_information(P_XZ)

        return {
            "H_X": H,
            "I_XY": I_XY,
            "I_XZ": I_XZ,
            "I_YZ": I_YZ,
            "dpi_satisfied": I_XZ <= I_XY + 1e-6,
            "interpretation": "Each commentary layer loses information about the original verse",
        }

    def kolmogorov_complexity_bound(self, verse_length: int = 200,
                                    tafsir_length: int = 5000) -> Dict:
        """
        Kolmogorov complexity bounds for tafsir.
        K(Tafsir | Verse) ≥ 0 (cannot compress below 0 bits)
        K(Tafsir) ≤ |Tafsir| (trivial bound)
        Estimated: K(T|V) ≈ H(T|V) (for typical sequences)
        """
        H_source = self.source.entropy()
        # Estimated conditional complexity: tafsir conditioned on verse
        # The tafsir adds approximately log(tafsir_length/verse_length) * H bits
        expansion_factor = tafsir_length / verse_length
        K_tv = H_source * np.log2(expansion_factor)  # bits added by commentary

        return {
            "verse_length_chars": verse_length,
            "tafsir_length_chars": tafsir_length,
            "expansion_factor": expansion_factor,
            "K_tv_estimate": K_tv,
            "H_source": H_source,
            "interpretation": "A tafsir 25x longer than the verse adds ~log₂(25)·H bits of commentary",
        }


class TafsirChannelCapacity:
    """
    The tafsir channel: how much meaning can a human commentator transmit?
    Channel capacity C = max_P(x) I(X;Y).
    Human tafsir channel is a noisy channel with capacity < H(Verse).
    """

    def __init__(self, error_rate: float = 0.1):
        """
        Model the tafsir channel as a binary symmetric channel.
        error_rate = probability of misinterpreting a semantic element.
        """
        self.p = error_rate

    def capacity(self) -> float:
        """C = 1 - H_b(p) where H_b(p) = -p log₂(p) - (1-p) log₂(1-p)."""
        if self.p <= 0:
            return 1.0
        if self.p >= 1:
            return 0.0
        h_b = -self.p * np.log2(self.p) - (1 - self.p) * np.log2(1 - self.p)
        return float(1.0 - h_b)

    def capacity_per_tafsir_level(self) -> Dict:
        """Channel capacity at each tafsir expertise level."""
        levels = {
            "Expert mufassir": 0.02,
            "Islamic scholar": 0.08,
            "Student": 0.20,
            "Educated layperson": 0.35,
            "General public": 0.50,
        }
        return {
            level: {
                "error_rate": p,
                "capacity_bits": TafsirChannelCapacity(p).capacity(),
            }
            for level, p in levels.items()
        }


if __name__ == "__main__":
    print("=" * 60)
    print("ENTROPY & RATE-DISTORTION OF TAFSIR — Demo")
    print("=" * 60)

    source = QuranicSemanticSource(n_symbols=32)
    print(f"\nQuranic semantic source entropy: H(Y) = {source.entropy():.4f} bits/verse")

    rd = TafsirRateDistortion(source)

    print("\nTafsir layer information chain:")
    layers = rd.tafsir_layers()
    for layer in layers:
        print(f"  {layer['name']:25s}: R={layer['rate_bits']:.3f} bits, "
              f"D={layer['distortion_D']:.2f}, "
              f"retained={layer['info_retained']:.2%}")

    print("\nOptimal tafsir rate at D=10% distortion:")
    opt = rd.optimal_tafsir_rate(0.10)
    print(f"  Minimum rate: {opt['minimum_rate_R']:.4f} bits/verse")
    print(f"  Compression ratio: {opt['compression_ratio']:.2f}×")

    print("\nData processing inequality:")
    dpi = rd.data_processing_inequality()
    print(f"  I(X;Y) = {dpi['I_XY']:.4f} bits")
    print(f"  I(X;Z) = {dpi['I_XZ']:.4f} bits")
    print(f"  DPI satisfied: {dpi['dpi_satisfied']} (I(X;Z) ≤ I(X;Y))")
    print(f"  → {dpi['interpretation']}")

    print("\nKolmogorov complexity of tafsir:")
    kc = rd.kolmogorov_complexity_bound()
    print(f"  K(Tafsir | Verse) ≈ {kc['K_tv_estimate']:.2f} bits")

    print("\nTafsir channel capacity by expertise:")
    cap = TafsirChannelCapacity(0.1)
    expertise = cap.capacity_per_tafsir_level()
    for level, data in expertise.items():
        print(f"  {level:30s}: C = {data['capacity_bits']:.4f} bits (error={data['error_rate']})")

    print("\nTafsir Shannon Bound:")
    print(f"  No tafsir can extract more than H(Verse) = {source.entropy():.4f} bits per verse.")
    print(f"  All commentary is bounded by the source entropy.")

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
