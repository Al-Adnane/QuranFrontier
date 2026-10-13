"""
Crystallographic Hadith
========================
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

Field: X-ray crystallography methods applied to hadith sanad (chain) structure.
Core object: Diffraction pattern I(k) of the narrator chain —
             each narrator = atomic scatterer with reliability = form factor f_j(k).

Analogy:
  Crystal lattice      ←→  Narrator chain (isnad)
  Atomic form factor   ←→  Narrator reliability score (thiqah, sadduq, daif, matruk)
  Bragg diffraction    ←→  Coherent hadith transmission (mutawatir)
  Amorphous scattering ←→  Incoherent/weak transmission (ahad, shadhdh)
  Miller indices (hkl) ←→  Transmission generation (h), school (k), region (l)

Central equation:
  I(k) = |F(k)|² where F(k) = Σ_j f_j(k) exp(i k·r_j)
  F(k) = Structure factor of the isnad
  I(k) → sharp peaks at reciprocal lattice points for authentic isnads (sahih)
  I(k) → diffuse background for weak chains (daif)
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


# Narrator reliability grades → form factor magnitude
NARRATOR_GRADES: Dict[str, float] = {
    "thiqah":       1.00,   # fully reliable
    "thiqah_thiqah":1.00,   # doubly confirmed reliable
    "sadduq":       0.85,   # truthful
    "sadduq_wahm":  0.70,   # truthful but makes errors
    "maqbul":       0.60,   # acceptable
    "majhul_hal":   0.50,   # unknown status
    "layyyin":      0.40,   # weak
    "daif":         0.30,   # weak
    "daif_jiddan":  0.15,   # very weak
    "munkar":       0.05,   # rejected
    "matruk":       0.02,   # abandoned
    "kadhdhab":     0.00,   # liar
}

# Transmission schools → crystal axis direction
SCHOOL_VECTORS: Dict[str, np.ndarray] = {
    "Hijaz":      np.array([1, 0, 0], dtype=float),
    "Iraq":       np.array([0, 1, 0], dtype=float),
    "Sham":       np.array([0.7, 0.7, 0], dtype=float) / np.sqrt(2),
    "Egypt":      np.array([0.5, 0.5, 0.7], dtype=float),
    "Khurasan":   np.array([0.3, 0.6, 0.7], dtype=float),
}


@dataclass
class Narrator:
    """Atomic scatterer in the crystallographic model."""
    id: str
    name: str
    grade: str              # reliability grade
    generation: int         # tabaqah (0=Sahabi, 1=Tabi'i, ...)
    school: str             # transmission school
    position: np.ndarray    # 3D position in isnad space [generation, school_x, school_y]

    @property
    def form_factor(self) -> float:
        """f_j = narrator reliability amplitude."""
        return NARRATOR_GRADES.get(self.grade, 0.5)


@dataclass
class Isnad:
    """A complete narrator chain for one hadith."""
    hadith_id: str
    text_preview: str
    narrators: List[Narrator]  # ordered from Companion → collector


class IsnadCrystallography:
    """
    Models isnad as a 1D crystal lattice and computes its diffraction pattern.
    The sharpness of Bragg peaks quantifies authenticity.
    """

    def __init__(self, isnad: Isnad):
        self.isnad = isnad
        self.narrators = isnad.narrators

    def structure_factor(self, k: float) -> complex:
        """
        F(k) = Σ_j f_j exp(i k z_j)
        z_j = narrator position along the generation axis.
        k = wave vector (momentum transfer in reciprocal space).
        """
        F = 0.0 + 0j
        for narrator in self.narrators:
            z = float(narrator.position[0])  # generation coordinate
            f = narrator.form_factor
            F += f * np.exp(1j * k * z)
        return F

    def diffraction_intensity(self, k_values: np.ndarray) -> np.ndarray:
        """I(k) = |F(k)|² — the diffraction pattern."""
        return np.array([abs(self.structure_factor(k))**2 for k in k_values])

    def bragg_peaks(self, k_range: Tuple[float, float] = (0, 20),
                    n_points: int = 500) -> Dict:
        """
        Find Bragg peaks in the diffraction pattern.
        Sharp peaks → coherent (authentic) transmission.
        Broad diffuse → incoherent (weak) transmission.
        """
        k_values = np.linspace(*k_range, n_points)
        I = self.diffraction_intensity(k_values)

        # Peak finding via local maxima
        from scipy.signal import find_peaks
        peaks, properties = find_peaks(I, height=0.1 * I.max(), prominence=0.05 * I.max())

        peak_data = []
        for p in peaks:
            peak_data.append({
                "k": float(k_values[p]),
                "intensity": float(I[p]),
                "width": float(1.0 / (k_values[p] + 0.1)),  # Scherrer formula analog
            })

        # Crystallinity index: ratio of Bragg peak area to total area
        total_area = float(np.trapezoid(I, k_values))
        peak_area = sum(p["intensity"] * p["width"] for p in peak_data)
        crystallinity = min(1.0, peak_area / (total_area + 1e-9))

        return {
            "n_peaks": len(peaks),
            "max_intensity": float(I.max()),
            "crystallinity_index": crystallinity,
            "peaks": peak_data[:5],  # top 5 peaks
            "bragg_condition": crystallinity > 0.5,
        }

    def debye_waller_factor(self) -> float:
        """
        B = ⟨u²⟩ = mean square displacement (narrator uncertainty).
        High B → thermal disorder (transmission errors) → diffuse scattering.
        """
        # Uncertainty = variance in form factors
        form_factors = np.array([n.form_factor for n in self.narrators])
        mean_sq_displacement = float(np.var(1 - form_factors))  # unreliability variance
        return float(np.exp(-0.5 * mean_sq_displacement))

    def unit_cell_parameters(self) -> Dict:
        """
        Fit an effective unit cell a, b, c to the isnad lattice.
        a = generation spacing, b = school breadth, c = geographic spread.
        """
        positions = np.array([n.position for n in self.narrators])
        if len(positions) < 2:
            return {"a": 1.0, "b": 0.0, "c": 0.0}

        gen_spacing = float(np.mean(np.diff(positions[:, 0])))
        school_spread = float(np.std(positions[:, 1])) if len(positions) > 1 else 0.0
        geo_spread = float(np.std(positions[:, 2])) if len(positions) > 1 else 0.0

        return {"a": abs(gen_spacing), "b": school_spread, "c": geo_spread}

    def authenticity_score(self) -> Dict:
        """
        Combined crystallographic authenticity score.
        Combines: crystallinity, Debye-Waller factor, form factor mean.
        """
        bragg = self.bragg_peaks()
        dw = self.debye_waller_factor()
        mean_ff = float(np.mean([n.form_factor for n in self.narrators]))

        score = 0.4 * bragg["crystallinity_index"] + 0.3 * dw + 0.3 * mean_ff
        grade = ("Sahih" if score > 0.8 else
                 "Hasan" if score > 0.6 else
                 "Da'if" if score > 0.3 else "Mawdu'")

        return {
            "score": float(score),
            "grade": grade,
            "crystallinity": bragg["crystallinity_index"],
            "debye_waller": dw,
            "mean_form_factor": mean_ff,
        }


class IsnadDiffractometer:
    """
    Compare multiple isnads for the same matn (hadith text).
    Different transmission chains = same crystal structure viewed from different angles.
    """

    def __init__(self, isnads: List[Isnad]):
        self.isnads = isnads
        self.analyzers = [IsnadCrystallography(i) for i in isnads]

    def powder_diffraction(self, k_values: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Powder diffraction = average over all isnad orientations.
        Analogous to Debye-Scherrer powder pattern.
        """
        if k_values is None:
            k_values = np.linspace(0, 20, 300)

        total = np.zeros(len(k_values))
        for analyzer in self.analyzers:
            total += analyzer.diffraction_intensity(k_values)
        return total / len(self.analyzers)

    def inter_isnad_similarity(self) -> np.ndarray:
        """
        Crystallographic similarity between isnads.
        S[i,j] = correlation between diffraction patterns I_i(k) and I_j(k).
        """
        k_values = np.linspace(0, 20, 200)
        n = len(self.isnads)
        S = np.zeros((n, n))
        patterns = [a.diffraction_intensity(k_values) for a in self.analyzers]

        for i in range(n):
            for j in range(n):
                cor = float(np.corrcoef(patterns[i], patterns[j])[0, 1])
                S[i, j] = max(0.0, cor)

        return S

    def tawatur_detection(self, tawatur_threshold: float = 0.7) -> Dict:
        """
        Mutawatir detection: chains that form a coherent crystal (all peak at same k).
        Mutawatir hadith = multiple strong independent chains = crystal superlattice.
        """
        k_values = np.linspace(0, 20, 300)
        patterns = [a.diffraction_intensity(k_values) for a in self.analyzers]

        # Find shared peaks across all chains
        from scipy.signal import find_peaks
        peak_sets = []
        for pattern in patterns:
            peaks, _ = find_peaks(pattern, height=0.1 * pattern.max())
            peak_sets.append(set(peaks.tolist()))

        if not peak_sets:
            return {"is_mutawatir": False, "shared_peaks": 0}

        # Peaks shared across majority of chains
        shared = peak_sets[0]
        for ps in peak_sets[1:]:
            # Fuzzy intersection: peaks within 5 indices of each other
            new_shared = set()
            for p1 in shared:
                for p2 in ps:
                    if abs(p1 - p2) <= 5:
                        new_shared.add(p1)
            shared = new_shared

        n_shared = len(shared)
        is_mutawatir = n_shared >= 3 and len(self.isnads) >= 3

        scores = [a.authenticity_score() for a in self.analyzers]
        mean_score = float(np.mean([s["score"] for s in scores]))

        return {
            "is_mutawatir": is_mutawatir,
            "shared_bragg_peaks": n_shared,
            "n_chains": len(self.isnads),
            "mean_authenticity": mean_score,
            "tawatur_grade": "Mutawatir" if is_mutawatir else "Ahad",
        }


