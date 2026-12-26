"""
Active Inference and the Free Energy Principle in Perception
============================================================
Field: Variational Bayesian mechanics of perception and action (Friston 2010).
Core object: Generative model p(o, s) = p(o|s) p(s) where:
  o = observations (sensory data)
  s = hidden states (causes of observations)
  q(s) = approximate posterior (recognition density)
  F[q] = variational free energy = E_q[log q(s) - log p(o,s)]
       = KL[q(s) || p(s|o)] - log p(o)  [variational bound on surprise]

Free energy decomposition:
  F = accuracy + complexity
    = -E_q[log p(o|s)] + KL[q(s) || p(s)]

  For Gaussian q(s) = N(μ_s, Σ_s) and p(s) = N(μ_p, Σ_p):
    KL[q||p] = ½ [ Tr(Σ_p^{-1} Σ_s) + (μ_p-μ_s)^T Σ_p^{-1} (μ_p-μ_s) - n + ln|Σ_p|/|Σ_s| ]

  For Gaussian likelihood p(o|s) = N(g(s), Σ_o):
    Accuracy = -½ (o - g(s))^T Σ_o^{-1} (o - g(s)) + const

Active inference: agents minimize F through:
  - Perceptual inference: update q(s) to minimize F (perception)
  - Active inference: select actions a to minimize expected F (action)

Predictive coding implementation:
  Top-down prediction: μ̂ = g(μ_s)  (predicted observation)
  Prediction error: ε = o - μ̂
  State update: dμ_s/dt = -∂F/∂μ_s = Π_s · (μ_p - μ_s) + g'(μ_s)^T · Π_o · ε
  Precision: Π_o = Σ_o^{-1} (sensory precision), Π_s = Σ_s^{-1} (prior precision)

Hierarchical predictive coding:
  Level l has state μ^l, precision Π^l
  Prediction: μ̂^{l-1} = g^l(μ^l)
  Error: ε^{l-1} = μ^{l-1} - μ̂^{l-1}
  Each level predicts the level below; errors propagate upward.

Empirical grounding:
  - FEP explains perception, attention, and pathological inference (hallucinations)
    Friston 2010, Nature Reviews Neuroscience.
  - Predictive coding implemented in cortical hierarchy
    Rao & Ballard 1999, Nature Neuroscience.
  - Precision weighting ↔ dopaminergic neuromodulation
    Friston et al. 2012, Neuron.
  - Active inference unifies reflex arcs and deliberate action
    Friston et al. 2016, Neural Computation.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.special import expit  # logistic sigmoid


# ──────────────────────────────────────────────────────────────────────────────
# Generative model
# ──────────────────────────────────────────────────────────────────────────────

class GenerativeModel:
    """
    Univariate Gaussian generative model for 1D perception.

    Model:
      p(s)   = N(μ_p, σ_p²)         [prior over hidden state]
      p(o|s) = N(g(s), σ_o²)        [likelihood]
      g(s)   = s                     [linear observation function]

    Approximate posterior:
      q(s)   = N(μ_q, σ_q²)

    Free energy:
      F = -E_q[log p(o|s)] + KL[q(s) || p(s)]
        = ½ Π_o (o - μ_q)²  +  ½ Π_s (μ_q - μ_p)²
          - ½ log(Π_s σ_q²)  +  ½ (Π_s σ_q² - 1)  + const

    where Π_o = 1/σ_o², Π_s = 1/σ_p².
    """

    def __init__(
        self,
        prior_mean: float = 0.0,
        prior_precision: float = 1.0,
        likelihood_precision: float = 4.0,
    ):
        """
        Parameters
        ----------
        prior_mean : float
            μ_p — expected hidden state under prior p(s).
        prior_precision : float
            Π_s = 1/σ_p² — precision (inverse variance) of prior.
        likelihood_precision : float
            Π_o = 1/σ_o² — precision of sensory channel.
        """
        self.mu_p = prior_mean
        self.Pi_s = prior_precision
        self.Pi_o = likelihood_precision

    def g(self, mu_s: float) -> float:
        """Observation function: g(s) = s (identity mapping)."""
        return mu_s

    def g_prime(self, mu_s: float) -> float:  # noqa: ARG002
        """Jacobian of g: g'(s) = 1 for linear model."""
        return 1.0

    def free_energy(
        self,
        obs: float,
        q_mean: float,
        q_precision: float,
    ) -> float:
        """
        F = ½ Π_o (o - g(μ_q))²       [accuracy term — prediction error]
          + ½ Π_s (μ_q - μ_p)²        [complexity term — KL to prior mean]
          + ½ (Π_s/q_precision - 1)   [complexity term — KL covariance part]
          - ½ log(Π_s/q_precision)    [complexity term — entropy]

        Returns scalar free energy F.
        """
        pred_error = obs - self.g(q_mean)
        accuracy = 0.5 * self.Pi_o * pred_error ** 2
        kl_mean = 0.5 * self.Pi_s * (q_mean - self.mu_p) ** 2
        ratio = self.Pi_s / max(q_precision, 1e-12)
        kl_cov = 0.5 * (ratio - 1.0 - np.log(ratio))
        return accuracy + kl_mean + kl_cov

    def gradient_dF_dmu(self, obs: float, q_mean: float) -> float:
        """
        ∂F/∂μ_q = -Π_o · g'(μ_q) · (o - g(μ_q))  +  Π_s · (μ_q - μ_p)
                = -Π_o · ε  +  Π_s · (μ_q - μ_p)

        The first term is the precision-weighted prediction error.
        The second term is the prior penalty.
        """
        pred_error = obs - self.g(q_mean)
        return -self.Pi_o * self.g_prime(q_mean) * pred_error + self.Pi_s * (q_mean - self.mu_p)

    def update_beliefs(
        self,
        obs: float,
        n_steps: int = 50,
        learning_rate: float = 0.1,
        q_mean_init: Optional[float] = None,
    ) -> Dict:
        """
        Gradient descent on F with respect to μ_q.
        Implements perceptual inference.

        μ_q^{t+1} = μ_q^t - η · ∂F/∂μ_q

        Analytical posterior for linear Gaussian:
          μ_q* = (Π_o · o + Π_s · μ_p) / (Π_o + Π_s)
          Π_q* = Π_o + Π_s

        Returns trajectory of μ_q and F over iterations.
        """
        # Initialize belief at prior mean (or custom)
        mu_q = q_mean_init if q_mean_init is not None else self.mu_p
        q_prec = self.Pi_s  # start at prior precision

        mu_trajectory: List[float] = [mu_q]
        F_trajectory: List[float] = [self.free_energy(obs, mu_q, q_prec)]
        error_trajectory: List[float] = [obs - self.g(mu_q)]

        for _ in range(n_steps):
            grad = self.gradient_dF_dmu(obs, mu_q)
            mu_q = mu_q - learning_rate * grad
            # Posterior precision (analytically exact for linear Gaussian)
            q_prec = self.Pi_o + self.Pi_s
            F = self.free_energy(obs, mu_q, q_prec)
            mu_trajectory.append(mu_q)
            F_trajectory.append(F)
            error_trajectory.append(obs - self.g(mu_q))

        # Analytical Bayes-optimal posterior
        mu_optimal = (self.Pi_o * obs + self.Pi_s * self.mu_p) / (self.Pi_o + self.Pi_s)
        F_optimal = self.free_energy(obs, mu_optimal, self.Pi_o + self.Pi_s)

        return {
            "mu_trajectory": np.array(mu_trajectory),
            "F_trajectory": np.array(F_trajectory),
            "error_trajectory": np.array(error_trajectory),
            "mu_final": mu_q,
            "mu_optimal": mu_optimal,
            "F_final": F_trajectory[-1],
            "F_optimal": F_optimal,
            "convergence_error": abs(mu_q - mu_optimal),
            "n_steps": n_steps,
        }


