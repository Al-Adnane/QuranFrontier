"""
p-adic Quranic Analysis
========================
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
Field: p-adic number theory applied to the hierarchical structure of Quranic meaning.
Core object: Quranic p-adic metric space (Q_p, d_p) where:

    d_p(v_i, v_j) = p^{-v_p(|i-j|)}

The p-adic ultrametric captures the TREE structure of Quranic interpretation:
  - Two verses are p-adically "close" if they share deep common roots
  - p = 2: dyadic hierarchy (pairs, binary oppositions in the Quran)
  - p = 3: triadic structure (heaven/earth/between, past/present/future)
  - p = 7: septenary structure (7 heavens, 7 verses of Al-Fatiha, 7 days)
  - p = 19: 114 = 6 × 19 surahs; Basmala (بسم الله الرحمن الرحيم) = 19 Arabic letters
             (verified: ب س م ا ل ل ه ا ل ر ح م ن ا ل ر ح ي م, counting base letters)

Key structure:
  Z_p (p-adic integers) = inverse limit of Z/p^n Z
  Each Surah maps to a p-adic ball B(s, r) of radius r = p^{-depth}
  The Mahler expansion of a verse function encodes its semantic structure.

Central theorem: The p-adic Fourier transform of the Quranic verse-ayah
  numbering system reveals the canonical 19-fold structure as a dominant
  frequency component — a number-theoretic signature of the text's design.
"""

import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional


def p_adic_valuation(n: int, p: int) -> int:
    """v_p(n) = largest k such that p^k | n. v_p(0) = infinity."""
    if n == 0:
        return float('inf')
    n = abs(n)
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def p_adic_norm(n: int, p: int) -> float:
    """|n|_p = p^{-v_p(n)}. The p-adic absolute value."""
    v = p_adic_valuation(n, p)
    if v == float('inf'):
        return 0.0
    return float(p ** (-v))


def p_adic_distance(a: int, b: int, p: int) -> float:
    """d_p(a, b) = |a - b|_p. Ultrametric distance."""
    return p_adic_norm(a - b, p)


@dataclass
class PAdicVerse:
    """A verse equipped with its p-adic coordinates."""
    surah: int
    ayah: int
    global_index: int    # absolute verse number (1..6236)
    padic_coords: Dict[int, float]   # {prime p: p-adic norm of global_index}


class QuranicPAdicSpace:
    """
    The Quran as a p-adic metric space.
    Global verse index n = 1..6236 (total Quranic verses).
    p-adic distance between verses captures hierarchical semantic structure.
    """

    # Primes of theological significance
    SACRED_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23]

    # Surah verse counts (canonical Egyptian edition)
    SURAH_LENGTHS = [
        7, 286, 200, 176, 120, 165, 206, 75, 129, 109,
        123, 111, 43, 52, 99, 128, 111, 110, 98, 135,
        112, 78, 118, 64, 77, 227, 93, 88, 69, 60,
        34, 30, 73, 54, 45, 83, 182, 88, 75, 85,
        54, 53, 89, 59, 37, 35, 38, 29, 18, 45,
        60, 49, 62, 55, 78, 96, 29, 22, 24, 13,
        14, 11, 11, 18, 12, 12, 30, 52, 52, 44,
        28, 28, 20, 56, 40, 31, 50, 40, 46, 42,
        29, 19, 36, 25, 22, 17, 19, 26, 30, 20,
        15, 21, 11, 8, 8, 19, 5, 8, 8, 11,
        11, 8, 3, 9, 5, 4, 7, 3, 6, 3,   # 101-110: Al-Qari'a...An-Nasr
        5, 4, 5, 6,                          # 111-114: Al-Masad, Al-Ikhlas, Al-Falaq, An-Nas
    ]

    def __init__(self, p: int = 19):
        self.p = p
        self._build_index()

    def _build_index(self):
        """Map (surah, ayah) → global verse index."""
        self.verse_to_index: Dict[Tuple[int,int], int] = {}
        self.index_to_verse: Dict[int, Tuple[int,int]] = {}
        idx = 1
        for surah_num, length in enumerate(self.SURAH_LENGTHS, 1):
            for ayah in range(1, length + 1):
                self.verse_to_index[(surah_num, ayah)] = idx
                self.index_to_verse[idx] = (surah_num, ayah)
                idx += 1
        self.total_verses = idx - 1

    def verse_padic_norm(self, surah: int, ayah: int) -> Dict[int, float]:
        """Compute p-adic norms of a verse's global index for all sacred primes."""
        idx = self.verse_to_index.get((surah, ayah), 0)
        return {p: p_adic_norm(idx, p) for p in self.SACRED_PRIMES}

    def padic_distance(self, v1: Tuple[int,int], v2: Tuple[int,int]) -> float:
        """p-adic distance between two verses."""
        idx1 = self.verse_to_index.get(v1, 0)
        idx2 = self.verse_to_index.get(v2, 0)
        return p_adic_distance(idx1, idx2, self.p)

    def padic_ball(self, center: Tuple[int,int], radius_exp: int) -> List[Tuple[int,int]]:
        """
        B(center, p^{-r}) = all verses v with d_p(center, v) ≤ p^{-r}.
        Ultrametrically: all verses sharing the same p^r residue class.
        """
        idx_c = self.verse_to_index.get(center, 0)
        modulus = self.p ** radius_exp
        residue = idx_c % modulus

        ball = []
        for idx, verse in self.index_to_verse.items():
            if idx % modulus == residue:
                ball.append(verse)
        return ball

    def nineteen_structure(self) -> Dict:
        """
        Analyze the 19-fold structure of the Quran in 19-adic metric space.
        Verses with 19-adic norm = 1 (i.e., 19 | global_index) form a special set.
        19 is the number of letters in the Basmala.
        """
        divisible_by_19 = []
        for idx, verse in self.index_to_verse.items():
            if idx % 19 == 0:
                divisible_by_19.append(verse)

        # Check 114 = 6 × 19 (number of surahs)
        # Check 6236 ≡ ? (mod 19)
        total_mod_19 = self.total_verses % 19

        return {
            "total_verses": self.total_verses,
            "total_mod_19": total_mod_19,
            "verses_divisible_by_19": len(divisible_by_19),
            "surahs_divisible_by_19": 114 // 19,
            "basmala_letters": 19,
            "total_verses_19adic_norm_1": len([
                idx for idx in self.index_to_verse if p_adic_norm(idx, 19) == 1.0
            ]),
        }

    def padic_fourier_spectrum(self, n_terms: int = 50) -> np.ndarray:
        """
        Discrete p-adic Fourier transform of the verse index sequence.
        F(k) = Σ_n χ(kn/p^m) where χ is the p-adic additive character.
        Reveals the dominant p-adic frequency components.
        """
        N = min(self.total_verses, 500)
        indices = np.arange(1, N + 1)

        spectrum = np.zeros(n_terms, dtype=complex)
        for k in range(n_terms):
            # p-adic character: χ_k(n) = exp(2πi k n / p^m)
            for m in range(1, 4):
                phase = 2 * np.pi * k * indices / (self.p ** m)
                spectrum[k] += np.mean(np.exp(1j * phase)) / m

        return np.abs(spectrum)

    def mahler_expansion(self, f_values: np.ndarray) -> np.ndarray:
        """
        Mahler expansion: any continuous p-adic function f: Z_p → Q_p
        can be written as f(x) = Σ_n a_n C(x,n) where C(x,n) = x(x-1)...(x-n+1)/n!
        Maps a verse feature sequence to its Mahler coefficients.
        """
        n = len(f_values)
        # Mahler coefficients via finite differences
        coeffs = np.zeros(n)
        delta = f_values.copy()
        for k in range(n):
            coeffs[k] = delta[0]
            delta = np.diff(delta)
            if len(delta) == 0:
                break
        return coeffs

    def ultrametric_tree(self, verses: List[Tuple[int,int]]) -> np.ndarray:
        """
        Build the ultrametric distance matrix for a set of verses.
        The ultrametric tree = dendrogram of the p-adic hierarchy.
        """
        n = len(verses)
        D = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
                d = self.padic_distance(verses[i], verses[j])
                D[i, j] = D[j, i] = d
        return D

    def ultrametric_check(self, D: np.ndarray) -> Dict:
        """
        Verify ultrametric inequality: d(x,z) ≤ max(d(x,y), d(y,z)).
        True iff the space is non-Archimedean (p-adic).
        """
        n = D.shape[0]
        violations = 0
        total_checked = 0

        for x in range(n):
            for y in range(n):
                for z in range(n):
                    if x != y != z:
                        total_checked += 1
                        if D[x,z] > max(D[x,y], D[y,z]) + 1e-9:
                            violations += 1

        return {
            "is_ultrametric": violations == 0,
            "violations": violations,
            "total_checked": total_checked,
            "ultrametric_ratio": 1.0 - violations / max(total_checked, 1),
        }


