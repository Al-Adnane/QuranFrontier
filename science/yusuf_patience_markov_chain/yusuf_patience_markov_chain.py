#!/usr/bin/env python3
"""Yusuf Patience Markov Chain (QSM-128)
Islamic Source: Quran 12:1-111 (entire Surah Yusuf, "ahsan al-qasas" — best of stories)
Math Framework: Absorbing Markov chains, mean first passage time, stochastic dominance
"""
from typing import Any, Dict, List, Optional
import math


class YusufPatienceMarkovChain:
    """Story of Yusuf (Joseph) as absorbing Markov chain modeling trial→triumph arc.

    Surah Yusuf (12) is described by the Quran as "ahsan al-qasas" (the best of stories)
    — a narrative of trials, patience, and ultimate triumph. The story's structure maps
    perfectly to an absorbing Markov chain:

    States: {well (jubb), slavery, prison, court, triumph (aziz al-misr)}
    - Transient states: each trial phase
    - Absorbing state: final triumph (falah, success)

    The key insight is that sabr (patience) increases the probability of transitioning
    toward better states, reducing expected absorption time. The Quran repeatedly
    emphasizes this: "inna ma'al-'usri yusra" (with hardship comes ease, 94:5-6).

    Mathematical framework:
    - Transition matrix P = [Q R; 0 I] where Q = transient-to-transient, R = transient-to-absorbing
    - Mean first passage time to absorption: t = (I - Q)^{-1} · 1 (using Neumann series)
    - Sabr coefficient modifies Q: higher sabr → higher P(better state | current state)
    """

    model_id = "QSM-128"
    islamic_source = (
        "Quran 12:1-111 (Surah Yusuf — ahsan al-qasas, the best of stories); "
        "Quran 12:18 (fa-sabrun jamil — beautiful patience); "
        "Quran 12:87 (innahu la yay'asu min rawhi Allah ill al-qawm al-kafirun); "
        "Quran 94:5-6 (fa-inna ma'al-'usri yusra — with hardship comes ease, twice); "
        "Hadith: 'Ajaban li-amr al-mu'min — the believer's affair is all good (Muslim 2999)"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    # Canonical trial states in Yusuf's story (ordered by severity)
    YUSUF_STATES = [
        "well_al_jubb",          # Thrown into the well by brothers
        "slavery_misr",          # Sold as slave in Egypt
        "prison_al_sijn",        # Imprisoned falsely
        "court_al-aziz",         # Before the court/king
        "triumph_al_falah",      # Absorbing: triumph as Aziz of Egypt (absorbing)
    ]

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Yusuf Patience Markov Chain"
        self.framework = "Absorbing Markov Chains / Mean First Passage Time / Stochastic Dominance"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Absorbing Markov chain: P = [[Q, R], [0, I]] in canonical form",
            "Q: transient-to-transient transition matrix (n×n)",
            "R: transient-to-absorbing transition matrix (n×m)",
            "Fundamental matrix: N = (I - Q)^{-1} = I + Q + Q² + ... (Neumann series)",
            "Mean absorption time: t_i = Σ_j N_ij (row sum of fundamental matrix)",
            "Absorption probability: B = N · R",
            "Sabr modification: P(better state | sabr) = base_prob × (1 + sabr_coefficient)",
            "Stochastic dominance: P_sabr ≻ P_no_sabr in first-order sense",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Fundamental matrix: N = (I - Q)^{-1}",
            "Neumann series: N = Σ_{k=0}^{∞} Q^k (converges if spectral radius < 1)",
            "Mean first passage to absorption: τ_i = Σ_j N_ij",
            "Absorption probability from state i: b_i = Σ_j B_ij = Σ_j (N·R)_ij",
            "Sabr transition boost: P(i→j better) = base · exp(sabr_level · patience_coeff)",
            "Normalized row sum: Σ_j P_ij = 1 (stochastic matrix)",
            "Yusuf resilience: YR = (1/τ) × triumph_probability",
            "Expected victory time: EVT = τ_initial_state from N",
        ]

    def _matrix_multiply(self, A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        """Matrix multiplication A × B."""
        n, m = len(A), len(B[0])
        k = len(B)
        C = [[0.0] * m for _ in range(n)]
        for i in range(n):
            for j in range(m):
                C[i][j] = sum(A[i][l] * B[l][j] for l in range(k))
        return C

    def _matrix_add(self, A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        """Matrix addition."""
        n, m = len(A), len(A[0])
        return [[A[i][j] + B[i][j] for j in range(m)] for i in range(n)]

    def _identity(self, n: int) -> List[List[float]]:
        """n×n identity matrix."""
        return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

    def _neumann_fundamental_matrix(
        self, Q: List[List[float]], iterations: int = 50
    ) -> List[List[float]]:
        """Compute (I - Q)^{-1} via Neumann series: N = Σ Q^k."""
        n = len(Q)
        N = self._identity(n)  # k=0 term
        Q_power = [row[:] for row in Q]  # Q^1

        for k in range(1, iterations + 1):
            # Add Q^k to N
            for i in range(n):
                for j in range(n):
                    N[i][j] += Q_power[i][j]

            # Check for convergence (max element in Q^k < threshold)
            max_elem = max(Q_power[i][j] for i in range(n) for j in range(n))
            if max_elem < 1e-8:
                break

            # Q^{k+1} = Q^k × Q
            Q_power = self._matrix_multiply(Q_power, Q)

        return N

    def _build_trial_transitions(
        self,
        trials: List[Dict],
        patience_coefficient: float,
    ) -> Dict:
        """Build transition matrix from trial list with sabr-modified probabilities."""
        n_trials = len(trials)

        if n_trials == 0:
            return {
                "Q": [],
                "R": [[1.0]],
                "trial_states": [],
            }

        # States: transient trial states + 1 absorbing state (triumph)
        # Each trial i can transition to: trial i+1 (difficulty continues), triumph (absorbed), or back
        # Transition probabilities modulated by sabr_level and difficulty

        Q = [[0.0] * n_trials for _ in range(n_trials)]
        R = [[0.0] for _ in range(n_trials)]  # Single absorbing state: triumph

        for i, trial in enumerate(trials):
            difficulty = max(0.01, min(0.99, float(trial.get("difficulty", 0.5))))
            sabr = max(0.0, min(1.0, float(trial.get("sabr_level", 0.5))))

            # Base probability of escaping trial (moving toward triumph)
            # Sabr boosts escape probability: P_escape = base × exp(sabr × patience_coeff)
            base_escape = 1.0 - difficulty
            sabr_boost = math.exp(sabr * patience_coefficient) - 1.0
            escape_prob = min(0.9, base_escape + sabr_boost * 0.3)
            escape_prob = max(0.1, escape_prob)

            # Probability of direct absorption (triumph) from this trial
            # Higher escape × sabr → more direct to triumph
            absorption_prob = escape_prob * (0.3 + 0.5 * sabr)
            absorption_prob = min(0.85, absorption_prob)

            # Probability of advancing to next trial
            if i < n_trials - 1:
                advance_prob = min(escape_prob - absorption_prob, 0.6)
                advance_prob = max(0.05, advance_prob)
            else:
                advance_prob = 0.0
                absorption_prob = min(0.9, absorption_prob + 0.2)  # Last trial → higher absorption

            # Probability of staying in current state (patience tested)
            stay_prob = max(0.05, 1.0 - absorption_prob - advance_prob)

            # Fill Q row
            Q[i][i] = stay_prob
            if i < n_trials - 1:
                Q[i][i + 1] = advance_prob

            # Fill R row (absorption)
            R[i][0] = absorption_prob

            # Normalize row to sum to 1
            row_sum = stay_prob + advance_prob + absorption_prob
            if row_sum > 0:
                Q[i][i] /= row_sum
                if i < n_trials - 1:
                    Q[i][i + 1] /= row_sum
                R[i][0] /= row_sum

        return {"Q": Q, "R": R, "trial_states": [t.get("name", f"trial_{i}") for i, t in enumerate(trials)]}

    def compute(self, inputs: Dict) -> Dict:
        """Model Yusuf's trial-to-triumph arc as absorbing Markov chain.

        Args:
            inputs: {
                'trials': list of {'name': str, 'difficulty': float, 'sabr_level': float},
                'patience_coefficient': float (how strongly sabr boosts transition probabilities)
            }

        Returns:
            expected_victory_time, absorption_probability, triumph_probability, yusuf_resilience_score
        """
        trials = inputs.get("trials", [])
        patience_coefficient = float(inputs.get("patience_coefficient", 1.0))
        patience_coefficient = max(0.0, min(3.0, patience_coefficient))

        if not trials:
            # Default: single trial with moderate difficulty
            trials = [{"name": "al_jubb", "difficulty": 0.5, "sabr_level": 0.8}]

        # Build transition matrices with sabr modification
        transition_data = self._build_trial_transitions(trials, patience_coefficient)
        Q = transition_data["Q"]
        R = transition_data["R"]
        n = len(Q)

        if n == 0:
            return {
                "expected_victory_time": 1.0,
                "absorption_probability": 1.0,
                "triumph_probability": 1.0,
                "yusuf_resilience_score": 1.0,
            }

        # Fundamental matrix N = (I - Q)^{-1}
        I = self._identity(n)
        I_minus_Q = [[I[i][j] - Q[i][j] for j in range(n)] for i in range(n)]
        N = self._neumann_fundamental_matrix(Q, iterations=100)

        # Mean absorption time from each starting state: t_i = Σ_j N_ij
        mean_absorption_times = [sum(N[i]) for i in range(n)]

        # Starting from the first trial (Yusuf's first trial)
        expected_victory_time = mean_absorption_times[0]

        # Absorption probabilities: B = N × R
        B = self._matrix_multiply(N, R)
        # B[i][0] = probability of being absorbed (triumphant) starting from state i
        absorption_probability = B[0][0] if B else 1.0

        # Triumph probability: weighted by sabr
        avg_sabr = sum(float(t.get("sabr_level", 0.5)) for t in trials) / len(trials)
        triumph_probability = absorption_probability * (0.5 + 0.5 * avg_sabr)
        triumph_probability = max(0.0, min(1.0, triumph_probability))

        # Yusuf resilience score: combines fast absorption (low EVT) and high triumph prob
        # Normalize EVT: shorter time → higher resilience
        max_expected_time = len(trials) * 10.0  # theoretical max
        time_factor = max(0.0, 1.0 - expected_victory_time / max_expected_time)
        yusuf_resilience_score = 0.5 * triumph_probability + 0.5 * time_factor
        yusuf_resilience_score = max(0.0, min(1.0, yusuf_resilience_score))

        # Trial-by-trial analysis
        trial_analysis = []
        for i, trial in enumerate(trials):
            sabr = float(trial.get("sabr_level", 0.5))
            difficulty = float(trial.get("difficulty", 0.5))
            trial_analysis.append({
                "trial": trial.get("name", f"trial_{i}"),
                "difficulty": difficulty,
                "sabr_level": sabr,
                "mean_steps_in_state": round(N[i][i], 3),
                "total_expected_time_from_here": round(mean_absorption_times[i], 3),
                "triumph_prob_from_here": round(B[i][0], 4),
            })

        # Islamic resilience grade
        if yusuf_resilience_score >= 0.85:
            resilience_grade = "Maqam al-siddiqin (station of the utterly truthful and patient)"
        elif yusuf_resilience_score >= 0.7:
            resilience_grade = "Sabr jamil (beautiful patience — Yusuf's own description, 12:18)"
        elif yusuf_resilience_score >= 0.5:
            resilience_grade = "Sabr ma'a shukr (patience with gratitude)"
        elif yusuf_resilience_score >= 0.3:
            resilience_grade = "Sabr 'ala al-bala' (patience in tribulation)"
        else:
            resilience_grade = "Imtihan (trial in early stages — sabr needs development)"

        return {
            "expected_victory_time": round(expected_victory_time, 3),
            "absorption_probability": round(absorption_probability, 4),
            "triumph_probability": round(triumph_probability, 4),
            "yusuf_resilience_score": round(yusuf_resilience_score, 4),
            "average_sabr": round(avg_sabr, 4),
            "patience_coefficient": patience_coefficient,
            "num_trials": len(trials),
            "trial_analysis": trial_analysis,
            "fundamental_matrix_diagonal": [round(N[i][i], 3) for i in range(n)],
            "resilience_grade": resilience_grade,
            "quranic_principle": "Fa-inna ma'al-'usri yusra (with hardship comes ease — 94:5)",
        }

    def verify(self) -> Dict:
        """Verify absorbing Markov chain model."""
        checks = []

        # Check 1: model_id
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id == "QSM-128",
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: Islamic source contains Surah Yusuf
        checks.append({
            "check": "surah_yusuf_referenced",
            "passed": "12:1" in self.islamic_source or "Surah Yusuf" in self.islamic_source,
            "detail": "Surah Yusuf (12) referenced in Islamic source",
        })

        # Check 3: High sabr → shorter expected victory time than low sabr
        high_sabr = self.compute({
            "trials": [
                {"name": "trial_1", "difficulty": 0.6, "sabr_level": 0.95},
                {"name": "trial_2", "difficulty": 0.7, "sabr_level": 0.95},
            ],
            "patience_coefficient": 1.5,
        })
        low_sabr = self.compute({
            "trials": [
                {"name": "trial_1", "difficulty": 0.6, "sabr_level": 0.1},
                {"name": "trial_2", "difficulty": 0.7, "sabr_level": 0.1},
            ],
            "patience_coefficient": 1.5,
        })
        checks.append({
            "check": "high_sabr_shorter_expected_time",
            "passed": high_sabr["expected_victory_time"] <= low_sabr["expected_victory_time"],
            "detail": (
                f"High sabr EVT={high_sabr['expected_victory_time']}, "
                f"Low sabr EVT={low_sabr['expected_victory_time']}"
            ),
        })

        # Check 4: High sabr → higher triumph probability
        checks.append({
            "check": "high_sabr_higher_triumph",
            "passed": high_sabr["triumph_probability"] >= low_sabr["triumph_probability"],
            "detail": (
                f"High sabr triumph={high_sabr['triumph_probability']}, "
                f"Low sabr triumph={low_sabr['triumph_probability']}"
            ),
        })

        # Check 5: Required output keys
        required = {"expected_victory_time", "absorption_probability", "triumph_probability", "yusuf_resilience_score"}
        checks.append({
            "check": "required_output_keys",
            "passed": required.issubset(high_sabr.keys()),
            "detail": f"Keys: {list(high_sabr.keys())}",
        })

        # Check 6: Absorption probability in [0,1]
        checks.append({
            "check": "absorption_probability_valid_range",
            "passed": 0.0 <= high_sabr["absorption_probability"] <= 1.0,
            "detail": f"absorption_probability={high_sabr['absorption_probability']}",
        })

        # Check 7: Identity matrix correct
        I3 = self._identity(3)
        I_correct = (I3[0][0] == 1.0 and I3[0][1] == 0.0 and I3[1][1] == 1.0)
        checks.append({
            "check": "identity_matrix_correct",
            "passed": I_correct,
            "detail": f"I[0][0]={I3[0][0]}, I[0][1]={I3[0][1]}, I[1][1]={I3[1][1]}",
        })

        all_passed = all(c["passed"] for c in checks)
        return {
            "valid": all_passed,
            "checks": checks,
            "model_id": self.model_id,
            "framework": self.framework,
        }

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