# ──────────────────────────────────────────────────────────────────────────────
# Hierarchical Predictive Coding Network
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class CorticalLevel:
    """
    Single level of a hierarchical predictive coding network.

    Attributes
    ----------
    mu : float
        State estimate at this level (mean of q(s^l)).
    Pi : float
        Precision at this level.
    level_id : int
        Level index (0 = sensory, higher = more abstract).
    """
    mu: float
    Pi: float
    level_id: int
    prediction_error: float = 0.0
    prediction: float = 0.0


class PredictiveCodingNetwork:
    """
    Three-level hierarchical predictive coding network.

    Architecture (Rao & Ballard 1999):
      Level 2 (Prefrontal)     — high-level context / prior
      Level 1 (Association)    — intermediate representation
      Level 0 (Primary cortex) — sensory input

    Each level l generates a prediction of level l-1:
      pred^{l→l-1} = g^l(μ^l)  (identity here; extend to nonlinear)
    Prediction error at level l-1:
      ε^{l-1} = μ^{l-1} - pred^{l→l-1}
    State update (gradient descent on total F):
      dμ^l/dt = -∂F/∂μ^l
              = Π^{l+1} · ε^l  -  Π^l · ε^{l-1}

    Total free energy:
      F_total = Σ_l  ½ Π^l (ε^{l-1})²
    """

    def __init__(
        self,
        level_precisions: Tuple[float, float, float] = (8.0, 2.0, 0.5),
        level_init_means: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        learning_rate: float = 0.05,
    ):
        """
        Parameters
        ----------
        level_precisions : tuple
            (Π_0, Π_1, Π_2) — precision at each level.
            High Π_0 = trust senses; high Π_2 = strong top-down prior.
        level_init_means : tuple
            Initial state estimates at each level.
        learning_rate : float
            Step size for gradient descent.
        """
        self.eta = learning_rate
        self.levels = [
            CorticalLevel(mu=level_init_means[l], Pi=level_precisions[l], level_id=l)
            for l in range(3)
        ]
        self.F_history: List[float] = []
        self.mu_history: List[Tuple[float, float, float]] = []

    def _prediction_errors(self, obs: float) -> List[float]:
        """
        Compute prediction errors at each level given observation.
        ε^0 = obs - g(μ^1)   [sensory error]
        ε^1 = μ^1 - g(μ^2)  [intermediate error]
        (ε^2 = μ^2 - μ_prior, treated as prior error with prior=0)
        """
        errors = [
            obs - self.levels[1].mu,          # ε^0: sensory prediction error
            self.levels[1].mu - self.levels[2].mu,  # ε^1: intermediate error
            self.levels[2].mu - 0.0,           # ε^2: prior error (prior mean=0)
        ]
        return errors

    def total_free_energy(self, obs: float) -> float:
        """
        F = ½ Σ_l Π^l (ε^{l-1})²
        """
        errors = self._prediction_errors(obs)
        return 0.5 * sum(
            self.levels[l].Pi * errors[l] ** 2 for l in range(3)
        )

    def forward(self, obs: float) -> Dict:
        """
        Single forward pass: compute predictions and prediction errors.
        Predictions flow downward (top-down); errors flow upward (bottom-up).
        """
        errors = self._prediction_errors(obs)
        for l, level in enumerate(self.levels):
            level.prediction_error = errors[l]
            level.prediction = self.levels[l + 1].mu if l < 2 else 0.0
        return {
            "obs": obs,
            "errors": errors,
            "predictions": [l.prediction for l in self.levels],
        }

    def update(self, obs: float) -> float:
        """
        One gradient-descent update step on all levels simultaneously.

        dμ^1/dt = Π^1 · ε^0 - Π^2 · ε^1   [driven by sensory + intermediate errors]
        dμ^2/dt = Π^2 · ε^1 - Π^3 · ε^2   [driven by intermediate + prior errors]
        (μ^0 = obs, fixed; μ^2 drives toward prior = 0)

        Returns total free energy after update.
        """
        info = self.forward(obs)
        errors = info["errors"]

        # Gradient at level 1: Π^0*ε^0 pulls toward obs; Π^1*ε^1 pulls toward level-2
        dmu1 = self.levels[0].Pi * errors[0] - self.levels[1].Pi * errors[1]
        # Gradient at level 2: Π^1*ε^1 pulls toward level-1; Π^2*ε^2 pulls toward prior
        dmu2 = self.levels[1].Pi * errors[1] - self.levels[2].Pi * errors[2]

        self.levels[1].mu += self.eta * dmu1
        self.levels[2].mu += self.eta * dmu2

        F = self.total_free_energy(obs)
        self.F_history.append(F)
        self.mu_history.append(
            (obs, self.levels[1].mu, self.levels[2].mu)
        )
        return F

    def run(self, observations: np.ndarray, reset: bool = True) -> Dict:
        """
        Process a sequence of observations, updating beliefs at each step.

        Parameters
        ----------
        observations : np.ndarray, shape (T,)
            Time series of sensory inputs.
        reset : bool
            If True, reset state history before running.

        Returns
        -------
        dict with F_history, mu_history, final prediction errors.
        """
        if reset:
            self.F_history = []
            self.mu_history = []
            for level in self.levels:
                level.mu = 0.0

        for obs in observations:
            self.update(float(obs))

        mu_arr = np.array(self.mu_history)
        return {
            "F_trajectory": np.array(self.F_history),
            "mu_sensory": mu_arr[:, 0],
            "mu_level1": mu_arr[:, 1],
            "mu_level2": mu_arr[:, 2],
            "final_F": self.F_history[-1] if self.F_history else float("nan"),
            "final_errors": self._prediction_errors(float(observations[-1])),
        }