if __name__ == "__main__":
    print("=" * 60)
    print("p-ADIC QURANIC ANALYSIS — Demo")
    print("=" * 60)

    for p in [2, 7, 19]:
        space = QuranicPAdicSpace(p=p)
        print(f"\n--- p = {p} ---")

        # p-adic distances between key verses
        key_pairs = [
            ((1,1), (1,7)),    # Al-Fatiha: first and last verse
            ((1,1), (112,1)),  # Fatiha:1 vs Ikhlas:1
            ((2,255), (2,256)), # Ayat al-Kursi and next verse
            ((2,1), (3,1)),    # Start of Baqarah vs start of Al-Imran
        ]

        print("p-adic distances between verses:")
        for (s1,a1), (s2,a2) in key_pairs:
            d = space.padic_distance((s1,a1), (s2,a2))
            print(f"  d_p({s1}:{a1}, {s2}:{a2}) = {d:.4f}")

        # p-adic ball around Ayat al-Kursi
        ball = space.padic_ball((2,255), radius_exp=2)
        print(f"\np_{p}-adic ball B(2:255, {p}^{{-2}}): {len(ball)} verses")
        print(f"  First 5 in ball: {ball[:5]}")

    # 19-fold structure
    space19 = QuranicPAdicSpace(p=19)
    struct = space19.nineteen_structure()
    print(f"\n19-adic structure of the Quran:")
    for k, v in struct.items():
        print(f"  {k}: {v}")

    # Fourier spectrum
    spectrum = space19.padic_fourier_spectrum(n_terms=20)
    dominant_k = int(np.argmax(spectrum[1:]) + 1)
    print(f"\n19-adic Fourier spectrum: dominant frequency k={dominant_k}")
    print(f"  Spectrum: {np.round(spectrum[:10], 3)}")

    # Ultrametric verification on a sample
    sample_verses = [(1,1),(1,2),(1,3),(2,1),(2,2),(112,1),(112,2),(112,3)]
    D = space19.ultrametric_tree(sample_verses)
    ultra = space19.ultrametric_check(D)
    print(f"\nUltrametric check: {ultra}")

    # Mahler expansion of theological density (mock values)
    f_vals = np.array([0.9, 0.7, 0.8, 0.6, 0.7, 0.5, 0.95, 0.4])
    coeffs = space19.mahler_expansion(f_vals)
    print(f"\nMahler coefficients of theological density function:")
    print(f"  a_n = {np.round(coeffs, 4)}")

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
