"""
Cymatic Tajwid Mechanics
=========================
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

Field: Acoustic resonance topology of Quranic phonemes.
Core object: Sajdah Manifold — the nodal geometry of standing wave patterns
             induced by correct Tajweed recitation in a bounded resonant cavity.

Chladni figures of Arabic phonemes form a topological atlas:
  - Makhraj (articulation point) → source geometry of the acoustic mode
  - Sifat (attribute) → symmetry group of the resonance pattern
  - Qalb (transformation) → topological phase transition between modes

Central hypothesis: The set of Tajweed-valid phoneme sequences traces a
  codimension-1 submanifold in acoustic mode space — the Tajweed manifold T.
  Valid recitation = geodesic on T; errors = leaving T.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy import signal, linalg


# Makhraj (articulation points) with anatomical coordinates [throat, tongue, lips]
MAKHRAJ = {
    "halq_aqsa":   np.array([1.0, 0.0, 0.0]),   # deepest throat
    "halq_wast":   np.array([0.9, 0.1, 0.0]),   # mid throat
    "halq_adna":   np.array([0.8, 0.2, 0.0]),   # upper throat
    "lisan_aqsa":  np.array([0.3, 0.8, 0.1]),   # back tongue
    "lisan_wast":  np.array([0.2, 0.9, 0.1]),   # mid tongue
    "lisan_taraf": np.array([0.1, 0.8, 0.3]),   # tip tongue
    "shafatan":    np.array([0.0, 0.1, 1.0]),   # lips
    "khayshum":    np.array([0.5, 0.5, 0.2]),   # nasal
}

# Arabic phonemes → makhraj + fundamental frequency (Hz) + sifat (symmetry)
PHONEME_TABLE: Dict[str, Dict] = {
    "ء": {"makhraj": "halq_aqsa",   "freq": 200,  "sifat": "jahr",    "symmetry": "C1"},
    "ه": {"makhraj": "halq_adna",   "freq": 280,  "sifat": "hams",    "symmetry": "C2"},
    "ع": {"makhraj": "halq_wast",   "freq": 320,  "sifat": "jahr",    "symmetry": "C1"},
    "ح": {"makhraj": "halq_wast",   "freq": 340,  "sifat": "hams",    "symmetry": "C1"},
    "غ": {"makhraj": "lisan_aqsa",  "freq": 380,  "sifat": "jahr",    "symmetry": "C2v"},
    "خ": {"makhraj": "lisan_aqsa",  "freq": 400,  "sifat": "hams",    "symmetry": "C2v"},
    "ق": {"makhraj": "lisan_aqsa",  "freq": 450,  "sifat": "jahr",    "symmetry": "D2"},
    "ك": {"makhraj": "lisan_wast",  "freq": 480,  "sifat": "hams",    "symmetry": "D2"},
    "ن": {"makhraj": "lisan_taraf", "freq": 520,  "sifat": "jahr",    "symmetry": "C2v"},
    "م": {"makhraj": "shafatan",    "freq": 400,  "sifat": "jahr",    "symmetry": "C2v"},
    "ب": {"makhraj": "shafatan",    "freq": 600,  "sifat": "jahr",    "symmetry": "C1"},
    "ف": {"makhraj": "shafatan",    "freq": 700,  "sifat": "hams",    "symmetry": "C1"},
    "و": {"makhraj": "shafatan",    "freq": 350,  "sifat": "jahr",    "symmetry": "C2"},
    "ي": {"makhraj": "lisan_wast",  "freq": 500,  "sifat": "jahr",    "symmetry": "C2"},
}


@dataclass
class AcousticMode:
    """Standing wave mode in the vocal tract resonator."""
    phoneme: str
    frequency: float          # Hz
    modal_shape: np.ndarray   # spatial amplitude pattern [n_points]
    nodal_lines: int          # topological invariant = Chladni number
    symmetry_group: str


@dataclass
class TajweedRecitation:
    """A sequence of phonemes with timing (ms) and intensity."""
    phonemes: List[str]
    durations: List[float]    # ms per phoneme
    intensities: List[float]  # 0-1
    verse_id: str = ""


class SajdahManifold:
    """
    The Sajdah manifold T ⊂ acoustic_mode_space.
    Points on T = valid Tajweed-correct acoustic configurations.
    Topology of T encodes the constraint structure of Tajweed rules.
    """

    def __init__(self, n_modes: int = 8):
        self.n_modes = n_modes
        self.phonemes = list(PHONEME_TABLE.keys())

    def acoustic_mode(self, phoneme: str, n_spatial: int = 64) -> AcousticMode:
        """Compute the acoustic standing-wave mode for a phoneme."""
        if phoneme not in PHONEME_TABLE:
            raise ValueError(f"Unknown phoneme: {phoneme}")

        info = PHONEME_TABLE[phoneme]
        freq = info["freq"]
        makhraj_coord = MAKHRAJ[info["makhraj"]]

        # Chladni-like modal shape: superposition of harmonics from makhraj source
        x = np.linspace(0, 1, n_spatial)
        shape = np.zeros(n_spatial)
        for harmonic in range(1, self.n_modes + 1):
            k = harmonic * np.pi
            source_pos = makhraj_coord[0]  # throat-lips axis
            shape += (1 / harmonic) * np.sin(k * x) * np.cos(k * source_pos)

        shape /= (np.linalg.norm(shape) + 1e-9)

        # Nodal lines = zero crossings of shape
        nodal_lines = int(np.sum(np.diff(np.sign(shape)) != 0))

        return AcousticMode(
            phoneme=phoneme,
            frequency=freq,
            modal_shape=shape,
            nodal_lines=nodal_lines,
            symmetry_group=info["symmetry"],
        )

    def mode_transition_matrix(self) -> np.ndarray:
        """
        M[i,j] = acoustic overlap ⟨mode_i | mode_j⟩ between consecutive phonemes.
        High overlap = smooth articulation (valid Tajweed transition).
        Low overlap = abrupt transition (requires Tajweed rules like Idgham).
        """
        n = len(self.phonemes)
        M = np.zeros((n, n))
        modes = {p: self.acoustic_mode(p) for p in self.phonemes}

        for i, p1 in enumerate(self.phonemes):
            for j, p2 in enumerate(self.phonemes):
                overlap = float(np.dot(modes[p1].modal_shape, modes[p2].modal_shape))
                M[i, j] = overlap

        return M

    def tajweed_geodesic(self, recitation: TajweedRecitation) -> Dict:
        """
        Compute the geodesic path on T traced by a recitation.
        Returns path length, smoothness (inverse curvature), and deviation from manifold.
        """
        modes = []
        for phoneme in recitation.phonemes:
            if phoneme in PHONEME_TABLE:
                modes.append(self.acoustic_mode(phoneme))

        if len(modes) < 2:
            return {"path_length": 0.0, "smoothness": 1.0, "deviation": 0.0}

        # Path length = sum of mode distances
        path_length = 0.0
        curvatures = []
        for i in range(len(modes) - 1):
            m1, m2 = modes[i], modes[i+1]
            dist = float(np.linalg.norm(m1.modal_shape - m2.modal_shape))
            path_length += dist

            if i < len(modes) - 2:
                m3 = modes[i+2]
                # Discrete curvature via angle between consecutive segments
                v1 = m2.modal_shape - m1.modal_shape
                v2 = m3.modal_shape - m2.modal_shape
                cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-9)
                curvatures.append(1.0 - float(np.clip(cos_angle, -1, 1)))

        smoothness = 1.0 - float(np.mean(curvatures)) if curvatures else 1.0
        deviation = float(np.std([m.frequency for m in modes])) / 500.0

        return {
            "path_length": path_length,
            "smoothness": float(np.clip(smoothness, 0, 1)),
            "manifold_deviation": float(np.clip(deviation, 0, 1)),
            "n_phonemes": len(modes),
            "avg_nodal_lines": float(np.mean([m.nodal_lines for m in modes])),
        }

    def chladni_number(self, phoneme: str) -> int:
        """Topological invariant: number of nodal lines in Chladni figure."""
        return self.acoustic_mode(phoneme).nodal_lines

    def sajdah_topology(self) -> Dict:
        """
        Compute the topology of the Sajdah manifold via the transition matrix.
        Returns: Betti numbers β0, β1, spectral gap.
        """
        M = self.mode_transition_matrix()

        # Threshold to adjacency (valid transitions)
        threshold = 0.3
        A = (np.abs(M) > threshold).astype(float)
        np.fill_diagonal(A, 0)

        # Graph Laplacian
        D = np.diag(A.sum(axis=1))
        L = D - A

        # Eigenspectrum
        eigenvalues = np.sort(np.linalg.eigvalsh(L))
        beta_0 = int(np.sum(eigenvalues < 1e-6))   # connected components
        spectral_gap = float(eigenvalues[beta_0]) if beta_0 < len(eigenvalues) else 0.0

        # β1 estimate from Euler characteristic χ = β0 - β1 + β2
        n_edges = int(A.sum() / 2)
        n_vertices = len(self.phonemes)
        euler_char = n_vertices - n_edges
        beta_1 = max(0, beta_0 - euler_char)

        return {
            "beta_0": beta_0,
            "beta_1": beta_1,
            "spectral_gap": spectral_gap,
            "n_valid_transitions": n_edges,
            "n_phonemes": n_vertices,
        }


class TajweedPhaseTransition:
    """
    Detects phase transitions in recitation quality as Tajweed rule compliance varies.
    Critical point = transition from 'mujawwad' (beautiful) to 'murattal' (correct) to 'laḥn' (error).
    """

    def __init__(self, manifold: SajdahManifold):
        self.manifold = manifold

    def compliance_order_parameter(self, error_rate: float, n_phonemes: int = 20) -> float:
        """
        Order parameter ψ(error_rate) for Tajweed compliance.
        ψ → 1: perfect recitation on T
        ψ → 0: random phoneme errors off T
        """
        rng = np.random.default_rng(int(error_rate * 1000) % (2**32))
        phoneme_list = list(PHONEME_TABLE.keys())

        # Generate recitation with given error rate
        correct = [phoneme_list[i % len(phoneme_list)] for i in range(n_phonemes)]
        recited = []
        for p in correct:
            if rng.random() < error_rate:
                recited.append(rng.choice(phoneme_list))  # error: random phoneme
            else:
                recited.append(p)

        recitation = TajweedRecitation(
            phonemes=recited,
            durations=[200.0] * len(recited),
            intensities=[0.8] * len(recited),
        )
        result = self.manifold.tajweed_geodesic(recitation)
        return result["smoothness"]

    def phase_diagram(self, error_rates: Optional[List[float]] = None) -> List[Dict]:
        """Sweep error rate and find phase transition."""
        if error_rates is None:
            error_rates = np.linspace(0.0, 1.0, 20).tolist()

        results = []
        for rate in error_rates:
            psi = self.compliance_order_parameter(rate)
            results.append({
                "error_rate": rate,
                "order_parameter": psi,
                "phase": "mujawwad" if psi > 0.8 else ("murattal" if psi > 0.5 else "lahn"),
            })

        # Find critical point
        psi_values = [r["order_parameter"] for r in results]
        dpsi = np.gradient(psi_values, error_rates)
        critical_idx = int(np.argmin(dpsi))  # steepest drop

        for i, r in enumerate(results):
            r["is_critical"] = (i == critical_idx)
            r["d_psi_d_epsilon"] = float(dpsi[i])

        return results


if __name__ == "__main__":
    print("=" * 60)
    print("CYMATIC TAJWID MECHANICS — Sajdah Manifold Demo")
    print("=" * 60)

    manifold = SajdahManifold()

    print("\nAcoustic modes (Chladni numbers) per phoneme:")
    for phoneme in list(PHONEME_TABLE.keys())[:6]:
        mode = manifold.acoustic_mode(phoneme)
        print(f"  {phoneme}: freq={mode.frequency}Hz, nodal_lines={mode.nodal_lines}, "
              f"symmetry={mode.symmetry_group}")

    print("\nSajdah Manifold topology:")
    topo = manifold.sajdah_topology()
    print(f"  β0={topo['beta_0']}, β1={topo['beta_1']}, "
          f"spectral_gap={topo['spectral_gap']:.4f}")
    print(f"  Valid transitions: {topo['n_valid_transitions']}")

    # Test recitation
    test_recitation = TajweedRecitation(
        phonemes=["ب", "س", "م"] if "س" in PHONEME_TABLE else ["ب", "م", "ن"],
        durations=[200, 300, 200],
        intensities=[0.9, 0.8, 0.7],
        verse_id="1:1",
    )
    # Use available phonemes
    test_phonemes = list(PHONEME_TABLE.keys())[:5]
    test_recitation = TajweedRecitation(
        phonemes=test_phonemes,
        durations=[200.0] * 5,
        intensities=[0.85] * 5,
        verse_id="1:1",
    )
    geodesic = manifold.tajweed_geodesic(test_recitation)
    print(f"\nGeodesic analysis of test recitation:")
    print(f"  Path length: {geodesic['path_length']:.4f}")
    print(f"  Smoothness: {geodesic['smoothness']:.4f}")
    print(f"  Manifold deviation: {geodesic['manifold_deviation']:.4f}")

    print("\nTajweed Phase Transition:")
    phase_analyzer = TajweedPhaseTransition(manifold)
    diagram = phase_analyzer.phase_diagram(np.linspace(0, 1, 10).tolist())
    for row in diagram:
        crit = " ← CRITICAL" if row["is_critical"] else ""
        print(f"  ε={row['error_rate']:.2f}: ψ={row['order_parameter']:.3f}, "
              f"phase={row['phase']}{crit}")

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
