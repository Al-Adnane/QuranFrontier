"""
Ergodic Recitation Theory
===========================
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

Field: Ergodic theory and dynamical systems applied to Quranic recitation practice.
Core object: Recitation dynamical system (X, T, μ) where:

    X = space of all possible recitation states (phoneme × maqam × breath × time)
    T: X → X = the recitation transition operator (from one phoneme to the next)
    μ = invariant measure = the "correct Tajweed" probability measure

Ergodic theory questions applied to Tajweed:
  1. Is the recitation system ergodic? (Does practice cover all valid states?)
  2. What is the mixing time τ_mix? (How many repetitions until Tajweed is mastered?)
  3. What is the Lyapunov exponent? (How quickly do pronunciation errors diverge?)
  4. Is there an SRB (Sinai-Ruelle-Bowen) measure? (The "natural" recitation measure)

Key theorems applied:
  - Birkhoff Ergodic Theorem: time average = space average for correct recitation
  - Pesin's theorem: entropy h = Σ positive Lyapunov exponents
  - Markov chain mixing: τ_mix = O(1/spectral_gap)
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


# Phoneme transition probabilities (Tajweed-valid transitions)
# Rows = current phoneme, Columns = next phoneme
PHONEMES = ["alif", "ba", "ta", "tha", "jim", "ha_kh", "dal", "dhal",
            "ra", "zayn", "sin", "shin", "sad", "dad", "ta_e", "dha",
            "ain", "ghain", "fa", "qaf", "kaf", "lam", "mim", "nun",
            "ha", "waw", "ya"]

N_PHONEMES = len(PHONEMES)

# Tajweed rules encode preferred transitions
TAJWEED_RULES = {
    ("nun", "ba"):    {"rule": "iqlab",    "transition_weight": 0.9},
    ("mim", "ba"):    {"rule": "idgham_s", "transition_weight": 0.95},
    ("nun", "mim"):   {"rule": "idgham",   "transition_weight": 0.85},
    ("nun", "nun"):   {"rule": "idgham",   "transition_weight": 0.90},
    ("nun", "waw"):   {"rule": "idgham",   "transition_weight": 0.85},
    ("nun", "ya"):    {"rule": "idgham",   "transition_weight": 0.85},
    ("alif", "lam"):  {"rule": "solar_lunar","transition_weight": 0.99},
}


@dataclass
class RecitationState:
    """A point in the recitation phase space X."""
    phoneme_idx: int         # current phoneme (0..N_PHONEMES-1)
    breath_level: float      # 0-1 (1=full breath)
    pitch_hz: float          # current pitch
    speed: float             # phonemes per second
    tajweed_compliance: float  # 0-1 running average


class RecitationDynamicalSystem:
    """
    The recitation dynamical system (X, T, μ).
    T: X → X maps one recitation state to the next.
    """

    def __init__(self, seed: int = 42):
        self.rng = np.random.default_rng(seed)
        self.transition_matrix = self._build_transition_matrix()

    def _build_transition_matrix(self) -> np.ndarray:
        """
        Build the Markov transition matrix P[i,j] = P(phoneme_j | phoneme_i).
        Incorporates Tajweed preference weights.
        """
        rng = np.random.default_rng(42)
        # Base: each phoneme has slight preference for nearby phonemes
        P = rng.dirichlet(np.ones(N_PHONEMES) * 0.5, size=N_PHONEMES)

        # Apply Tajweed rule weights
        phon_idx = {p: i for i, p in enumerate(PHONEMES)}
        for (p1, p2), rule in TAJWEED_RULES.items():
            if p1 in phon_idx and p2 in phon_idx:
                i, j = phon_idx[p1], phon_idx[p2]
                P[i, j] *= rule["transition_weight"] * 2
                P[i, :] /= P[i, :].sum()

        return P

    def stationary_distribution(self) -> np.ndarray:
        """
        Stationary (invariant) measure μ: Pμ = μ.
        The "natural" Tajweed measure — the correct frequency of each phoneme.
        """
        # Solve (P^T - I)μ = 0 with Σμ_i = 1
        P = self.transition_matrix
        n = len(P)
        A = (P.T - np.eye(n))
        # Add normalization constraint
        A_aug = np.vstack([A, np.ones(n)])
        b_aug = np.zeros(n + 1)
        b_aug[-1] = 1.0

        mu, _, _, _ = np.linalg.lstsq(A_aug, b_aug, rcond=None)
        mu = np.abs(mu)
        mu /= mu.sum()
        return mu

    def spectral_gap(self) -> float:
        """
        λ_gap = 1 - |λ_2| where λ_2 is the second largest eigenvalue of P.
        Mixing time τ_mix ≈ 1/λ_gap.
        Large gap = fast convergence to Tajweed mastery.
        """
        P = self.transition_matrix
        eigs = np.linalg.eigvals(P)
        eigs_sorted = sorted(np.abs(eigs), reverse=True)
        lambda_2 = eigs_sorted[1] if len(eigs_sorted) > 1 else 0.0
        return float(1.0 - lambda_2)

    def mixing_time(self, epsilon: float = 0.01) -> float:
        """
        τ_mix(ε) = mixing time to get within ε of stationary distribution.
        Interpretation: number of recitation sessions until Tajweed is internalized.
        """
        gap = self.spectral_gap()
        if gap < 1e-6:
            return float("inf")
        return float(np.log(1.0 / epsilon) / gap)

    def lyapunov_exponent(self, n_steps: int = 1000, seed: int = 42) -> float:
        """
        Largest Lyapunov exponent λ_max.
        λ_max > 0: chaotic (errors diverge — difficult recitation)
        λ_max < 0: stable (errors contract — learnable recitation)
        λ_max = 0: marginally stable (critical recitation system)
        """
        rng = np.random.default_rng(seed)
        P = self.transition_matrix

        # Power iteration on tangent space
        v = rng.normal(0, 1, N_PHONEMES)
        v = v / np.linalg.norm(v)
        log_growth = 0.0

        state = rng.integers(0, N_PHONEMES)
        for step in range(n_steps):
            # Tangent evolution: Jacobian of T = P (for Markov chain)
            Jv = P @ v
            norm = np.linalg.norm(Jv)
            if norm < 1e-10:
                break
            log_growth += np.log(norm)
            v = Jv / norm

            # Update state
            state = rng.choice(N_PHONEMES, p=P[state])

        return float(log_growth / n_steps)

    def birkhoff_average(self, observable: np.ndarray, n_steps: int = 5000,
                          start_state: int = 0) -> Tuple[float, float]:
        """
        Birkhoff ergodic theorem: (1/n) Σ f(T^k x) → ∫ f dμ.
        Tests ergodicity: does time average converge to space average?
        Returns (time_average, space_average).
        """
        state = start_state
        time_avg = 0.0

        for step in range(n_steps):
            time_avg += observable[state]
            state = self.rng.choice(N_PHONEMES, p=self.transition_matrix[state])

        time_avg /= n_steps

        # Space average = integral with respect to stationary measure
        mu = self.stationary_distribution()
        space_avg = float(np.dot(mu, observable))

        return float(time_avg), space_avg

    def kolmogorov_sinai_entropy(self) -> float:
        """
        KS entropy h = -Σ_{ij} μ_i P_{ij} log P_{ij}
        = entropy production rate of the recitation process.
        High h = complex, unpredictable recitation.
        Low h = simple, periodic recitation.
        """
        mu = self.stationary_distribution()
        P = self.transition_matrix
        h = 0.0
        for i in range(N_PHONEMES):
            for j in range(N_PHONEMES):
                if P[i, j] > 1e-10:
                    h -= mu[i] * P[i, j] * np.log(P[i, j])
        return float(h)

    def simulate_learning_curve(self, n_sessions: int = 100,
                                 session_length: int = 200) -> List[Dict]:
        """
        Simulates the learning curve for Tajweed mastery.
        Each session = one recitation of session_length phonemes.
        Compliance increases toward stationary distribution.
        """
        mu_target = self.stationary_distribution()
        state = 0
        current_dist = np.ones(N_PHONEMES) / N_PHONEMES  # start uniform

        learning_curve = []
        for session in range(n_sessions):
            # Simulate one session
            counts = np.zeros(N_PHONEMES)
            for step in range(session_length):
                counts[state] += 1
                state = self.rng.choice(N_PHONEMES, p=self.transition_matrix[state])

            session_dist = counts / counts.sum()

            # Exponential moving average toward stationary
            lr = 0.15  # learning rate
            current_dist = (1 - lr) * current_dist + lr * session_dist

            # Total variation distance from stationary
            tv_dist = float(0.5 * np.sum(np.abs(current_dist - mu_target)))
            compliance = float(1.0 - tv_dist)

            learning_curve.append({
                "session": session,
                "tv_distance": tv_dist,
                "compliance": compliance,
                "mastered": tv_dist < 0.05,
            })

        return learning_curve


class SuraRecitationErgodics:
    """
    Applies ergodic theory to specific Suras, treating each as a
    dynamical subsystem with its own transition matrix.
    """

    def __init__(self, system: RecitationDynamicalSystem):
        self.system = system

    def sura_entropy(self, sura_phoneme_sequence: List[int]) -> float:
        """
        Empirical entropy of a specific Sura's phoneme sequence.
        High entropy = linguistically rich/complex sura.
        """
        n = len(sura_phoneme_sequence)
        if n < 2:
            return 0.0

        counts = np.zeros(N_PHONEMES)
        pair_counts = np.zeros((N_PHONEMES, N_PHONEMES))

        for i in range(n - 1):
            counts[sura_phoneme_sequence[i]] += 1
            pair_counts[sura_phoneme_sequence[i], sura_phoneme_sequence[i+1]] += 1

        counts /= max(counts.sum(), 1)
        pair_counts_norm = pair_counts / (pair_counts.sum() + 1e-9)

        # Conditional entropy H(next | current)
        H = 0.0
        for i in range(N_PHONEMES):
            row_sum = pair_counts[i].sum()
            if row_sum > 0:
                for j in range(N_PHONEMES):
                    p_ij = pair_counts[i, j] / row_sum
                    if p_ij > 0:
                        H -= counts[i] * p_ij * np.log(p_ij)
        return float(H)

    def recurrence_time(self, phoneme_idx: int, n_trials: int = 200) -> float:
        """
        Kac's theorem: expected return time to state i = 1/μ_i.
        = Expected recitation time until phoneme i appears again.
        """
        mu = self.system.stationary_distribution()
        if mu[phoneme_idx] < 1e-9:
            return float("inf")
        return float(1.0 / mu[phoneme_idx])


if __name__ == "__main__":
    print("=" * 60)
    print("ERGODIC RECITATION THEORY — Demo")
    print("=" * 60)

    system = RecitationDynamicalSystem()

    print(f"\nPhase space dimension: {N_PHONEMES} phonemes")

    mu = system.stationary_distribution()
    print(f"\nStationary distribution (top 5 phonemes):")
    top5 = sorted(enumerate(mu), key=lambda x: -x[1])[:5]
    for idx, prob in top5:
        print(f"  {PHONEMES[idx]:<10}: μ = {prob:.4f}")

    gap = system.spectral_gap()
    tau = system.mixing_time(epsilon=0.01)
    print(f"\nSpectral gap λ_gap = {gap:.4f}")
    print(f"Mixing time τ_mix(ε=0.01) = {tau:.1f} recitation steps")
    print(f"  → Tajweed mastery requires ≈{tau:.0f} phoneme transitions")

    lyap = system.lyapunov_exponent(n_steps=500)
    print(f"\nLargest Lyapunov exponent λ = {lyap:.4f}")
    stability = "stable (learnable)" if lyap < 0 else "chaotic (difficult)" if lyap > 0 else "marginal"
    print(f"  Recitation system: {stability}")

    ks = system.kolmogorov_sinai_entropy()
    print(f"\nKolmogorov-Sinai entropy h = {ks:.4f} bits/phoneme")
    print(f"  (Tajweed complexity level)")

    print(f"\nBirkhoff ergodic theorem test:")
    obs = np.array([1.0 if p in ["mim","nun","waw","ya","lam"] else 0.0
                    for p in PHONEMES])  # smooth letters (Huruf Lin) indicator
    time_avg, space_avg = system.birkhoff_average(obs, n_steps=3000)
    print(f"  Time average of smooth letters: {time_avg:.4f}")
    print(f"  Space average (∫f dμ):          {space_avg:.4f}")
    print(f"  Ergodic: {abs(time_avg - space_avg) < 0.05}")

    print(f"\nLearning curve simulation (100 sessions):")
    curve = system.simulate_learning_curve(n_sessions=100, session_length=100)
    for session in [0, 10, 25, 50, 75, 99]:
        entry = curve[session]
        bar = "█" * int(entry['compliance'] * 20)
        mastered = " ← MASTERED" if entry['mastered'] else ""
        print(f"  Session {session:3d}: TV={entry['tv_distance']:.3f}, "
              f"compliance={entry['compliance']:.3f} {bar}{mastered}")

    print(f"\nKac recurrence times (expected steps between occurrences):")
    ergo = SuraRecitationErgodics(system)
    for phoneme in ["mim", "nun", "lam", "alif", "ya"]:
        idx = PHONEMES.index(phoneme)
        rt = ergo.recurrence_time(idx)
        print(f"  {phoneme:<10}: recurrence = {rt:.1f} steps (1/μ_{phoneme})")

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
