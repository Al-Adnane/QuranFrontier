#!/usr/bin/env python3
"""
Sabr Temporal Discounting Model (QSM-056b)

Mathematical Framework: Dynamic programming, Bellman equation for patience,
intertemporal choice under willpower constraints, optimal patience policy.

Application: Modelling sabr (patience) as a dynamic programming problem
where an agent must resist temptation at each time step to secure a larger
future reward. The willpower reserve depletes with temptation and is
restored by sabr. Optimal policy via Bellman equation.

Islamic Source:
  Quran 2:153 ("inna Allah ma'a al-sabirin" -- Allah is with the patient);
  Quran 39:10 ("innama yuwaffa al-sabirun ajrahum bi-ghayri hisab" --
    the patient receive their reward without measure);
  Quran 94:5-6 ("fa-inna ma'a al-'usr yusra" -- indeed with hardship comes ease);
  Ibn al-Qayyim, 'Uddat al-Sabirin (The Provision of the Patient):
    sabr is of three types: sabr 'ala al-ta'a (on obedience), sabr 'an
    al-ma'siya (from sin), and sabr 'ala al-qadar (on Allah's decree).

Bellman equation for optimal patience policy V*(s):
  V*(s, t) = max{yield_now(s), -temptation_cost + gamma * V*(s', t+1)}
where:
  s = willpower reserve (state)
  temptation = distraction reducing willpower
  gamma = patience discount factor in [0,1] (close to 1 = patient)
  yield_now = immediate reward (giving in to temptation)

Optimal policy: wait if V*(s, t+1) > yield_now, else act now.
"""

from typing import Any, Dict, List, Optional
import math