# ──────────────────────────────────────────────────────────────────────────────
# Active Inference Agent
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class ActiveInferenceAgent:
    """
    Active inference agent minimizing variational free energy
    through both perceptual inference and action selection.

    State: (μ_s, Π_s) — mean and precision of q(s)
    Action space: discrete {-Δ, 0, +Δ} (move toward preferred state)
    Preferred state (prior): μ_p_preferred (agent 'wants' to be here)

    Generative model:
      p(o|s) = N(s, 1/Π_o)
      p(s)   = N(μ_pref, 1/Π_s_prior)

    Expected free energy G(a) for action a:
      G(a) = E_{p(o|s,a)}[F]  ≈ -E[log p(o)] - H[q(s|a)]
    Agent selects action minimizing G (expected surprise).
    """

    mu_s: float = 0.0
    Pi_s: float = 1.0
    Pi_o: float = 4.0
    mu_pref: float = 2.0         # preferred hidden state (target position)
    Pi_s_prior: float = 0.5      # prior precision
    action_step: float = 0.5     # Δ — step size for discrete actions
    learning_rate: float = 0.15

    def __post_init__(self):
        self._obs_history: List[float] = []
        self._action_history: List[float] = []
        self._F_history: List[float] = []
        self._mu_history: List[float] = []
        self._gen_model = GenerativeModel(
            prior_mean=self.mu_pref,
            prior_precision=self.Pi_s_prior,
            likelihood_precision=self.Pi_o,
        )

    def observe(self, obs: float, n_steps: int = 10) -> float:
        """
        Perceptual inference: update μ_s to minimize F given obs.
        Returns updated μ_s.
        """
        result = self._gen_model.update_beliefs(
            obs=obs,
            n_steps=n_steps,
            learning_rate=self.learning_rate,
            q_mean_init=self.mu_s,
        )
        self.mu_s = result["mu_final"]
        F = result["F_final"]
        self._obs_history.append(obs)
        self._F_history.append(F)
        self._mu_history.append(self.mu_s)
        return self.mu_s

    def expected_free_energy(self, action: float) -> float:
        """
        G(a) = E_q[F(o, s + a)]
        Approximated as F evaluated at expected next state μ_s + a.
        Agents with strong preferences: G ≈ (μ_s + a - μ_pref)² · Π_prior
        """
        next_state = self.mu_s + action
        # Epistemic value (entropy of q after action, estimated)
        epistemic = 0.5 / max(self.Pi_o + self.Pi_s_prior, 1e-12)
        # Pragmatic value (divergence from preferred state)
        pragmatic = 0.5 * self.Pi_s_prior * (next_state - self.mu_pref) ** 2
        return pragmatic - epistemic

    def act(self) -> float:
        """
        Select action minimizing expected free energy G(a).
        Action space: {-Δ, 0, +Δ} — move left, stay, or move right.
        """
        actions = [-self.action_step, 0.0, self.action_step]
        G_values = [self.expected_free_energy(a) for a in actions]
        best_action = actions[int(np.argmin(G_values))]
        self._action_history.append(best_action)
        return best_action

    def simulate(self, T: int = 100, env_noise_std: float = 0.3) -> Dict:
        """
        Simulate agent for T timesteps.
        Environment: hidden state drifts toward 0; agent acts to reach mu_pref.
        Observations: o_t = s_t + N(0, noise_std²)

        Returns trajectory of μ_s, actions, F, and observations.
        """
        rng = np.random.RandomState(42)
        s_true = 0.0  # true environmental state starts at 0
        self.mu_s = 0.0
        self._obs_history = []
        self._action_history = []
        self._F_history = []
        self._mu_history = []

        s_trajectory = [s_true]

        for t in range(T):
            # Noisy observation
            obs = s_true + rng.randn() * env_noise_std

            # Perceptual inference
            self.observe(obs)

            # Action selection
            action = self.act()

            # Environment responds to action (agent moves toward preferred state)
            s_true = s_true + action + rng.randn() * 0.05
            s_trajectory.append(s_true)

        return {
            "T": T,
            "s_trajectory": np.array(s_trajectory[:-1]),
            "obs_trajectory": np.array(self._obs_history),
            "mu_trajectory": np.array(self._mu_history),
            "action_trajectory": np.array(self._action_history),
            "F_trajectory": np.array(self._F_history),
            "mu_preferred": self.mu_pref,
            "F_initial": float(self._F_history[0]) if self._F_history else float("nan"),
            "F_final": float(self._F_history[-1]) if self._F_history else float("nan"),
            "F_reduction_pct": float(
                (self._F_history[0] - self._F_history[-1])
                / max(abs(self._F_history[0]), 1e-12) * 100
            ) if self._F_history else 0.0,
            "mean_final_error": float(
                np.mean(np.abs(np.array(self._mu_history[-10:]) - self.mu_pref))
            ) if self._F_history else float("nan"),
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ──────────────────────────────────────────────────────────────────────────────
# Demo
# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 68)
    print("ACTIVE INFERENCE AND FREE ENERGY PRINCIPLE — Demo")
    print("=" * 68)

    # ---- 1. Single GenerativeModel: perceptual inference ----
    print("\n[1] Generative Model — Perceptual Inference")
    print("    Prior: N(μ_p=0, σ_p²=1)  |  Likelihood precision Π_o=4")
    gm = GenerativeModel(prior_mean=0.0, prior_precision=1.0, likelihood_precision=4.0)

    obs_values = [1.5, -1.0, 3.0]
    for obs in obs_values:
        result = gm.update_beliefs(obs=obs, n_steps=50, learning_rate=0.1)
        print(f"\n    Observation o = {obs:.1f}")
        print(f"      Initial F      : {result['F_trajectory'][0]:.4f}")
        print(f"      Final F        : {result['F_final']:.4f}")
        print(f"      μ_q (learned)  : {result['mu_final']:.4f}")
        print(f"      μ_q (Bayesian) : {result['mu_optimal']:.4f}")
        print(f"      Convergence err: {result['convergence_error']:.6f}")

    # Show F decreasing over gradient steps
    result50 = gm.update_beliefs(obs=2.0, n_steps=50)
    print(f"\n    F over gradient descent (obs=2.0):")
    steps_to_show = [0, 5, 10, 20, 49]
    for step in steps_to_show:
        print(f"      Step {step:3d}: F = {result50['F_trajectory'][step]:.6f},"
              f"  μ_q = {result50['mu_trajectory'][step]:.4f},"
              f"  ε = {result50['error_trajectory'][step]:.4f}")

    # ---- 2. Hierarchical Predictive Coding ----
    print("\n[2] Hierarchical Predictive Coding Network (3 levels)")
    print("    Precisions: Π_0=8 (sensory), Π_1=2 (intermediate), Π_2=0.5 (prior)")
    pcn = PredictiveCodingNetwork(
        level_precisions=(8.0, 2.0, 0.5),
        learning_rate=0.05,
    )

    # Sinusoidal signal with noise
    T = 80
    t_arr = np.linspace(0, 4 * np.pi, T)
    signal = np.sin(t_arr) + 0.5 * np.sin(3 * t_arr)
    observations = signal + np.random.RandomState(7).randn(T) * 0.3

    run_result = pcn.run(observations)

    print(f"    Signal length T = {T}")
    print(f"    Initial F: {run_result['F_trajectory'][0]:.6f}")
    print(f"    Final F  : {run_result['final_F']:.6f}")
    print(f"    F reduction: {(1 - run_result['final_F']/run_result['F_trajectory'][0])*100:.1f}%")
    print(f"    Final prediction errors:")
    errors = run_result["final_errors"]
    print(f"      ε^0 (sensory)      : {errors[0]:.6f}")
    print(f"      ε^1 (intermediate) : {errors[1]:.6f}")
    print(f"      ε^2 (prior)        : {errors[2]:.6f}")

    # Show convergence at selected timesteps
    print(f"\n    F trajectory (selected steps):")
    for step in [0, 10, 20, 40, 79]:
        print(f"      t={step:3d}: F={run_result['F_trajectory'][step]:.6f},"
              f"  μ^1={run_result['mu_level1'][step]:.4f},"
              f"  μ^2={run_result['mu_level2'][step]:.4f}")

    # ---- 3. Active Inference Agent ----
    print("\n[3] Active Inference Agent Simulation")
    print("    Agent starts at s=0, prefers s=2.0, acts to minimize expected F")
    agent = ActiveInferenceAgent(
        mu_s=0.0,
        Pi_o=4.0,
        mu_pref=2.0,
        Pi_s_prior=0.5,
        action_step=0.4,
        learning_rate=0.15,
    )

    sim = agent.simulate(T=80, env_noise_std=0.25)
    print(f"    T = {sim['T']} timesteps, preferred state = {sim['mu_preferred']}")
    print(f"    Initial F : {sim['F_initial']:.4f}")
    print(f"    Final F   : {sim['F_final']:.4f}")
    print(f"    F reduction: {sim['F_reduction_pct']:.1f}%")
    print(f"    Mean |μ_s - μ_pref| (last 10 steps): {sim['mean_final_error']:.4f}")

    print(f"\n    State trajectory (selected steps):")
    for t in [0, 10, 20, 40, 60, 79]:
        print(f"      t={t:3d}: s_true={sim['s_trajectory'][t]:.3f},"
              f"  μ_s={sim['mu_trajectory'][t]:.3f},"
              f"  action={sim['action_trajectory'][t]:+.2f},"
              f"  F={sim['F_trajectory'][t]:.4f}")

    # ---- 4. Precision weighting (attention) ----
    print("\n[4] Precision Weighting — Effect of Attention on Inference")
    print("    High Π_o = attend to senses; Low Π_o = rely on prior")
    obs = 1.5
    for Pi_o in [0.5, 1.0, 4.0, 16.0]:
        gm_test = GenerativeModel(prior_mean=0.0, prior_precision=1.0,
                                  likelihood_precision=Pi_o)
        result = gm_test.update_beliefs(obs=obs, n_steps=50)
        mu_opt = result["mu_optimal"]
        weight = Pi_o / (Pi_o + 1.0)
        print(f"    Π_o={Pi_o:5.1f}: μ_q* = {mu_opt:.3f}  (obs weight={weight:.2f},"
              f"  prior weight={1-weight:.2f})")

    print("\n" + "=" * 68)
    print("Done.")

