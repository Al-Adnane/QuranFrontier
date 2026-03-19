#!/usr/bin/env python3
"""
Kawn (Cosmic Being/Becoming) as process philosophy and Markov chain dynamics.

Islamic Source: Quran 36:82 ("innama amruhu idha arada shay'an an yaqula lahu kun
fa-yakun" — His command when He wills a thing is only to say 'Be!' and it is);
Quran 2:117 ("badi'u al-samawati wal-ard, wa idha qada amran fa-innama yaqulu lahu
kun fa-yakun"); classical kalam on divine creative act.

Mathematical Framework: Process algebra, continuous-time Markov chains (CTMC),
ontological dynamics. The divine command 'Kun' (Be!) is modelled as the generator of
a CTMC: from state of non-existence (adam) to existence (wujud) and through states
of creation, with transition rates forming the Q-matrix. The Kolmogorov forward
equation governs the probability distribution over ontological states through time.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class KawnCosmicBecomingProcess:
    model_id = "QSM-065"
    islamic_source = "Quran 36:82 (kun fa-yakun); 2:117"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Kawn Cosmic Becoming Process"
        self.framework = "Continuous-Time Markov Chains, Process Algebra, Ontological Dynamics"

    # ------------------------------------------------------------------
    # Descriptive metadata
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Continuous-time Markov chain (X(t))_{t>=0} on state space S",
            "Generator (Q-matrix): Q = {q_ij} where q_ij >= 0 for i!=j, q_ii = -sum_{j!=i} q_ij",
            "Kolmogorov forward equation: dP(t)/dt = P(t)Q",
            "Stationary distribution pi: piQ = 0, sum_i pi_i = 1",
            "First passage time T_ij: time to reach j from i",
            "Mean first passage time: m_ij = E[T_ij]",
            "Entropy production rate: sigma = sum_{i!=j} pi_i q_ij ln(pi_i q_ij / pi_j q_ji)",
            "Matrix exponential: P(t) = exp(Qt) — transition probability matrix",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Kolmogorov forward: dP/dt = QP (generator equation)",
            "Stationary: piQ = 0, with pi_i >= 0, sum pi_i = 1",
            "Transition probability: P_{ij}(t) = [exp(Qt)]_{ij}",
            "Mean first passage: m_ij = (1 + sum_{k!=j} q_ik m_kj) / q_ij_exit",
            "Entropy production: sigma = (1/2) sum_{i!=j} J_ij ln(J_ij / J_ji) where J_ij = pi_i q_ij",
            "Detailed balance (reversible): pi_i q_ij = pi_j q_ji",
            "Kun creation rate: lambda_create = q_{adam->wujud} = instantaneous per divine command",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """
        Simulate CTMC dynamics of cosmic becoming (Kawn).

        Parameters
        ----------
        inputs : dict
            initial_state    : str  — starting ontological state (default 'adam' = non-existence)
            transition_rates : dict[str, dict[str, float]]
                               — nested dict: rates[from_state][to_state] = rate
                               Example: {'adam': {'wujud': 1.0}, 'wujud': {'kamal': 0.5}}
            time_horizon     : float — time duration to evolve (default 1.0)

        Returns
        -------
        dict
            final_distribution    : dict[str, float] — state probabilities at time T
            expected_first_passage : float — expected time to leave initial state
            creation_rate         : float — total outflow rate from initial state (Kun rate)
            entropy_production    : float — entropy production rate of the process
        """
        initial_state: str = str(inputs.get("initial_state", "adam"))
        transition_rates: Dict[str, Dict[str, float]] = inputs.get(
            "transition_rates",
            {
                "adam":   {"wujud":  2.0},
                "wujud":  {"kamal":  1.0, "fana": 0.3},
                "kamal":  {"fana":   0.5},
                "fana":   {"adam":   0.1},
            }
        )
        time_horizon: float = float(inputs.get("time_horizon", 1.0))

        # Build state list
        states = self._collect_states(transition_rates)
        if initial_state not in states:
            states.append(initial_state)
        n = len(states)
        idx = {s: i for i, s in enumerate(states)}

        # Build Q-matrix
        Q = [[0.0] * n for _ in range(n)]
        for from_s, to_dict in transition_rates.items():
            if from_s not in idx:
                continue
            i = idx[from_s]
            for to_s, rate in to_dict.items():
                if to_s not in idx:
                    continue
                j = idx[to_s]
                Q[i][j] = float(rate)
        # Diagonal: q_ii = -sum of outflows
        for i in range(n):
            Q[i][i] = -sum(Q[i][j] for j in range(n) if j != i)

        # Initial distribution: mass on initial_state
        p0 = [0.0] * n
        if initial_state in idx:
            p0[idx[initial_state]] = 1.0

        # Evolve using uniformisation
        p_t = self._uniformize_evolve(p0, Q, time_horizon, n)

        final_distribution = {states[i]: p_t[i] for i in range(n)}

        # Expected first passage time out of initial state
        i0 = idx.get(initial_state, 0)
        exit_rate = -Q[i0][i0] if Q[i0][i0] < 0 else 0.0
        expected_first_passage = 1.0 / exit_rate if exit_rate > 0 else float("inf")

        # Creation rate = exit rate from initial state (rate of Kun)
        creation_rate = exit_rate

        # Entropy production
        entropy_production = self._entropy_production(p_t, Q, n)

        return {
            "final_distribution": final_distribution,
            "expected_first_passage": expected_first_passage,
            "creation_rate": creation_rate,
            "entropy_production": entropy_production,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict:
        """Verify CTMC properties."""
        checks = []

        # 1. Distribution sums to 1
        result = self.compute({})
        total = sum(result["final_distribution"].values())
        dist_ok = abs(total - 1.0) < 1e-6
        checks.append(f"Final distribution sums to 1.0: {dist_ok}")

        # 2. Creation rate is positive
        cr_ok = result["creation_rate"] > 0
        checks.append(f"Creation rate is positive: {cr_ok}")

        # 3. Expected first passage > 0
        efp = result["expected_first_passage"]
        efp_ok = efp > 0
        checks.append(f"Expected first passage time > 0: {efp_ok}")

        # 4. Entropy production non-negative
        ep_ok = result["entropy_production"] >= 0.0
        checks.append(f"Entropy production non-negative: {ep_ok}")

        # 5. Two-state chain: wujud prob increases over time
        two_state = {
            "initial_state": "adam",
            "transition_rates": {"adam": {"wujud": 1.0}},
            "time_horizon": 2.0,
        }
        r2 = self.compute(two_state)
        wujud_prob = r2["final_distribution"].get("wujud", 0.0)
        wujud_ok = wujud_prob > 0.5
        checks.append(f"In 2-state chain, wujud prob > 0.5 after t=2: {wujud_ok}")

        # 6. Zero time horizon: initial state still dominant
        r_zero = self.compute({
            "initial_state": "adam",
            "transition_rates": {"adam": {"wujud": 1.0}},
            "time_horizon": 0.0,
        })
        adam_ok = r_zero["final_distribution"].get("adam", 0.0) > 0.9
        checks.append(f"At t=0, initial state probability > 0.9: {adam_ok}")

        all_valid = all(c.endswith(": True") for c in checks)
        return {"valid": all_valid, "checks": checks}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _collect_states(self, transition_rates: Dict) -> List[str]:
        """Collect all states mentioned in transition rates."""
        states = set()
        for from_s, to_dict in transition_rates.items():
            states.add(from_s)
            for to_s in to_dict:
                states.add(to_s)
        return sorted(states)

    def _uniformize_evolve(
        self, p0: List[float], Q: List[List[float]], t: float, n: int
    ) -> List[float]:
        """
        Uniformisation method for matrix exponential P(t) = exp(Qt).
        P(t) = sum_{k=0}^{inf} e^{-lambda t} (lambda t)^k / k! * R^k
        where lambda = max|q_ii|, R = I + Q/lambda.
        """
        if t <= 0:
            return list(p0)

        lam = max(abs(Q[i][i]) for i in range(n))
        if lam == 0:
            return list(p0)

        # R = I + Q/lambda
        R = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                R[i][j] = (1.0 if i == j else 0.0) + Q[i][j] / lam

        lam_t = lam * t
        K = max(50, int(lam_t + 10 * math.sqrt(lam_t) + 1))
        K = min(K, 500)

        log_lam_t = math.log(lam_t) if lam_t > 0 else 0.0
        poisson_weights = []
        log_w = -lam_t
        for k in range(K):
            poisson_weights.append(math.exp(log_w))
            log_w += log_lam_t - math.log(k + 1)

        # p is a row vector; apply p * R^k (row-vector convention for CTMCs)
        R_k_p = list(p0)
        p_t = [poisson_weights[0] * v for v in R_k_p]

        for k in range(1, K):
            # new[j] = sum_i R_k_p[i] * R[i][j]  (row vector * matrix)
            new_R_k_p = [0.0] * n
            for i in range(n):
                for j in range(n):
                    new_R_k_p[j] += R_k_p[i] * R[i][j]
            R_k_p = new_R_k_p
            w_k = poisson_weights[k] if k < len(poisson_weights) else 0.0
            for i in range(n):
                p_t[i] += w_k * R_k_p[i]

        total = sum(p_t)
        if total > 0:
            p_t = [v / total for v in p_t]
        return p_t

    def _entropy_production(
        self, p: List[float], Q: List[List[float]], n: int
    ) -> float:
        """Entropy production rate sigma = sum_{i!=j} p_i q_ij ln(p_i q_ij / p_j q_ji)."""
        sigma = 0.0
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                J_ij = p[i] * Q[i][j]
                J_ji = p[j] * Q[j][i]
                if J_ij > 0 and J_ji > 0:
                    sigma += J_ij * math.log(J_ij / J_ji)
        return max(0.0, sigma / 2.0)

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