class SabrTemporalDiscounting:
    """
    Sabr (patience) as dynamic programming with willpower dynamics.

    Islamic Source: Quran 2:153, 39:10, 94:5-6;
    Ibn al-Qayyim, 'Uddat al-Sabirin (the three types of patience).
    """

    model_id = "QSM-056b"
    islamic_source = (
        "Quran 2:153 (inna Allah ma'a al-sabirin), 39:10 (ajrahum bi-ghayri hisab), "
        "94:5-6 (inna ma'a al-'usr yusra); Ibn al-Qayyim, 'Uddat al-Sabirin"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Sabr Temporal Discounting Model"
        self.framework = "Dynamic Programming: Bellman Equation + Willpower Dynamics"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Markov Decision Process (MDP): (S, A, P, R, gamma)",
            "State space S: willpower reserve w in [0, 1]",
            "Actions A: {wait, yield} at each time step",
            "Transition: w_{t+1} = max(0, w_t - temptation * (1 - yield))",
            "Reward: R(wait) = 0, R(yield) = immediate_reward",
            "Terminal reward: future_reward if waited until end, 0 otherwise",
            "Bellman equation: V*(w,t) = max{R_yield, gamma * V*(w',t+1)}",
            "Optimal sabr policy pi*: pi*(w,t) = wait if V*(w,t+1)*gamma > R_yield",
            "Willpower integral: W = integral_0^T w(t) dt / T (average reserve)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Bellman: V*(w, t) = max{R_now, -temptation*dt + gamma*V*(w', t+1)}",
            "Willpower dynamics: w_{t+1} = clip(w_t - epsilon*temptation, 0, 1)",
            "Sabr value: V_sabr = gamma^T * future_reward (discounted future reward)",
            "Temptation value: V_tempt = immediate_reward",
            "Optimal wait condition: gamma^T * future_reward > immediate_reward",
            "Willpower reserve: W(t) = w_0 * exp(-lambda * t) + sabr_boost",
            "Patience discount factor: gamma in [0,1], higher = more patient",
            "Sabr ROI: S = future_reward / immediate_reward * gamma^T",
        ]

    def _bellman_backwards(self, future_reward: float, time_steps: int,
                           temptation: float, gamma: float,
                           initial_willpower: float) -> Dict[str, Any]:
        """
        Backward induction via Bellman equation.
        At each step t, agent can:
          - Wait: w decreases by temptation*drain_per_step, receive 0 now
          - Yield: receive immediate reward = temptation * future_reward * (1-t/T)
                   (larger temptation = larger immediate alternative)

        Returns optimal policy, value function trace, and willpower trace.
        """
        T = time_steps
        drain = float(self.config.get("willpower_drain", 0.05))

        # Build value function backwards
        # V[t] = optimal value starting from time t with willpower w
        # Simplify: treat willpower as scalar state, compute expected value

        # Terminal condition: V[T] = future_reward (if still waiting)
        V = [0.0] * (T + 1)
        V[T] = future_reward

        immediate_rewards = [
            temptation * future_reward * max(0.0, 1.0 - t / max(T, 1))
            for t in range(T + 1)
        ]

        policy = ["wait"] * (T + 1)
        willpower = [0.0] * (T + 1)
        willpower[0] = initial_willpower

        # Forward pass to compute willpower trajectory
        for t in range(T):
            if policy[t] == "wait":
                willpower[t + 1] = max(0.0, willpower[t] - drain * temptation)
            else:
                willpower[t + 1] = willpower[t]

        # Backward induction for optimal policy
        for t in range(T - 1, -1, -1):
            value_wait = gamma * V[t + 1]
            value_yield = immediate_rewards[t]
            if value_wait >= value_yield and willpower[t] > 0:
                V[t] = value_wait
                policy[t] = "wait"
            else:
                V[t] = value_yield
                policy[t] = "yield"

        return {
            "V0": V[0],
            "V_trace": V,
            "policy": policy,
            "willpower_trace": willpower,
            "immediate_rewards": [round(ir, 4) for ir in immediate_rewards],
        }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute sabr optimal patience policy via dynamic programming.

        Args:
            inputs: dict with:
                - future_reward (float): reward available at end of T steps, default 100.0
                - time_steps (int): number of decision periods T, default 10
                - temptation (float in [0,1]): strength of distraction/nafs, default 0.3
                - gamma (float in [0,1]): patience discount factor, default 0.95
                - initial_willpower (float in [0,1]): starting willpower reserve, default 1.0

        Returns:
            dict with:
                - optimal_policy: list of 'wait'/'yield' decisions per step
                - willpower_reserve: final willpower at end of T steps
                - sabr_value: V*(0) = optimal expected value from Bellman
                - patience_ratio: sabr_value / future_reward
                - sabr_score: composite patience effectiveness score
                - willpower_trace: willpower at each step
                - verse_reference: Islamic source
        """
        if not isinstance(inputs, dict):
            inputs = {}

        future_reward = float(inputs.get("future_reward", 100.0))
        time_steps = max(1, int(inputs.get("time_steps", 10)))
        temptation = float(inputs.get("temptation", 0.3))
        temptation = max(0.0, min(1.0, temptation))
        gamma = float(inputs.get("gamma", 0.95))
        gamma = max(0.0, min(1.0, gamma))
        initial_willpower = float(inputs.get("initial_willpower", 1.0))
        initial_willpower = max(0.0, min(1.0, initial_willpower))

        result = self._bellman_backwards(
            future_reward, time_steps, temptation, gamma, initial_willpower
        )

        optimal_policy = result["policy"]
        willpower_trace = result["willpower_trace"]
        sabr_value = result["V0"]
        willpower_reserve = willpower_trace[-1] if willpower_trace else 0.0

        # Patience ratio: how close to full future reward is achieved
        patience_ratio = min(1.0, sabr_value / max(future_reward, 1e-10))

        # Count wait steps
        wait_count = sum(1 for p in optimal_policy if p == "wait")
        wait_fraction = wait_count / max(1, len(optimal_policy))

        # Average willpower reserve
        avg_willpower = sum(willpower_trace) / max(1, len(willpower_trace))

        # Sabr score: combination of patience_ratio, wait_fraction, and avg_willpower
        sabr_score = round(
            0.4 * patience_ratio + 0.4 * wait_fraction + 0.2 * avg_willpower,
            4
        )

        return {
            "optimal_policy": optimal_policy,
            "willpower_reserve": round(willpower_reserve, 4),
            "sabr_value": round(sabr_value, 4),
            "patience_ratio": round(patience_ratio, 4),
            "sabr_score": sabr_score,
            "willpower_trace": [round(w, 4) for w in willpower_trace],
            "wait_fraction": round(wait_fraction, 4),
            "avg_willpower": round(avg_willpower, 4),
            "future_reward": future_reward,
            "time_steps": time_steps,
            "temptation": temptation,
            "gamma": gamma,
            "verse_reference": "Quran 2:153, 39:10, 94:5-6",
            "islamic_source": self.islamic_source,
            "framework": self.framework,
        }

    def verify(self) -> Dict[str, Any]:
        """Verify model correctness via internal consistency checks."""
        checks = []

        # Check 1: High gamma (patient) → higher sabr score than low gamma
        r_patient = self.compute({
            "future_reward": 100.0, "time_steps": 5,
            "temptation": 0.2, "gamma": 0.99,
        })
        r_impatient = self.compute({
            "future_reward": 100.0, "time_steps": 5,
            "temptation": 0.2, "gamma": 0.3,
        })
        checks.append({
            "name": "patient_gamma_higher_sabr",
            "passed": r_patient["sabr_score"] >= r_impatient["sabr_score"],
        })

        # Check 2: Sabr score in [0, 1]
        checks.append({
            "name": "sabr_score_in_unit_interval",
            "passed": 0.0 <= r_patient["sabr_score"] <= 1.0,
        })

        # Check 3: Willpower reserve in [0, 1]
        checks.append({
            "name": "willpower_reserve_in_unit_interval",
            "passed": 0.0 <= r_patient["willpower_reserve"] <= 1.0,
        })

        # Check 4: High temptation depletes willpower more
        r_low_t = self.compute({"temptation": 0.1, "time_steps": 10, "gamma": 0.9})
        r_high_t = self.compute({"temptation": 0.9, "time_steps": 10, "gamma": 0.9})
        checks.append({
            "name": "high_temptation_lower_willpower",
            "passed": r_high_t["willpower_reserve"] <= r_low_t["willpower_reserve"],
        })

        # Check 5: compute returns required keys
        result = self.compute({})
        for key in ["optimal_policy", "willpower_reserve", "sabr_value"]:
            checks.append({
                "name": f"key_{key}_present",
                "passed": key in result,
            })

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks, "model_id": self.model_id}


if __name__ == "__main__":
    model = SabrTemporalDiscounting()
    result = model.compute({
        "future_reward": 100.0,
        "time_steps": 10,
        "temptation": 0.3,
        "gamma": 0.95,
        "initial_willpower": 1.0,
    })
    print(f"Optimal policy: {result['optimal_policy']}")
    print(f"Sabr value: {result['sabr_value']}")
    print(f"Patience ratio: {result['patience_ratio']}")
    print(f"Willpower reserve: {result['willpower_reserve']}")
    print(f"Sabr score: {result['sabr_score']}")
    v = model.verify()
    print(f"Verification: {v['valid']}")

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