def _make_narrator(nid: str, name: str, grade: str, gen: int, school: str) -> Narrator:
    school_vec = SCHOOL_VECTORS.get(school, np.array([0.5, 0.5, 0.5]))
    pos = np.array([float(gen), school_vec[0], school_vec[1]])
    return Narrator(nid, name, grade, gen, school, pos)


if __name__ == "__main__":
    print("=" * 60)
    print("CRYSTALLOGRAPHIC HADITH — Isnad Diffraction Demo")
    print("=" * 60)

    # Build a sample isnad (Sahih Bukhari chain for hadith on intention)
    chain1 = Isnad(
        hadith_id="bukhari_1",
        text_preview="Actions are judged by intentions...",
        narrators=[
            _make_narrator("N1", "Umar ibn al-Khattab", "thiqah",       0, "Hijaz"),
            _make_narrator("N2", "Alqamah ibn Waqqas",  "thiqah",       1, "Hijaz"),
            _make_narrator("N3", "Muhammad ibn Ibrahim","thiqah",        2, "Hijaz"),
            _make_narrator("N4", "Yahya ibn Said",       "thiqah_thiqah",3, "Hijaz"),
            _make_narrator("N5", "Sufyan al-Thawri",    "thiqah_thiqah",4, "Iraq"),
            _make_narrator("N6", "Humaydi",             "thiqah",        5, "Hijaz"),
            _make_narrator("N7", "Bukhari",             "thiqah_thiqah", 6, "Khurasan"),
        ],
    )

    chain2 = Isnad(
        hadith_id="muslim_1",
        text_preview="Actions are judged by intentions...",
        narrators=[
            _make_narrator("M1", "Umar ibn al-Khattab", "thiqah",       0, "Hijaz"),
            _make_narrator("M2", "Alqamah ibn Waqqas",  "thiqah",       1, "Hijaz"),
            _make_narrator("M3", "Muhammad ibn Ibrahim","thiqah",        2, "Hijaz"),
            _make_narrator("M4", "Yahya ibn Said",       "thiqah_thiqah",3, "Hijaz"),
            _make_narrator("M5", "Ibn Mahdi",           "thiqah",        4, "Iraq"),
            _make_narrator("M6", "Muslim",              "thiqah_thiqah", 5, "Khurasan"),
        ],
    )

    # Weak chain for comparison
    chain3 = Isnad(
        hadith_id="weak_1",
        text_preview="Actions are judged by intentions...",
        narrators=[
            _make_narrator("W1", "Unknown Companion",   "majhul_hal",    0, "Sham"),
            _make_narrator("W2", "Weak Tabi'i",         "daif",          1, "Sham"),
            _make_narrator("W3", "Unknown",             "majhul_hal",    2, "Egypt"),
            _make_narrator("W4", "Munkar narrator",     "munkar",        3, "Egypt"),
        ],
    )

    print("\nSingle chain analysis (Bukhari):")
    analyzer = IsnadCrystallography(chain1)
    auth = analyzer.authenticity_score()
    print(f"  Score: {auth['score']:.3f} → {auth['grade']}")
    print(f"  Crystallinity: {auth['crystallinity']:.3f}")
    print(f"  Debye-Waller factor: {auth['debye_waller']:.3f}")

    bragg = analyzer.bragg_peaks()
    print(f"  Bragg peaks found: {bragg['n_peaks']}")
    print(f"  Bragg condition (mutawatir-like): {bragg['bragg_condition']}")

    unit_cell = analyzer.unit_cell_parameters()
    print(f"  Unit cell: a={unit_cell['a']:.3f}, b={unit_cell['b']:.3f}, c={unit_cell['c']:.3f}")

    print("\nWeak chain analysis:")
    weak_analyzer = IsnadCrystallography(chain3)
    weak_auth = weak_analyzer.authenticity_score()
    print(f"  Score: {weak_auth['score']:.3f} → {weak_auth['grade']}")
    print(f"  Crystallinity: {weak_auth['crystallinity']:.3f}")

    print("\nMulti-chain diffractometer (tawatur detection):")
    diffractometer = IsnadDiffractometer([chain1, chain2, chain3])
    tawatur = diffractometer.tawatur_detection()
    print(f"  Grade: {tawatur['tawatur_grade']}")
    print(f"  Shared Bragg peaks: {tawatur['shared_bragg_peaks']}")
    print(f"  Mean authenticity: {tawatur['mean_authenticity']:.3f}")

    S = diffractometer.inter_isnad_similarity()
    print(f"\n  Inter-isnad similarity matrix:")
    for i, chain_id in enumerate(["Bukhari", "Muslim", "Weak"]):
        row = [f"{S[i,j]:.2f}" for j in range(3)]
        print(f"    {chain_id}: {row}")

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
